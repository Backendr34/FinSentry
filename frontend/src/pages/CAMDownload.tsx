import { useState } from 'react'
import { generateCAM, downloadCAM } from '../lib/api'
import {
    FileText, Download, Loader2, CheckCircle2, AlertTriangle,
    Building2, Calendar, Shield, RefreshCw
} from 'lucide-react'
import { formatCurrency } from '../lib/utils'

/**
 * CAM Download page – Step 5.
 * Triggers the backend CAM PDF generator and allows the user to download it.
 */
export default function CAMDownload() {
    const docId = sessionStorage.getItem('document_id') || ''
    const company = sessionStorage.getItem('company_name') || 'Sample Corp Ltd.'

    const [stage, setStage] = useState<'idle' | 'generating' | 'ready' | 'error'>('idle')
    const [reportId, setReportId] = useState('')
    const [error, setError] = useState('')
    const [downloading, setDownloading] = useState(false)

    const doGenerate = async () => {
        setStage('generating')
        setError('')
        try {
            const res = await generateCAM(docId || 'demo', company)
            setReportId(res.report_id)
            setStage('ready')
        } catch {
            setError('CAM generation failed. Make sure the backend is running and ReportLab is installed.')
            setStage('error')
        }
    }

    const doDownload = async () => {
        if (!reportId) return
        setDownloading(true)
        try {
            const blob = await downloadCAM(reportId)
            const url = URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `CAM_${company.replace(/\s+/g, '_')}.pdf`
            a.click()
            URL.revokeObjectURL(url)
        } finally {
            setDownloading(false)
        }
    }

    // Preview sections of what the CAM will contain
    const camSections = [
        { num: '01', title: 'Executive Summary', desc: 'Credit rating, risk level, and key recommendations' },
        { num: '02', title: 'Company Overview', desc: 'Business profile, promoter details, and industry segment' },
        { num: '03', title: 'Financial Analysis', desc: 'Revenue, profitability, leverage, and liquidity ratios' },
        { num: '04', title: 'Five Cs Assessment', desc: 'Detailed scoring for Character, Capacity, Capital, Collateral, Conditions' },
        { num: '05', title: 'AI Research Intelligence', desc: 'News sentiment, promoter background, litigation, sector risks' },
        { num: '06', title: 'Risk Score & Rating', desc: 'XGBoost ML model output + overall credit grade' },
        { num: '07', title: 'Loan Structure Recommendation', desc: 'Suggested amount, rate, tenor, security, and covenants' },
        { num: '08', title: 'Conditions Precedent', desc: 'Documentation requirements and pre-disbursement conditions' },
    ]

    const fakeLoan = {
        recommended_amount: 120_000_000,
        interest_rate: 10.75,
        tenor_months: 60,
    }

    return (
        <div className="fade-in-up space-y-6">
            {/* Header */}
            <div>
                <span className="badge badge-purple mb-2">Step 5 of 5</span>
                <h2 className="text-3xl font-bold text-gray-900 mb-2 flex items-center gap-3">
                    <FileText size={28} className="text-brand-500" />
                    Credit Appraisal Memo (CAM)
                </h2>
                <p className="text-gray-600">
                    Generate a professional, bank-grade Credit Appraisal Memo as an export-ready PDF.
                </p>
            </div>

            {/* Company Summary Banner */}
            <div className="card flex items-center gap-6"
                style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.12), rgba(167,139,250,0.05))' }}>
                <div className="w-14 h-14 rounded-2xl flex items-center justify-center flex-shrink-0"
                    style={{ background: 'linear-gradient(135deg, #6366f1, #a78bfa)' }}>
                    <Building2 size={24} className="text-white" />
                </div>
                <div className="flex-1">
                    <h3 className="text-xl font-bold text-gray-900">{company}</h3>
                    <div className="flex items-center gap-4 mt-1">
                        <span className="text-xs text-gray-500 flex items-center gap-1">
                            <Calendar size={11} /> {new Date().toLocaleDateString('en-IN', { dateStyle: 'long' })}
                        </span>
                        <span className="text-xs text-gray-500 flex items-center gap-1">
                            <Shield size={11} /> Credit Appraisal Committee
                        </span>
                    </div>
                </div>
                <div className="border-l border-gray-200 pl-6 text-right">
                    <div className="text-xs text-gray-600">Proposed Facility</div>
                    <div className="text-2xl font-black text-gray-900">{formatCurrency(fakeLoan.recommended_amount)}</div>
                    <div className="text-xs text-gray-500">@ {fakeLoan.interest_rate}% for {fakeLoan.tenor_months}m</div>
                </div>
            </div>

            {/* CAM Sections Preview */}
            <div className="card">
                <h4 className="text-sm font-semibold text-gray-900 mb-4">Document Contents</h4>
                <div className="grid grid-cols-2 gap-3">
                    {camSections.map(({ num, title, desc }) => (
                        <div key={num} className="flex items-start gap-3 p-3 rounded-xl bg-gray-50 border border-gray-200">
                            <span className="text-xs font-black text-brand-500">{num}</span>
                            <div>
                                <div className="text-xs font-semibold text-gray-900">{title}</div>
                                <div className="text-xs text-gray-500 mt-0.5">{desc}</div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Generate / Download */}
            <div className="card space-y-4">
                <h4 className="text-sm font-semibold text-gray-900">Generate & Export</h4>

                {stage === 'idle' && (
                    <button onClick={doGenerate} className="btn-primary py-4 w-full justify-center text-base">
                        <FileText size={20} />
                        Generate Credit Appraisal Memo
                    </button>
                )}

                {stage === 'generating' && (
                    <div className="flex flex-col items-center gap-4 py-8">
                        <Loader2 size={40} className="text-brand-400 spin" />
                        <div className="text-center">
                            <p className="font-semibold text-gray-900">Generating PDF…</p>
                            <p className="text-sm text-gray-500 mt-1">
                                ReportLab is composing your professional banking memo
                            </p>
                        </div>
                        <div className="progress-bar w-64">
                            <div className="progress-fill" style={{ width: '70%' }} />
                        </div>
                    </div>
                )}

                {stage === 'ready' && (
                    <div className="flex flex-col items-center gap-4">
                        <div className="w-16 h-16 rounded-full flex items-center justify-center"
                            style={{ background: 'rgba(34,197,94,0.1)' }}>
                            <CheckCircle2 size={36} className="text-success" />
                        </div>
                        <div className="text-center">
                            <p className="font-semibold text-gray-900 text-lg">CAM Ready!</p>
                            <p className="text-sm text-gray-500">Report ID: {reportId}</p>
                        </div>
                        <div className="flex gap-3">
                            <button onClick={doDownload} disabled={downloading} className="btn-primary py-3 px-8 text-base">
                                {downloading ? <Loader2 size={18} className="spin" /> : <Download size={18} />}
                                {downloading ? 'Downloading…' : 'Download PDF'}
                            </button>
                            <button onClick={() => setStage('idle')} className="btn-ghost">
                                <RefreshCw size={16} /> Regenerate
                            </button>
                        </div>
                    </div>
                )}

                {stage === 'error' && (
                    <div className="flex items-start gap-3 p-4 rounded-xl border border-danger/30 bg-danger/5">
                        <AlertTriangle size={18} className="text-danger flex-shrink-0 mt-0.5" />
                        <div>
                            <p className="text-sm font-semibold text-gray-900 mb-1">Generation Failed</p>
                            <p className="text-xs text-gray-500">{error}</p>
                        </div>
                        <button onClick={doGenerate} className="ml-auto btn-ghost py-1.5 px-3 text-xs whitespace-nowrap">
                            Retry
                        </button>
                    </div>
                )}
            </div>

            {/* Compliance Note */}
            <div className="text-xs text-slate-600 text-center leading-relaxed">
                Generated CAM is for internal credit committee use only. All risk assessments are AI-assisted
                and must be validated by a qualified credit officer before final sanction.
            </div>
        </div>
    )
}
