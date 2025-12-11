from docx.oxml.shared import OxmlElement
from docx.oxml.ns import qn
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_hyperlink(paragraph, text, url):
    # This places a hyperlink within a paragraph object.
    # Create the w:hyperlink tag and add needed values
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)

    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)

    # Create a w:r element and a new w:rPr element
    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')

    # Join all the xml elements together add add the required text to the w:r element
    new_run.append(rPr)
    new_run.text = text
    hyperlink.append(new_run)

    # Create a new Run object and add the hyperlink into it
    paragraph._p.append(hyperlink)

    # Apply style to the run (blue/underline usually, or just inherit but we want to force font)
    # Since we can't easily get the 'run' object back from Oxml to set font in python-docx standard way,
    # we rely on standard style or we'd have to manipulate XML more.
    # HOWEVER, for simplicity, we rely on the paragraph font settings or manual XML.
    # Let's try to set the font by appending rFonts to rPr
    
    # Set font to TNR 11pt
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rPr.append(rFonts)
    
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '22') # 11pt * 2
    rPr.append(sz)

    return hyperlink

def create_master_resume():
    doc = Document()
    
    # ... (rest of margins/styles code) ...
    # 1. OPTIMIZATION: Narrow Margins (0.5 inch)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)

    # Helper Styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    
    # --- SPACING CONSTANTS ---
    SECTION_SPACE_BEFORE = Pt(8) # Consistent gap before headers
    SECTION_SPACE_AFTER = Pt(3)  # Consistent gap after headers
    ITEM_SPACE = Pt(2)           # Consistent gap between items

    # helper for formatting headers with borders - COMPACT
    def add_section_header(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = SECTION_SPACE_BEFORE
        p.paragraph_format.space_after = SECTION_SPACE_AFTER
        
        # Border logic (Bottom Border)
        p_element = p._p
        pPr = p_element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '4')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), 'auto')
        pBdr.append(bottom)
        pPr.append(pBdr)

        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.all_caps = True

    #Helper for Right-Aligned Date (Single Line)
    def add_compact_entry(left_text, right_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = ITEM_SPACE
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        # Tab stop for right alignment
        p.paragraph_format.tab_stops.add_tab_stop(Inches(7.5), WD_ALIGN_PARAGRAPH.RIGHT)

        run = p.add_run(left_text)
        run.font.name = 'Times New Roman'
        
        run = p.add_run(f'\t{right_text}')
        run.bold = True
        run.font.name = 'Times New Roman'
        return p

    # 1. Compact Header
    h1 = doc.add_paragraph()
    h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_after = Pt(2)
    run = h1.add_run('CHIDHVILAS KACHAM')
    run.bold = True
    run.font.name = 'Times New Roman'
    run.font.size = Pt(18)
    run.font.all_caps = True

    contact = doc.add_paragraph()
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact.paragraph_format.space_after = Pt(4) # Reduced
    
    # Add Hyperlinks
    add_hyperlink(contact, 'kachamchidhvilas@gmail.com', 'mailto:kachamchidhvilas@gmail.com')
    
    run = contact.add_run(' | ')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    
    add_hyperlink(contact, 'LinkedIn', 'https://www.linkedin.com/in/chidhvilas-kacham/')
    
    run = contact.add_run(' | ')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)

    add_hyperlink(contact, 'GitHub', 'https://github.com/chidhvilaskacham')

    # 2. Summary
    add_section_header('PROFESSIONAL SUMMARY')
    p = doc.add_paragraph('{{DYNAMIC_SUMMARY}}')
    p.paragraph_format.space_after = ITEM_SPACE
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.style.font.name = 'Times New Roman'

    # 3. Education - SINGLE LINE COMPACT
    add_section_header('EDUCATION')
    
    # Entry 1
    p = doc.add_paragraph()
    p.paragraph_format.space_after = ITEM_SPACE
    p.paragraph_format.tab_stops.add_tab_stop(Inches(7.5), WD_ALIGN_PARAGRAPH.RIGHT)
    
    r1 = p.add_run('University of Central Missouri — M.S. Computer Science')
    r1.font.name = 'Times New Roman'
    r1.bold = True 
    
    r2 = p.add_run('\tAug 2022 – May 2024')
    r2.bold = True
    r2.font.name = 'Times New Roman'

    # Entry 2
    p = doc.add_paragraph()
    p.paragraph_format.space_after = ITEM_SPACE
    p.paragraph_format.tab_stops.add_tab_stop(Inches(7.5), WD_ALIGN_PARAGRAPH.RIGHT)
    
    r1 = p.add_run('GITAM University — B.Tech Computer Science Engineering')
    r1.bold = True
    r1.font.name = 'Times New Roman'

    r2 = p.add_run('\tAug 2017 – Jun 2021')
    r2.bold = True
    r2.font.name = 'Times New Roman'

    # 4. Work Experience
    add_section_header('WORK EXPERIENCE')
    
    p = doc.add_paragraph()
    p.paragraph_format.space_after = ITEM_SPACE
    p.paragraph_format.tab_stops.add_tab_stop(Inches(7.5), WD_ALIGN_PARAGRAPH.RIGHT)

    r1 = p.add_run('NthLine Solutions, LLC — DevOps Engineer')
    r1.bold = True
    r1.font.name = 'Times New Roman'
    
    r2 = p.add_run('\tMar 2024 – Present')
    r2.bold = True
    r2.font.name = 'Times New Roman'
    
    # Placeholder for dynamic bullets
    p = doc.add_paragraph('{{DYNAMIC_EXPERIENCE}}')
    p.style.font.name = 'Times New Roman'
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 5. Projects
    add_section_header('PROJECTS')
    p = doc.add_paragraph('{{DYNAMIC_PROJECT}}')
    p.style.font.name = 'Times New Roman'
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 6. Technical Skills
    add_section_header('TECHNICAL SKILLS')
    p = doc.add_paragraph('{{DYNAMIC_SKILLS}}')
    p.style.font.name = 'Times New Roman'
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 7. Certifications & Achievements
    add_section_header('CERTIFICATIONS & ACHIEVEMENTS')
    p = doc.add_paragraph('Certified Kubernetes Administrator (CKA) - June 2024', style='List Bullet')
    p.paragraph_format.space_after = ITEM_SPACE
    p.paragraph_format.left_indent = Inches(0.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in p.runs:
        run.font.name = 'Times New Roman'
    
    p = doc.add_paragraph('Publication: “An Analysis on Feature Engineering and Neural Networks Based on Malicious URL Prediction”', style='List Bullet')
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = ITEM_SPACE
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in p.runs:
        run.font.name = 'Times New Roman'

    doc.save('master_resume.docx')
    print("✅ Created single-page master_resume.docx with dynamic placeholders.")

if __name__ == "__main__":
    create_master_resume()
