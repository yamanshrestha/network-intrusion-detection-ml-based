import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Define paths
REPORT_MD_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\project_report.md"
REPORT_DOCX_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\project_report.docx"

def create_word_report():
    print(f"Reading markdown report from {REPORT_MD_PATH}...")
    
    if not os.path.exists(REPORT_MD_PATH):
        print("Error: Markdown report not found.")
        return

    with open(REPORT_MD_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    doc = Document()
    
    # Set up some basic styles if needed, or just use default
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    in_code_block = False
    code_lines = []
    in_table = False
    table_lines = []

    for line in lines:
        line = line.rstrip()
        
        # Handle Code Blocks
        if line.startswith("```"):
            if in_code_block:
                # End of code block
                p = doc.add_paragraph()
                p.style = 'No Spacing'
                runner = p.add_run("\n".join(code_lines))
                runner.font.name = 'Courier New'
                runner.font.size = Pt(9)
                runner.font.color.rgb = RGBColor(0, 0, 128) # Navy blue for code
                code_lines = []
                in_code_block = False
            else:
                # Start of code block
                in_code_block = True
            continue
        
        if in_code_block:
            code_lines.append(line)
            continue

        # Handle Tables
        if line.startswith("|"):
            in_table = True
            table_lines.append(line)
            continue
        else:
            if in_table:
                # Process the accumulated table
                process_table(doc, table_lines)
                table_lines = []
                in_table = False

        # Handle Headers
        if line.startswith("# "):
            doc.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)
        elif line.startswith("### "):
            doc.add_heading(line[4:], level=3)
        elif line.startswith("#### "):
            doc.add_heading(line[5:], level=4)
        
        # Handle List Items
        elif line.strip().startswith("- "):
            p = doc.add_paragraph(line.strip()[2:], style='List Bullet')
        elif line.strip().startswith("* "):
            p = doc.add_paragraph(line.strip()[2:], style='List Bullet')
        elif line.strip().startswith("1. "): # Simple numbered list detection
             p = doc.add_paragraph(line.strip()[3:], style='List Number')
        
        # Handle Normal Text
        else:
            if line.strip():
                doc.add_paragraph(line)

    # If file ended while in table
    if in_table:
        process_table(doc, table_lines)

    print(f"Saving Word document to {REPORT_DOCX_PATH}...")
    doc.save(REPORT_DOCX_PATH)
    print("Done.")

def process_table(doc, table_lines):
    # Filter out separator lines (e.g., |---|---|)
    data_lines = [line for line in table_lines if not set(line.strip()) <= {'|', '-', ' ', ':'}]
    
    if not data_lines:
        return

    # Determine dimensions
    rows = len(data_lines)
    cols = len(data_lines[0].strip('|').split('|'))

    table = doc.add_table(rows=rows, cols=cols)
    table.style = 'Table Grid'

    for r, line in enumerate(data_lines):
        # Split by pipe and remove empty first/last elements caused by leading/trailing pipes
        cells = line.strip().strip('|').split('|')
        row_cells = table.rows[r].cells
        for c, cell_text in enumerate(cells):
            if c < len(row_cells):
                row_cells[c].text = cell_text.strip()

if __name__ == "__main__":
    create_word_report()
