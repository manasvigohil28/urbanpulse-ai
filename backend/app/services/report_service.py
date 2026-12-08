# =============================================
# ENGINE: report_service.py
# Report Engine — template management and KPI report generation.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.reports import (
    RecentReport, ReportKPI, ReportTemplate, ReportsResponse,
)
from app.ai import get_engine

logger = get_logger("ReportEngine")

class ReportEngine:
    def __init__(self):
        self._reports = []

    @log_engine_call(logger, "get_reports_data")
    def get_reports_data(self) -> ReportsResponse:
        return ReportsResponse(
            templates=self.get_templates(),
            recent_reports=self.get_recent_reports(),
            today_kpis=self.get_today_kpis(),
        )

    def get_templates(self) -> list[ReportTemplate]:
        return [
            ReportTemplate(id="daily",    name="Daily Operator Briefing",
                           desc="AI-generated shift summary with KPIs, incidents, and recommendations",
                           tag="Daily",      color="blue",    icon="📋"),
            ReportTemplate(id="weekly",   name="Weekly Analytics Report",
                           desc="Network performance trends, LOS analysis, and signal optimization outcomes",
                           tag="Weekly",     color="cyan",    icon="📊"),
            ReportTemplate(id="emission", name="Emission Audit Report",
                           desc="CO₂ tracking, attribution, and CPCB compliance data",
                           tag="Compliance", color="green",   icon="🌱"),
            ReportTemplate(id="council",  name="City Council Presentation",
                           desc="Executive summary with key achievements for city leadership",
                           tag="Executive",  color="violet",  icon="🏛️"),
            ReportTemplate(id="incident", name="Incident Response Report",
                           desc="Timeline, response metrics, and lessons learned for all incidents",
                           tag="Operations", color="amber",   icon="🚨"),
            ReportTemplate(id="custom",   name="Custom Report Builder",
                           desc="Drag-and-drop widget selector with your choice of metrics and date ranges",
                           tag="Custom",     color="default", icon="⚙️"),
        ]

    def get_recent_reports(self) -> list[RecentReport]:
        if not self._reports:
            now = datetime.now(timezone.utc).isoformat()
            self._reports = [
                RecentReport(id="rpt-001", name="Morning Shift Briefing — Jul 17, 2026",
                             type="Daily",      size="1.2 MB", generated_at=now, status="ready"),
                RecentReport(id="rpt-002", name="Weekly Analytics — Week 29, 2026",
                             type="Weekly",     size="4.7 MB", generated_at=now, status="ready"),
            ]
        now_dt = datetime.now(timezone.utc)
        for r in self._reports:
            if r.status == "generating":
                try:
                    gen_dt = datetime.fromisoformat(r.generated_at)
                    if (now_dt - gen_dt).total_seconds() > 10:
                        r.status = "ready"
                        r.size = "1.5 MB"
                except Exception:
                    pass
        return self._reports

    def get_today_kpis(self) -> list[ReportKPI]:
        engine = get_engine()
        return [
            ReportKPI(label="Congestion Index",   value="34.2",  unit="%",    delta="-8.3%",  period="vs yesterday"),
            ReportKPI(label="Avg Network Speed",  value="28.4",  unit="km/h", delta="+3.1",   period="vs baseline"),
            ReportKPI(label="AI Latency",         value=f"{engine.metrics.average_latency:.1f}", unit="ms", delta="0", period="live"),
            ReportKPI(label="AI Frames",          value=f"{engine.metrics.total_frames}", unit="", delta="+live", period="since start"),
            ReportKPI(label="AI FPS",             value=f"{engine.metrics.fps:.1f}", unit="fps", delta="0", period="live"),
        ]

    def generate_report(self, report_type: str) -> dict:
        logger.info(f"-> Generating report: {report_type}")
        now = datetime.now(timezone.utc).isoformat()
        
        type_mapping = {
            "daily": ("Daily", "Daily Operator Briefing"),
            "weekly": ("Weekly", "Weekly Analytics Report"),
            "emission": ("Compliance", "Emission Audit Report"),
            "council": ("Executive", "City Council Presentation"),
            "incident": ("Operations", "Incident Response Report"),
            "custom": ("Custom", "Custom Report Builder")
        }
        tag, name = type_mapping.get(report_type.lower(), ("Custom", "Custom Report"))
        
        new_id = f"rpt-{int(datetime.now().timestamp())}"
        new_report = RecentReport(
            id=new_id,
            name=f"{name} — AI Generated",
            type=tag,
            size="0.1 MB",
            generated_at=now,
            status="generating"
        )
        
        self.get_recent_reports().insert(0, new_report)
        
        return {
            "id": new_id,
            "type": tag,
            "status": "generating",
            "estimated_completion": "15s",
            "generated_at": now,
        }

    def generate_pdf_bytes(self, report_id: str) -> bytes:
        report_name = "UrbanPulse AI Report"
        for r in self.get_recent_reports():
            if r.id == report_id:
                report_name = r.name
                break
                
        kpis = self.get_today_kpis()
        
        lines = [
            "BT",
            "/F1 16 Tf",
            "50 780 Td",
            "(URBANPULSE AI SMART CITY MISSION CONTROL) Tj",
            "/F1 11 Tf",
            "0 -30 Td",
            f"(Document Name: {report_name}) Tj",
            "0 -20 Td",
            f"(Report Reference ID: {report_id}) Tj",
            "0 -20 Td",
            f"(Generated: {datetime.now(timezone.utc).strftime('%b %d, %Y at %H:%M:%S')} UTC) Tj",
            "0 -35 Td",
            "(DAILY METRICS SNAPSHOT FOR MUMBAI METROPOLIS:) Tj",
            "0 -25 Td"
        ]
        
        for kpi in kpis:
            label = kpi.label.replace("CO₂", "CO2")
            unit = kpi.unit.replace("CO₂", "CO2") if kpi.unit else ""
            delta = kpi.delta.replace("CO₂", "CO2")
            
            unit_str = f" {unit}" if unit else ""
            lines.append(f"(- {label}: {kpi.value}{unit_str} [{delta} {kpi.period}]) Tj")
            lines.append("0 -20 Td")
            
        lines.extend([
            "0 -25 Td",
            "(Explainable AI Decision Trace: Active) Tj",
            "0 -20 Td",
            "(Operational Status of Subsystems: ready) Tj",
            "0 -20 Td",
            "(All junctions operating under dynamic AI constraints.) Tj",
            "ET"
        ])
        
        stream_content = "\n".join(lines).encode("utf-8")
        stream_len = len(stream_content)
        
        pdf_template = (
            b"%PDF-1.4\n"
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> >>\nendobj\n"
            b"4 0 obj\n<< /Length " + str(stream_len).encode("utf-8") + b" >>\n"
            b"stream\n" + stream_content + b"\nendstream\nendobj\n"
            b"xref\n"
            b"0 5\n"
            b"0000000000 65535 f\n"
            b"0000000009 00000 n\n"
            b"0000000058 00000 n\n"
            b"0000000115 00000 n\n"
            b"0000000300 00000 n\n"
            b"trailer\n<< /Size 5 /Root 1 0 R >>\n"
            b"startxref\n"
            b"400\n"
            b"%%EOF"
        )
        return pdf_template

report_engine = ReportEngine()
