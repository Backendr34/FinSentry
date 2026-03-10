import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { queryOpenRouter } from '../lib/openrouter'
import { BadgeCheck, Shield } from 'lucide-react'

const checklist = [
  { id: 'dscr', title: 'Debt Service Coverage Ratio (DSCR)', desc: 'Ability to repay loan obligations from income.' },
  { id: 'dte', title: 'Debt-to-Equity Ratio', desc: 'Level of leverage compared to net worth.' },
  { id: 'exposure', title: 'Exposure Limits', desc: 'Regulatory cap on total lending to a single entity.' },
  { id: 'npa', title: 'NPA Risk Indicators', desc: 'Signs of potential default based on historical behavior.' },
]

export default function RBICompliance() {
  const navigate = useNavigate()
  const [answer, setAnswer] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [question, setQuestion] = useState('Explain why DSCR matters for RBI compliance')
  const [error, setError] = useState<string | null>(null)

  async function askAI() {
    setError(null)
    setAnswer(null)
    setLoading(true)
    try {
      const prompt = `You are an RBI compliance expert. ${question}`
      const res = await queryOpenRouter(prompt)
      setAnswer(res)
    } catch (err: any) {
      setError(err?.message ?? String(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fade-in-up">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-semibold">RBI Compliance Verification</h2>
          <p className="text-sm text-slate-400 mt-1">Ensuring the application satisfies regulatory norms.</p>
        </div>
        <div>
          <button onClick={() => navigate('/decision')} className="btn-primary">Next: Decision <span className="ml-2">›</span></button>
        </div>
      </div>

      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl flex items-center justify-center bg-[#06102a]">
              <Shield size={18} className="text-slate-200" />
            </div>
            <div>
              <div className="font-semibold">Regulatory Checklist</div>
              <div className="text-xs text-slate-500">Updated: Mar 2024</div>
            </div>
          </div>
          <div className="text-xs text-slate-500">Status: <span className="badge badge-success">All Pass</span></div>
        </div>

        <div className="space-y-2">
          {checklist.map((c) => (
            <div key={c.id} className="flex items-center justify-between px-4 py-4 bg-[#0f0f1a] rounded-xl border border-[#1f1f2e]">
              <div>
                <div className="font-medium text-slate-200">{c.title}</div>
                <div className="text-xs text-slate-500 mt-1">{c.desc}</div>
              </div>
              <div className="flex items-center gap-3">
                <div className="badge badge-success flex items-center gap-2"><BadgeCheck size={14} />PASS</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-6 card">
        <div className="flex items-start gap-4">
          <div className="w-10 h-10 rounded-full flex items-center justify-center bg-[#ecfdf5] text-green-600">
            <Shield size={18} />
          </div>
          <div>
            <div className="font-semibold">Compliance Summary</div>
            <div className="text-sm text-slate-400 mt-2">The borrower satisfies all major RBI regulatory requirements for the proposed loan amount. No regulatory red flags detected.</div>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <h3 className="font-semibold mb-2">Ask the AI about these checks</h3>
        <textarea
          className="input mb-3"
          rows={3}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about RBI guidelines or a specific check"
        />
        <div className="flex items-center gap-3">
          <button disabled={loading} onClick={askAI} className="btn-primary">{loading ? 'Thinking…' : 'Ask AI'}</button>
          <button onClick={() => { setQuestion('Explain why DSCR matters for RBI compliance'); setAnswer(null); setError(null); }} className="btn-ghost">Reset</button>
        </div>

        <div className="mt-4">
          {error && <div className="text-sm text-danger">{error}</div>}
          {answer && (
            <div className="mt-2 p-4 bg-[#071018] rounded-xl border border-[#162032]">
              <div className="whitespace-pre-wrap text-sm text-slate-200">{answer}</div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
