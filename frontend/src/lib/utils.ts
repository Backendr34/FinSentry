import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs))
}

/** Format a number as Indian currency string */
export function formatCurrency(val: number): string {
    if (val >= 10_000_000) return `₹${(val / 10_000_000).toFixed(2)} Cr`
    if (val >= 100_000) return `₹${(val / 100_000).toFixed(2)} L`
    return `₹${val.toLocaleString('en-IN')}`
}

/** Return color class based on risk level */
export function riskColor(level: string): string {
    switch (level) {
        case 'Low': return 'badge-success'
        case 'Medium': return 'badge-warning'
        case 'High': return 'badge-danger'
        case 'Very High': return 'badge-danger'
        default: return 'badge-info'
    }
}

/** Get score color */
export function scoreColor(score: number): string {
    if (score >= 75) return '#22c55e'
    if (score >= 50) return '#f59e0b'
    if (score >= 25) return '#f97316'
    return '#ef4444'
}

/** Sleep utility */
export const sleep = (ms: number) => new Promise(r => setTimeout(r, ms))
