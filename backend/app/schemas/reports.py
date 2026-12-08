# =============================================
# SCHEMAS: reports.py
# Report Engine schemas.
# =============================================

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class ReportTemplate(BaseModel):
    """A report type that operators can generate."""
    id:    str
    name:  str
    desc:  str
    tag:   str
    color: str
    icon:  str


class RecentReport(BaseModel):
    """A previously generated report available for download."""
    id:           str
    name:         str
    type:         str
    size:         str
    generated_at: str
    status:       str   # ready | generating | failed


class ReportKPI(BaseModel):
    """A KPI entry in a generated report."""
    label:  str
    value:  str
    unit:   str
    delta:  str
    period: str


class ReportsResponse(BaseModel):
    """Full reports page payload."""
    templates:      List[ReportTemplate]
    recent_reports: List[RecentReport]
    today_kpis:     List[ReportKPI]
