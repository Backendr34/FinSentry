import { useState, useEffect } from 'react'
import {
    Chart as ChartJS,
    CategoryScale, LinearScale, BarElement, LineElement,
    PointElement, ArcElement, Title, Tooltip, Legend, Filler
} from 'chart.js'
import { Bar, Doughnut, Line } from 'react-chartjs-2'
import {
    TrendingUp, TrendingDown, Building2, IndianRupee,
    BarChart3, Shield, ArrowRight, RefreshCw, Loader2
} from 'lucide-react'
import { calculateScore, getLoanRecommendation } from '../lib/api'
import { formatCurrency, scoreColor } from '../lib/utils'

ChartJS.register(
    CategoryScale, LinearScale, BarElement, LineElement,
    PointElement, ArcElement, Title, Tooltip, Legend, Filler
)

const chartDefaults = {
    plugins: { legend: { labels: { color: '#94a3b8', font: { family: 'Inter' } } } },
    scales: {
        x: { ticks: { color: '#64748b' }, grid: { color: '#1e1e3a' } },
        y: { ticks: { color: '#64748b' }, grid: { color: '#1e1e3a' } },
    },
}

export default function RiskDashboard() {
    const [loading, setLoading] = useState(false)
    const [scoreData, setScoreData] = useState<Awaited<ReturnType<typeof calculateScore>> | null>(null)
    const [loanData, setLoanData] = useState<Awaited<ReturnType<typeof getLoanRecommendation>> | null>(null)

    const docId = sessionStorage.getItem('document_id') || ''
    const company = sessionStorage.getItem('company_name') || 'Sample Corp Ltd.'
    const financials = JSON.parse(sessionStorage.getItem('financials') || '{}')
    const collateral = JSON.parse(sessionStorage.getItem('collateral') || '{}')

    const runAnalysis = async () => {
        if (!docId) return
        setLoading(true)
        try {
            const [score, loan] = await Promise.all([
                calculateScore(docId, company),
                getLoanRecommendation(docId, 72),
            ])
            setScoreData(score)
            setLoanData(loan)
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        if (docId) runAnalysis()
    }, [])

    // ── Demo data for charts (used when no real data yet) ──
    const fin = {
        revenue: financials.revenue ?? 450_000_000,
        net_profit: financials.net_profit ?? 52_000_000,
        total_assets: financials.total_assets ?? 620_000_000,
        total_liabilities: financials.total_liabilities ?? 310_000_000,
        equity: financials.equity ?? 310_000_000,
        debt_equity_ratio: financials.debt_equity_ratio ?? 1.0,
        current_ratio: financials.current_ratio ?? 1.8,
        interest_coverage: financials.interest_coverage ?? 4.2,
        revenue_trend: financials.revenue_trend?.length ? financials.revenue_trend : [850_000_000, 920_000_000, 1080_000_000, 1150_000_000, 1180_000_000, 1320_000_000],
        profit_trend: financials.profit_trend?.length ? financials.profit_trend : [90_000_000, 110_000_000, 130_000_000, 140_000_000, 135_000_000, 160_000_000],
        trend_labels: financials.trend_labels?.length ? financials.trend_labels : ['Q1 FY23', 'Q2 FY23', 'Q3 FY23', 'Q4 FY23', 'Q1 FY24', 'Q2 FY24'],
    }
    const col = {
        type: collateral.type ?? 'Immovable Property',
        estimated_value: collateral.estimated_value ?? 280_000_000,
        ltv_ratio: collateral.ltv_ratio ?? 0.65,
    }

    const metricCards = [
        {
            label: 'Annual Revenue',
            value: formatCurrency(fin.revenue),
            icon: IndianRupee,
            trend: +8.2,
            color: '#22c55e',
        },
        {
            label: 'Net Profit',
            value: formatCurrency(fin.net_profit),
            icon: TrendingUp,
            trend: +5.1,
            color: '#818cf8',
        },
        {
            label: 'Debt/Equity Ratio',
            value: fin.debt_equity_ratio.toFixed(2),
            icon: BarChart3,
            trend: -0.15,
            color: '#f59e0b',
        },
        {
            label: 'Current Ratio',
            value: fin.current_ratio.toFixed(2),
            icon: Shield,
            trend: +0.3,
            color: '#38bdf8',
        },
    ]

    const balanceSheetData = {
        labels: ['Assets', 'Liabilities', 'Equity'],
        datasets: [{
            data: [fin.total_assets, fin.total_liabilities, fin.equity],
            backgroundColor: ['rgba(99,102,241,0.8)', 'rgba(239,68,68,0.8)', 'rgba(34,197,94,0.8)'],
            borderColor: ['#6366f1', '#ef4444', '#22c55e'],
            borderWidth: 2,
            borderRadius: 8,
        }],
    }

    const trendData = {
        labels: fin.trend_labels,
        datasets: [
            {
                label: 'Revenue (₹ Cr)',
                data: fin.revenue_trend.map((v: number) => v / 10000000),
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99,102,241,0.1)',
                tension: 0.4,
                fill: true,
            },
            {
                label: 'Net Profit (₹ Cr)',
                data: fin.profit_trend.map((v: number) => v / 10000000),
                borderColor: '#22c55e',
                backgroundColor: 'rgba(34,197,94,0.1)',
                tension: 0.4,
                fill: true,
            },
        ],
    }

    const score = scoreData?.overall_score ?? 72
    const riskLevel = scoreData?.risk_level ?? 'Medium'

    return (
        <div className="fade-in-up space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <span className="badge badge-purple mb-2">Step 2 of 5</span>
                    <h2 className="text-3xl font-bold text-white flex items-center gap-3">
                        <Building2 className="text-brand-400" size={28} />
                        {company}
                    </h2>
                    <p className="text-slate-400 mt-1">Credit appraisal dashboard — financial overview</p>
                </div>
                <button
                    onClick={runAnalysis}
                    disabled={loading || !docId}
                    className="btn-primary"
                >
                    {loading ? <Loader2 size={16} className="spin" /> : <RefreshCw size={16} />}
                    {loading ? 'Analyzing…' : 'Re-analyze'}
                </button>
            </div>

            {/* Score Banner */}
            <div className="card flex items-center gap-6"
                style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.15), rgba(167,139,250,0.05))' }}>
                <div className="relative">
                    <div className="w-24 h-24 rounded-full flex items-center justify-center score-pulse"
                        style={{
                            background: `conic-gradient(${scoreColor(score)} ${score * 3.6}deg, #1e1e3a 0deg)`,
                        }}>
                        <div className="w-20 h-20 rounded-full bg-[#0a0a14] flex items-center justify-center">
                            <span className="text-3xl font-black" style={{ color: scoreColor(score) }}>{score}</span>
                        </div>
                    </div>
                </div>
                <div className="flex-1">
                    <div className="flex items-center gap-3 mb-1">
                        <h3 className="text-xl font-bold text-gray-900">Credit Score</h3>
                        <span className={`badge ${riskLevel === 'Low' ? 'badge-success' : riskLevel === 'Medium' ? 'badge-warning' : 'badge-danger'}`}>
                            {riskLevel} Risk
                        </span>
                    </div>
                    <p className="text-slate-400 text-sm">{scoreData?.recommendation ?? 'Run analysis to get AI-powered recommendation'}</p>
                    {scoreData && (
                        <div className="flex gap-4 mt-3">
                            {Object.entries(scoreData.five_cs).map(([k, v]) => (
                                <div key={k} className="text-center">
                                    <div className="text-xs text-slate-500 capitalize">{k}</div>
                                    <div className="text-sm font-bold" style={{ color: scoreColor(v as number) }}>{v}</div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
                {loanData && (
                    <div className="border-l border-surface-border pl-6">
                        <div className="text-xs text-slate-500 mb-1">Recommended Loan</div>
                        <div className="text-2xl font-black text-gray-900">{formatCurrency(loanData.recommended_amount)}</div>
                        <div className="text-xs text-slate-400 mt-1">
                            @ {loanData.interest_rate}% p.a. — {loanData.tenor_months}m tenor
                        </div>
                    </div>
                )}
            </div>

            {/* Metric Cards */}
            <div className="grid grid-cols-4 gap-4">
                {metricCards.map(({ label, value, icon: Icon, trend, color }) => (
                    <div key={label} className="card glass-hover">
                        <div className="flex items-center justify-between mb-3">
                            <p className="text-xs text-slate-500 font-medium">{label}</p>
                            <div className="w-8 h-8 rounded-lg flex items-center justify-center"
                                style={{ background: `${color}20` }}>
                                <Icon size={15} style={{ color }} />
                            </div>
                        </div>
                        <p className="text-xl font-bold text-gray-900 mb-2">{value}</p>
                        <div className={`flex items-center gap-1 text-xs ${trend > 0 ? 'text-success' : 'text-danger'}`}>
                            {trend > 0 ? <TrendingUp size={12} /> : <TrendingDown size={12} />}
                            {Math.abs(trend)}% YoY
                        </div>
                    </div>
                ))}
            </div>

            {/* Charts */}
            <div className="grid grid-cols-3 gap-6">
                {/* Revenue Trend — takes 2 cols */}
                <div className="card col-span-2">
                    <h4 className="text-sm font-semibold text-gray-900 mb-4">Revenue & Profit Trend</h4>
                    <Line
                        data={trendData}
                        options={{
                            ...chartDefaults,
                            responsive: true,
                            plugins: { ...chartDefaults.plugins },
                        }}
                        height={100}
                    />
                </div>

                {/* Balance Sheet Donut */}
                <div className="card flex flex-col">
                    <h4 className="text-sm font-semibold text-gray-900 mb-4">Balance Sheet Split</h4>
                    <div className="flex-1 flex items-center justify-center">
                        <Doughnut
                            data={balanceSheetData}
                            options={{
                                responsive: true,
                                cutout: '65%',
                                plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8', padding: 12, font: { size: 11, family: 'Inter' } } } },
                            }}
                        />
                    </div>
                </div>
            </div>

            {/* Key Ratios */}
            <div className="grid grid-cols-2 gap-6">
                <div className="card">
                    <h4 className="text-sm font-semibold text-gray-900 mb-4">Financial Ratios</h4>
                    <Bar
                        data={{
                            labels: ['Debt/Equity', 'Current Ratio', 'Interest Coverage'],
                            datasets: [{
                                label: 'Actual',
                                data: [fin.debt_equity_ratio, fin.current_ratio, fin.interest_coverage],
                                backgroundColor: ['rgba(249,115,22,0.7)', 'rgba(34,197,94,0.7)', 'rgba(99,102,241,0.7)'],
                                borderRadius: 6,
                            }],
                        }}
                        options={{ ...chartDefaults, responsive: true }}
                        height={120}
                    />
                </div>

                {/* Collateral */}
                <div className="card space-y-4">
                    <h4 className="text-sm font-semibold text-gray-900">Collateral Details</h4>
                    <div className="space-y-3">
                        {[
                            { label: 'Type', value: col.type },
                            { label: 'Estimated Value', value: formatCurrency(col.estimated_value) },
                            { label: 'LTV Ratio', value: `${(col.ltv_ratio * 100).toFixed(0)}%` },
                            { label: 'Loan Coverage', value: loanData ? `${((loanData.recommended_amount / col.estimated_value) * 100).toFixed(0)}%` : '—' },
                        ].map(({ label, value }) => (
                            <div key={label} className="flex justify-between items-center py-2 border-b border-surface-border last:border-0">
                                <span className="text-sm text-slate-500">{label}</span>
                                <span className="text-sm font-semibold text-gray-900">{value}</span>
                            </div>
                        ))}
                    </div>
                    <a href="/score" className="btn-primary w-full justify-center mt-2"
                        onClick={e => { e.preventDefault(); window.location.href = '/score' }}>
                        View Full Risk Score <ArrowRight size={15} />
                    </a>
                </div>
            </div>
        </div>
    )
}
