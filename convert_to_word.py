#!/usr/bin/env python3
"""
Convert Markdown Project Report to Word Document
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re

def create_word_document(md_file_path, output_path):
    """Convert markdown to Word document with formatting"""
    
    # Create a new Document
    doc = Document()
    
    # Set up styles
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    
    # Read the markdown file
    with open(md_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into lines
    lines = content.split('\n')
    
    in_code_block = False
    code_lang = ''
    code_content = []
    
    for line in lines:
        # Handle code blocks
        if line.startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_lang = line[3:].strip()
                code_content = []
            else:
                # End of code block - add it
                in_code_block = False
                if code_content:
                    p = doc.add_paragraph()
                    run = p.add_run('\n'.join(code_content))
                    run.font.name = 'Courier New'
                    run.font.size = Pt(9)
                    p.paragraph_format.left_indent = Inches(0.5)
                    # Light gray background effect
                code_content = []
            continue
        
        if in_code_block:
            code_content.append(line)
            continue
        
        # Handle headers
        if line.startswith('# '):
            p = doc.add_heading(line[2:], level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=4)
        
        # Handle horizontal rules
        elif line.strip() == '---':
            doc.add_paragraph('_' * 80)
        
        # Handle bullet points
        elif line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            # Remove markdown bold/italic
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'\*(.*?)\*', r'\1', text)
            doc.add_paragraph(text, style='List Bullet')
        
        # Handle numbered lists
        elif re.match(r'^\d+\.\s', line.strip()):
            text = re.sub(r'^\d+\.\s', '', line.strip())
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'\*(.*?)\*', r'\1', text)
            doc.add_paragraph(text, style='List Number')
        
        # Handle tables (simplified)
        elif '|' in line and line.strip().startswith('|'):
            # Skip table separator lines
            if '---' in line or '━━━' in line or '═══' in line:
                continue
            
            # Extract table cells
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            
            # Check if we need to create a new table
            if not hasattr(create_word_document, 'current_table'):
                # Count columns
                num_cols = len(cells)
                table = doc.add_table(rows=1, cols=num_cols)
                table.style = 'Light Grid Accent 1'
                create_word_document.current_table = table
                
                # Add header row
                for i, cell_text in enumerate(cells):
                    cell = table.rows[0].cells[i]
                    cell.text = cell_text
                    # Bold header
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            run.bold = True
            else:
                # Add data row
                table = create_word_document.current_table
                row = table.add_row()
                for i, cell_text in enumerate(cells):
                    if i < len(row.cells):
                        row.cells[i].text = cell_text
        
        # Handle checkmarks
        elif line.strip().startswith('✅') or line.strip().startswith('❌'):
            doc.add_paragraph(line.strip(), style='List Bullet')
        
        # Handle blockquotes
        elif line.strip().startswith('>'):
            text = line.strip()[1:].strip()
            p = doc.add_paragraph(text)
            p.paragraph_format.left_indent = Inches(0.5)
            p.paragraph_format.right_indent = Inches(0.5)
            run = p.runs[0]
            run.italic = True
        
        # Handle regular paragraphs
        elif line.strip():
            # Reset table tracking on empty line or new content
            if hasattr(create_word_document, 'current_table'):
                delattr(create_word_document, 'current_table')
            
            # Remove markdown formatting
            text = line.strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
            text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
            text = re.sub(r'`(.*?)`', r'\1', text)        # Inline code
            
            # Skip drawing characters for boxes
            if not any(char in text for char in ['┌', '│', '└', '┐', '┘', '├', '┤', '┬', '┴', '┼', '─', '╔', '║', '╚', '╗', '╝', '╠', '╣', '╦', '╩', '╬', '═']):
                doc.add_paragraph(text)
        
        # Empty lines
        else:
            # Reset table tracking
            if hasattr(create_word_document, 'current_table'):
                delattr(create_word_document, 'current_table')
    
    # Save the document
    doc.save(output_path)
    print(f"✅ Word document created successfully: {output_path}")

if __name__ == "__main__":
    md_file = "docs/project_report.md"
    output_file = "docs/project_report.docx"
    
    print("🔄 Converting markdown to Word document...")
    create_word_document(md_file, output_file)
    print("✨ Conversion complete!")
