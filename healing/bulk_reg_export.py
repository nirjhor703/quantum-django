"""Server-side PDF/XLSX exports for the bulk registration-number search."""

from datetime import date
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

from django.conf import settings
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, LongTable, Paragraph, SimpleDocTemplate, TableStyle


def participant_image_path(participant):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    candidates = []
    if participant.image:
        raw = str(participant.image).replace("\\", "/")
        raw = raw.split("?", 1)[0]
        if "/media/" in raw:
            raw = raw.split("/media/", 1)[1]
        candidates.append(media_root / raw.lstrip("/"))
    for extension in ("jpeg", "jpg", "png", "webp"):
        candidates.append(media_root / f"{participant.sl}.{extension}")
    candidates.append(media_root / "none.jpg")

    for candidate in candidates:
        try:
            resolved = candidate.resolve()
            resolved.relative_to(media_root)
            if resolved.is_file():
                relative = resolved.relative_to(media_root).as_posix()
                return str(resolved), f"{settings.MEDIA_URL.rstrip('/')}/{relative}"
        except (OSError, ValueError):
            continue
    return None, ""


def _display_age(participant):
    if participant.age is not None:
        return str(participant.age)
    if participant.dob:
        today = date.today()
        return str(today.year - participant.dob.year - ((today.month, today.day) < (participant.dob.month, participant.dob.day)))
    return ""


def _display_phone(phone):
    value = str(phone or "").strip()
    if value and not value.startswith("+"):
        return f"+{value}"
    return value


def _fit_dimensions(path, max_width, max_height):
    with PILImage.open(path) as image:
        width, height = image.size
    scale = min(max_width / width, max_height / height)
    return max(1, width * scale), max(1, height * scale)


def build_bulk_reg_pdf(rows):
    output = BytesIO()
    doc = SimpleDocTemplate(
        output, pagesize=landscape(A4), leftMargin=7 * mm, rightMargin=7 * mm,
        topMargin=8 * mm, bottomMargin=8 * mm,
    )
    styles = getSampleStyleSheet()
    cell_style = styles["BodyText"]
    cell_style.fontName = "Helvetica"
    cell_style.fontSize = 7.5
    cell_style.leading = 9
    header = ["Sl", "Img", "Age", "Occupation", "Status", "Name", "Branch", "Reg No.", "Mobile"]
    data = [header]
    for index, row in enumerate(rows, 1):
        participant = row["participant"]
        image_cell = Paragraph(str(participant.sl), cell_style)
        if row["image_path"]:
            width, height = _fit_dimensions(row["image_path"], 18 * mm, 22 * mm)
            image_cell = [Paragraph(str(participant.sl), cell_style), Image(row["image_path"], width=width, height=height)]
        data.append([
            str(index), image_cell, _display_age(participant), participant.occupation or "",
            participant.qt_status or "", Paragraph(escape(participant.name or ""), cell_style),
            Paragraph(escape(participant.branch.branch if participant.branch else ""), cell_style),
            participant.reg_no, _display_phone(participant.phone),
        ])

    table = LongTable(data, repeatRows=1, colWidths=[9*mm, 22*mm, 10*mm, 29*mm, 26*mm, 50*mm, 40*mm, 25*mm, 35*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("ALIGN", (0, 0), (2, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    doc.build([table])
    return output.getvalue()


def _cell(ref, value, style=0):
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(str(value or ""))}</t></is></c>'


def build_bulk_reg_xlsx(rows):
    """Build a dependency-free XLSX with embedded, aspect-ratio-safe participant photos."""
    output = BytesIO()
    headers = ["Sl", "Img", "Age", "Occupation", "Status", "Name", "Branch", "Reg No.", "Mobile"]
    sheet_rows = ['<row r="1" ht="34" customHeight="1">' + ''.join(_cell(f"{chr(65+i)}1", h, 1) for i, h in enumerate(headers)) + '</row>']
    drawing_anchors, relationships, media = [], [], []

    for row_number, item in enumerate(rows, 2):
        participant = item["participant"]
        values = [row_number - 1, participant.sl, _display_age(participant), participant.occupation or "",
                  participant.qt_status or "", participant.name or "", participant.branch.branch if participant.branch else "",
                  participant.reg_no, _display_phone(participant.phone)]
        sheet_rows.append(f'<row r="{row_number}" ht="92" customHeight="1">' + ''.join(_cell(f"{chr(65+i)}{row_number}", value) for i, value in enumerate(values)) + '</row>')
        if item["image_path"]:
            image_number = len(media) + 1
            image_buffer = BytesIO()
            with PILImage.open(item["image_path"]) as source:
                source.convert("RGB").save(image_buffer, format="JPEG", quality=88)
                width, height = source.size
            media.append(image_buffer.getvalue())
            relationships.append(f'<Relationship Id="rId{image_number}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image{image_number}.jpg"/>')
            max_w, max_h = 105, 96
            scale = min(max_w / width, max_h / height)
            cx, cy = int(width * scale * 9525), int(height * scale * 9525)
            drawing_anchors.append(f'''<xdr:oneCellAnchor><xdr:from><xdr:col>1</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>{row_number-1}</xdr:row><xdr:rowOff>190500</xdr:rowOff></xdr:from><xdr:ext cx="{cx}" cy="{cy}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="{image_number}" name="Participant {image_number}"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr><xdr:blipFill><a:blip r:embed="rId{image_number}"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill><xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor>''')

    drawing_tag = '<drawing r:id="rId1"/>' if drawing_anchors else ''
    sheet_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="1" width="7" customWidth="1"/><col min="2" max="2" width="17" customWidth="1"/><col min="3" max="3" width="9" customWidth="1"/><col min="4" max="5" width="20" customWidth="1"/><col min="6" max="6" width="32" customWidth="1"/><col min="7" max="7" width="28" customWidth="1"/><col min="8" max="8" width="20" customWidth="1"/><col min="9" max="9" width="22" customWidth="1"/></cols><sheetData>{''.join(sheet_rows)}</sheetData><autoFilter ref="A1:I{len(rows)+1}"/><pageMargins left="0.25" right="0.25" top="0.5" bottom="0.5" header="0.2" footer="0.2"/>{drawing_tag}</worksheet>'''
    content_types = ['<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>', '<Default Extension="xml" ContentType="application/xml"/>', '<Default Extension="jpg" ContentType="image/jpeg"/>', '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>', '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>', '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
    if drawing_anchors:
        content_types.append('<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>')

    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' + ''.join(content_types) + '</Types>')
        archive.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        archive.writestr("xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Participants" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr("xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        archive.writestr("xl/styles.xml", '<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="12"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFD9E2F3"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="2"><border/><border><left style="thin"><color rgb="FFD0D7DE"/></left><right style="thin"><color rgb="FFD0D7DE"/></right><top style="thin"><color rgb="FFD0D7DE"/></top><bottom style="thin"><color rgb="FFD0D7DE"/></bottom></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0"><alignment vertical="center" wrapText="1"/></xf><xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0"><alignment horizontal="center" vertical="center"/></xf></cellXfs></styleSheet>')
        archive.writestr("xl/worksheets/sheet1.xml", sheet_xml)
        if drawing_anchors:
            archive.writestr("xl/worksheets/_rels/sheet1.xml.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
            archive.writestr("xl/drawings/drawing1.xml", '<?xml version="1.0" encoding="UTF-8"?><xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">' + ''.join(drawing_anchors) + '</xdr:wsDr>')
            archive.writestr("xl/drawings/_rels/drawing1.xml.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(relationships) + '</Relationships>')
            for index, image_data in enumerate(media, 1):
                archive.writestr(f"xl/media/image{index}.jpg", image_data)
    return output.getvalue()
