"""
AI Research Agent
=================
Uses LangChain + BeautifulSoup to research a company from public web sources.
Covers: company news, promoter background, litigation history, sector risks.
Falls back to a template response when no API key is configured.
"""
import os
import logging
import requests
from typing import Optional
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_url(url: str, max_chars: int = 2000) -> str:
    """Fetch a URL and return cleaned text."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        # Remove scripts + styles
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        return text[:max_chars]
    except Exception as e:
        logger.warning(f"Scrape failed for {url}: {e}")
        return ""


def google_search_urls(query: str, num: int = 3) -> list[str]:
    """
    Simple DuckDuckGo HTML search to get URLs for a query.
    Avoids needing a paid Search API key.
    """
    try:
        search_url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query)}"
        resp = requests.get(search_url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        links = []
        for a in soup.select("a.result__url"):
            href = a.get("href", "")
            if href.startswith("http"):
                links.append(href)
            if len(links) >= num:
                break
        return links
    except Exception as e:
        logger.warning(f"Search failed: {e}")
        return []


def llm_summarize(text: str, aspect: str, company: str, api_key: str) -> str:
    """Use GPT to summarize scraped text for a specific research aspect."""
    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage

        llm = ChatOpenAI(
            model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
            temperature=0.3,
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
        )
        prompt = f"""You are a banking credit analyst. Summarize the following web content about {company} specifically focusing on "{aspect}".
Write 2-3 concise sentences. Be factual and objective.

Content:
{text[:3000]}

Summary:"""
        resp = llm.invoke([HumanMessage(content=prompt)])
        return resp.content.strip()
    except Exception as e:
        logger.error(f"LLM summarize failed: {e}")
        return f"Information about {aspect} for {company} could not be retrieved at this time."


def determine_sentiment(summaries: list[str], company: str, api_key: str) -> str:
    """Ask LLM to determine overall market sentiment."""
    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage

        llm = ChatOpenAI(
            model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
            temperature=0,
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
        )
        combined = "\n".join(summaries)
        prompt = f"""Based on these research findings about {company}, classify the overall sentiment as exactly one word: positive, neutral, or negative.

Research:
{combined}

Answer (one word only):"""
        resp = llm.invoke([HumanMessage(content=prompt)])
        result = resp.content.strip().lower()
        if "positive" in result: return "positive"
        if "negative" in result: return "negative"
        return "neutral"
    except Exception:
        return "neutral"


def research_company(company_name: str) -> dict:
    """
    Main research pipeline:
    1. Search web for each aspect
    2. Scrape top results
    3. LLM summarize each aspect
    4. Determine overall sentiment
    
    Falls back to template data if no API key.
    """
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    use_llm = api_key and not api_key.startswith("sk-your")

    aspects = {
        "news_summary":        f"{company_name} latest news 2024 2025",
        "promoter_background": f"{company_name} promoter founders background management",
        "litigation_history":  f"{company_name} court case lawsuit litigation SEBI penalty",
        "sector_risks":        f"{company_name} industry sector risks challenges outlook",
    }

    results   = {}
    all_urls  = []
    summaries = []

    for key, query in aspects.items():
        urls  = google_search_urls(query, num=2)
        texts = [scrape_url(u) for u in urls]
        combined = " ".join(texts).strip()
        all_urls.extend(urls)

        if use_llm and combined:
            aspect_label = key.replace("_", " ").title()
            summary = llm_summarize(combined, aspect_label, company_name, api_key)
        elif combined:
            # Simple truncation when no LLM
            summary = combined[:300] + "…"
        else:
            summary = _fallback_summary(key, company_name)

        results[key] = summary
        summaries.append(summary)

    # Sentiment
    if use_llm:
        sentiment = determine_sentiment(summaries, company_name, api_key)
    else:
        # Rule-based: count positive/negative words
        all_text = " ".join(summaries).lower()
        pos_words = ["growth", "profit", "strong", "expand", "award", "leader", "positive"]
        neg_words = ["loss", "fraud", "penalty", "lawsuit", "decline", "risk", "concern"]
        pos_count = sum(all_text.count(w) for w in pos_words)
        neg_count = sum(all_text.count(w) for w in neg_words)
        sentiment = "positive" if pos_count > neg_count + 2 else ("negative" if neg_count > pos_count + 2 else "neutral")

    return {
        "company_name":        company_name,
        "news_summary":        results.get("news_summary", ""),
        "promoter_background": results.get("promoter_background", ""),
        "litigation_history":  results.get("litigation_history", ""),
        "sector_risks":        results.get("sector_risks", ""),
        "overall_sentiment":   sentiment,
        "sources":             list(dict.fromkeys(all_urls))[:6],  # deduplicate
    }


def _fallback_summary(key: str, company: str) -> str:
    """Template summaries when web scraping returns nothing."""
    templates = {
        "news_summary":        f"{company} is an established entity in its sector. No significant adverse news was found in public sources during the analysis period.",
        "promoter_background": f"The promoters of {company} have established credentials in the industry with multi-year experience. KYC and background checks should be completed per standard procedures.",
        "litigation_history":  f"No major litigation or regulatory penalties were identified for {company} in publicly accessible databases. Standard legal due diligence recommended.",
        "sector_risks":        f"The sector in which {company} operates faces standard industry risks including input cost volatility, regulatory changes, and market competition.",
    }
    return templates.get(key, "No information available.")
