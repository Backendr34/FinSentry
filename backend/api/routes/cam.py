"""
CAM Route – POST /api/cam/generate, GET /api/cam/download/{report_id}
Generates the CAM PDF and serves it for download.
"""
import os
import glob
from datetime import datetime
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from models.schemas import CAMRequest, CAMResponse
from services.cam_generator import generate_cam_pdf
from services.document_ingestor import ingest_document
from services.risk_scorer import compute_risk_score
from services.loan_recommender import recommend_loan
from services.ai_research_agent import _fallback_summary

router     = APIRouter(tags=["CAM"])
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
CAM_DIR    = os.getenv("CAM_OUTPUT_DIR", "generated_cams")

# Map report_id → file_path
_report_registry: dict[str, str] = {}


@router.post("/cam/generate", response_model=CAMResponse)
async def generate_cam(req: CAMRequest):
    """
    Full CAM generation pipeline:
    1. Load/generate financial data
    2. Score the credit risk
    3. Get loan recommendation
    4. Generate PDF via ReportLab
    5. Return download URL
    """
    # ── Load data ──
    if req.document_id == "demo":
        fin      = {"revenue": 450_000_000, "net_profit": 52_000_000, "total_assets": 620_000_000,
                    "total_liabilities": 310_000_000, "equity": 310_000_000,
                    "debt_equity_ratio": 1.0, "current_ratio": 1.8, "interest_coverage": 4.2}
        col      = {"type": "Immovable Property", "estimated_value": 280_000_000, "ltv_ratio": 0.65}
        research = {
            "news_summary":        _fallback_summary("news_summary", req.company_name),
            "promoter_background": _fallback_summary("promoter_background", req.company_name),
            "litigation_history":  _fallback_summary("litigation_history", req.company_name),
            "sector_risks":        _fallback_summary("sector_risks", req.company_name),
            "overall_sentiment":   "neutral",
        }
    else:
        pdf_path = os.path.join(UPLOAD_DIR, f"{req.document_id}.pdf")
        if not os.path.exists(pdf_path):
            raise HTTPException(404, "Document not found. Upload first.")
        extracted = ingest_document(pdf_path, req.document_id)
        fin       = extracted["financials"]
        col       = extracted["collateral"]
        research  = {
            "news_summary":        _fallback_summary("news_summary", req.company_name),
            "promoter_background": _fallback_summary("promoter_background", req.company_name),
            "litigation_history":  _fallback_summary("litigation_history", req.company_name),
            "sector_risks":        _fallback_summary("sector_risks", req.company_name),
            "overall_sentiment":   "neutral",
        }

    # ── Score & loan ──
    score_data = compute_risk_score(fin, col, research, req.company_name)
    loan_data  = recommend_loan(score_data["overall_score"], fin, col)

    # ── Generate PDF ──
    try:
        report_id, file_path = generate_cam_pdf(
            company_name=req.company_name,
            financials=fin,
            collateral=col,
            research=research,
            score_data=score_data,
            loan_data=loan_data,
            output_dir=CAM_DIR,
        )
    except Exception as e:
        raise HTTPException(500, f"PDF generation failed: {str(e)}")

    _report_registry[report_id] = file_path

    return CAMResponse(
        report_id=report_id,
        company_name=req.company_name,
        generated_at=datetime.now().isoformat(),
        download_url=f"/api/cam/download/{report_id}",
    )


@router.get("/cam/download/{report_id}")
async def download_cam(report_id: str):
    """Serve the pre-generated CAM PDF for download."""
    file_path = _report_registry.get(report_id)

    # Fallback: search files dir
    if not file_path:
        matches = glob.glob(os.path.join(CAM_DIR, f"*{report_id}*"))
        if matches:
            file_path = matches[0]

    if not file_path or not os.path.exists(file_path):
        raise HTTPException(404, f"Report {report_id} not found")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=os.path.basename(file_path),
    )
