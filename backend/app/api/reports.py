# =============================================
# API: reports.py
# GET /api/v1/reports
# =============================================

from fastapi import APIRouter, Response
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.services.report_service import report_engine
from app.utils.response import error_response, success_response

router = APIRouter(prefix="/reports", tags=["Reports"])
logger = get_logger("API.Reports")


@router.get(
    "",
    summary="Get report templates and recent reports",
    description=(
        "Returns all available report templates, previously generated reports, "
        "and today's KPI summary for the reports page."
    ),
)
def get_reports():
    """GET /api/v1/reports"""
    try:
        logger.info("REQUEST /reports")
        data = report_engine.get_reports_data()
        return success_response(data.model_dump(), "Reports data loaded")
    except Exception as exc:
        logger.error(f"Reports error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )


@router.post(
    "/{report_type}",
    summary="Generate a new report",
    description="Triggers the generation of a new report from a template ID.",
)
def generate_report(report_type: str):
    """POST /api/v1/reports/{report_type}"""
    try:
        logger.info(f"REQUEST POST /reports/{report_type}")
        result = report_engine.generate_report(report_type)
        return success_response(result, "Report generation triggered")
    except Exception as exc:
        logger.error(f"Report generation error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )


@router.get(
    "/{report_id}/download",
    summary="Download report PDF",
    description="Serves the generated report PDF file download.",
)
def download_report(report_id: str):
    """GET /api/v1/reports/{report_id}/download"""
    try:
        logger.info(f"REQUEST GET /reports/{report_id}/download")
        pdf_bytes = report_engine.generate_pdf_bytes(report_id)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={report_id}.pdf"
            }
        )
    except Exception as exc:
        logger.error(f"Download error: {exc}")
        return JSONResponse(
            status_code=500,
            content=error_response(500, "Internal Server Error", str(exc)),
        )
