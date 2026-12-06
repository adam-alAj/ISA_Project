"""Render the technical report Markdown to a paginated PDF.

Supports the subset used in docs/technical_report.md: headings, paragraphs,
bullet/numbered lists, fenced code, pipe tables and local images.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "technical_report.md"
OUTPUT = ROOT / "docs" / "technical_report.pdf"

INLINE = (
    (re.compile(r"\*\*(.+?)\*\*"), r"<b>\1</b>"),
    (re.compile(r"`(.+?)`"), r"<font name='Courier'>\1</font>"),
    (re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)"), r"<i>\1</i>"),
)


ASCII = {"\u2014": "-", "\u2013": "-", "\u00d7": "x", "\u2248": "~", "\u2265": ">=",
         "\u2264": "<=", "\u2192": "->", "\u2022": "-", "\u2019": "'", "\u201c": '"',
         "\u201d": '"', "\u2026": "...", "\u2212": "-"}


def ascii_text(text: str) -> str:
    """Replace typographic glyphs the base PDF fonts cannot render."""
    for source, target in ASCII.items():
        text = text.replace(source, target)
    return text


def inline(text: str) -> str:
    """Escape Markdown text and apply the supported inline formatting."""
    escaped = html.escape(ascii_text(text), quote=False)
    for pattern, replacement in INLINE:
        escaped = pattern.sub(replacement, escaped)
    return escaped


def styles():
    """Return the report's paragraph styles."""
    base = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=base["BodyText"], fontName="Helvetica",
                          fontSize=9.6, leading=14, alignment=TA_JUSTIFY, spaceAfter=6)
    return {
        "body": body,
        "h1": ParagraphStyle("H1", parent=base["Title"], fontName="Helvetica-Bold",
                             fontSize=19, leading=23, spaceAfter=10, textColor=colors.HexColor("#1d4ed8")),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold",
                             fontSize=13.5, leading=17, spaceBefore=14, spaceAfter=6,
                             textColor=colors.HexColor("#111827")),
        "h3": ParagraphStyle("H3", parent=base["Heading3"], fontName="Helvetica-Bold",
                             fontSize=11, leading=14, spaceBefore=10, spaceAfter=4,
                             textColor=colors.HexColor("#374151")),
        "bullet": ParagraphStyle("Bullet", parent=body, leftIndent=14, bulletIndent=4, spaceAfter=3),
        "caption": ParagraphStyle("Caption", parent=body, fontSize=8.2, alignment=1,
                                  textColor=colors.HexColor("#4b5563"), spaceAfter=10),
        "code": ParagraphStyle("Code", parent=base["Code"], fontName="Courier", fontSize=8.2,
                               leading=11, leftIndent=8, backColor=colors.HexColor("#f3f4f6"),
                               borderPadding=5, spaceBefore=4, spaceAfter=8),
    }


def table_flowable(rows: list[list[str]], style) -> Table:
    """Build a styled table with wrapped cells."""
    header = [Paragraph(f"<b>{inline(cell)}</b>", style["body"]) for cell in rows[0]]
    body = [[Paragraph(inline(cell), style["body"]) for cell in row] for row in rows[1:]]
    widths = [14.6 * cm / len(rows[0])] * len(rows[0])
    table = Table([header] + body, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbe7ff")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca3af")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
    ]))
    return table


def image_flowable(target: str, alt: str, style) -> list:
    """Return a scaled image plus caption for a local path."""
    path = (ROOT / "docs" / target).resolve()
    if not path.exists():
        return [Paragraph(f"[missing image: {html.escape(target)}]", style["body"])]
    from PIL import Image as PILImage
    with PILImage.open(path) as probe:
        width, height = probe.size
    render_width = 15.5 * cm
    render_height = render_width * height / width
    max_height = 11.0 * cm
    if render_height > max_height:
        render_height = max_height
        render_width = render_height * width / height
    return [Image(str(path), width=render_width, height=render_height),
            Paragraph(inline(alt), style["caption"])]


def build_story(markdown: str, style) -> list:
    """Convert the supported Markdown subset into flowables."""
    story = []
    lines = markdown.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue
        if stripped.startswith("```"):
            index += 1
            block = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                block.append(lines[index])
                index += 1
            story.append(Preformatted(ascii_text("\n".join(block)), style["code"]))
            index += 1
            continue
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            story.append(Paragraph(inline(text), style["h1" if level == 1 else "h2" if level == 2 else "h3"]))
            index += 1
            continue
        if stripped.startswith("|") and index + 1 < len(lines) and set(lines[index + 1].strip()) <= set("|-: "):
            rows = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
                if not all(set(cell) <= set("-: ") for cell in cells):
                    rows.append(cells)
                index += 1
            story.append(table_flowable(rows, style))
            story.append(Spacer(1, 8))
            continue
        match = re.match(r"!\[(.*?)\]\((.*?)\)", stripped)
        if match:
            story.extend(image_flowable(match.group(2), match.group(1), style))
            index += 1
            continue
        if re.match(r"^[-*] ", stripped):
            text = re.sub(r"^[-*] ", "", stripped)
            story.append(Paragraph(inline(text), style["bullet"], bulletText="•"))
            index += 1
            continue
        if re.match(r"^\d+\. ", stripped):
            marker, text = stripped.split(". ", 1)
            story.append(Paragraph(inline(text), style["bullet"], bulletText=f"{marker}."))
            index += 1
            continue
        paragraph = [stripped]
        index += 1
        while index < len(lines) and lines[index].strip() and not re.match(
                r"^(#|\||```|!\[|[-*] |\d+\. )", lines[index].strip()):
            paragraph.append(lines[index].strip())
            index += 1
        story.append(Paragraph(inline(" ".join(paragraph)), style["body"]))
    return story


def footer(canvas, doc) -> None:
    """Draw the report footer and page number."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#6b7280"))
    canvas.drawString(2.0 * cm, 1.2 * cm, "Smart Vacuum Cleaner - Technical Report v1.0")
    canvas.drawRightString(A4[0] - 2.0 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def main() -> int:
    """Render docs/technical_report.md to docs/technical_report.pdf."""
    style = styles()
    document = SimpleDocTemplate(str(OUTPUT), pagesize=A4,
                                 leftMargin=2.0 * cm, rightMargin=2.0 * cm,
                                 topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                                 title="Smart Vacuum Cleaner — Technical Report",
                                 author="Intelligence Systems project")
    story = build_story(SOURCE.read_text(encoding="utf-8"), style)
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
