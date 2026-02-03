from fpdf import FPDF
import os

def sanitize_for_pdf(text):
    """Sanitize text for PDF (strip non-latin-1 characters)."""
    if not text:
        return ""
    try:
        # FPDF standard fonts only support latin-1. 
        return str(text).encode('latin-1', 'replace').decode('latin-1')
    except Exception:
        return "".join(c if ord(c) < 256 else '?' for c in str(text))

try:
    print("Initializing FPDF...")
    pdf = FPDF()
    pdf.add_page()
    
    # Using 'helvetica' as it is a standard core font in FPDF2
    pdf.set_font("helvetica", "B", 16)
    
    raw_text = "F-PDF Test ✅ 🚀 📌 ⚡"
    sanitized_text = sanitize_for_pdf(raw_text)
    
    print(f"Original Text: {raw_text}")
    print(f"Sanitized Text: {sanitized_text}")
    
    # Use effective page width for proper layout
    epw = pdf.epw
    pdf.multi_cell(epw, 10, sanitized_text, align="C")
    
    pdf.ln(5)
    pdf.set_font("helvetica", "", 12)
    pdf.multi_cell(epw, 8, "This is a verification cell to ensure that the PDF rendering logic is correctly sanitizing Unicode emojis and maintaining proper alignment.")
    
    output_path = "fpdf_verification.pdf"
    pdf.output(output_path)
    
    if os.path.exists(output_path):
        print(f"\nSUCCESS: PDF created at {os.path.abspath(output_path)}")
    else:
        print("\nFAILURE: PDF file was not created.")
        
except Exception as e:
    print(f"\nCRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
