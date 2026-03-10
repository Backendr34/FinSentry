"""
Analyze Route – POST /api/analyze/{document_id}
Runs the document ingestion pipeline and returns structured JSON.
"""
import os
from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv
from models.schemas import AnalyzeResponse, Financials, Collateral
from services.document_ingestor import ingest_document

load_dotenv()
router     = APIRouter(tags=["Analyze"])
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")

# In-memory cache to avoid re-processing same document
_cache: dict = {}


@router.post("/analyze/{document_id}", response_model=AnalyzeResponse)
async def analyze_document(document_id: str):
    """
    Analyze an uploaded document:
    1. Load from disk
    2. Extract text (PyMuPDF + OCR fallback)
    3. Parse financials via LLM or rule-based fallback
    4. Return structured JSON
    """
    if document_id in _cache:
        return _cache[document_id]

    # Handle demo mode
    if document_id == "demo":
        return _demo_response()

    pdf_path = os.path.join(UPLOAD_DIR, f"{document_id}.pdf")
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail=f"Document {document_id} not found")

    try:
        result = ingest_document(pdf_path, document_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

    fin         = result["financials"]
    col         = result["collateral"]
    response    = AnalyzeResponse(
        company_name=result["company_name"],
        document_id=document_id,
        financials=Financials(
            **{k: fin.get(k, 0) for k in Financials.model_fields if "trend" not in k and k != "trend_labels"},
            revenue_trend=fin.get("revenue_trend", []),
            profit_trend=fin.get("profit_trend", []),
            trend_labels=fin.get("trend_labels", []),
        ),
        collateral=Collateral(
            type=col.get("type", "Unknown"),
            estimated_value=col.get("estimated_value", 0),
            ltv_ratio=col.get("ltv_ratio", 0),
        ),
        raw_text_preview=result["raw_text_preview"],
    )
    _cache[document_id] = response
    return response


def _demo_response() -> AnalyzeResponse:
    return AnalyzeResponse(
        company_name="Acme Manufacturing Ltd.",
        document_id="demo",
        financials=Financials(
            revenue=450_000_000,
            net_profit=52_000_000,
            total_assets=620_000_000,
            total_liabilities=310_000_000,
            equity=310_000_000,
            debt_equity_ratio=1.0,
            current_ratio=1.8,
            interest_coverage=4.2,
            revenue_trend=[85_000_000, 92_000_000, 108_000_000, 115_000_000, 118_000_000, 132_000_000],
            profit_trend=[9_000_000, 11_000_000, 13_000_000, 14_000_000, 13_500_000, 16_000_000],
            trend_labels=['Q1 FY23', 'Q2 FY23', 'Q3 FY23', 'Q4 FY23', 'Q1 FY24', 'Q2 FY24'],
        ),
        collateral=Collateral(
            type="Immovable Property",
            estimated_value=280_000_000,
            ltv_ratio=0.65,
        ),
        raw_text_preview="[Demo Mode] Acme Manufacturing Ltd. – Annual Report FY2024",
    )
