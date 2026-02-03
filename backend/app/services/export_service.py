"""
Export service for generating various file formats.
"""
import os
import json
import csv
import logging
from typing import List, Dict, Any
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from docx import Document as DocxDocument
from docx.shared import Inches, Pt
from fpdf import FPDF
from app.config import settings

# Setup logging
logger = logging.getLogger(__name__)


class PDFReport(FPDF):
    """Custom FPDF class for professional reports with headers and footers."""
    
    def __init__(self, title="Test Report", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.report_title = title

    def header(self):
        # Report Title
        self.set_font("helvetica", "B", 16)
        self.set_text_color(54, 96, 146)  # Dark blue
        self.cell(0, 10, ExportService._sanitize_for_pdf(self.report_title), border=0, ln=1, align="L")
        
        # Metadata / Generation Date
        self.set_font("helvetica", "I", 8)
        self.set_text_color(100, 100, 100)  # Grey
        self.cell(0, 5, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", border=0, ln=1, align="L")
        
        # Horizontal Line
        self.set_draw_color(200, 200, 200)
        self.line(10, 30, 200, 30)
        self.ln(10)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        # Page number
        self.cell(0, 10, f"Page {self.page_no()} / {{nb}}", align="C")


class ExportService:
    """Service for exporting data to various formats."""
    
    @staticmethod
    def _sanitize_for_pdf(text: str) -> str:
        """Sanitize text for PDF (strip non-latin-1 characters)."""
        if not text:
            return ""
        try:
            # FPDF standard fonts only support latin-1. 
            # We encode and decode with 'replace' to safely handle emojis/unicode.
            return str(text).encode('latin-1', 'replace').decode('latin-1')
        except Exception:
            # Absolute fallback: strip anything non-ascii/non-latin1
            return "".join(c if ord(c) < 256 else '?' for c in str(text))

    @staticmethod
    def validate_data(data: List[Dict]) -> List[Dict]:
        """
        Validate and clean data before export.
        
        Args:
            data: List of dictionaries to validate
            
        Returns:
            Cleaned list of dictionaries
        """
        if not data:
            return []
        
        cleaned_data = []
        for item in data:
            if not isinstance(item, dict):
                continue
            
            # Ensure all values are strings or numbers for export
            cleaned_item = {}
            for k, v in item.items():
                if v is None:
                    cleaned_item[k] = ""
                elif isinstance(v, (list, dict)):
                    cleaned_item[k] = json.dumps(v)
                else:
                    cleaned_item[k] = str(v)
            
            # Ensure specific fields exist for test cases if missing
            mandatory_columns = [
                "Created Date", "Test Scenario", "Test Case ID", 
                "Test Case Description", "Test Data", "Test Steps", 
                "Expected Results", "Actual Results", "Test Case Priority", 
                "Test Case Status"
            ]
            
            # Check if this looks like a test case (has some of the columns)
            # Use case-insensitive check for common column names
            lower_keys = [k.lower() for k in cleaned_item.keys()]
            test_case_indicators = [
                "test scenario", "scenario", "test steps", "steps", 
                "expected result", "expected results", "priority", "test case id"
            ]
            is_test_case = any(indicator in lower_keys for indicator in test_case_indicators)
            
            if is_test_case:
                ordered_item = {}
                for col in mandatory_columns:
                    # Match existing data to mandatory columns even if keys are slightly different
                    val = cleaned_item.get(col)
                    if val is None:
                        # Fallback for common alternative names
                        alt_names = {
                            "Test Case ID": ["ID", "Case ID"],
                            "Test Steps": ["Steps", "Step Details"],
                            "Expected Results": ["Expected Result"],
                            "Actual Results": ["Actual Result"],
                            "Test Case Priority": ["Priority"],
                            "Test Case Status": ["Status"]
                        }
                        if col in alt_names:
                            for alt in alt_names[col]:
                                if alt in cleaned_item:
                                    val = cleaned_item[alt]
                                    break
                    
                    ordered_item[col] = val if val is not None else ("" if col != "Test Case Status" else "Not Run")
                cleaned_data.append(ordered_item)
            else:
                cleaned_data.append(cleaned_item)
            
        return cleaned_data

    @staticmethod
    def export_to_excel(data: List[Dict], filename: str, sheet_name: str = "Test Cases") -> str:
        """
        Export data to Excel format.
        
        Args:
            data: List of dictionaries to export
            filename: Output filename
            sheet_name: Excel sheet name
            
        Returns:
            Path to exported file
        """
        logger.info(f"Generating Excel export: {filename}")
        
        data = ExportService.validate_data(data)
        if not data:
            logger.warning("No data provided for Excel export")
            return None
        
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name
        
        # Style for header
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        
        # Write headers
        headers = list(data[0].keys())
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Write data
        for row_num, row_data in enumerate(data, 2):
            for col_num, header in enumerate(headers, 1):
                ws.cell(row=row_num, column=col_num, value=row_data.get(header, ""))
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    val = str(cell.value) if cell.value is not None else ""
                    if len(val) > max_length:
                        max_length = len(val)
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Ensure directory exists
        os.makedirs(settings.export_dir, exist_ok=True)
        
        # Save file
        filepath = os.path.join(settings.export_dir, filename)
        wb.save(filepath)
        logger.info(f"Excel export saved to: {filepath}")
        return filepath
    
    @staticmethod
    def export_to_csv(data: List[Dict], filename: str) -> str:
        """
        Export data to CSV format.
        """
        logger.info(f"Generating CSV export: {filename}")
        data = ExportService.validate_data(data)
        if not data:
            return None
        
        os.makedirs(settings.export_dir, exist_ok=True)
        filepath = os.path.join(settings.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            headers = list(data[0].keys())
            writer = csv.DictWriter(csvfile, fieldnames=headers)
            writer.writeheader()
            writer.writerows(data)
        
        logger.info(f"CSV export saved to: {filepath}")
        return filepath
    
    @staticmethod
    def export_to_json(data: List[Dict] | Dict, filename: str) -> str:
        """
        Export data to JSON format.
        """
        logger.info(f"Generating JSON export: {filename}")
        os.makedirs(settings.export_dir, exist_ok=True)
        filepath = os.path.join(settings.export_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON export saved to: {filepath}")
        return filepath
    
    @staticmethod
    def export_to_markdown(content: str, filename: str) -> str:
        """
        Export content to Markdown format.
        """
        logger.info(f"Generating Markdown export: {filename}")
        os.makedirs(settings.export_dir, exist_ok=True)
        filepath = os.path.join(settings.export_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as mdfile:
            mdfile.write(content)
        
        logger.info(f"Markdown export saved to: {filepath}")
        return filepath
    
    @staticmethod
    def export_to_docx(data: List[Dict], filename: str, title: str = "Test Report") -> str:
        """
        Export data to Word (DOCX) format.
        """
        logger.info(f"Generating DOCX export: {filename}")
        doc = DocxDocument()
        doc.add_heading(title, 0)
        
        # Add timestamp
        doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        if isinstance(data, list) and data:
            # Check if it's a list of dictionaries (standard test cases)
            if isinstance(data[0], dict):
                # We'll use a table for test cases, or sections for more detail
                # For reports/summaries, sections are better
                for item in data:
                    # If it has a heading/key, use it
                    item_title = item.get("Test Case ID") or item.get("Requirement ID") or "Item"
                    doc.add_heading(str(item_title), level=1)
                    
                    for k, v in item.items():
                        if k not in ["Test Case ID", "Requirement ID"]:
                            p = doc.add_paragraph()
                            p.add_run(f"{k}: ").bold = True
                            p.add_run(str(v))
            else:
                doc.add_paragraph(str(data))
        elif isinstance(data, dict):
             for k, v in data.items():
                doc.add_heading(str(k), level=1)
                doc.add_paragraph(str(v))
        
        os.makedirs(settings.export_dir, exist_ok=True)
        filepath = os.path.join(settings.export_dir, filename)
        doc.save(filepath)
        logger.info(f"DOCX export saved to: {filepath}")
        return filepath

    @staticmethod
    def export_to_pdf(data: List[Dict], filename: str, title: str = "Test Report") -> str:
        """
        Export data to PDF format using professional table layouts.
        """
        logger.info(f"Generating professional PDF export: {filename}")
        
        # Validate and prepare data
        data = ExportService.validate_data(data)
        if not data:
            logger.warning("No data provided for PDF export")
            return None

        try:
            pdf = PDFReport(title=title)
            pdf.alias_nb_pages()
            pdf.add_page()
            epw = pdf.epw  # Effective page width (total width - margins)
            
            if isinstance(data, list) and data:
                # Group data by key structure to decide on layout
                all_keys = list(data[0].keys())
                
                # Check if it's a "wide" table (e.g. Test Cases with 10 columns)
                is_test_case_list = all(col in all_keys for col in ["Test Case ID", "Test Scenario", "Expected Results"])
                
                if is_test_case_list:
                    # Professional Table Layout for Test Cases
                    # We pick the most important columns for the table, or use a multi-row strategy
                    headers = ["ID", "Scenario", "Steps", "Expected Result", "Status"]
                    # Map actual keys to these headers
                    key_map = {
                        "ID": "Test Case ID",
                        "Scenario": "Test Scenario",
                        "Steps": "Test Steps",
                        "Expected Result": "Expected Results",
                        "Status": "Test Case Status"
                    }
                    
                    # Define relative column widths (percentage of epw)
                    col_widths = (12, 22, 28, 28, 10) 
                    
                    pdf.set_font("helvetica", "B", 10)
                    with pdf.table(
                        borders_layout="HORIZONTAL_LINES",
                        cell_fill_color=245,
                        cell_fill_mode="ROWS",
                        col_widths=col_widths,
                        line_height=pdf.font_size * 2.5,
                        text_align=("CENTER", "LEFT", "LEFT", "LEFT", "CENTER"),
                        width=epw
                    ) as table:
                        # Header Row
                        header_row = table.row()
                        pdf.set_font("helvetica", "B", 9)
                        pdf.set_fill_color(54, 96, 146)
                        pdf.set_text_color(255, 255, 255)
                        for h in headers:
                            header_row.cell(ExportService._sanitize_for_pdf(h))
                        
                        # Data Rows
                        pdf.set_font("helvetica", "", 8)
                        pdf.set_text_color(0, 0, 0)
                        for item in data:
                            row = table.row()
                            for h in headers:
                                raw_val = item.get(key_map[h], "")
                                val = ExportService._sanitize_for_pdf(str(raw_val))
                                row.cell(val)
                else:
                    # Detailed View for non-tabular or custom data
                    for item in data:
                        pdf.set_font("helvetica", "B", 11)
                        pdf.set_fill_color(240, 240, 240)
                        item_id = item.get("Test Case ID") or item.get("Requirement ID") or "Item"
                        pdf.multi_cell(epw, 8, f"Details: {ExportService._sanitize_for_pdf(str(item_id))}", fill=True, ln=1)
                        pdf.ln(2)
                        
                        pdf.set_font("helvetica", "", 9)
                        for k, v in item.items():
                            if k not in ["Test Case ID", "Requirement ID"]:
                                pdf.set_font("helvetica", "B", 9)
                                pdf.write(5, f"{ExportService._sanitize_for_pdf(str(k))}: ")
                                pdf.set_font("helvetica", "", 9)
                                pdf.write(5, f"{ExportService._sanitize_for_pdf(str(v))}\n")
                        pdf.ln(5)
            
            elif isinstance(data, dict):
                # Standard Key-Value summary rendering
                pdf.set_font("helvetica", "B", 12)
                for k, v in data.items():
                    pdf.set_font("helvetica", "B", 10)
                    pdf.multi_cell(epw, 7, ExportService._sanitize_for_pdf(str(k)), border="B", ln=1)
                    pdf.set_font("helvetica", "", 9)
                    pdf.multi_cell(epw, 5, ExportService._sanitize_for_pdf(str(v)))
                    pdf.ln(4)

            # Ensure export directory exists
            os.makedirs(settings.export_dir, exist_ok=True)
            filepath = os.path.join(settings.export_dir, filename)
            pdf.output(filepath)
            logger.info(f"Professional PDF export saved to: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to generate professional PDF: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    @staticmethod
    def export_test_cases(test_cases: List[Dict], format: str = "excel") -> str:
        """
        Export test cases in specified format.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Ensure data is validated and ordered for test cases
        test_cases = ExportService.validate_data(test_cases)
        
        if format == "excel":
            filename = f"test_cases_{timestamp}.xlsx"
            # Excel export logic already calls validate_data, but double-calling is safe
            return ExportService.export_to_excel(test_cases, filename, "Test Cases")
        elif format == "csv":
            filename = f"test_cases_{timestamp}.csv"
            return ExportService.export_to_csv(test_cases, filename)
        elif format == "json":
            filename = f"test_cases_{timestamp}.json"
            return ExportService.export_to_json(test_cases, filename)
        elif format == "docx":
            filename = f"test_cases_{timestamp}.docx"
            return ExportService.export_to_docx(test_cases, filename, "Test Cases Report")
        elif format == "pdf":
            filename = f"test_cases_{timestamp}.pdf"
            return ExportService.export_to_pdf(test_cases, filename, "Test Cases Report")
        elif format == "markdown":
            # Convert to markdown format
            md_content = "# Test Cases\n\n"
            for i, tc in enumerate(test_cases, 1):
                md_content += f"## Test Case {i}\n\n"
                for key, value in tc.items():
                    md_content += f"**{key}:** {value}\n\n"
                md_content += "---\n\n"
            filename = f"test_cases_{timestamp}.md"
            return ExportService.export_to_markdown(md_content, filename)
        else:
            raise ValueError(f"Unsupported format: {format}")
