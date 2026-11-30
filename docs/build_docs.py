#!/usr/bin/env python3
"""Genera la guía didáctica (Markdown) y el tutorial DOCX con imágenes, en ES/EN/AST."""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from content import DATE, DOC, LANGS, VERSION

BASE = Path(__file__).resolve().parent
IMG = BASE / "img"

LABELS = {
    "es": {"question": "Pregunta", "answer": "Respuesta", "page": "Página",
           "footer": "YouTube Toolkit — Tutorial de configuración", "tip": "Consejo", "warn": "Importante"},
    "en": {"question": "Question", "answer": "Answer", "page": "Page",
           "footer": "YouTube Toolkit — Setup tutorial", "tip": "Tip", "warn": "Important"},
    "ast": {"question": "Pregunta", "answer": "Respuesta", "page": "Páxina",
           "footer": "YouTube Toolkit — Tutorial de configuración", "tip": "Conseyu", "warn": "Importante"},
}

COLORS = {
    "blue": RGBColor(0x1A, 0x73, 0xE8),
    "ink": RGBColor(0x20, 0x21, 0x24),
    "muted": RGBColor(0x5F, 0x63, 0x68),
    "green": RGBColor(0x18, 0x80, 0x38),
    "orange": RGBColor(0xB0, 0x60, 0x00),
}


# --------------------------------------------------------------------------- #
# Utilidades DOCX
# --------------------------------------------------------------------------- #
def shade(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_border(cell, color="DADCE0", size=8) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), str(size))
        element.set(qn("w:color"), color)
        borders.append(element)
    tc_pr.append(borders)


def callout(doc, label: str, message: str, fill: str, label_color: RGBColor) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    cell.width = Cm(16.2)
    shade(cell, fill)
    set_cell_border(cell, "C9D6E8" if fill != "FEF7E0" else "F6D98A")
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(f"{label}: ")
    run.bold = True
    run.font.size = Pt(10)
    run.font.color.rgb = label_color
    rest = paragraph.add_run(message)
    rest.font.size = Pt(10)
    doc.add_paragraph()


def code_block(doc, code: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    cell.width = Cm(16.2)
    shade(cell, "F1F3F4")
    set_cell_border(cell, "DADCE0")
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(4)
    for index, line in enumerate(code.splitlines()):
        run = paragraph.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9.5)
        run.font.color.rgb = COLORS["ink"]
        if index < len(code.splitlines()) - 1:
            run.add_break()
    doc.add_paragraph()


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def configure_styles(doc) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = COLORS["ink"]
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    for name, size, color in (
        ("Heading 1", 20, COLORS["blue"]),
        ("Heading 2", 15, COLORS["ink"]),
        ("Title", 34, COLORS["blue"]),
    ):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color


def setup_page(doc) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.4)


def add_footer(doc, text: str, page_label: str) -> None:
    section = doc.sections[0]
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(f"{text}    |    {page_label} ")
    run.font.size = Pt(8)
    run.font.color.rgb = COLORS["muted"]
    add_page_number(paragraph)
    for run in paragraph.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = COLORS["muted"]


def add_cover(doc, data, lang: str) -> None:
    for _ in range(3):
        doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run(data["title"])
    run.bold = True
    run.font.size = Pt(34)
    run.font.color.rgb = COLORS["blue"]

    subtitle = doc.add_paragraph()
    run = subtitle.add_run(data["subtitle"])
    run.font.size = Pt(15)
    run.font.color.rgb = COLORS["muted"]

    doc.add_paragraph()
    meta = doc.add_paragraph()
    run = meta.add_run(f"YouTube Toolkit  •  v{VERSION}  •  {data['lang_label']}  •  {DATE}")
    run.font.size = Pt(11)
    run.bold = True
    run.font.color.rgb = COLORS["ink"]

    doc.add_paragraph()
    image = IMG / lang / "01_flow.png"
    if image.exists():
        doc.add_picture(str(image), width=Cm(16.2))

    doc.add_paragraph()
    callout(doc, "i", data["illustration_note"], "E8F0FE", COLORS["blue"])
    doc.add_page_break()

    heading = doc.add_paragraph()
    run = heading.add_run(data["toc_title"])
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = COLORS["ink"]
    for section in data["sections"]:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.add_run(section["heading"]).font.size = Pt(11)
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.add_run(data["checklist_title"]).font.size = Pt(11)
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.add_run(data["faq_title"]).font.size = Pt(11)
    doc.add_page_break()


def build_docx(lang: str) -> Path:
    data = DOC[lang]
    labels = LABELS[lang]
    doc = Document()
    setup_page(doc)
    configure_styles(doc)
    add_footer(doc, labels["footer"], labels["page"])
    doc.core_properties.title = data["title"]
    doc.core_properties.author = "YouTube Toolkit"
    doc.core_properties.language = {"es": "es-ES", "en": "en-GB", "ast": "ast"}[lang]

    add_cover(doc, data, lang)

    for index, section in enumerate(data["sections"], start=1):
        doc.add_heading(section["heading"], level=1)
        for paragraph in section.get("body", []):
            doc.add_paragraph(paragraph)
        for bullet in section.get("bullets", []):
            doc.add_paragraph(bullet, style="List Bullet")
        if section.get("code"):
            code_block(doc, section["code"])
        if section.get("image"):
            path = IMG / lang / section["image"]
            if path.exists():
                doc.add_picture(str(path), width=Cm(15.8))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption = doc.add_paragraph()
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = caption.add_run(section.get("caption", ""))
                run.italic = True
                run.font.size = Pt(9)
                run.font.color.rgb = COLORS["muted"]
        if section.get("tip"):
            callout(doc, labels["tip"], section["tip"], "E6F4EA", COLORS["green"])
        if section.get("warn"):
            callout(doc, labels["warn"], section["warn"], "FEF7E0", COLORS["orange"])
        if index != len(data["sections"]):
            doc.add_page_break()

    doc.add_heading(data["checklist_title"], level=1)
    for item in data["checklist"]:
        paragraph = doc.add_paragraph()
        run = paragraph.add_run("☐  ")
        run.font.size = Pt(14)
        run.font.color.rgb = COLORS["blue"]
        paragraph.add_run(item).font.size = Pt(11)

    doc.add_page_break()
    doc.add_heading(data["faq_title"], level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header = table.rows[0].cells
    for cell, label in zip(header, (labels["question"], labels["answer"])):
        shade(cell, "1A73E8")
        paragraph = cell.paragraphs[0]
        run = paragraph.add_run(label)
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for question, answer in data["faq"]:
        cells = table.add_row().cells
        cells[0].width = Cm(6.2)
        cells[1].width = Cm(10.0)
        cells[0].paragraphs[0].add_run(question).bold = True
        cells[1].paragraphs[0].add_run(answer)

    doc.add_paragraph()
    closing = doc.add_paragraph()
    closing.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = closing.add_run(f"YouTube Toolkit v{VERSION}  •  {DATE}")
    run.font.size = Pt(9)
    run.font.color.rgb = COLORS["muted"]

    out = BASE / f"tutorial-configuracion-youtube.{lang}.docx"
    doc.save(out)
    return out


# --------------------------------------------------------------------------- #
# Markdown
# --------------------------------------------------------------------------- #
def build_markdown(lang: str) -> Path:
    data = DOC[lang]
    labels = LABELS[lang]
    lines: list[str] = [
        f"# {data['title']}",
        "",
        f"*{data['subtitle']}*",
        "",
        f"**YouTube Toolkit v{VERSION}** · {data['lang_label']} · {DATE}",
        "",
        f"> {data['illustration_note']}",
        "",
        f"## {data['toc_title']}",
        "",
    ]
    for section in data["sections"]:
        lines.append(f"- {section['heading']}")
    lines += [f"- {data['checklist_title']}", f"- {data['faq_title']}", "", "---", ""]

    for section in data["sections"]:
        lines.append(f"## {section['heading']}")
        lines.append("")
        for paragraph in section.get("body", []):
            lines += [paragraph, ""]
        for bullet in section.get("bullets", []):
            lines.append(f"- {bullet}")
        if section.get("bullets"):
            lines.append("")
        if section.get("code"):
            lines += ["```bash", section["code"], "```", ""]
        if section.get("image"):
            path = IMG / lang / section["image"]
            if path.exists():
                lines += [f"![{section.get('caption', '')}](img/{lang}/{section['image']})", ""]
                lines += [f"*{section.get('caption', '')}*", ""]
        if section.get("tip"):
            lines += [f"> **{labels['tip']}:** {section['tip']}", ""]
        if section.get("warn"):
            lines += [f"> **{labels['warn']}:** {section['warn']}", ""]

    lines += [f"## {data['checklist_title']}", ""]
    for item in data["checklist"]:
        lines.append(f"- [ ] {item}")
    lines += ["", f"## {data['faq_title']}", ""]
    for question, answer in data["faq"]:
        lines += [f"**{question}**", "", answer, ""]

    out = BASE / f"guia-didactica.{lang}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> int:
    for lang in LANGS:
        docx = build_docx(lang)
        md = build_markdown(lang)
        print(f"  {docx.name}\n  {md.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
