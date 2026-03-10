import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import { Bell, Settings } from 'lucide-react'

export default function Layout() {
    return (
        <div className="flex h-screen overflow-hidden bg-white">
            <Sidebar />

            <div className="flex flex-col flex-1 min-w-0">
                {/* Top Bar */}
                <header className="flex items-center justify-between px-8 py-5 border-b border-gray-200 bg-white flex-shrink-0">
                    <div className="flex flex-col">
                        <h1 className="text-lg font-bold text-gray-900 leading-tight">
                            Corporate Credit Appraisal Engine
                        </h1>
                        <p className="text-xs text-gray-500 mt-1">
                            AI-powered risk analysis · CAM generation · Compliance
                        </p>
                    </div>

                    <div className="flex items-center gap-3">
                        <div className="hidden sm:flex items-center gap-3">
                            <button aria-label="Notifications" className="w-9 h-9 rounded-xl hover:bg-gray-100 flex items-center justify-center transition-colors">
                                <Bell size={18} className="text-gray-600" />
                            </button>
                            <button aria-label="Settings" className="w-9 h-9 rounded-xl hover:bg-gray-100 flex items-center justify-center transition-colors">
                                <Settings size={18} className="text-gray-600" />
                            </button>
                        </div>

                        <div className="flex items-center gap-3 ml-2 pl-3 border-l border-gray-200">
                            <div className="w-9 h-9 rounded-full flex items-center justify-center text-xs font-semibold text-white" style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)' }}>
                                IC
                            </div>
                            <div className="text-xs text-right">
                                <div className="font-semibold text-gray-900">Credit Analyst</div>
                                <div className="text-gray-500">admin@bank.co</div>
                            </div>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <main className="flex-1 overflow-y-auto p-8 bg-gray-50">
                    <div className="max-w-7xl mx-auto w-full">
                        <Outlet />
                    </div>
                </main>
            </div>
        </div>
    )
}
