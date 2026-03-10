"""RBI-style compliance evaluation utilities for corporate credit appraisal."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_SECTOR_RISK: dict[str, int] = {
    "real_estate": 8,
    "nbfc": 7,
    "infrastructure": 7,
    "manufacturing": 5,
    "pharma": 3,
    "it_services": 2,
}


class RBIComplianceEngine:
    """Evaluate regulatory risk indicators and produce explainable score outputs."""

    def __init__(self, sector_risk_path: str | Path | None = None) -> None:
        self._sector_risk_path = Path(sector_risk_path) if sector_risk_path else self._default_sector_risk_path()
        self._sector_risk = self._load_sector_risk()

    @staticmethod
    def _default_sector_risk_path() -> Path:
        return Path(__file__).resolve().parents[2] / "data" / "sector_risk.json"

    def _load_sector_risk(self) -> dict[str, int]:
        if not self._sector_risk_path.exists():
            return dict(DEFAULT_SECTOR_RISK)

        try:
            raw = json.loads(self._sector_risk_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return dict(DEFAULT_SECTOR_RISK)

            normalized: dict[str, int] = {}
            for key, value in raw.items():
                key_norm = str(key).strip().lower().replace(" ", "_")
                normalized[key_norm] = self._safe_int(value, default=5)
            return normalized or dict(DEFAULT_SECTOR_RISK)
        except (OSError, json.JSONDecodeError):
            return dict(DEFAULT_SECTOR_RISK)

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

    def evaluate_dscr(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Evaluate DSCR risk according to RBI-style thresholds."""
        dscr = self._safe_float(metrics.get("dscr"))
        if dscr <= 0:
            comments.append("DSCR data is missing or invalid; treated as elevated risk.")
            flags.append("DSCR not available for independent repayment assessment.")
            return 35
        if dscr < 1:
            comments.append(f"DSCR is {dscr:.2f}, below 1.00, indicating debt servicing stress.")
            flags.append("DSCR below 1 indicates repayment capacity is inadequate.")
            return 20
        if dscr < 1.5:
            comments.append(f"DSCR is {dscr:.2f}, between 1.00 and 1.50, indicating high servicing risk.")
            return 45
        if dscr <= 2:
            comments.append(f"DSCR is {dscr:.2f}, between 1.50 and 2.00, indicating moderate servicing comfort.")
            return 70
        comments.append(f"DSCR is {dscr:.2f}, above 2.00, indicating good servicing headroom.")
        return 90

    def evaluate_leverage(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Evaluate debt-to-equity leverage risk."""
        debt_to_equity = self._safe_float(metrics.get("debt_to_equity"))
        if debt_to_equity <= 0:
            comments.append("Debt-to-equity data is missing or invalid; leverage marked as risky by default.")
            flags.append("Debt-to-equity ratio unavailable for leverage assessment.")
            return 40
        if debt_to_equity > 3:
            comments.append(f"Debt-to-equity is {debt_to_equity:.2f}x, above 3.00x and a material red flag.")
            flags.append("Leverage red flag: debt-to-equity exceeds 3.00x.")
            return 20
        if 2 <= debt_to_equity <= 3:
            comments.append(f"Debt-to-equity is {debt_to_equity:.2f}x, in the 2.00x-3.00x risky band.")
            return 45
        comments.append(f"Debt-to-equity is {debt_to_equity:.2f}x, below 2.00x and acceptable.")
        return 80

    def evaluate_collateral(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Evaluate collateral coverage against requested loan amount."""
        collateral_value = self._safe_float(metrics.get("collateral_value"))
        loan_amount = self._safe_float(metrics.get("loan_amount"))

        if loan_amount <= 0:
            comments.append("Loan amount is missing or zero; collateral coverage cannot be computed confidently.")
            flags.append("Collateral coverage could not be validated due to missing loan amount.")
            return 40

        collateral_ratio = collateral_value / loan_amount
        if collateral_ratio < 1:
            comments.append(
                f"Collateral coverage ratio is {collateral_ratio:.2f}x (<1.00x), indicating unsecured exposure."
            )
            flags.append("Collateral coverage red flag: value is below sanctioned exposure.")
            return 20
        if collateral_ratio < 1.5:
            comments.append(
                f"Collateral coverage ratio is {collateral_ratio:.2f}x (1.00x-1.50x), moderate protection."
            )
            return 65
        comments.append(f"Collateral coverage ratio is {collateral_ratio:.2f}x (>1.50x), strong protection.")
        return 90

    def evaluate_litigation(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Evaluate legal and litigation risk concentration."""
        litigation_count = self._safe_int(metrics.get("litigation_count"))
        if litigation_count <= 0:
            comments.append("No active litigation cases reported.")
            return 90
        if litigation_count <= 2:
            comments.append(f"{litigation_count} litigation case(s) reported; monitor legal outcomes closely.")
            return 65
        if litigation_count <= 5:
            comments.append(f"{litigation_count} litigation cases reported; legal risk is elevated.")
            flags.append("Multiple litigation matters may impact cash flow stability.")
            return 45
        comments.append(f"{litigation_count} litigation cases reported; legal overhang is severe.")
        flags.append("Severe litigation concentration observed.")
        return 20

    def evaluate_gst_mismatch(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Flag potential turnover inconsistencies between GST and bank records."""
        gst_turnover = self._safe_float(metrics.get("gst_turnover"))
        bank_turnover = self._safe_float(metrics.get("bank_turnover"))

        if gst_turnover <= 0:
            comments.append("GST turnover is missing/invalid; mismatch risk cannot be validated.")
            flags.append("GST turnover data unavailable for consistency checks.")
            return 40

        mismatch_ratio = abs(gst_turnover - bank_turnover) / gst_turnover
        if mismatch_ratio > 0.25:
            comments.append(
                f"GST vs bank turnover mismatch is {mismatch_ratio:.1%}, above 25%, suggesting potential circular trading risk."
            )
            flags.append("GST turnover mismatch above 25% indicates potential transaction quality concerns.")
            return 25

        comments.append(f"GST vs bank turnover mismatch is {mismatch_ratio:.1%}, within the acceptable range.")
        return 85

    def evaluate_overdue(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Evaluate overdue behavior and potential NPA migration risk."""
        overdue_days = self._safe_int(metrics.get("overdue_days"))
        if overdue_days > 90:
            comments.append(f"Overdues are {overdue_days} days, above 90 days and indicate NPA migration risk.")
            flags.append("Overdue days exceed 90, indicating heightened NPA risk.")
            return 20
        if overdue_days > 30:
            comments.append(f"Overdues are {overdue_days} days, reflecting delayed repayment behavior.")
            return 55
        comments.append(f"Overdues are {overdue_days} days, within low-risk repayment behavior.")
        return 85

    def evaluate_sector_risk(self, metrics: dict[str, Any], comments: list[str], flags: list[str]) -> int:
        """Evaluate sector stress score loaded from local sector risk intelligence."""
        sector = str(metrics.get("sector", "")).strip().lower().replace(" ", "_")
        sector_score = self._sector_risk.get(sector, 5)

        if sector_score >= 8:
            comments.append(f"Sector risk score for '{sector or 'unknown'}' is {sector_score}/10 (high risk sector).")
            flags.append("Sector is classified as high risk in internal RBI-aligned risk map.")
            return 35
        if sector_score >= 6:
            comments.append(f"Sector risk score for '{sector or 'unknown'}' is {sector_score}/10 (elevated risk).")
            return 55
        if sector_score <= 3:
            comments.append(f"Sector risk score for '{sector or 'unknown'}' is {sector_score}/10 (low risk).")
            return 85
        comments.append(f"Sector risk score for '{sector or 'unknown'}' is {sector_score}/10 (moderate risk).")
        return 70

    def evaluate(self, metrics: dict[str, Any]) -> dict[str, Any]:
        """Run full RBI compliance evaluation and return explainable structured output."""
        comments: list[str] = []
        flags: list[str] = []

        dscr_score = self.evaluate_dscr(metrics, comments, flags)
        leverage_score = self.evaluate_leverage(metrics, comments, flags)
        collateral_score = self.evaluate_collateral(metrics, comments, flags)
        litigation_score = self.evaluate_litigation(metrics, comments, flags)
        gst_score = self.evaluate_gst_mismatch(metrics, comments, flags)
        overdue_score = self.evaluate_overdue(metrics, comments, flags)
        sector_score = self.evaluate_sector_risk(metrics, comments, flags)

        weighted_score = round(
            (dscr_score * 0.22)
            + (leverage_score * 0.18)
            + (collateral_score * 0.18)
            + (litigation_score * 0.12)
            + (gst_score * 0.10)
            + (overdue_score * 0.12)
            + (sector_score * 0.08)
        )

        return {
            "dscr_score": int(dscr_score),
            "leverage_score": int(leverage_score),
            "collateral_score": int(collateral_score),
            "litigation_score": int(litigation_score),
            "regulatory_flags": flags,
            "rbi_compliance_score": int(max(0, min(100, weighted_score))),
            "comments": comments,
        }
