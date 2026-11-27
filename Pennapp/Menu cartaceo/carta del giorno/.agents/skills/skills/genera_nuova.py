from pathlib import Path
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.colors import black
from genera_carta import split_pages, is_section_heading, MARGIN, TITLE_FONT, DEFAULT_FONT, PAGE_SIZE

menu_file = Path('menu_oggi.txt')
text = menu_file.read_text(encoding='utf-8')
pages = split_pages(text)
today = datetime.datetime.now().strftime('%d-%m-%Y')
pdf_filename = Path.cwd() / f'Carta del giorno {today} - NUOVA.pdf'
doc = SimpleDocTemplate(str(pdf_filename), pagesize=PAGE_SIZE, rightMargin=MARGIN, leftMargin=MARGIN, topMargin=MARGIN, bottomMargin=MARGIN)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='OsteriaTitle', parent=styles['Heading1'], fontName=TITLE_FONT, fontSize=20, leading=24, alignment=TA_CENTER, textColor=black, spaceAfter=6))
styles.add(ParagraphStyle(name='OsteriaSubtitle', parent=styles['Normal'], fontName=DEFAULT_FONT, fontSize=12, leading=14, alignment=TA_CENTER, textColor=black, spaceAfter=14))
styles.add(ParagraphStyle(name='SectionHeading', parent=styles['Heading2'], fontName=TITLE_FONT, fontSize=13, leading=16, textColor=black, spaceBefore=10, spaceAfter=4))
styles.add(ParagraphStyle(name='MenuLine', parent=styles['Normal'], fontName=DEFAULT_FONT, fontSize=11.5, leading=14, textColor=black, spaceAfter=2))
story = []
for i, page_text in enumerate(pages):
    story.append(Paragraph('L’OSTERIA', styles['OsteriaTitle']))
    story.append(Paragraph('Oggi abbiamo…', styles['OsteriaSubtitle']))
    for raw in page_text.split('\n'):
        stripped = raw.rstrip().strip()
        if not stripped:
            story.append(Spacer(1, 0.08*inch))
            continue
        if is_section_heading(stripped):
            story.append(Paragraph(stripped, styles['SectionHeading']))
            continue
        safe = stripped.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
        story.append(Paragraph(safe, styles['MenuLine']))
    if i < len(pages)-1:
        story.append(PageBreak())
doc.build(story)
print(pdf_filename)
