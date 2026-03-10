"""Early warning signal detector for proactive corporate credit monitoring."""

from __future__ import annotations

from typing import Any


class EarlyWarningDetector:
    """Detect financial distress patterns and return explainable EWS outputs."""

    @staticmethod
    def _safe_float(value: Any, default: float = 0.0) -> float:
        try:
            result = float(value)
            return result if result == result else default
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _safe_int(value: Any, default: int = 0) -> int:
        try:
            return int(float(value))
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _safe_revenue_history(value: Any) -> list[float]:
        if not isinstance(value, list):
            return []
        history: list[float] = []
        for item in value:
            try:
                num = float(item)
                if num == num:
                    history.append(num)
            except (TypeError, ValueError):
                continue
        return history

    def detect(self, metrics: dict[str, Any]) -> dict[str, Any]:
        """Run early warning checks and return risk score with signal explanations."""
        signals_detected: list[str] = []
        explanations: list[str] = []
        risk_points = 0

        revenue_history = self._safe_revenue_history(metrics.get("revenue_history", []))
        if len(revenue_history) >= 3 and all(
            revenue_history[idx] < revenue_history[idx - 1] for idx in range(1, len(revenue_history))
        ):
            signals_detected.append("declining_revenue")
            explanations.append(
                "Revenue declined for three consecutive years indicating potential demand stress."
            )
            risk_points += 20

        related_party_ratio = self._safe_float(metrics.get("related_party_ratio"))
        if related_party_ratio > 0.20:
            signals_detected.append("high_related_party_transactions")
            explanations.append(
                f"Related-party transaction ratio is {related_party_ratio:.1%}, above prudent governance thresholds."
            )
            risk_points += 15

        director_changes = self._safe_int(metrics.get("director_changes"))
        if director_changes >= 3:
            signals_detected.append("frequent_director_resignation")
            explanations.append(
                f"{director_changes} director changes were observed, indicating possible governance instability."
            )
            risk_points += 15

        tax_dues = self._safe_float(metrics.get("tax_dues"))
        if tax_dues > 0:
            signals_detected.append("tax_dues")
            explanations.append(
                f"Outstanding tax dues of INR {tax_dues:,.0f} indicate statutory payment stress."
            )
            risk_points += 20

        legal_cases = self._safe_int(metrics.get("legal_cases"))
        if legal_cases > 0:
            signals_detected.append("legal_cases")
            explanations.append(
                f"{legal_cases} ongoing legal case(s) may elevate contingent liability and reputation risk."
            )
            risk_points += 15

        news_sentiment = str(metrics.get("news_sentiment", "")).strip().lower()
        if news_sentiment in {"negative", "very_negative", "adverse"}:
            signals_detected.append("negative_news")
            explanations.append(
                "Recent news sentiment is negative, which can pressure liquidity and market confidence."
            )
            risk_points += 15

        if not explanations:
            explanations.append("No material early warning signals were detected from available inputs.")

        return {
            "ews_score": int(max(0, min(100, risk_points))),
            "signals_detected": signals_detected,
            "explanations": explanations,
        }
