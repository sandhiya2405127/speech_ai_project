from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import textwrap

def create_pdf(text, filename):
    """Generate PDF with proper line wrapping and multiple pages."""
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Force line breaks every 100 chars
    wrapped_text = "\n".join(textwrap.wrap(text, width=100))
    paragraphs = wrapped_text.split('\n')

    for para in paragraphs:
        if para.strip():  # ignore empty lines
            story.append(Paragraph(para, styles["Normal"]))
            story.append(Spacer(1, 12))  # space between lines

    doc.build(story)