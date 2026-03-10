"""Loan recommendation service with risk-based pricing and safe compatibility wrappers."""

from __future__ import annotations

import math
from typing import Any


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        result = float(value)
        return result if result == result else default
    except (TypeError, ValueError):
        return default


def compute_emi(principal: float, annual_rate: float, months: int) -> float:
    """Compute EMI using the standard reducing-balance formula."""
    if principal <= 0 or months <= 0:
        return 0.0
    if annual_rate <= 0:
        return principal / months

    monthly_rate = annual_rate / 1200.0
    growth = math.pow(1 + monthly_rate, months)
    denominator = growth - 1
    if denominator <= 0:
        return principal / months

    return principal * monthly_rate * growth / denominator


class LoanRecommender:
    """Recommend sanction limit and pricing based on risk-adjusted policy bands."""

    BASE_RATE = 9.0

    def recommend(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Return policy-driven loan recommendation for corporate lending."""
        net_worth = max(0.0, _safe_float(payload.get("net_worth"), default=0.0))
        annual_cash_flow = max(0.0, _safe_float(payload.get("annual_cash_flow"), default=0.0))
        risk_score = _safe_float(payload.get("risk_score"), default=0.0)

        max_loan = min(net_worth * 0.25, annual_cash_flow * 3)
        if max_loan <= 0:
            return {
                "recommended_limit": 0,
                "interest_rate": 0.0,
                "decision_reason": "Rejected: insufficient net worth or annual cash flow for policy eligibility.",
            }

        if risk_score > 80:
            interest_rate = 9.0
            reason = "Approved at prime pricing based on strong risk score above 80."
        elif 70 <= risk_score <= 80:
            interest_rate = 11.0
            reason = "Approved with moderate risk premium for risk score between 70 and 80."
        elif 60 <= risk_score < 70:
            interest_rate = 13.0
            reason = "Conditional approval with high risk premium for risk score between 60 and 70."
        else:
            return {
                "recommended_limit": 0,
                "interest_rate": 0.0,
                "decision_reason": "Rejected: risk score below 60 does not meet policy threshold.",
            }

        return {
            "recommended_limit": int(round(max_loan)),
            "interest_rate": float(interest_rate),
            "decision_reason": reason,
        }


def recommend_loan(credit_score: float, fin: dict[str, Any], col: dict[str, Any]) -> dict[str, Any]:
    """Backward-compatible wrapper used by existing API routes."""
    net_worth = _safe_float(fin.get("equity", fin.get("net_worth")), default=0.0)
    annual_cash_flow = _safe_float(fin.get("annual_cash_flow", fin.get("net_profit")), default=0.0)

    recommender = LoanRecommender()
    policy_result = recommender.recommend(
        {
            "net_worth": net_worth,
            "annual_cash_flow": annual_cash_flow,
            "risk_score": credit_score,
        }
    )

    recommended_limit = _safe_float(policy_result.get("recommended_limit"), default=0.0)
    interest_rate = _safe_float(policy_result.get("interest_rate"), default=0.0)

    if recommended_limit <= 0 or interest_rate <= 0:
        return {
            "recommended_amount": 0.0,
            "max_amount": 0.0,
            "interest_rate": 0.0,
            "risk_premium": 0.0,
            "tenor_months": 0,
            "emi": 0.0,
            "recommended_limit": 0,
            "decision_reason": policy_result.get("decision_reason", "Rejected by policy."),
        }

    max_loan = min(max(0.0, net_worth * 0.25), max(0.0, annual_cash_flow * 3))

    if credit_score > 80:
        tenor_months = 60
    elif credit_score >= 70:
        tenor_months = 48
    else:
        tenor_months = 36

    emi = compute_emi(recommended_limit, interest_rate, tenor_months)

    return {
        "recommended_amount": round(recommended_limit, 2),
        "max_amount": round(max_loan, 2),
        "interest_rate": round(interest_rate, 2),
        "risk_premium": round(max(0.0, interest_rate - LoanRecommender.BASE_RATE), 2),
        "tenor_months": tenor_months,
        "emi": round(emi, 2),
        "recommended_limit": int(round(recommended_limit)),
        "decision_reason": policy_result.get("decision_reason", "Approved."),
    }
