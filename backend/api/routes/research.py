"""
Research Route – POST /api/research
Triggers the AI research agent for a company name.
"""
from fastapi import APIRouter, HTTPException
from models.schemas import ResearchRequest, ResearchResponse, Sentiment
from services.ai_research_agent import research_company

router = APIRouter(tags=["Research"])


@router.post("/research", response_model=ResearchResponse)
async def run_research(req: ResearchRequest):
    """
    Run the AI research agent:
    1. DuckDuckGo search for each aspect
    2. Scrape top results
    3. LLM summarize (if API key set), else rule-based
    4. Return structured intelligence report
    """
    try:
        result = research_company(req.company_name)
        sentiment = result.get("overall_sentiment", "neutral")
        if sentiment not in ("positive", "neutral", "negative"):
            sentiment = "neutral"

        return ResearchResponse(
            company_name=result["company_name"],
            news_summary=result["news_summary"],
            promoter_background=result["promoter_background"],
            litigation_history=result["litigation_history"],
            sector_risks=result["sector_risks"],
            overall_sentiment=Sentiment(sentiment),
            sources=result.get("sources", []),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Research agent failed: {str(e)}")
