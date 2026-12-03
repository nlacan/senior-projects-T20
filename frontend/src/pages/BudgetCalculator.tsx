/**
 * BudgetCalculator.tsx shows a cost breakdown pie chart for the selected
 * program's budget, then subtracts any scholarships the user has marked
 * "Received" to show a final Out of Pocket estimate.
 */

import { Link } from 'react-router'
import { mockPrograms } from '../mockData'
import './BudgetCalculator.css'

type ScholarshipStatus = 'Applied' | 'Rejected' | 'Received'
type SavedScholarships = Record<string, ScholarshipStatus>

const CATEGORY_COLORS: Record<string, string> = {
    Tuition: '#3d6d87',
    Housing: '#f5d976',
    Flights: '#7fb8d9',
    'Daily Expenses': '#1f3b4d',
}
const FALLBACK_COLORS = ['#3d6d87', '#f5d976', '#7fb8d9', '#1f3b4d', '#a9d6f5']

function getSelectedProgram() {
    const selectedId = localStorage.getItem('selected_program')
    return mockPrograms.find((p) => p.id === selectedId) ?? null
}

function loadSavedScholarships(): SavedScholarships {
    const stored = localStorage.getItem('saved_scholarships')
    return stored ? JSON.parse(stored) : {}
}

export default function BudgetCalculator() {
    const program = getSelectedProgram()

    if (!program) {
        return (
            <div className="budget-page">
                <p className="empty-note">Select a program in the Programs List first.</p>
                <Link to="/programs" className="back-button">Select</Link>
            </div>
        )
    }

    const budgetTotal = program.budget.reduce((sum, item) => sum + item.amount, 0)

    const saved = loadSavedScholarships()
    const receivedScholarships = program.scholarships.filter((s) => saved[s.id] === 'Received')
    const receivedTotal = receivedScholarships.reduce((sum, s) => sum + s.amount, 0)
    const outOfPocket = Math.max(budgetTotal - receivedTotal, 0)

    let cumulative = 0
    const slices = program.budget.map((item, index) => {
        const color = CATEGORY_COLORS[item.label] ?? FALLBACK_COLORS[index % FALLBACK_COLORS.length]
        const start = (cumulative / budgetTotal) * 100
        cumulative += item.amount
        const end = (cumulative / budgetTotal) * 100
        return { ...item, color, start, end }
    })

    const gradient = slices.map((s) => `${s.color} ${s.start}% ${s.end}%`).join(', ')

    return (
        <div className="budget-page">
            <h2 className="page-title">Budget Calculator</h2>
            <p className="program-subtitle">Estimate for {program.name}</p>

            <div className="budget-layout">
                <div className="section-box chart-box">
                    <div className="section-header-bar">Cost Breakdown</div>
                    <div className="pie-chart" style={{ background: `conic-gradient(${gradient})` }} />
                    <ul className="chart-legend">
                        {slices.map((s) => (
                            <li key={s.label}>
                                <span className="legend-swatch" style={{ backgroundColor: s.color }} />
                                {s.label} — ${s.amount.toLocaleString()}
                            </li>
                        ))}
                    </ul>
                </div>

                <div className="section-box summary-box">
                    <div className="section-header-bar">Summary</div>
                    <div className="summary-row">
                        <span>Total Estimated Cost</span>
                        <span>${budgetTotal.toLocaleString()}</span>
                    </div>
                    <div className="summary-row received-row">
                        <span>Scholarships Received</span>
                        <span>− ${receivedTotal.toLocaleString()}</span>
                    </div>
                    {receivedScholarships.length > 0 && (
                        <ul className="received-list">
                            {receivedScholarships.map((s) => (
                                <li key={s.id}>{s.name} — ${s.amount.toLocaleString()}</li>
                            ))}
                        </ul>
                    )}
                    <div className="summary-row out-of-pocket-row">
                        <span>Out of Pocket</span>
                        <span>${outOfPocket.toLocaleString()}</span>
                    </div>
                </div>
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}