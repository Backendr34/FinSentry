import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import DocumentUpload from './pages/DocumentUpload'
import RiskDashboard from './pages/RiskDashboard'
import ResearchInsights from './pages/ResearchInsights'
import RiskScoreVisualization from './pages/RiskScoreVisualization'
import CAMDownload from './pages/CAMDownload'
import RBICompliance from './pages/RBICompliance'
import Decision from './pages/Decision'

/**
 * Root application component with React Router v6.
 * All pages share the Layout (sidebar + top bar) wrapper.
 */
export default function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<Layout />}>
                    <Route index element={<DocumentUpload />} />
                    <Route path="dashboard" element={<RiskDashboard />} />
                    <Route path="research" element={<ResearchInsights />} />
                    <Route path="score" element={<RiskScoreVisualization />} />
                    <Route path="compliance" element={<RBICompliance />} />
                    <Route path="decision" element={<Decision />} />
                    <Route path="cam" element={<CAMDownload />} />
                </Route>
            </Routes>
        </BrowserRouter>
    )
}
