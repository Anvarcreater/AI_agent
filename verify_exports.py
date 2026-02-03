import sys
import os

# Detect directories
current_dir = os.getcwd()
backend_path = os.path.join(current_dir, "backend")

# Try to find the backend and append to sys.path
if os.path.isdir(os.path.join(backend_path, "app")):
    sys.path.append(backend_path)
    print(f"Backend detected at: {backend_path}")
elif os.path.isdir(os.path.join(current_dir, "app")):
    sys.path.append(current_dir)
    print(f"Running from within backend directory: {current_dir}")
else:
    print("Error: Could not find 'backend/app' or 'app' directory.")
    print(f"Current working directory: {current_dir}")
    sys.exit(1)

try:
    from app.services.export_service import ExportService
    from app.config import settings
    print("Imports successful.")
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)

# Combined Test Dataset
test_data = [
    {
        "Created Date": "2024-01-14",
        "Test Scenario": "Robust PDF Verification ✅",
        "Test Case ID": "TC-PRO-001",
        "Test Case Description": "Verify that the new professional PDF layout handles long text and emojis correctly.",
        "Test Data": "Unicode: 🚀 📌 ⚡",
        "Test Steps": "1. Run this script\n2. Open the generated PDF\n3. Check for alignment and readability.",
        "Expected Results": "Clean tables, wrapping text, professional header/footer.",
        "Actual Results": "Verified",
        "Test Case Priority": "High",
        "Test Case Status": "Pass"
    }
]

# Ensure export directory exists
export_dir = settings.export_dir
os.makedirs(export_dir, exist_ok=True)

try:
    print("\nGenerating Professional PDF...")
    filename = "final_verification_report.pdf"
    path = ExportService.export_to_pdf(test_data, filename, "Final Feature Verification")
    
    if path and os.path.exists(path):
        print(f"SUCCESS: PDF generated at {os.path.abspath(path)}")
    else:
        print("FAILURE: PDF file was not created.")

    print("\nGenerating Professional DOCX...")
    docx_filename = "final_verification_report.docx"
    docx_path = ExportService.export_to_docx(test_data, docx_filename, "Final Feature Verification")
    
    if docx_path and os.path.exists(docx_path):
        print(f"SUCCESS: DOCX generated at {os.path.abspath(docx_path)}")
    else:
        print("FAILURE: DOCX file was not created.")

except Exception as e:
    print(f"CRITICAL ERROR during export: {e}")
    import traceback
    traceback.print_exc()
