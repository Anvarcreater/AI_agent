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
    sys.exit(1)

try:
    from app.services.export_service import ExportService
    from app.config import settings
    print("Imports successful.")
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)

test_data = [
    {
        "Created Date": "2024-01-14",
        "Test Scenario": "Verification",
        "Test Case ID": "TC-001",
        "Test Case Description": "Test description",
        "Test Data": "Test data",
        "Test Steps": "1. Step 1\n2. Step 2",
        "Expected Results": "Expected results",
        "Actual Results": "Pass",
        "Test Case Priority": "High",
        "Test Case Status": "Pass"
    }
]

# Ensure export directory exists
export_dir = settings.export_dir
os.makedirs(export_dir, exist_ok=True)

formats = ["excel", "csv", "json", "docx", "pdf", "markdown"]

for fmt in formats:
    try:
        print(f"\nTesting {fmt} export...")
        path = ExportService.export_test_cases(test_data, fmt)
        if path and os.path.exists(path):
            print(f"SUCCESS: {fmt} generated at {path}")
        else:
            print(f"FAILURE: {fmt} file was not created.")
    except Exception as e:
        print(f"ERROR during {fmt} export: {e}")
