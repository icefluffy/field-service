# Field Service - JNS-controle

Odoo 18 addon that digitises the JNS Gotthard wheelset check ("JNS Gotthard Broken Wheels") as its own dossier line, working the same way as "Opname Wielstellen". The RSN paper form FG04-01_03-01.03 "Registratie controle wielstellen JNS Gotthard" (Revisie 04, 30/11/26) is the default print layout. The print preview can also use the form of the customer:

- RSN FG04-01_03-01.03 (default): RSN form, in the language of the performer (NL/FR/DE/EN).
- Lineas ECM-EI-300-003: "wheel inspection and white marking removal", English as the original.
- VPI IS-WI: IS-WI traceability form, French, German or English (one layout each).
- MII PRC JNS: MII "Overhaul and Control Report" (A4 landscape), English as the original.
- HUPAC DT Anlage 3: DT.HUP.11.0.12-2026001 Anlage 3, Italian / German as the original.

Customer layouts keep the original wording, logo and colours of the customer form and are not translated. The logo is set per layout under Configuration > JNS print layouts (Lineas, VPI, Mercitalia Intermodal and HUPAC by default); the RSN layout prints the company logo.

Depends on fieldservice_dossier, fieldservice_damage_codes and fieldservice_equipment_stock. The wheelset data comes from the wagon's Wheelsets tab (fieldservice_vtg_wheelsets, through fieldservice_equipment_stock).

## Installation

1. Pull the branch and run fsmupdate.sh.
2. Update the Apps list and install "Field Service - JNS-controle" once.
3. The NL / FR / DE translations are in i18n/ and are loaded on install and upgrade.

Test on a database copy first.

On install, the dossier inspection type "JNS-controle" (code JNS, xml id inspection_type_jns) is created. It is not added to new dossiers automatically: add the line when a JNS check is needed.

## Usage

- On the dossier, add a line "JNS-controle" and link a work order to it (+ button), as for "Opname Wielstellen".
- The column "JNS layout" on the line chooses the print layout. It is proposed automatically from the customer of the dossier, or the keeper or owner of the wagon (see Configuration), and can be changed at any time, also after completion.
- The button "JNS check" on the line, or the large button at the top of the work order (orange while open, green when completed), opens the JNS check of that work order, creating it if needed. There is one active check per work order.
- When created, the rows (positions 1-8) are prefilled from the wagon's Wheelsets tab: wheelset number and type. The wagon type is taken from the wagon property "UIC code" if it exists.
- Per check: performer (a technician, proposed from the work order), date (set to the completion day when left empty), workshop / mobile team, reasons for the check (dropdown table), brake blocks replaced (qty), wheelsets replaced (qty), measuring instruments and remarks.
- Per wheelset row: check type EC / E1 / E2, sound test (K), result OK / Not OK, damage types for side A and side B (dropdown table), GCU codes, damage remark, marked diameter (D), white stripe on the axle box (present / present, removed / not present) and the replacement wheelset number and diameter.
- A warning is shown (on the form and on the RSN PDF) when E2 is used while a reason does not allow it (brake blocks replaced, signs of thermal overload, fixed brake). It does not block completion.
- Complete requires a performer, at least one reason, at least one row, and on every row a wheelset number (NA if it cannot be read), a check type and a result. A row that is Not OK needs a damage type on side A or B (GCU codes and the remark are extra): the damage types tick the columns of the customer layouts, such as section C of IS-WI. A row that is OK cannot have damage types.
- Completing locks the check and sets the dossier line to Completed with result Passed (all rows OK) or Failed (one row Not OK) and the performed date.
- Correct (only on a completed check) marks it Replaced and creates an editable copy on the same work order.
- The print icon on the dossier line and the Print preview button on the check print the selected layout.
- The wagon gets a "JNS checks" tab with all checks of that wagon.
- Menu: Dossiers > JNS checks.

## Configuration

Field Service > Configuration:

- JNS reasons: the reasons for the check, with the "E2 not allowed" flag.
- JNS damage types: the damages that can be ticked per side, with the column (category) in which they are ticked on the customer layouts.
- JNS print layouts: the layouts, with the customers / keepers they are proposed for, the words the partner name must contain (Lineas and HUPAC by default), and the default layout.

## Limitations

- The HUPAC measurement protocol (DT.HUP.11.0.12-2025001 Anlage 1, BAV) is not included.
- Nothing is written back to the wagon's Wheelsets tab. Replaced wheelsets are recorded on the check only.
- On the IS-WI layout, side A is printed as L and side B as R.
- Damage types of the category Other, and damages without their own column on a customer form, are printed in the remarks of that form.
- Signatures are left blank on the printouts for a handwritten signature.
- This digitises the supplied forms and is not an approved safety procedure. Check labels, revisions and wording against the controlled source documents before production use.
