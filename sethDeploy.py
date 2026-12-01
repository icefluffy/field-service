#!/usr/bin/env python3
"""Prepare: python3 /mnt/sethDeploy.py --prepare
Deploy after restart: python3 /mnt/sethDeploy.py

Installed modules that changed are staged and upgraded after a restart.
Modules that are not installed (new on GitHub, or changed) are copied to the
addons folder right away and the Apps list is updated, so they can be
installed once from Apps. No restart is needed for those.
"""
import argparse
import ast
import base64
import fcntl
import getpass
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xmlrpc.client

# Login settings live outside this script, so a new copy from GitHub never
# overwrites them. Create once on the server (chmod 600):
#   /mnt/.fsmdeploy/settings.json
#   {"db": "20260921", "user": "vanherck.s", "password": "...",
#    "url": "http://localhost:8069"}
# Leave "password" empty to be asked for it. Environment variables FSM_DB,
# FSM_USER, FSM_PASSWORD and FSM_URL override the file.
SETTINGS = Path(os.environ.get("FSM_SETTINGS", "/mnt/.fsmdeploy/settings.json"))


def _settings():
    values = {}
    if SETTINGS.is_file():
        try:
            values = json.loads(SETTINGS.read_text())
        except ValueError as exc:
            raise SystemExit(f"ERROR: {SETTINGS} is not valid JSON: {exc}")
    for key in ("url", "db", "user", "password"):
        env = os.environ.get("FSM_" + key.upper())
        if env is not None:
            values[key] = env
    return values


_S = _settings()
URL = _S.get("url") or "http://localhost:8069"
DB = _S.get("db", "")
USER = _S.get("user", "")
PASSWORD = _S.get("password", "")

BRANCH = os.environ.get("FSM_BRANCH", "")
# Repositories whose installed modules are deployed. Module names must be
# unique across them. "project" is an optional full copy of the checkout.
REPOSITORIES = [
    {"name": "field-service",
     "url": "https://github.com/icefluffy/field-service.git",
     "branch": BRANCH, "project": Path("/mnt/field-service")},
    {"name": "stock-logistics-request",
     "url": "https://github.com/icefluffy/stock-logistics-request.git",
     "branch": "18.0", "project": None},
]
ADDONS = Path("/mnt/extra-addons")
STATE = Path("/mnt/.fsmdeploy")
BASELINE = STATE / "successful.json"
PENDING = STATE / "pending.json"


def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def save(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    os.replace(temp, path)


def connect():
    password = PASSWORD or getpass.getpass(f"Odoo password for {USER}: ")
    common = xmlrpc.client.ServerProxy(URL + "/xmlrpc/2/common")
    uid = common.authenticate(DB, USER, password, {})
    if not uid:
        raise RuntimeError("Odoo authentication failed")
    proxy = xmlrpc.client.ServerProxy(URL + "/xmlrpc/2/object", allow_none=True)

    def call(model, method, *args, **kwargs):
        return proxy.execute_kw(DB, uid, password, model, method, list(args), kwargs)
    return call


def modules_in(root):
    return {p.name: p for p in root.iterdir()
            if p.is_dir() and (p / "__manifest__.py").is_file()}


def digest(folder):
    h = hashlib.sha256()
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder)
        if any(x in {".git", "__pycache__", ".pytest_cache"} for x in rel.parts):
            continue
        if p.suffix in {".pyc", ".pyo"}:
            continue
        if p.is_symlink():
            raise RuntimeError(f"Symlink not supported in module: {p}")
        if p.is_file():
            h.update(str(rel).encode())
            h.update(b"\0")
            h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def version(folder):
    try:
        text = (folder / "__manifest__.py").read_text()
        return ast.literal_eval(text).get("version", "?")
    except Exception:
        return "?"


def installed(call):
    rows = call("ir.module.module", "search_read", [["state", "=", "installed"]], fields=["name"])
    return {r["name"]: r["id"] for r in rows}


def copy_available(source, temp, baseline):
    """Copy modules that are not installed: new ones and changed ones.

    Returns the copied names. The fingerprint is stored in the baseline, so a
    module installed later from Apps is not upgraded again on the next run
    unless it changes on GitHub.
    """
    copied = []
    backup_root = STATE / "backup-not-installed"
    for name, folder in sorted(source.items()):
        destination = ADDONS / name
        if destination.is_symlink():
            raise RuntimeError(f"Refusing to replace symlink: {destination}")
        fingerprint = digest(folder)
        if destination.exists() and digest(destination) == fingerprint:
            baseline["modules"][name] = fingerprint
            continue
        label = "NEW"
        if destination.exists():
            label = "UPDATED not installed"
            old = backup_root / name
            if old.exists():
                shutil.rmtree(old)
            shutil.copytree(destination, old)
        replacement = temp / (name + "-available")
        shutil.copytree(folder, replacement)
        if destination.exists():
            shutil.rmtree(destination)
        shutil.move(str(replacement), str(destination))
        baseline["modules"][name] = fingerprint
        copied.append(name)
        print(f"{label}: {name} ({version(folder)})")
    return copied


def prepare():
    call = connect()
    live = installed(call)

    baseline = load(BASELINE, {"database": DB, "modules": {}})
    if baseline.get("database") != DB:
        raise RuntimeError(
            "Saved deployment state belongs to another database"
        )

    previous_pending = load(
        PENDING,
        {"database": DB, "modules": {}},
    )
    if previous_pending.get("database") != DB:
        raise RuntimeError(
            "Pending deployment belongs to another database"
        )

    unfinished = set(previous_pending.get("modules", {}))

    STATE.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="checkout-", dir=STATE) as temp:
        source = {}
        checkouts = []
        commits = {}
        for repo in REPOSITORIES:
            checkout = Path(temp) / repo["name"]
            cmd = ["git", "clone", "--depth", "1"]
            if repo["branch"]:
                cmd += ["--branch", repo["branch"]]
            subprocess.run(cmd + [repo["url"], str(checkout)], check=True)
            commits[repo["name"]] = subprocess.check_output(
                ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True
            ).strip()
            found = modules_in(checkout)
            if not found:
                raise RuntimeError(f"No module directories found at the root of {repo['name']}")
            duplicate = sorted(set(found) & set(source))
            if duplicate:
                raise RuntimeError(f"Module(s) in more than one repository: {', '.join(duplicate)}")
            source.update(found)
            checkouts.append((repo, checkout))
        commit = ", ".join(f"{n} {c[:12]}" for n, c in commits.items())
        removed = sorted((set(baseline["modules"]) & set(live)) - set(source))
        if removed:
            raise RuntimeError("Previously deployed installed modules disappeared from GitHub; review manually: " + ", ".join(removed))
        missing_unfinished = sorted(
            (unfinished & set(live)) - set(source)
        )
        if missing_unfinished:
            raise RuntimeError(
                "Unfinished installed modules disappeared from GitHub: "
                + ", ".join(missing_unfinished)
            )

        wanted = {}

        for name in sorted(source):
            if name not in live:
                continue

            fingerprint = digest(source[name])

            if (
                baseline["modules"].get(name) == fingerprint
                and name not in unfinished
            ):
                print(f"SKIP unchanged: {name}")
                continue

            reason = "RETRY" if name in unfinished else "CHANGED"
            current = ADDONS / name
            old = version(current) if current.is_dir() else "not present"
            print(f"{reason}: {name} ({old} -> {version(source[name])})")
            wanted[name] = fingerprint
            
        # Refresh full repository copies, including root-level files.
        for repo, checkout in checkouts:
            project = repo["project"]
            if not project:
                continue
            if project.is_symlink():
                raise RuntimeError(f"Refusing to replace a symlink: {project}")
            if project.exists():
                shutil.rmtree(project)
            shutil.copytree(checkout, project)
            print(f"Full GitHub repository copied to {project}")

        # Modules that are not installed: copy now and refresh the Apps list.
        available = {n: p for n, p in source.items()
                     if n not in live and n not in unfinished}
        copied = copy_available(available, Path(temp), baseline)
        save(BASELINE, baseline)
        if copied:
            call("ir.module.module", "update_list")
            print("\nApps list updated. Install once from Apps (remove the 'Apps' filter): "
                  + ", ".join(copied))

        if not wanted:
            print("No changed installed modules. No restart or upgrade needed.")
            return 0
        backup = Path(
            tempfile.mkdtemp(
                prefix=f"backup-{commits['field-service'][:12]}-",
                dir=STATE,
            )
        )
        originals = []
        try:
            for name in sorted(wanted):
                destination = ADDONS / name
                if destination.is_symlink():
                    raise RuntimeError(f"Refusing to replace symlink: {destination}")
                if destination.exists():
                    old = backup / name
                    if old.exists():
                        raise RuntimeError(f"Backup already exists; review manually: {old}")
                    shutil.copytree(destination, old)
                    originals.append((destination, old))
                else:
                    originals.append((destination, None))
                replacement = Path(temp) / (name + "-ready")
                shutil.copytree(source[name], replacement)
                if destination.exists():
                    shutil.rmtree(destination)
                shutil.move(str(replacement), str(destination))
            pending = {"database": DB, "commit": commit, "modules": wanted, "backup": str(backup)}
            save(PENDING, pending)
        except Exception:
            for destination, old in reversed(originals):
                if destination.exists():
                    shutil.rmtree(destination)
                if old:
                    shutil.copytree(old, destination)
            raise
        print("\nPending: " + ", ".join(sorted(wanted)))
        print("Git commit: " + commit)
        print("Source backup: " + str(backup))
        print("Restart odoo18, reconnect, then run python3 /mnt/sethDeploy.py")
        return 10


def deploy():
    if not PENDING.exists():
        print("Nothing pending. Run /mnt/fsmupdate.sh to check GitHub first.")
        return 0
    pending = load(PENDING, {})
    if pending["database"] != DB:
        raise RuntimeError("Pending deployment belongs to another database")
    previous_pending = load(PENDING, {"database": DB, "modules": {}})
    if previous_pending.get("database") != DB:
        raise RuntimeError("Pending deployment belongs to another database")

    unfinished = set(previous_pending.get("modules", {}))
    for name, expected in pending["modules"].items():
        if digest(ADDONS / name) != expected:
            raise RuntimeError(f"Files for {name} changed after preparation. Pending list retained; review files before continuing.")
    print("Pending Git commit: " + pending["commit"])
    print("Modules: " + ", ".join(sorted(pending["modules"])))
    if input("Has odoo18 restarted since these files were copied? [yes/no]: ").strip().lower() not in {"y", "yes"}:
        print("Restart odoo18 first. Pending list retained.")
        return 1
    call = connect()
    live = installed(call)
    names = sorted(n for n in pending["modules"] if n in live)
    for name in sorted(set(pending["modules"]) - set(names)):
        print(f"SKIP no longer installed: {name}")
    if names:
        print("Upgrading: " + ", ".join(names), flush=True)
        call("ir.module.module", "button_immediate_upgrade", [live[n] for n in names])
    active = {r["code"] for r in call("res.lang", "search_read", [["active", "=", True]], fields=["code"])} if names else set()
    errors = []
    count = 0
    for name in names:
        i18n = ADDONS / name / "i18n"
        used = set()
        # Same lookup as Odoo (odoo.tools.translate.get_po_paths): for an active
        # language such as fr_BE, load the base file fr.po first, then the
        # specific fr_BE.po, so specific translations override the base ones.
        for lang in sorted(active - {"en_US"}):
            base = lang.split("_", 1)[0]
            for stem in dict.fromkeys([base, lang]):
                po = i18n / f"{stem}.po"
                if not po.is_file():
                    continue
                used.add(po)
                try:
                    record = call("base.language.import", "create", {
                        "name": lang, "code": lang,
                        "data": base64.b64encode(po.read_bytes()).decode("ascii"),
                        "filename": po.name, "overwrite": True,
                    })
                    call("base.language.import", "import_lang", [record])
                    count += 1
                    print(f"Imported: {name}/{po.name} -> {lang}")
                except Exception as exc:
                    errors.append(f"{po} -> {lang}")
                    print(f"FAILED {po} -> {lang}: {exc}")
        for po in sorted(set(i18n.glob("*.po")) - used):
            print(f"SKIP no active language for: {name}/{po.name}")
    if errors:
        print("Translation import failed. Pending list retained; fix errors and rerun.")
        return 1
    baseline = load(BASELINE, {"database": DB, "modules": {}})
    if baseline.get("database") != DB:
        raise RuntimeError("Saved deployment state belongs to another database")
    baseline["modules"].update({n: pending["modules"][n] for n in names})
    baseline["commit"] = pending["commit"]
    save(BASELINE, baseline)
    PENDING.unlink()
    print(f"Success: {len(names)} module(s) upgraded, {count} PO file(s) imported.")
    print("Deployment baseline saved. Refresh your browser.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true", help="Fetch GitHub and stage changed installed modules")
    args = parser.parse_args()
    if not DB or not USER:
        raise RuntimeError(
            f"Database and user are not set. Create {SETTINGS} with "
            '{"db": "...", "user": "...", "password": "..."} (see the top of this script)'
        )
    STATE.mkdir(parents=True, exist_ok=True)
    ADDONS.mkdir(parents=True, exist_ok=True)
    with (STATE / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another deployment script is already running")
        return prepare() if args.prepare else deploy()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print("No successful deployment has been recorded for this attempt.", file=sys.stderr)
        sys.exit(1)
