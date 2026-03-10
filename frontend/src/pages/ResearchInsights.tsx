import { useState } from 'react'
import { runResearch } from '../lib/api'
import {
    Search, Globe, UserCheck, AlertTriangle, TrendingDown,
    ExternalLink, Loader2, RefreshCw, ThumbsUp, Minus, ThumbsDown
} from 'lucide-react'
import type { ResearchResponse } from '../lib/api'

/**
 * ResearchInsights page – displays AI-researched intelligence about the company:
 * news, promoter background, litigation, and sector risks.
 */
export default function ResearchInsights() {
    const company = sessionStorage.getItem('company_name') || 'Reliance Industries'
    const [loading, setLoading] = useState(false)
    const [data, setData] = useState<ResearchResponse | null>(null)
    const [error, setError] = useState('')
    const [customQuery, setCustomQuery] = useState(company)

    const doResearch = async (name: string) => {
        setLoading(true)
        setError('')
        try {
            const res = await runResearch(name)
            setData(res)
        } catch {
            setError('Research agent failed. Make sure the backend is running with a valid API key.')
        } finally {
            setLoading(false)
        }
    }

    const sentimentIcon = (s?: string) => {
        if (s === 'positive') return <ThumbsUp size={14} className="text-success" />
        if (s === 'negative') return <ThumbsDown size={14} className="text-danger" />
        return <Minus size={14} className="text-slate-400" />
    }

    const sentimentBadge = (s?: string) => {
        if (s === 'positive') return 'badge-success'
        if (s === 'negative') return 'badge-danger'
        return 'badge-info'
    }

    const sections = data
        ? [
            {
                title: 'Company News',
                icon: Globe,
                content: data.news_summary,
                color: '#818cf8',
            },
            {
                title: 'Promoter Background',
                icon: UserCheck,
                content: data.promoter_background,
                color: '#22c55e',
            },
            {
                title: 'Litigation History',
                icon: AlertTriangle,
                content: data.litigation_history,
                color: '#f59e0b',
            },
            {
                title: 'Sector Risks',
                icon: TrendingDown,
                content: data.sector_risks,
                color: '#ef4444',
            },
        ]
        : []

    return (
        <div className="fade-in-up space-y-6">
            {/* Header */}
            <div>
                <span className="badge badge-purple mb-2">Step 3 of 5</span>
                <h2 className="text-3xl font-bold text-gray-900 mb-2">AI Research Insights</h2>
                <p className="text-slate-400">
                    LangChain agent scrapes news, regulatory databases, and public records to build a
                    comprehensive intelligence profile.
                </p>
            </div>

            {/* Search Bar */}
            <div className="card flex items-center gap-3">
                <div className="flex-1">
                    <input
                        className="input"
                        value={customQuery}
                        onChange={e => setCustomQuery(e.target.value)}
                        placeholder="Company name e.g. Tata Motors Ltd"
                        onKeyDown={e => e.key === 'Enter' && doResearch(customQuery)}
                    />
                </div>
                <button
                    onClick={() => doResearch(customQuery)}
                    disabled={loading}
                    className="btn-primary whitespace-nowrap"
                >
                    {loading ? <Loader2 size={16} className="spin" /> : <Search size={16} />}
                    {loading ? 'Researching…' : 'Run Research'}
                </button>
            </div>

            {/* Error */}
            {error && (
                <div className="card border border-danger/30 flex items-center gap-3">
                    <AlertTriangle size={18} className="text-danger flex-shrink-0" />
                    <p className="text-sm text-slate-300">{error}</p>
                </div>
            )}

            {/* Loading skeleton */}
            {loading && (
                <div className="grid grid-cols-2 gap-4">
                    {[1, 2, 3, 4].map(i => (
                        <div key={i} className="card space-y-3">
                            <div className="shimmer h-4 rounded w-1/3" />
                            <div className="shimmer h-3 rounded w-full" />
                            <div className="shimmer h-3 rounded w-5/6" />
                            <div className="shimmer h-3 rounded w-4/6" />
                        </div>
                    ))}
                </div>
            )}

            {/* Results */}
            {data && !loading && (
                <>
                    {/* Sentiment Banner */}
                    <div className="card flex items-center gap-4"
                        style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.1), rgba(167,139,250,0.05))' }}>
                        <div>
                            {sentimentIcon(data.overall_sentiment)}
                        </div>
                        <div className="flex-1">
                            <span className="text-sm text-slate-400">Overall Sentiment for </span>
                            <span className="text-sm font-semibold text-gray-900">{data.company_name}</span>
                        </div>
                        <span className={`badge ${sentimentBadge(data.overall_sentiment)} capitalize text-sm px-3 py-1`}>
                            {data.overall_sentiment}
                        </span>
                        <button onClick={() => doResearch(customQuery)} className="btn-ghost py-1.5 px-3 text-xs">
                            <RefreshCw size={13} /> Refresh
                        </button>
                    </div>

                    {/* Section Cards */}
                    <div className="grid grid-cols-2 gap-4">
                        {sections.map(({ title, icon: Icon, content, color }) => (
                            <div key={title} className="card glass-hover space-y-3">
                                <div className="flex items-center gap-2">
                                    <div className="w-8 h-8 rounded-lg flex items-center justify-center"
                                        style={{ background: `${color}20` }}>
                                        <Icon size={15} style={{ color }} />
                                    </div>
                                    <h4 className="text-sm font-semibold text-gray-900">{title}</h4>
                                </div>
                                <p className="text-sm text-slate-400 leading-relaxed">{content}</p>
                            </div>
                        ))}
                    </div>

                    {/* Sources */}
                    {data.sources.length > 0 && (
                        <div className="card">
                            <h4 className="text-sm font-semibold text-gray-900 mb-3">Sources</h4>
                            <div className="space-y-2">
                                {data.sources.map((src, i) => (
                                    <a
                                        key={i}
                                        href={src}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="flex items-center gap-2 text-xs text-brand-400 hover:text-brand-300 transition-colors"
                                    >
                                        <ExternalLink size={12} />
                                        <span className="truncate">{src}</span>
                                    </a>
                                ))}
                            </div>
                        </div>
                    )}
                </>
            )}

            {/* Empty state */}
            {!data && !loading && !error && (
                <div className="text-center py-16">
                    <div className="w-20 h-20 rounded-2xl flex items-center justify-center mx-auto mb-4"
                        style={{ background: 'rgba(99,102,241,0.1)' }}>
                        <Search size={32} className="text-brand-400" />
                    </div>
                    <h3 className="text-gray-900 font-semibold mb-2">No Research Yet</h3>
                    <p className="text-slate-500 text-sm">
                        Enter a company name above and click <strong>Run Research</strong> to start.
                    </p>
                </div>
            )}
        </div>
    )
}
