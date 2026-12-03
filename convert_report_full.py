#!/usr/bin/env python3
"""
Convert the full project report Markdown to a formatted Word (.docx) document.

Handles: H1-H4 headings, paragraphs with inline bold/italic/code, bullet and
numbered lists, Markdown tables, horizontal rules, and fenced code blocks.
Mermaid code blocks are replaced with a labelled placeholder because .docx
cannot render Mermaid diagrams.
"""

import re
import sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


INLINE_RE = re.compile(r'(\*\*.+?\*\*|\*.+?\*|`.+?`)')


def add_inline(paragraph, text):
    """Add text to a paragraph, rendering **bold**, *italic*, and `code`."""
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('*') and part.endswith('*'):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif part.startswith('`') and part.endswith('`'):
            run = paragraph.add_run(part[1:-1])
            run.font.name = 'Courier New'
            run.font.size = Pt(10)
        else:
            paragraph.add_run(part)


def is_table_separator(cells):
    return all(set(c.strip()) <= set('-: ') and '-' in c for c in cells)


def flush_table(doc, rows):
    """Render accumulated table rows into a Word table."""
    if not rows:
        return
    header = rows[0]
    num_cols = len(header)
    table = doc.add_table(rows=1, cols=num_cols)
    try:
        table.style = 'Light Grid Accent 1'
    except KeyError:
        table.style = 'Table Grid'
    for i, cell_text in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ''
        add_inline(cell.paragraphs[0], cell_text)
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for data in rows[1:]:
        row = table.add_row()
        for i in range(num_cols):
            text = data[i] if i < len(data) else ''
            cell = row.cells[i]
            cell.text = ''
            add_inline(cell.paragraphs[0], text)
    doc.add_paragraph()


def flush_code(doc, code_lines, lang):
    if lang == 'mermaid':
        p = doc.add_paragraph()
        run = p.add_run('[Diagram: Mermaid flow chart - see source Markdown to render]')
        run.italic = True
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        return
    if not code_lines:
        return
    p = doc.add_paragraph()
    run = p.add_run('\n'.join(code_lines))
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    p.paragraph_format.left_indent = Inches(0.5)


def convert(md_path, out_path):
    doc = Document()
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)

    with open(md_path, encoding='utf-8') as f:
        lines = f.read().split('\n')

    in_code = False
    code_lang = ''
    code_lines = []
    table_rows = []

    def end_table():
        nonlocal table_rows
        if table_rows:
            flush_table(doc, table_rows)
            table_rows = []

    for line in lines:
        if line.startswith('```'):
            if not in_code:
                end_table()
                in_code = True
                code_lang = line[3:].strip()
                code_lines = []
            else:
                in_code = False
                flush_code(doc, code_lines, code_lang)
                code_lines = []
            continue

        if in_code:
            code_lines.append(line)
            continue

        stripped = line.strip()

        # Tables
        if stripped.startswith('|') and stripped.endswith('|'):
            cells = [c.strip() for c in stripped.split('|')[1:-1]]
            if is_table_separator(cells):
                continue
            table_rows.append(cells)
            continue
        else:
            end_table()

        if line.startswith('#### '):
            doc.add_heading(line[5:], level=4)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith('# '):
            h = doc.add_heading(line[2:], level=1)
            h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif stripped == '---':
            doc.add_paragraph('_' * 60).alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif stripped.startswith(('- ', '* ')):
            p = doc.add_paragraph(style='List Bullet')
            add_inline(p, stripped[2:])
        elif re.match(r'^\d+\.\s', stripped):
            p = doc.add_paragraph(style='List Number')
            add_inline(p, re.sub(r'^\d+\.\s', '', stripped))
        elif stripped:
            p = doc.add_paragraph()
            add_inline(p, stripped)
        # blank lines: ignored (headings/paragraphs provide spacing)

    end_table()
    doc.save(out_path)
    print(f"Word document created: {out_path}")


if __name__ == '__main__':
    md = sys.argv[1] if len(sys.argv) > 1 else 'docs/project_report_full.md'
    out = sys.argv[2] if len(sys.argv) > 2 else 'docs/project_report_full.docx'
    convert(md, out)
