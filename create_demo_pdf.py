from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_contract_pdf(filename):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, height - inch, "SOFTWARE SERVICES AGREEMENT")
    
    # Body text
    c.setFont("Helvetica", 11)
    
    y_position = height - 2 * inch
    line_height = 14
    
    text_content = [
        "This Agreement is entered into by and between TechSolutions Inc. ('Provider') and GlobalCorp ('Client').",
        "",
        "1.1 'Confidential Information' means any data or information, oral or written, treated as confidential.",
        "",
        "Each party agrees to hold the other party's Confidential Information in strict confidence.",
        "The Receiving Party shall not disclose such Confidential Information to any third party without",
        "the prior written consent of the Disclosing Party.",
        "",
        "This Agreement shall commence on the Effective Date and continue for a period of one (1) year.",
        "Either party may terminate this Agreement for convenience upon thirty (30) days written notice.",
        "Upon termination, Client shall pay Provider for all services rendered up to the date of termination.",
        "",
        "This Agreement shall be governed by and construed in accordance with the laws of the State of New York,",
        "without regard to its conflict of laws principles.",
        "",
        "In no event shall either party be liable for any indirect, incidental, special or consequential damages.",
        "The total liability of Provider under this Agreement shall not exceed the amount paid by Client.",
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
    create_contract_pdf("demo_agreement.pdf")
