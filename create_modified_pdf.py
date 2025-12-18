from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_modified_pdf(filename):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, height - inch, "SOFTWARE SERVICES AGREEMENT (MODIFIED)")
    
    # Body text
    c.setFont("Helvetica", 11)
    
    y_position = height - 2 * inch
    line_height = 14
    
    text_content = [
        "This Agreement is entered into by and between TechSolutions Inc. ('Provider') and GlobalCorp ('Client').",
        "",
        "1. DEFINITIONS",
        "1.1 'Confidential Information' means any data or information, oral or written, treated as confidential.",
        "",
        "2. CONFIDENTIALITY",
        "Each party agrees to hold the other party's Confidential Information in strict confidence.",
        "The Receiving Party shall not disclose such Confidential Information to any third party without",
        "the prior written consent of the Disclosing Party.",
        "",
        "3. TERM AND TERMINATION",
        "This Agreement shall commence on the Effective Date and continue for a period of two (2) years.", # CHANGED: 2 years
        "Either party may terminate this Agreement for convenience upon sixty (60) days written notice.", # CHANGED: 60 days
        "Upon termination, Client shall pay Provider for all services rendered up to the date of termination.",
        "",
        "4. GOVERNING LAW",
        "This Agreement shall be governed by and construed in accordance with the laws of the State of California,", # CHANGED: California
        "without regard to its conflict of laws principles.",
        "",
        "5. LIMITATION OF LIABILITY",
        "In no event shall either party be liable for any indirect, incidental, special or consequential damages.",
        "The total liability of Provider under this Agreement shall not exceed $1,000,000.", # CHANGED: Specific amount
        "",
        "IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first above written."
    ]
    
    for line in text_content:
        if y_position < inch:
            c.showPage()
            y_position = height - inch
            c.setFont("Helvetica", 11)
            
        c.drawString(inch, y_position, line)
        y_position -= line_height

    c.save()
    print(f"PDF created: {filename}")

if __name__ == "__main__":
    create_modified_pdf("demo_agreement_modified.pdf")
