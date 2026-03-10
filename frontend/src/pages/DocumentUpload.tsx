import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useNavigate } from 'react-router-dom'
import {
    Upload, FileText, CheckCircle2, AlertCircle,
    ArrowRight, Loader2, X
} from 'lucide-react'
import { uploadDocument, analyzeDocument } from '../lib/api'

type Stage = 'idle' | 'uploading' | 'analyzing' | 'done' | 'error'

interface FileState {
    file: File
    documentId?: string
    companyName?: string
    error?: string
}

/** 
 * DocumentUpload page – Step 1 of the credit appraisal workflow.
 * Supports drag-and-drop PDF upload with progress stages.
 */
export default function DocumentUpload() {
    const navigate = useNavigate()
    const [stage, setStage] = useState<Stage>('idle')
    const [fileState, setFileState] = useState<FileState | null>(null)
    const [progress, setProgress] = useState(0)

    const onDrop = useCallback(async (acceptedFiles: File[]) => {
        const file = acceptedFiles[0]
        if (!file) return

        setFileState({ file })
        setStage('uploading')
        setProgress(10)

        try {
            // Upload document
            const uploadRes = await uploadDocument(file)
            setProgress(40)
            setStage('analyzing')

            // Analyze document
            const analyzeRes = await analyzeDocument(uploadRes.document_id)
            setProgress(100)

            // Store in sessionStorage for other pages
            sessionStorage.setItem('document_id', uploadRes.document_id)
            sessionStorage.setItem('company_name', analyzeRes.company_name)
            sessionStorage.setItem('financials', JSON.stringify(analyzeRes.financials))
            sessionStorage.setItem('collateral', JSON.stringify(analyzeRes.collateral))

            setFileState({
                file,
                documentId: uploadRes.document_id,
                companyName: analyzeRes.company_name,
            })
            setStage('done')
        } catch (err: unknown) {
            const msg = err instanceof Error ? err.message : 'Upload failed'
            setFileState(f => f ? { ...f, error: msg } : null)
            setStage('error')
        }
    }, [])

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: { 'application/pdf': ['.pdf'] },
        maxFiles: 1,
        disabled: stage !== 'idle' && stage !== 'error',
    })

    const reset = () => { setStage('idle'); setFileState(null); setProgress(0) }

    return (
        <div className="max-w-3xl mx-auto fade-in-up">
            {/* Header */}
            <div className="mb-8">
                <span className="badge badge-purple mb-3">Step 1 of 5</span>
                <h2 className="text-3xl font-bold text-gray-900 mb-2">Document Ingestion</h2>
                <p className="text-slate-400">
                    Upload company financial documents — annual reports, bank statements, or legal filings.
                    Our AI will extract structured data automatically.
                </p>
            </div>

            {/* Supported Formats */}
            <div className="flex gap-3 mb-6">
                {['Annual Report', 'Bank Statement', 'Balance Sheet', 'Legal Document'].map(t => (
                    <span key={t} className="badge badge-info">{t}</span>
                ))}
            </div>

            {/* Drop Zone */}
            <div
                {...getRootProps()}
                className={`card border-2 border-dashed transition-all duration-300 cursor-pointer min-h-64 flex flex-col items-center justify-center gap-4
          ${isDragActive
                        ? 'border-brand-500 bg-brand-600/10 shadow-glow'
                        : stage === 'done'
                            ? 'border-success/40 bg-success/5'
                            : stage === 'error'
                                ? 'border-danger/40 bg-danger/5'
                                : 'border-surface-border hover:border-brand-500/50 hover:bg-brand-600/5'
                    }`}
            >
                <input {...getInputProps()} />

                {stage === 'idle' && (
                    <>
                        <div className="w-16 h-16 rounded-2xl flex items-center justify-center"
                            style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.2), rgba(167,139,250,0.2))' }}>
                            <Upload size={28} className="text-brand-500" />
                        </div>
                        <div className="text-center">
                            <p className="font-semibold text-gray-900 mb-1">
                                {isDragActive ? 'Drop your PDF here' : 'Drag & drop a PDF file'}
                            </p>
                            <p className="text-sm text-slate-500">or click to browse — max 50 MB</p>
                        </div>
                    </>
                )}

                {(stage === 'uploading' || stage === 'analyzing') && (
                    <div className="text-center w-full px-12">
                        <Loader2 size={36} className="text-brand-500 spin mx-auto mb-4" />
                        <p className="font-semibold text-gray-900 mb-1">
                            {stage === 'uploading' ? 'Uploading & parsing PDF…' : 'AI extracting structured data…'}
                        </p>
                        <p className="text-sm text-slate-500 mb-4">
                            {fileState?.file.name}
                        </p>
                        <div className="progress-bar">
                            <div className="progress-fill" style={{ width: `${progress}%` }} />
                        </div>
                        <p className="text-xs text-slate-600 mt-2">{progress}% complete</p>
                    </div>
                )}

                {stage === 'done' && (
                    <div className="text-center">
                        <CheckCircle2 size={48} className="text-success mx-auto mb-3" />
                        <p className="font-semibold text-gray-900 text-lg mb-1">Analysis Complete!</p>
                        <p className="text-gray-600 text-sm">
                            Company: <span className="text-brand-600 font-semibold">{fileState?.companyName}</span>
                        </p>
                        <p className="text-xs text-slate-600 mt-1">Doc ID: {fileState?.documentId}</p>
                    </div>
                )}

                {stage === 'error' && (
                    <div className="text-center">
                        <AlertCircle size={48} className="text-danger mx-auto mb-3" />
                        <p className="font-semibold text-gray-900 mb-1">Upload Failed</p>
                        <p className="text-sm text-slate-400">{fileState?.error}</p>
                    </div>
                )}
            </div>

            {/* File Info & Actions */}
            {fileState && stage !== 'uploading' && stage !== 'analyzing' && (
                <div className="mt-4 card flex items-center gap-4">
                    <div className="w-10 h-10 rounded-xl flex items-center justify-center"
                        style={{ background: 'rgba(99,102,241,0.15)' }}>
                        <FileText size={18} className="text-brand-400" />
                    </div>
                    <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-white truncate">{fileState.file.name}</p>
                        <p className="text-xs text-slate-500">
                            {(fileState.file.size / 1024 / 1024).toFixed(2)} MB
                        </p>
                    </div>
                    <button onClick={reset} className="btn-ghost py-1.5 px-3 text-xs">
                        <X size={14} />
                        Remove
                    </button>
                </div>
            )}

            {/* CTA */}
            {stage === 'done' && (
                <div className="mt-6 flex gap-3">
                    <button
                        onClick={() => navigate('/dashboard')}
                        className="btn-primary flex-1 justify-center py-3"
                    >
                        View Risk Dashboard
                        <ArrowRight size={16} />
                    </button>
                    <button onClick={reset} className="btn-ghost px-4">
                        Upload Another
                    </button>
                </div>
            )}

            {stage === 'error' && (
                <div className="mt-4">
                    <button onClick={reset} className="btn-primary">
                        Try Again
                    </button>
                </div>
            )}

            {/* Instructions */}
            {stage === 'idle' && (
                <div className="mt-6 grid grid-cols-3 gap-4">
                    {[
                        { step: '01', title: 'Upload PDF', desc: 'Drop your company document' },
                        { step: '02', title: 'AI Extraction', desc: 'LangChain + OCR parse the data' },
                        { step: '03', title: 'Risk Analysis', desc: 'Five Cs + XGBoost scoring' },
                    ].map(({ step, title, desc }) => (
                        <div key={step} className="card glass-hover text-center">
                            <div className="text-3xl font-black gradient-text mb-2">{step}</div>
                            <div className="text-sm font-semibold text-white mb-1">{title}</div>
                            <div className="text-xs text-slate-500">{desc}</div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
