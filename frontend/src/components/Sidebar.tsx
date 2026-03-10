import { NavLink } from 'react-router-dom'
import {
    Upload, LayoutDashboard, Search, BarChart3, FileText, Cpu, ChevronRight, Shield
} from 'lucide-react'

const navItems = [
    { to: '/', icon: Upload, label: 'Document Upload' },
    { to: '/dashboard', icon: LayoutDashboard, label: 'Risk Dashboard' },
    { to: '/research', icon: Search, label: 'Research Insights' },
    { to: '/score', icon: BarChart3, label: 'Risk Score' },
    { to: '/compliance', icon: Shield, label: 'Compliance' },
    { to: '/cam', icon: FileText, label: 'CAM Download' },
]

export default function Sidebar() {
    return (
        <aside className="flex flex-col w-64 h-full border-r border-gray-200 bg-white flex-shrink-0">
            {/* Logo */}
            <div className="flex items-center gap-3 px-6 py-5 border-b border-gray-200">
                <div className="w-10 h-10 rounded-xl flex items-center justify-center">
                    <div className="w-9 h-9 rounded-xl flex items-center justify-center" style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)' }}>
                        <Cpu size={18} className="text-white" />
                    </div>
                </div>
                <div>
                    <div className="font-bold text-sm bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">IntelliCredit</div>
                    <div className="text-xs text-gray-500">AI Credit Engine</div>
                </div>
            </div>

            {/* Navigation */}
            <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
                <p className="px-4 pb-2 text-xs font-semibold uppercase tracking-wider text-gray-400">Modules</p>
                {navItems.map(({ to, icon: Icon, label }) => (
                    <NavLink
                        key={to}
                        to={to}
                        end={to === '/'}
                        className={({ isActive }) => `relative sidebar-item ${isActive ? 'active' : ''}`}
                    >
                        <span className="flex items-center gap-3 w-full">
                            <Icon size={17} className="text-gray-600" />
                            <span className="flex-1 text-gray-700">{label}</span>
                            <ChevronRight size={14} className="opacity-40" />
                        </span>
                        {/* active indicator */}
                        <span className="absolute-left-indicator" />
                    </NavLink>
                ))}
            </nav>

            {/* Footer */}
            <div className="px-6 py-4 border-t border-gray-200">
                <div className="text-xs text-gray-600">
                    <div className="font-semibold text-gray-700 mb-0.5">Version 1.0.0</div>
                    <div className="text-[11px] text-gray-500">Powered by LangChain · GPT</div>
                </div>
            </div>
        </aside>
    )
}
