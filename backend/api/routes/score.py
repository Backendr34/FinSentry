"""
Score Route – POST /api/score
Calculates the Five Cs + XGBoost credit risk score.
"""
import json
import os
from fastapi import APIRouter, HTTPException
from models.schemas import ScoreRequest, ScoreResponse, FiveCsScore, RiskLevel
from services.risk_scorer import compute_risk_score
from services.document_ingestor import ingest_document

router      = APIRouter(tags=["Score"])
UPLOAD_DIR  = os.getenv("UPLOAD_DIR", "uploads")


@router.post("/score", response_model=ScoreResponse)
async def calculate_score(req: ScoreRequest):
    """
    Full risk scoring pipeline:
    1. Load financials from analyzed document (or use demo data)
    2. Compute Five Cs scores
    3. Run XGBoost prediction
    4. Blend and return rated score with recommendation
    """
    # Load financial data
    if req.document_id == "demo":
        fin = {
            "revenue": 450_000_000, "net_profit": 52_000_000,
            "total_assets": 620_000_000, "total_liabilities": 310_000_000,
            "equity": 310_000_000, "debt_equity_ratio": 1.0,
            "current_ratio": 1.8, "interest_coverage": 4.2,
        }
        col = {"type": "Immovable Property", "estimated_value": 280_000_000, "ltv_ratio": 0.65}
        research = {"overall_sentiment": "neutral", "litigation_history": "", "news_summary": "", "sector_risks": ""}
    else:
        pdf_path = os.path.join(UPLOAD_DIR, f"{req.document_id}.pdf")
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="Document not found. Upload first.")
        try:
            extracted = ingest_document(pdf_path, req.document_id)
            fin       = extracted["financials"]
            col       = extracted["collateral"]
            research  = {"overall_sentiment": "neutral", "litigation_history": "",
                         "news_summary": "", "sector_risks": ""}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load document: {e}")

    try:
        result = compute_risk_score(fin, col, research, req.company_name)
        five_cs = result["five_cs"]
        return ScoreResponse(
            company_name=result["company_name"],
            overall_score=result["overall_score"],
            rating=result["rating"],
            five_cs=FiveCsScore(**five_cs),
            ml_score=result["ml_score"],
            risk_level=RiskLevel(result["risk_level"]),
            recommendation=result["recommendation"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scoring failed: {str(e)}")
