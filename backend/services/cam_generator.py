"""
CAM (Credit Appraisal Memo) PDF Generator
==========================================
Generates a professional, bank-grade Credit Appraisal Memo using ReportLab.
Includes tables, risk sections, Five Cs breakdown, and loan terms.
"""
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    from reportlab.lib import colors
    from reportlab.lib.colors import HexColor
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import (
        HRFlowable,
        KeepTogether,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    REPORTLAB_AVAILABLE = True
except ModuleNotFoundError:
    REPORTLAB_AVAILABLE = False

    class _ColorFallback:
        white = "#FFFFFF"
        black = "#000000"

    colors = _ColorFallback()  # type: ignore[assignment]

    def HexColor(color: str) -> str:  # type: ignore[override]
        return color



# â”€â”€ Brand Colors â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
NAVY    = HexColor("#0a1628")
INDIGO  = HexColor("#3730a3")
PURPLE  = HexColor("#6366f1")
LIGHT   = HexColor("#e2e8f0")
SLATE   = HexColor("#64748b")
WHITE   = colors.white
BLACK   = colors.black
GREEN   = HexColor("#16a34a")
AMBER   = HexColor("#d97706")
RED     = HexColor("#dc2626")


def _fmt_currency(val: float) -> str:
    if val >= 10_000_000: return f"â‚¹{val/10_000_000:.2f} Cr"
    if val >= 100_000:    return f"â‚¹{val/100_000:.2f} L"
    return f"â‚¹{val:,.0f}"


def _risk_color(level: str):
    if level == "Low":      return GREEN
    if level == "Medium":   return AMBER
    return RED


def _score_color(score: float):
    if score >= 75: return GREEN
    if score >= 50: return AMBER
    return RED


def generate_cam_pdf(
    company_name: str,
    financials:   dict,
    collateral:   dict,
    research:     dict,
    score_data:   dict,
    loan_data:    dict,
    output_dir:   str = "generated_cams"
) -> tuple[str, str]:
    """
    Generate the CAM PDF and save to output_dir.
    Returns: (report_id, file_path)
    """
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab is required for PDF generation. Install it to use generate_cam_pdf.")

    os.makedirs(output_dir, exist_ok=True)
    report_id  = str(uuid.uuid4())[:8].upper()
    filename   = f"CAM_{company_name.replace(' ', '_')}_{report_id}.pdf"
    file_path  = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        topMargin=15*mm, bottomMargin=20*mm,
        leftMargin=20*mm, rightMargin=20*mm,
    )

    styles = getSampleStyleSheet()
    story  = []

    # Helper styles
    h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=22, textColor=WHITE, alignment=TA_CENTER)
    h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=13, textColor=INDIGO, spaceAfter=4)
    h3 = ParagraphStyle("H3", fontName="Helvetica-Bold", fontSize=10, textColor=SLATE)
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9, textColor=BLACK, leading=14, spaceAfter=6, alignment=TA_JUSTIFY)
    small = ParagraphStyle("Small", fontName="Helvetica", fontSize=8, textColor=SLATE)
    center = ParagraphStyle("Center", fontName="Helvetica", fontSize=9, alignment=TA_CENTER, textColor=SLATE)

    risk_level   = score_data.get("risk_level", "Medium")
    overall_score= score_data.get("overall_score", 0)
    rating       = score_data.get("rating", "BBB")
    generated_at = datetime.now().strftime("%d %B %Y, %I:%M %p")

    # â”€â”€ HEADER BANNER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    header_table = Table(
        [[
            Paragraph("IntelliCredit", ParagraphStyle("logo", fontName="Helvetica-Bold", fontSize=20, textColor=WHITE)),
            Paragraph("<b>CREDIT APPRAISAL MEMO</b><br/><font size=9>Confidential â€“ For Internal Use Only</font>",
                      ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=13, textColor=WHITE, alignment=TA_RIGHT)),
        ]],
        colWidths=[90*mm, 80*mm],
    )
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TEXTCOLOR",  (0, 0), (-1, -1), WHITE),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING",   (0,0), (-1,-1), 15),
        ("RIGHTPADDING",  (0,0), (-1,-1), 15),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 5*mm))

    # â”€â”€ COMPANY + META INFO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    meta_table = Table(
        [
            ["Company Name", company_name,      "Report ID",     report_id],
            ["Date",         generated_at[:11], "Prepared By",   "IntelliCredit AI Engine"],
            ["Credit Rating", rating,            "Risk Level",    risk_level],
        ],
        colWidths=[38*mm, 62*mm, 35*mm, 37*mm],
    )
    meta_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (0,-1), HexColor("#f1f5f9")),
        ("BACKGROUND",    (2,0), (2,-1), HexColor("#f1f5f9")),
        ("FONTNAME",      (0,0),(0,-1), "Helvetica-Bold"),
        ("FONTNAME",      (2,0),(2,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
        ("GRID",          (0,0),(-1,-1), 0.5, HexColor("#cbd5e1")),
        ("TOPPADDING",    (0,0),(-1,-1), 5),
        ("BOTTOMPADDING", (0,0),(-1,-1), 5),
        ("LEFTPADDING",   (0,0),(-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 6*mm))

    # â”€â”€ 1. EXECUTIVE SUMMARY â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("1. Executive Summary", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))
    rec = score_data.get("recommendation", "")
    story.append(Paragraph(
        f"This Credit Appraisal Memo presents an AI-assisted credit assessment for <b>{company_name}</b>. "
        f"The company has been assigned an overall credit score of <b>{overall_score}/100</b> "
        f"(Rating: <b>{rating}</b>; Risk Level: <b>{risk_level}</b>). {rec}",
        body,
    ))
    story.append(Spacer(1, 5*mm))

    # â”€â”€ 2. FINANCIAL ANALYSIS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("2. Financial Analysis", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))

    fin = financials
    fin_rows = [
        ["Metric", "Value", "Metric", "Value"],
        ["Annual Revenue",     _fmt_currency(fin.get("revenue",0)),                  "Net Profit",       _fmt_currency(fin.get("net_profit",0))],
        ["Total Assets",       _fmt_currency(fin.get("total_assets",0)),             "Total Liabilities",_fmt_currency(fin.get("total_liabilities",0))],
        ["Shareholders Equity",_fmt_currency(fin.get("equity",0)),                   "D/E Ratio",        f"{fin.get('debt_equity_ratio',0):.2f}x"],
        ["Current Ratio",      f"{fin.get('current_ratio',0):.2f}x",                "Interest Coverage", f"{fin.get('interest_coverage',0):.2f}x"],
    ]
    fin_table = Table(fin_rows, colWidths=[48*mm, 35*mm, 48*mm, 41*mm])
    fin_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), INDIGO),
        ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTNAME",      (0,1), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",      (2,1), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [HexColor("#f8fafc"), WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, HexColor("#e2e8f0")),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ]))
    story.append(fin_table)
    story.append(Spacer(1, 5*mm))

    # â”€â”€ 3. FIVE Cs ASSESSMENT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("3. Five Cs Credit Assessment", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))

    five_cs = score_data.get("five_cs", {})
    cs_descriptions = {
        "character":  "Borrower integrity, repayment history, and management credibility",
        "capacity":   "Ability to generate sufficient cash flows for debt servicing",
        "capital":    "Equity cushion, net worth, and financial leverage",
        "collateral": "Quality and coverage of security/assets pledged",
        "conditions": "Macro-economic, industry, and market conditions",
    }
    cs_rows = [["Parameter", "Score", "Weight", "Description"]]
    weights = {"character":20, "capacity":30, "capital":20, "collateral":15, "conditions":15}
    for key, desc in cs_descriptions.items():
        val   = five_cs.get(key, 0)
        color = _score_color(val)
        cs_rows.append([key.capitalize(), f"{val}/100", f"{weights[key]}%", desc])

    cs_table = Table(cs_rows, colWidths=[28*mm, 22*mm, 18*mm, 104*mm])
    cs_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), INDIGO),
        ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTNAME",      (0,1), (0,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [HexColor("#f8fafc"), WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, HexColor("#e2e8f0")),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ]))
    story.append(cs_table)
    story.append(Spacer(1, 5*mm))

    # â”€â”€ 4. AI RESEARCH INTELLIGENCE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("4. AI Research Intelligence", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))

    for section, label in [
        ("news_summary",        "Company News & Recent Events"),
        ("promoter_background", "Promoter Background"),
        ("litigation_history",  "Litigation & Regulatory History"),
        ("sector_risks",        "Sector & Market Risks"),
    ]:
        story.append(Paragraph(label, h3))
        story.append(Paragraph(research.get(section, "No data available."), body))

    story.append(Spacer(1, 5*mm))

    # â”€â”€ 5. COLLATERAL â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("5. Collateral Details", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))
    col = collateral
    col_rows = [
        ["Collateral Type",  col.get("type", "N/A")],
        ["Estimated Value",  _fmt_currency(col.get("estimated_value", 0))],
        ["LTV Ratio",        f"{col.get('ltv_ratio', 0)*100:.0f}%"],
    ]
    col_table = Table(col_rows, colWidths=[55*mm, 117*mm])
    col_table.setStyle(TableStyle([
        ("FONTNAME",      (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("GRID",          (0,0), (-1,-1), 0.5, HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS",(0,0), (-1,-1), [HexColor("#f8fafc"), WHITE]),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ]))
    story.append(col_table)
    story.append(Spacer(1, 5*mm))

    # â”€â”€ 6. LOAN RECOMMENDATION â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("6. Proposed Loan Structure", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))

    loan = loan_data
    loan_rows = [
        ["Facility Amount",  _fmt_currency(loan.get("recommended_amount",0)), "Maximum Sanctionable", _fmt_currency(loan.get("max_amount",0))],
        ["Interest Rate",    f"{loan.get('interest_rate',0):.2f}% p.a.",      "Risk Premium",         f"+{loan.get('risk_premium',0):.2f}%"],
        ["Tenor",            f"{loan.get('tenor_months',0)} months",           "Monthly EMI",          _fmt_currency(loan.get("emi",0))],
    ]
    loan_table = Table(loan_rows, colWidths=[38*mm, 47*mm, 45*mm, 42*mm])
    loan_table.setStyle(TableStyle([
        ("FONTNAME",      (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",      (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("GRID",          (0,0), (-1,-1), 0.5, HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS",(0,0), (-1,-1), [HexColor("#f8fafc"), WHITE]),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ]))
    story.append(loan_table)
    story.append(Spacer(1, 5*mm))

    # â”€â”€ 7. CONDITIONS PRECEDENT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(Paragraph("7. Conditions Precedent & Covenants", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=4))
    cp_items = [
        "Execution of loan agreement and security documents",
        "Creation and registration of charge over collateral",
        "Submission of audited financial statements for last 3 years",
        "KYC documents of all promoters / directors",
        "NOC from existing lenders (if any existing charge exists)",
        f"Maintenance of Debt/Equity ratio below {fin.get('debt_equity_ratio',2)+0.5:.1f}x throughout tenor",
        "Quarterly submission of MIS/financial information",
        "Prior written permission for any further borrowings",
    ]
    for item in cp_items:
        story.append(Paragraph(f"â€¢ {item}", body))

    story.append(Spacer(1, 8*mm))

    # â”€â”€ DISCLAIMER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    story.append(HRFlowable(width="100%", thickness=0.5, color=SLATE))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph(
        "DISCLAIMER: This CAM has been generated by IntelliCredit AI Engine as a decision-support tool. "
        "All credit decisions must be reviewed and approved by a qualified credit officer as per prevailing RBI guidelines. "
        "This document is confidential and intended solely for internal banking use.",
        small,
    ))

    doc.build(story)
    return report_id, file_path


def generate_cam_report(company_data: dict, risk_output: dict, recommendation: dict) -> str:
    """Generate a structured CAM report in markdown format."""
    company_name = company_data.get("company_name", "Unknown Company")
    sector = company_data.get("sector", "Not specified")
    business_overview = company_data.get(
        "business_overview",
        "Business profile summary was not provided in the input payload.",
    )

    five_cs = risk_output.get("five_cs_scores", risk_output.get("five_cs", {}))
    compliance = risk_output.get("rbi_compliance", {})
    ews = risk_output.get("early_warning", {})
    explanations = risk_output.get("explanations", [])

    financial_ratios = company_data.get("financial_ratios", {})
    dscr = financial_ratios.get("dscr", company_data.get("dscr", "N/A"))
    debt_to_equity = financial_ratios.get("debt_to_equity", company_data.get("debt_to_equity", "N/A"))
    interest_coverage = financial_ratios.get(
        "interest_coverage",
        company_data.get("interest_coverage", "N/A"),
    )

    final_score = risk_output.get("final_risk_score", risk_output.get("overall_score", "N/A"))
    decision = risk_output.get("decision", "REVIEW")

    recommended_limit = recommendation.get("recommended_limit", recommendation.get("recommended_amount", 0))
    interest_rate = recommendation.get("interest_rate", 0)
    decision_reason = recommendation.get("decision_reason", risk_output.get("recommendation", "No reason provided."))

    compliance_comments = compliance.get("comments", [])
    compliance_flags = compliance.get("regulatory_flags", [])
    ews_signals = ews.get("signals_detected", [])
    ews_explanations = ews.get("explanations", [])

    five_cs_lines = [
        f"- Character: {five_cs.get('character', 'N/A')}",
        f"- Capacity: {five_cs.get('capacity', 'N/A')}",
        f"- Capital: {five_cs.get('capital', 'N/A')}",
        f"- Collateral: {five_cs.get('collateral', 'N/A')}",
        f"- Conditions: {five_cs.get('conditions', 'N/A')}",
    ]

    compliance_lines = [
        f"- RBI Compliance Score: {compliance.get('rbi_compliance_score', 'N/A')}",
        f"- DSCR Score: {compliance.get('dscr_score', 'N/A')}",
        f"- Leverage Score: {compliance.get('leverage_score', 'N/A')}",
        f"- Collateral Score: {compliance.get('collateral_score', 'N/A')}",
        f"- Litigation Score: {compliance.get('litigation_score', 'N/A')}",
    ]

    if compliance_flags:
        compliance_lines.append("- Regulatory Flags: " + ", ".join(compliance_flags))

    report_lines = [
        f"# Credit Appraisal Memo - {company_name}",
        "",
        "## 1 Executive Summary",
        f"- Final Risk Score: {final_score}",
        f"- Credit Decision: {decision}",
        f"- Summary: {decision_reason}",
        "",
        "## 2 Business Overview",
        f"- Sector: {sector}",
        f"- Overview: {business_overview}",
        "",
        "## 3 Five Cs Analysis",
        *five_cs_lines,
        "",
        "## 4 RBI Compliance Review",
        *compliance_lines,
    ]

    if compliance_comments:
        report_lines.append("- Compliance Commentary:")
        report_lines.extend([f"  - {comment}" for comment in compliance_comments])

    report_lines.extend(
        [
            "",
            "## 5 Financial Ratio Analysis",
            f"- DSCR: {dscr}",
            f"- Debt to Equity: {debt_to_equity}",
            f"- Interest Coverage Ratio: {interest_coverage}",
            "",
            "## 6 Early Warning Signals",
        ]
    )

    if ews_signals:
        report_lines.append("- Signals Detected: " + ", ".join(ews_signals))
    else:
        report_lines.append("- Signals Detected: None")

    if ews_explanations:
        report_lines.extend([f"- {item}" for item in ews_explanations])

    report_lines.extend(
        [
            "",
            "## 7 Risk Score Explanation",
        ]
    )

    if explanations:
        report_lines.extend([f"- {item}" for item in explanations])
    else:
        report_lines.append("- Risk explanation data not available.")

    report_lines.extend(
        [
            "",
            "## 8 Lending Recommendation",
            f"- Recommended Limit: {recommended_limit}",
            f"- Interest Rate: {interest_rate}",
            f"- Decision Rationale: {decision_reason}",
        ]
    )

    return "\n".join(report_lines)
