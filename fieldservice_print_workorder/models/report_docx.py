# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Minimal .docx writer for the customer report.

Builds a WordprocessingML package with the standard library only, so the
server needs no extra Python package. Supports what the report uses:
paragraphs, borderless tables, bold/coloured runs, page breaks and
inline images.
"""
import base64
import io
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

EMU_PER_PX = 9525  # at 96 dpi
ORANGE = "E84C1F"

# A4 portrait, 12 mm margins (twips).
PAGE_W = 11906
PAGE_H = 16838
MARGIN = 680
CONTENT_W = PAGE_W - 2 * MARGIN
CONTENT_W_EMU = int(CONTENT_W / 1440 * 914400)
PHOTO_MAX_H_EMU = int(250 / 25.4 * 914400)  # 250 mm, like the PDF

NS = (
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"'
)


def _t(text):
    return escape(str(text or ""))


class DocxBuilder:
    def __init__(self):
        self.body = []
        self.media = []  # (filename, bytes)

    # Runs and paragraphs ---------------------------------------------

    @staticmethod
    def run(text, bold=False, color=None, size=None):
        props = ""
        if bold:
            props += "<w:b/>"
        if color:
            props += f'<w:color w:val="{color}"/>'
        if size:
            props += f'<w:sz w:val="{int(size * 2)}"/><w:szCs w:val="{int(size * 2)}"/>'
        rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
        lines = str(text or "").split("\n")
        parts = []
        for i, line in enumerate(lines):
            if i:
                parts.append("<w:br/>")
            parts.append(f'<w:t xml:space="preserve">{_t(line)}</w:t>')
        return f"<w:r>{rpr}{''.join(parts)}</w:r>"

    @staticmethod
    def para(runs="", space_before=0, space_after=0, keep_next=False,
             border_bottom=False, page_break_before=False):
        ppr = f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
        if keep_next:
            ppr = "<w:keepNext/>" + ppr
        if page_break_before:
            ppr = "<w:pageBreakBefore/>" + ppr
        if border_bottom:
            ppr = (
                '<w:pBdr><w:bottom w:val="single" w:sz="12" w:space="1" '
                'w:color="000000"/></w:pBdr>' + ppr
            )
        return f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>"

    def add(self, xml):
        self.body.append(xml)

    def title(self, text):
        self.add(self.para(
            self.run(text, bold=True, color=ORANGE, size=17),
            space_after=160, border_bottom=True,
        ))

    def heading(self, text):
        self.add(self.para(
            self.run(text, bold=True, color=ORANGE, size=17),
            space_before=300, space_after=120, keep_next=True,
        ))

    def text(self, text, bold=False):
        for line in str(text or "").split("\n"):
            self.add(self.para(self.run(line, bold=bold), space_after=60))

    # Tables ----------------------------------------------------------

    def cell(self, width, content, bold=False):
        """content: text, or a list of ready-made paragraph XML strings."""
        if isinstance(content, list):
            inner = "".join(content) or self.para()
        else:
            inner = self.para(self.run(content, bold=bold))
        return (
            f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/></w:tcPr>'
            f"{inner}</w:tc>"
        )

    def table(self, widths_pct, rows, header=None):
        """rows: list of lists of (content, bold) tuples or plain text."""
        widths = [int(CONTENT_W * p / 100) for p in widths_pct]
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        xml_rows = []
        all_rows = ([(header, True)] if header else []) + [(r, False) for r in rows]
        for row, is_header in all_rows:
            cells = []
            for width, value in zip(widths, row):
                if isinstance(value, tuple):
                    content, bold = value
                else:
                    content, bold = value, is_header
                cells.append(self.cell(width, content, bold=bold))
            trpr = "<w:trPr><w:cantSplit/>" + (
                "<w:tblHeader/>" if is_header else ""
            ) + "</w:trPr>"
            xml_rows.append(f"<w:tr>{trpr}{''.join(cells)}</w:tr>")
        self.add(
            "<w:tbl><w:tblPr>"
            f'<w:tblW w:w="{CONTENT_W}" w:type="dxa"/>'
            '<w:tblLayout w:type="fixed"/>'
            '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/>'
            '<w:bottom w:val="nil"/><w:right w:val="nil"/>'
            '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
            '<w:tblCellMar><w:left w:w="0" w:type="dxa"/>'
            '<w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
            f"</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(xml_rows)}</w:tbl>"
        )
        # Word needs a paragraph between two tables or they merge; keep it tiny.
        self.add(
            '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" '
            'w:lineRule="exact"/></w:pPr></w:p>'
        )

    # Images ----------------------------------------------------------

    def image_run(self, data, max_w_emu, max_h_emu):
        """Inline image run from raw bytes; '' when not a readable image."""
        try:
            img = Image.open(io.BytesIO(data))
            img.load()
        except Exception:
            return ""
        fmt = (img.format or "").upper()
        if fmt not in ("PNG", "JPEG", "GIF"):
            out = io.BytesIO()
            img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB").save(
                out, "PNG"
            )
            data, fmt = out.getvalue(), "PNG"
        ext = {"JPEG": "jpeg", "PNG": "png", "GIF": "gif"}[fmt]
        width, height = img.size
        cx, cy = width * EMU_PER_PX, height * EMU_PER_PX
        scale = min(1.0, max_w_emu / cx, max_h_emu / cy)
        cx, cy = int(cx * scale), int(cy * scale)
        idx = len(self.media) + 1
        self.media.append((f"image{idx}.{ext}", data))
        rid = f"rIdImg{idx}"
        return (
            "<w:r><w:drawing>"
            '<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{idx}" name="Picture {idx}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/>'
            "</wp:cNvGraphicFramePr>"
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{idx}" name="image{idx}.{ext}"/>'
            "<pic:cNvPicPr/></pic:nvPicPr>"
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"
        )

    @staticmethod
    def data_uri_bytes(src):
        if not src.startswith("data:") or "," not in src:
            return b""
        header, payload = src.split(",", 1)
        if ";base64" not in header:
            return b""
        try:
            return base64.b64decode(payload)
        except Exception:
            return b""

    # Package ---------------------------------------------------------

    def render(self):
        sect = (
            f'<w:sectPr><w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/>'
            f'<w:pgMar w:top="{MARGIN}" w:right="{MARGIN}" w:bottom="{MARGIN}" '
            f'w:left="{MARGIN}" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>'
        )
        document = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f"<w:document {NS}><w:body>{''.join(self.body)}{sect}</w:body></w:document>"
        )
        styles = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:docDefaults><w:rPrDefault><w:rPr>"
            '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:eastAsia="Arial"/>'
            '<w:sz w:val="23"/><w:szCs w:val="23"/><w:lang w:val="nl-BE"/>'
            "</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>"
            '<w:spacing w:after="0" w:line="264" w:lineRule="auto"/>'
            "</w:pPr></w:pPrDefault></w:docDefaults>"
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
            '<w:name w:val="Normal"/></w:style></w:styles>'
        )
        exts = sorted({name.rsplit(".", 1)[1] for name, _data in self.media})
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            + "".join(
                f'<Default Extension="{e}" ContentType="image/{e}"/>' for e in exts
            )
            + '<Override PartName="/word/document.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
            "</Types>"
        )
        root_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
            'officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            "</Relationships>"
        )
        doc_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/'
            'officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            + "".join(
                f'<Relationship Id="rIdImg{i}" Type="http://schemas.openxmlformats.org/'
                f'officeDocument/2006/relationships/image" Target="media/{name}"/>'
                for i, (name, _data) in enumerate(self.media, start=1)
            )
            + "</Relationships>"
        )
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", root_rels)
            zf.writestr("word/document.xml", document)
            zf.writestr("word/_rels/document.xml.rels", doc_rels)
            zf.writestr("word/styles.xml", styles)
            for name, data in self.media:
                zf.writestr(f"word/media/{name}", data)
        return out.getvalue()
