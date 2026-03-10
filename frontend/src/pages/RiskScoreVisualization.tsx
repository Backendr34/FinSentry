import { useState, useEffect, useRef } from 'react'
import {
    Chart as ChartJS, RadialLinearScale, PointElement, LineElement,
    Filler, Tooltip, Legend, ArcElement, CategoryScale, LinearScale, BarElement
} from 'chart.js'
import { Radar, Bar } from 'react-chartjs-2'
import { calculateScore, getLoanRecommendation } from '../lib/api'
import { scoreColor, formatCurrency } from '../lib/utils'
import {
    BarChart3, Loader2, Shield, RefreshCw,
    CheckCircle2, AlertTriangle, XCircle, ArrowRight
} from 'lucide-react'
import type { ScoreResponse, LoanRecommendation } from '../lib/api'

ChartJS.register(
    RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend,
    ArcElement, CategoryScale, LinearScale, BarElement
)

function ScoreGauge({ score, color }: { score: number; color: string }) {
    const canvasRef = useRef<HTMLCanvasElement>(null)

    useEffect(() => {
        const canvas = canvasRef.current
        if (!canvas) return
        const ctx = canvas.getContext('2d')!
        const cx = canvas.width / 2
        const cy = canvas.height / 2
        const radius = cx - 16
        const startAngle = Math.PI * 0.75
        const endAngle = Math.PI * 2.25
        const sweep = endAngle - startAngle

        let current = 0
        const target = score
        const step = () => {
            ctx.clearRect(0, 0, canvas.width, canvas.height)
            ctx.beginPath()
            ctx.arc(cx, cy, radius, startAngle, endAngle)
            ctx.strokeStyle = '#1e1e3a'
            ctx.lineWidth = 16
            ctx.lineCap = 'round'
            ctx.stroke()

            const fillEnd = startAngle + (current / 100) * sweep
            ctx.beginPath()
            ctx.arc(cx, cy, radius, startAngle, fillEnd)
            ctx.strokeStyle = color
            ctx.lineWidth = 16
            ctx.lineCap = 'round'
            ctx.shadowColor = color
            ctx.shadowBlur = 20
            ctx.stroke()

            ctx.shadowBlur = 0
            ctx.fillStyle = '#ffffff'
            ctx.font = 'bold 42px Inter, sans-serif'
            ctx.textAlign = 'center'
            ctx.textBaseline = 'middle'
            ctx.fillText(String(Math.round(current)), cx, cy - 8)
            ctx.fillStyle = '#64748b'
            ctx.font = '14px Inter, sans-serif'
            ctx.fillText('/ 100', cx, cy + 22)

            if (current < target) {
                current = Math.min(current + 1.5, target)
                requestAnimationFrame(step)
            }
        }
        step()
    }, [score, color])

    return <canvas ref={canvasRef} width={220} height={220} />
}

export default function RiskScoreVisualization() {
    const docId = sessionStorage.getItem('document_id') || ''
    const company = sessionStorage.getItem('company_name') || 'Sample Corp Ltd.'
    const [loading, setLoading] = useState(false)
    const [score, setScore] = useState<ScoreResponse | null>(null)
    const [loan, setLoan] = useState<LoanRecommendation | null>(null)

    const doScore = async () => {
        setLoading(true)
        try {
            const [s, l] = await Promise.all([
                calculateScore(docId || 'demo', company),
                getLoanRecommendation(docId || 'demo', 72),
            ])
            setScore(s)
            setLoan(l)
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => { doScore() }, [])

    const demoScore: ScoreResponse = {
        company_name: company,
        overall_score: 74,
        rating: 'BBB+',
        five_cs: { character: 78, capacity: 72, capital: 68, collateral: 80, conditions: 71 },
        ml_score: 74,
        risk_level: 'Medium',
        recommendation: 'Loan may be considered with standard covenants and quarterly monitoring.',
    }
    const demoLoan: LoanRecommendation = {
        recommended_amount: 120_000_000,
        max_amount: 150_000_000,
        interest_rate: 10.75,
        risk_premium: 1.25,
        tenor_months: 60,
        emi: 2_580_000,
    }

    const s = score ?? demoScore
    const l = loan ?? demoLoan
    const color = scoreColor(s.overall_score)

    const radarData = {
        labels: ['Character', 'Capacity', 'Capital', 'Collateral', 'Conditions'],
        datasets: [{
            label: 'Five Cs Score',
            data: Object.values(s.five_cs),
            borderColor: '#6366f1',
            backgroundColor: 'rgba(99,102,241,0.2)',
            pointBackgroundColor: '#6366f1',
            pointBorderColor: '#fff',
            pointHoverRadius: 6,
        }],
    }

    const fiveCsBar = {
        labels: Object.keys(s.five_cs).map(k => k[0].toUpperCase() + k.slice(1)),
        datasets: [{
            label: 'Score (0-100)',
            data: Object.values(s.five_cs),
            backgroundColor: Object.values(s.five_cs).map(v => `${scoreColor(v as number)}cc`),
            borderRadius: 8,
            barThickness: 36,
        }],
    }

    const ratingColor = (r: string) => {
        if (r.startsWith('A')) return 'badge-success'
        if (r.startsWith('BB')) return 'badge-warning'
        return 'badge-danger'
    }

    const fiveCsInfo: Record<string, string> = {
        character: "Borrower's willingness and history of repaying debts — credit history & integrity.",
        capacity: "Ability to repay — cash flows, DSCR, interest coverage ratio.",
        capital: "Net worth & equity stake — financial cushion & skin in the game.",
        collateral: "Assets pledged as security — LTV and liquidation value.",
        conditions: "Economic & industry conditions — macro risk and market outlook.",
    }

    return (
        <div className="fade-in-up space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <span className="badge badge-purple mb-2">Step 4 of 5</span>
                    <h2 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
                        <BarChart3 size={28} className="text-brand-400" />
                        Risk Score Visualization
                    </h2>
                    <p className="text-slate-400 mt-1">
                        Five Cs of Credit + XGBoost ML model — transparent scoring breakdown
                    </p>
                </div>
                <button onClick={doScore} disabled={loading} className="btn-primary">
                    {loading ? <Loader2 size={16} className="spin" /> : <RefreshCw size={16} />}
                    Recalculate
                </button>
            </div>

            {loading && (
                <div className="card flex items-center gap-4 py-8 justify-center">
                    <Loader2 size={28} className="text-brand-400 spin" />
                    <span className="text-slate-400">Running XGBoost + Five Cs scoring model...</span>
                </div>
            )}

            {!loading && (
                <>
                    {/* Top Grid: Gauge + Rating + Recommendation */}
                    <div className="grid grid-cols-3 gap-6">
                        {/* Gauge */}
                        <div className="card col-span-1 flex flex-col items-center justify-center">
                            <h4 className="text-sm font-semibold text-gray-900 mb-2">Overall Credit Score</h4>
                            <ScoreGauge score={s.overall_score} color={color} />
                            <div className="flex items-center gap-2 mt-3">
                                <span className={`badge ${ratingColor(s.rating)} text-base px-3 py-1`}>
                                    {s.rating}
                                </span>
                                <span className={`badge ${s.risk_level === 'Low' ? 'badge-success' : s.risk_level === 'Medium' ? 'badge-warning' : 'badge-danger'}`}>
                                    {s.risk_level} Risk
                                </span>
                            </div>
                        </div>

                        {/* Radar */}
                        <div className="card col-span-1">
                            <h4 className="text-sm font-semibold text-gray-900 mb-3">Five Cs Radar</h4>
                            <Radar
                                data={radarData}
                                options={{
                                    responsive: true,
                                    scales: {
                                        r: {
                                            min: 0, max: 100,
                                            ticks: { color: '#64748b', backdropColor: 'transparent', count: 5 },
                                            grid: { color: '#1e1e3a' },
                                            pointLabels: { color: '#94a3b8', font: { size: 11, family: 'Inter' } },
                                        },
                                    },
                                    plugins: { legend: { display: false } },
                                }}
                            />
                        </div>

                        {/* Loan Recommendation */}
                        <div className="card col-span-1 space-y-4">
                            <div className="flex items-center gap-2">
                                <Shield size={16} className="text-brand-400" />
                                <h4 className="text-sm font-semibold text-gray-900">Loan Recommendation</h4>
                            </div>
                            <div>
                                <div className="text-xs text-slate-500 mb-1">Recommended Amount</div>
                                <div className="text-3xl font-black text-gray-900">{formatCurrency(l.recommended_amount)}</div>
                            </div>
                            {[
                                ['Max Sanctionable', formatCurrency(l.max_amount)],
                                ['Interest Rate', `${l.interest_rate}% p.a.`],
                                ['Risk Premium', `+${l.risk_premium}%`],
                                ['Tenor', `${l.tenor_months} months`],
                                ['EMI', formatCurrency(l.emi)],
                            ].map(([label, value]) => (
                                <div key={label} className="flex justify-between py-1.5 border-b border-surface-border last:border-0">
                                    <span className="text-xs text-slate-500">{label}</span>
                                    <span className="text-xs font-semibold text-gray-900">{value}</span>
                                </div>
                            ))}
                            <a
                                href="/cam"
                                onClick={e => { e.preventDefault(); window.location.href = '/cam' }}
                                className="btn-primary w-full justify-center mt-2"
                            >
                                Generate CAM <ArrowRight size={15} />
                            </a>
                        </div>
                    </div>

                    {/* Five Cs Bar Chart */}
                    <div className="card">
                        <h4 className="text-sm font-semibold text-gray-900 mb-4">Five Cs Detailed Scores</h4>
                        <Bar
                            data={fiveCsBar}
                            options={{
                                responsive: true,
                                scales: {
                                    x: { ticks: { color: '#94a3b8' }, grid: { color: '#1e1e3a' } },
                                    y: { min: 0, max: 100, ticks: { color: '#64748b' }, grid: { color: '#1e1e3a' } },
                                },
                                plugins: { legend: { display: false } },
                            }}
                            height={70}
                        />
                    </div>

                    {/* Five Cs Breakdown Cards */}
                    <div className="grid grid-cols-5 gap-3">
                        {Object.entries(s.five_cs).map(([key, val]) => {
                            const v = val as number
                            const clr = scoreColor(v)
                            const icon = v >= 75
                                ? <CheckCircle2 size={14} style={{ color: clr }} />
                                : v >= 50
                                    ? <AlertTriangle size={14} style={{ color: clr }} />
                                    : <XCircle size={14} style={{ color: clr }} />
                            return (
                                <div key={key} className="card glass-hover text-center space-y-2">
                                    <div className="flex items-center justify-center gap-1 text-xs font-semibold text-slate-400 uppercase tracking-wide">
                                        {icon} {key}
                                    </div>
                                    <div className="text-3xl font-black" style={{ color: clr }}>{v}</div>
                                    <div className="progress-bar">
                                        <div
                                            className="progress-fill"
                                            style={{ width: `${v}%`, background: `linear-gradient(90deg, ${clr}, ${clr}88)` }}
                                        />
                                    </div>
                                    <p className="text-xs text-slate-600 leading-tight">{fiveCsInfo[key]}</p>
                                </div>
                            )
                        })}
                    </div>
                </>
            )}
        </div>
    )
}
