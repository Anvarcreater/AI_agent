"""
Export router for exporting test artifacts.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict
from app.services.export_service import ExportService
from app.config import settings
import os
import logging

# Setup logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["export"])


class ExportRequest(BaseModel):
    """Export request schema."""
    data: List[Dict]
    format: str = "excel"  # excel, csv, json, markdown
    export_type: str = "test_cases"  # test_cases, automation_scripts, report


@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download an exported file."""
    filepath = os.path.join(settings.export_dir, filename)
    logger.info(f"Download request for: {filename}")
    
    if not os.path.exists(filepath):
        logger.error(f"File not found: {filepath}")
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        filepath,
        media_type="application/octet-stream",
        filename=filename
    )


@router.post("/generate")
async def generate_export(request: ExportRequest):
    """
    Generate export file.
    """
    logger.info(f"Export generation request: type={request.export_type}, format={request.format}")
    try:
        if request.export_type == "test_cases":
            filepath = ExportService.export_test_cases(request.data, request.format)
        else:
            # Generic export
            if request.format == "excel":
                filepath = ExportService.export_to_excel(
                    request.data,
                    f"{request.export_type}.xlsx",
                    request.export_type.replace("_", " ").title()
                )
            elif request.format == "csv":
                filepath = ExportService.export_to_csv(
                    request.data,
                    f"{request.export_type}.csv"
                )
            elif request.format == "json":
                filepath = ExportService.export_to_json(
                    request.data,
                    f"{request.export_type}.json"
                )
            elif request.format == "docx":
                filepath = ExportService.export_to_docx(
                    request.data,
                    f"{request.export_type}.docx",
                    request.export_type.replace("_", " ").title()
                )
            elif request.format == "pdf":
                filepath = ExportService.export_to_pdf(
                    request.data,
                    f"{request.export_type}.pdf",
                    request.export_type.replace("_", " ").title()
                )
            elif request.format == "markdown":
                 content = request.data[0].get("content", "") if isinstance(request.data, list) and request.data else ""
                 filepath = ExportService.export_to_markdown(
                    content,
                    f"{request.export_type}.md"
                )
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported format: {request.format}")
        
        if not filepath or not os.path.exists(filepath):
            logger.error(f"Export generation failed - path does not exist: {filepath}")
            raise HTTPException(status_code=500, detail="Export generation failed")
        
        filename = os.path.basename(filepath)
        download_url = f"{settings.base_url}/api/export/download/{filename}"
        
        logger.info(f"Export successful: {filename} -> {download_url}")
        
        return {
            "filename": filename,
            "download_url": download_url,
            "message": "File generated successfully"
        }
    
    except Exception as e:
        logger.exception("Error in generate_export")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test-cases")
async def export_test_cases(request: ExportRequest):
    """Export test cases."""
    request.export_type = "test_cases"
    return await generate_export(request)


@router.post("/automation-scripts")
async def export_automation_scripts(request: ExportRequest):
    """Export automation scripts."""
    request.export_type = "automation_scripts"
    return await generate_export(request)


@router.post("/report")
async def export_report(request: ExportRequest):
    """Export full report."""
    request.export_type = "report"
    return await generate_export(request)
