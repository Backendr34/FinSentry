import axios from 'axios'

const api = axios.create({
    baseURL: '/api',
    headers: { 'Content-Type': 'application/json' },
    timeout: 120000, // 2 min for AI calls
})

// ── Types ──────────────────────────────────────────────────────────────────
export interface UploadResponse {
    document_id: string
    filename: string
    pages: number
    message: string
}

export interface AnalyzeResponse {
    company_name: string
    document_id: string
    financials: {
        revenue: number
        net_profit: number
        total_assets: number
        total_liabilities: number
        equity: number
        debt_equity_ratio: number
        current_ratio: number
        interest_coverage: number
        revenue_trend: number[]
        profit_trend: number[]
        trend_labels: string[]
    }
    collateral: {
        type: string
        estimated_value: number
        ltv_ratio: number
    }
    raw_text_preview: string
}

export interface ResearchResponse {
    company_name: string
    news_summary: string
    promoter_background: string
    litigation_history: string
    sector_risks: string
    overall_sentiment: 'positive' | 'neutral' | 'negative'
    sources: string[]
}

export interface FiveCsScore {
    character: number
    capacity: number
    capital: number
    collateral: number
    conditions: number
}

export interface ScoreResponse {
    company_name: string
    overall_score: number
    rating: string
    five_cs: FiveCsScore
    ml_score: number
    risk_level: 'Low' | 'Medium' | 'High' | 'Very High'
    recommendation: string
}

export interface LoanRecommendation {
    recommended_amount: number
    max_amount: number
    interest_rate: number
    risk_premium: number
    tenor_months: number
    emi: number
}

export interface CAMResponse {
    report_id: string
    company_name: string
    generated_at: string
    download_url: string
}

// ── API Functions ──────────────────────────────────────────────────────────

/** Upload a PDF document */
export async function uploadDocument(file: File): Promise<UploadResponse> {
    const formData = new FormData()
    formData.append('file', file)
    const res = await api.post<UploadResponse>('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
    return res.data
}

/** Analyze uploaded document and extract structured data */
export async function analyzeDocument(documentId: string): Promise<AnalyzeResponse> {
    const res = await api.post<AnalyzeResponse>(`/analyze/${documentId}`)
    return res.data
}

/** Run AI research agent for company */
export async function runResearch(companyName: string): Promise<ResearchResponse> {
    const res = await api.post<ResearchResponse>('/research', { company_name: companyName })
    return res.data
}

/** Calculate risk score using Five Cs + ML */
export async function calculateScore(
    documentId: string,
    companyName: string
): Promise<ScoreResponse> {
    const res = await api.post<ScoreResponse>('/score', {
        document_id: documentId,
        company_name: companyName,
    })
    return res.data
}

/** Get loan recommendation */
export async function getLoanRecommendation(
    documentId: string,
    score: number
): Promise<LoanRecommendation> {
    const res = await api.post<LoanRecommendation>('/loan/recommend', {
        document_id: documentId,
        credit_score: score,
    })
    return res.data
}

/** Generate CAM PDF */
export async function generateCAM(
    documentId: string,
    companyName: string
): Promise<CAMResponse> {
    const res = await api.post<CAMResponse>('/cam/generate', {
        document_id: documentId,
        company_name: companyName,
    })
    return res.data
}

/** Download CAM PDF as blob */
export async function downloadCAM(reportId: string): Promise<Blob> {
    const res = await api.get(`/cam/download/${reportId}`, {
        responseType: 'blob',
    })
    return res.data
}

export default api
