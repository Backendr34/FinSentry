"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class RiskLevel(str, Enum):
    LOW       = "Low"
    MEDIUM    = "Medium"
    HIGH      = "High"
    VERY_HIGH = "Very High"


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEUTRAL  = "neutral"
    NEGATIVE = "negative"


# ── Upload ──────────────────────────────────────────────────────────────────
class UploadResponse(BaseModel):
    document_id: str
    filename:    str
    pages:       int
    message:     str


# ── Financials ───────────────────────────────────────────────────────────────
class Financials(BaseModel):
    revenue:           float = 0
    net_profit:        float = 0
    total_assets:      float = 0
    total_liabilities: float = 0
    equity:            float = 0
    debt_equity_ratio: float = 0
    current_ratio:     float = 0
    interest_coverage: float = 0
    revenue_trend:     List[float] = []
    profit_trend:      List[float] = []
    trend_labels:      List[str] = []


class Collateral(BaseModel):
    type:            str   = "Unknown"
    estimated_value: float = 0
    ltv_ratio:       float = 0


class AnalyzeResponse(BaseModel):
    company_name:      str
    document_id:       str
    financials:        Financials
    collateral:        Collateral
    raw_text_preview:  str


# ── Research ─────────────────────────────────────────────────────────────────
class ResearchRequest(BaseModel):
    company_name: str


class ResearchResponse(BaseModel):
    company_name:        str
    news_summary:        str
    promoter_background: str
    litigation_history:  str
    sector_risks:        str
    overall_sentiment:   Sentiment
    sources:             List[str] = []


# ── Score ─────────────────────────────────────────────────────────────────────
class ScoreRequest(BaseModel):
    document_id:  str
    company_name: str


class FiveCsScore(BaseModel):
    character:   float = Field(..., ge=0, le=100)
    capacity:    float = Field(..., ge=0, le=100)
    capital:     float = Field(..., ge=0, le=100)
    collateral:  float = Field(..., ge=0, le=100)
    conditions:  float = Field(..., ge=0, le=100)


class ScoreResponse(BaseModel):
    company_name:    str
    overall_score:   float
    rating:          str
    five_cs:         FiveCsScore
    ml_score:        float
    risk_level:      RiskLevel
    recommendation:  str


# ── Loan ──────────────────────────────────────────────────────────────────────
class LoanRequest(BaseModel):
    document_id:  str
    credit_score: float


class LoanRecommendation(BaseModel):
    recommended_amount: float
    max_amount:         float
    interest_rate:      float
    risk_premium:       float
    tenor_months:       int
    emi:                float


# ── CAM ──────────────────────────────────────────────────────────────────────
class CAMRequest(BaseModel):
    document_id:  str
    company_name: str


class CAMResponse(BaseModel):
    report_id:    str
    company_name: str
    generated_at: str
    download_url: str
