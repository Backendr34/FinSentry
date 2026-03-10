"""Risk scoring pipeline with Five Cs, RBI compliance, and early warning detection."""

from __future__ import annotations

import re
from typing import Any

try:
    from services.early_warning_detector import EarlyWarningDetector
    from services.rbi_compliance_engine import RBIComplianceEngine
except ModuleNotFoundError:  # pragma: no cover - supports package-relative execution
    from .early_warning_detector import EarlyWarningDetector
    from .rbi_compliance_engine import RBIComplianceEngine


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        result = float(value)
        return result if result == result else default
    except (TypeError, ValueError):
        return default


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def _clamp_score(value: float) -> int:
    return int(max(0, min(100, round(value))))


def _normalize_score_map(five_cs_scores: dict[str, Any]) -> dict[str, int]:
    normalized: dict[str, int] = {}
    for key in ("character", "capacity", "capital", "collateral", "conditions"):
        normalized[key] = _clamp_score(_safe_float(five_cs_scores.get(key), default=50.0))
    return normalized


def _extract_litigation_count(research: dict[str, Any]) -> int:
    if "litigation_count" in research:
        return max(0, _safe_int(research.get("litigation_count"), default=0))

    text = str(research.get("litigation_history", "")).lower()
    digit_matches = re.findall(r"\d+", text)
    if digit_matches:
        return max(0, int(digit_matches[0]))

    severe_keywords = ["fraud", "sebi", "default", "penalty", "court case", "lawsuit"]
    return 1 if any(keyword in text for keyword in severe_keywords) else 0


def _derive_dscr(financials: dict[str, Any]) -> float:
    explicit = _safe_float(financials.get("dscr"), default=0.0)
    if explicit > 0:
        return explicit

    annual_cash_flow = _safe_float(financials.get("annual_cash_flow"), default=0.0)
    debt_service = _safe_float(financials.get("debt_service"), default=0.0)
    if annual_cash_flow > 0 and debt_service > 0:
        return annual_cash_flow / debt_service

    interest_coverage = _safe_float(
        financials.get("interest_coverage", financials.get("interest_coverage_ratio")), default=1.5
    )
    return max(0.5, interest_coverage * 0.8)


def _derive_requested_loan(financials: dict[str, Any], collateral: dict[str, Any]) -> float:
    requested_loan = _safe_float(financials.get("loan_amount", financials.get("requested_loan_amount")), default=0.0)
    if requested_loan > 0:
        return requested_loan

    net_worth = _safe_float(financials.get("equity", financials.get("net_worth")), default=0.0)
    annual_cash_flow = _safe_float(financials.get("annual_cash_flow", financials.get("net_profit")), default=0.0)
    collateral_value = _safe_float(collateral.get("estimated_value", financials.get("collateral_value")), default=0.0)

    by_net_worth = net_worth * 0.25
    by_cash_flow = annual_cash_flow * 3
    by_collateral = collateral_value * 0.7

    candidates = [value for value in (by_net_worth, by_cash_flow, by_collateral) if value > 0]
    if candidates:
        return min(candidates)
    return max(1_000_000.0, _safe_float(financials.get("revenue"), default=0.0) * 0.1)


def compute_five_cs(fin: dict[str, Any], col: dict[str, Any], research: dict[str, Any], company_name: str) -> dict[str, int]:
    """Compute Five Cs scores with deterministic, explainable heuristics."""
    sentiment = str(research.get("overall_sentiment", "neutral")).lower()
    litigation_count = _extract_litigation_count(research)

    # Character
    character = 70.0
    if sentiment == "positive":
        character += 10
    elif sentiment == "negative":
        character -= 15
    if litigation_count >= 5:
        character -= 25
    elif litigation_count > 0:
        character -= 10

    promoter_shareholding = _safe_float(
        research.get("promoter_shareholding", fin.get("promoter_shareholding")), default=51.0
    )
    if promoter_shareholding < 25:
        character -= 10

    # Capacity
    interest_coverage = _safe_float(fin.get("interest_coverage", fin.get("interest_coverage_ratio")), default=2.0)
    dscr = _derive_dscr(fin)
    icr_score = 20 if interest_coverage < 1 else 40 if interest_coverage < 2 else 65 if interest_coverage < 3 else 85
    dscr_score = 20 if dscr < 1 else 45 if dscr < 1.5 else 70 if dscr <= 2 else 90
    capacity = (icr_score * 0.45) + (dscr_score * 0.55)

    # Capital
    debt_to_equity = _safe_float(fin.get("debt_equity_ratio", fin.get("debt_to_equity")), default=2.0)
    equity = _safe_float(fin.get("equity", fin.get("net_worth")), default=0.0)
    if debt_to_equity > 3:
        de_score = 25
    elif debt_to_equity >= 2:
        de_score = 50
    elif debt_to_equity >= 1:
        de_score = 70
    else:
        de_score = 85

    if equity >= 500_000_000:
        equity_score = 85
    elif equity >= 100_000_000:
        equity_score = 75
    elif equity >= 10_000_000:
        equity_score = 60
    else:
        equity_score = 40
    capital = (de_score * 0.7) + (equity_score * 0.3)

    # Collateral
    collateral_value = _safe_float(col.get("estimated_value", fin.get("collateral_value")), default=0.0)
    requested_loan = _derive_requested_loan(fin, col)
    coverage_ratio = collateral_value / requested_loan if requested_loan > 0 else 0.0
    if coverage_ratio < 1:
        collateral_score = 35
    elif coverage_ratio < 1.5:
        collateral_score = 60
    else:
        collateral_score = 85

    # Conditions
    conditions = 65.0
    if sentiment == "positive":
        conditions += 10
    elif sentiment == "negative":
        conditions -= 10

    revenue_history = fin.get("revenue_trend", [])
    if isinstance(revenue_history, list) and len(revenue_history) >= 3:
        cleaned = [float(v) for v in revenue_history if isinstance(v, (int, float))]
        if len(cleaned) >= 3:
            if all(cleaned[idx] < cleaned[idx - 1] for idx in range(1, len(cleaned))):
                conditions -= 12
            elif all(cleaned[idx] > cleaned[idx - 1] for idx in range(1, len(cleaned))):
                conditions += 8

    sector_context = str(research.get("sector_risks", "")).lower()
    if any(word in sector_context for word in ("recession", "slowdown", "headwind", "decline")):
        conditions -= 10
    if any(word in sector_context for word in ("growth", "tailwind", "opportunity", "expansion")):
        conditions += 6

    return {
        "character": _clamp_score(character),
        "capacity": _clamp_score(capacity),
        "capital": _clamp_score(capital),
        "collateral": _clamp_score(collateral_score),
        "conditions": _clamp_score(conditions),
    }


class RiskScorer:
    """Main scoring orchestrator integrating Five Cs, RBI compliance, and EWS."""

    def __init__(
        self,
        compliance_engine: RBIComplianceEngine | None = None,
        early_warning_detector: EarlyWarningDetector | None = None,
    ) -> None:
        self.compliance_engine = compliance_engine or RBIComplianceEngine()
        self.early_warning_detector = early_warning_detector or EarlyWarningDetector()

    @staticmethod
    def _decision_from_score(score: int) -> str:
        if score >= 80:
            return "APPROVE"
        if score >= 65:
            return "REVIEW"
        return "REJECT"

    @staticmethod
    def _risk_level_from_score(score: int) -> str:
        if score >= 80:
            return "Low"
        if score >= 65:
            return "Medium"
        if score >= 50:
            return "High"
        return "Very High"

    @staticmethod
    def _rating_from_score(score: int) -> str:
        if score >= 90:
            return "AAA"
        if score >= 80:
            return "AA"
        if score >= 70:
            return "A"
        if score >= 65:
            return "BBB"
        if score >= 55:
            return "BB"
        if score >= 45:
            return "B"
        return "CCC"

    @staticmethod
    def _build_regulatory_payload(
        financial_ratios: dict[str, Any],
        regulatory_inputs: dict[str, Any] | None,
    ) -> dict[str, Any]:
        payload = dict(regulatory_inputs or {})
        payload.setdefault("dscr", financial_ratios.get("dscr"))
        payload.setdefault("interest_coverage_ratio", financial_ratios.get("interest_coverage"))
        payload.setdefault("debt_to_equity", financial_ratios.get("debt_to_equity"))
        payload.setdefault("promoter_shareholding", financial_ratios.get("promoter_shareholding", 51.0))
        payload.setdefault("collateral_value", financial_ratios.get("collateral_value", 0.0))
        payload.setdefault("loan_amount", financial_ratios.get("loan_amount", 0.0))
        payload.setdefault("litigation_count", financial_ratios.get("litigation_count", 0))
        payload.setdefault("gst_turnover", financial_ratios.get("gst_turnover", 0.0))
        payload.setdefault("bank_turnover", financial_ratios.get("bank_turnover", 0.0))
        payload.setdefault("overdue_days", financial_ratios.get("overdue_days", 0))
        payload.setdefault("sector", financial_ratios.get("sector", "unknown"))
        return payload

    @staticmethod
    def _build_ews_payload(ews_inputs: dict[str, Any] | None, financial_ratios: dict[str, Any]) -> dict[str, Any]:
        payload = dict(ews_inputs or {})
        payload.setdefault("revenue_history", financial_ratios.get("revenue_history", []))
        payload.setdefault("related_party_ratio", financial_ratios.get("related_party_ratio", 0.0))
        payload.setdefault("director_changes", financial_ratios.get("director_changes", 0))
        payload.setdefault("tax_dues", financial_ratios.get("tax_dues", 0.0))
        payload.setdefault("legal_cases", financial_ratios.get("litigation_count", 0))
        payload.setdefault("news_sentiment", financial_ratios.get("news_sentiment", "neutral"))
        return payload

    @staticmethod
    def _build_explanations(
        financial_ratios: dict[str, Any],
        compliance_output: dict[str, Any],
        ews_output: dict[str, Any],
    ) -> list[str]:
        explanations: list[str] = []

        dscr = _safe_float(financial_ratios.get("dscr"), default=0.0)
        if dscr <= 0:
            explanations.append("DSCR insight: DSCR input was missing; risk assessed conservatively.")
        elif dscr < 1:
            explanations.append(f"DSCR insight: DSCR at {dscr:.2f} is below 1, indicating repayment stress.")
        elif dscr < 1.5:
            explanations.append(f"DSCR insight: DSCR at {dscr:.2f} is in a high-risk repayment band.")
        elif dscr <= 2:
            explanations.append(f"DSCR insight: DSCR at {dscr:.2f} indicates moderate debt servicing cushion.")
        else:
            explanations.append(f"DSCR insight: DSCR at {dscr:.2f} indicates strong servicing capacity.")

        debt_to_equity = _safe_float(financial_ratios.get("debt_to_equity"), default=0.0)
        if debt_to_equity <= 0:
            explanations.append("Leverage insight: Debt-to-equity data unavailable; leverage treated as uncertain.")
        elif debt_to_equity > 3:
            explanations.append(
                f"Leverage insight: Debt-to-equity at {debt_to_equity:.2f}x is a severe leverage red flag."
            )
        elif debt_to_equity >= 2:
            explanations.append(
                f"Leverage insight: Debt-to-equity at {debt_to_equity:.2f}x is elevated and requires monitoring."
            )
        else:
            explanations.append(
                f"Leverage insight: Debt-to-equity at {debt_to_equity:.2f}x remains within acceptable levels."
            )

        litigation_score = _safe_int(compliance_output.get("litigation_score"), default=0)
        if litigation_score <= 25:
            explanations.append("Litigation insight: Legal case burden is severe and may impair repayment behavior.")
        elif litigation_score <= 50:
            explanations.append("Litigation insight: Multiple legal matters raise contingent liability risk.")
        elif litigation_score <= 70:
            explanations.append("Litigation insight: Limited legal exposure exists and needs tracking.")
        else:
            explanations.append("Litigation insight: No major litigation stress identified.")

        signals = ews_output.get("signals_detected", [])
        if signals:
            signal_list = ", ".join(signals)
            explanations.append(f"Early warning signals: {signal_list}.")
        else:
            explanations.append("Early warning signals: None material were detected from available data.")

        for flag in compliance_output.get("regulatory_flags", []):
            explanations.append(f"Regulatory flag: {flag}")

        return explanations

    def score(
        self,
        five_cs_scores: dict[str, Any],
        financial_ratios: dict[str, Any],
        regulatory_inputs: dict[str, Any] | None = None,
        ews_inputs: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Compute final risk score and decision with explainable evidence trails."""
        normalized = _normalize_score_map(five_cs_scores)

        regulatory_payload = self._build_regulatory_payload(financial_ratios, regulatory_inputs)
        compliance_output = self.compliance_engine.evaluate(regulatory_payload)
        regulatory_compliance = _clamp_score(compliance_output.get("rbi_compliance_score", 0))

        ews_payload = self._build_ews_payload(ews_inputs, financial_ratios)
        ews_output = self.early_warning_detector.detect(ews_payload)

        final_score = _clamp_score(
            (0.25 * normalized["character"])
            + (0.25 * normalized["capacity"])
            + (0.15 * normalized["capital"])
            + (0.15 * normalized["collateral"])
            + (0.10 * normalized["conditions"])
            + (0.10 * regulatory_compliance)
        )
        decision = self._decision_from_score(final_score)

        explanations = self._build_explanations(financial_ratios, compliance_output, ews_output)

        return {
            "final_risk_score": final_score,
            "decision": decision,
            "explanations": explanations,
            "rbi_compliance": compliance_output,
            "early_warning": ews_output,
            "five_cs_scores": normalized,
            "rating": self._rating_from_score(final_score),
            "risk_level": self._risk_level_from_score(final_score),
        }


def compute_risk_score(fin: dict[str, Any], col: dict[str, Any], research: dict[str, Any], company_name: str) -> dict[str, Any]:
    """Compatibility wrapper used by existing API routes and CAM generation."""
    five_cs_scores = compute_five_cs(fin, col, research, company_name)

    loan_amount = _derive_requested_loan(fin, col)
    dscr = _derive_dscr(fin)
    debt_to_equity = _safe_float(fin.get("debt_equity_ratio", fin.get("debt_to_equity")), default=2.0)
    litigation_count = _extract_litigation_count(research)

    financial_ratios: dict[str, Any] = {
        "dscr": dscr,
        "debt_to_equity": debt_to_equity,
        "interest_coverage": _safe_float(fin.get("interest_coverage"), default=2.0),
        "promoter_shareholding": _safe_float(
            research.get("promoter_shareholding", fin.get("promoter_shareholding")), default=51.0
        ),
        "collateral_value": _safe_float(col.get("estimated_value", fin.get("collateral_value")), default=0.0),
        "loan_amount": loan_amount,
        "litigation_count": litigation_count,
        "gst_turnover": _safe_float(fin.get("gst_turnover", fin.get("revenue")), default=0.0),
        "bank_turnover": _safe_float(fin.get("bank_turnover", fin.get("revenue")), default=0.0),
        "overdue_days": _safe_int(fin.get("overdue_days", research.get("overdue_days")), default=0),
        "sector": str(research.get("sector", research.get("industry", "unknown"))),
        "revenue_history": fin.get("revenue_trend", []),
        "related_party_ratio": _safe_float(research.get("related_party_ratio", fin.get("related_party_ratio"))),
        "director_changes": _safe_int(research.get("director_changes", 0)),
        "tax_dues": _safe_float(research.get("tax_dues", fin.get("tax_dues"))),
        "news_sentiment": str(research.get("overall_sentiment", "neutral")).lower(),
    }

    ews_inputs: dict[str, Any] = {
        "revenue_history": fin.get("revenue_trend", []),
        "related_party_ratio": _safe_float(research.get("related_party_ratio", 0.0)),
        "director_changes": _safe_int(research.get("director_changes", 0)),
        "tax_dues": _safe_float(research.get("tax_dues", 0.0)),
        "legal_cases": litigation_count,
        "news_sentiment": str(research.get("overall_sentiment", "neutral")).lower(),
    }

    scorer = RiskScorer()
    scored = scorer.score(
        five_cs_scores=five_cs_scores,
        financial_ratios=financial_ratios,
        regulatory_inputs=financial_ratios,
        ews_inputs=ews_inputs,
    )

    decision = scored["decision"]
    if decision == "APPROVE":
        recommendation = "Credit profile is acceptable for approval under standard covenants."
    elif decision == "REVIEW":
        recommendation = "Borderline profile; recommend credit committee review with tighter covenants."
    else:
        recommendation = "Credit profile is weak; rejection recommended unless strong mitigants are provided."

    return {
        "company_name": company_name,
        "overall_score": scored["final_risk_score"],
        "rating": scored["rating"],
        "five_cs": scored["five_cs_scores"],
        "ml_score": float(scored["rbi_compliance"]["rbi_compliance_score"]),
        "risk_level": scored["risk_level"],
        "recommendation": recommendation,
        "final_risk_score": scored["final_risk_score"],
        "decision": decision,
        "explanations": scored["explanations"],
        "rbi_compliance": scored["rbi_compliance"],
        "early_warning": scored["early_warning"],
    }


def generate_credit_dashboard_summary(
    company_name: str = "",
    risk_output: dict[str, Any] | None = None,
    recommendation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a compact dashboard payload for frontend display."""
    risk_output = risk_output or {}
    recommendation = recommendation or {}

    compliance_output = risk_output.get("rbi_compliance", {})
    explanations = risk_output.get("explanations", [])

    top_risks = [
        item for item in explanations if isinstance(item, str) and ("flag" in item.lower() or "risk" in item.lower())
    ]
    if not top_risks:
        top_risks = [item for item in explanations if isinstance(item, str)][:3]

    return {
        "company_name": company_name,
        "risk_score": risk_output.get("final_risk_score", risk_output.get("overall_score", "")),
        "loan_decision": risk_output.get("decision", ""),
        "recommended_limit": recommendation.get("recommended_limit", recommendation.get("recommended_amount", "")),
        "interest_rate": recommendation.get("interest_rate", ""),
        "top_risks": top_risks[:3],
        "regulatory_flags": compliance_output.get("regulatory_flags", []),
    }
