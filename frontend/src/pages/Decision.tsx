import { useNavigate } from 'react-router-dom'

export default function Decision() {
  const navigate = useNavigate()
  return (
    <div className="card">
      <h2 className="text-xl font-semibold">Decision</h2>
      <p className="text-sm text-slate-400 mt-2">This is the decision step where the analyst records approval or conditions.</p>

      <div className="mt-4 flex gap-3">
        <button onClick={() => navigate('/cam')} className="btn-primary">Approve & Generate CAM</button>
        <button onClick={() => navigate(-1)} className="btn-ghost">Back</button>
      </div>
    </div>
  )
}
