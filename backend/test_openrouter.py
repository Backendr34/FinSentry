import os
import sys
from dotenv import load_dotenv

load_dotenv(".env")

from services.document_ingestor import llm_extract_financials
from services.ai_research_agent import llm_summarize
from services.loan_recommender import recommend_loan_ai

print("Testing OpenRouter API Configuration")
print(f"API Key Starts With: {os.getenv('OPENROUTER_API_KEY', '')[:10]}...")
print(f"Model: {os.getenv('OPENROUTER_MODEL', '')}")
print("-" * 40)

def test_ingestor():
    sample_text = """
    Company: ABC Technologies Pvt Ltd
    Revenue for FY23 was Rs. 150.5 Cr.
    Net profit stood at 25.2 Cr.
    Total Assets were around 500 Cr.
    Total Liabilities: 200 Cr.
    Equity: 300 Cr.
    """
    print("Testing document_ingestor.llm_extract_financials...")
    result = llm_extract_financials(sample_text)
    print("Result:", result)
    print("-" * 40)

def test_research():
    sample_text = """
    ABC Technologies has been performing well recently. They acquired XYZ Corp last month and their market share grew by 15%.
    The CEO, John Doe, is recognized as an industry leader.
    """
    print("Testing ai_research_agent.llm_summarize...")
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    result = llm_summarize(sample_text, "Recent Acquisitions and Market Growth", "ABC Technologies", api_key)
    print("Result:", result)
    print("-" * 40)

def test_loan():
    print("Testing loan_recommender.recommend_loan_ai...")
    score = 85
    fin = {"revenue": 450000000, "net_profit": 52000000, "total_assets": 620000000}
    col = {"estimated_value": 280000000}
    result = recommend_loan_ai(score, fin, col)
    print("Result:", result)
    print("-" * 40)


if __name__ == "__main__":
    try:
        test_ingestor()
    except Exception as e:
        print("Error in ingestor test:", e)
        
    try:
        test_research()
    except Exception as e:
        print("Error in research test:", e)

    try:
        test_loan()
    except Exception as e:
        print("Error in loan test:", e)
