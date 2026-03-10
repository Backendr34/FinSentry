"""
Loan Route – POST /api/loan/recommend
Returns a loan recommendation based on credit score and financials.
"""
import os
from fastapi import APIRouter, HTTPException
from models.schemas import LoanRequest, LoanRecommendation
from services.loan_recommender import recommend_loan
from services.document_ingestor import ingest_document

router    = APIRouter(tags=["Loan"])
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")


@router.post("/loan/recommend", response_model=LoanRecommendation)
async def get_loan_recommendation(req: LoanRequest):
    """
    Generate a loan structure recommendation:
    - Loan amount based on revenue multiple and collateral cap
    - Interest rate = base + risk premium
    - EMI calculation
    """
    if req.document_id == "demo":
        fin = {
            "revenue": 450_000_000, "net_profit": 52_000_000,
            "total_assets": 620_000_000, "total_liabilities": 310_000_000,
            "equity": 310_000_000, "debt_equity_ratio": 1.0,
            "current_ratio": 1.8, "interest_coverage": 4.2,
        }
        col = {"type": "Immovable Property", "estimated_value": 280_000_000, "ltv_ratio": 0.65}
    else:
        pdf_path = os.path.join(UPLOAD_DIR, f"{req.document_id}.pdf")
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="Document not found")
        extracted = ingest_document(pdf_path, req.document_id)
        fin       = extracted["financials"]
        col       = extracted["collateral"]

    result = recommend_loan(req.credit_score, fin, col)
    return LoanRecommendation(**result)
