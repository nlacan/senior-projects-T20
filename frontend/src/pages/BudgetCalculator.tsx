/**
 * BudgetCalculator.tsx shows a cost breakdown pie chart for the selected
 * program's budget, then subtracts any scholarships the student has marked
 * "Received" to show a final Out of Pocket estimate. Pulls real data from
 * the backend instead of mockData/localStorage.
 */

import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { getProfile, getBudget, getScholarships, type BackendBudgetItem, type BackendScholarship } from '../api'
import './BudgetCalculator.css'

const CATEGORY_COLORS: Record<string, string> = {
    Tuition: '#3d6d87',
    Housing: '#f5d976',
    Flights: '#7fb8d9',
    'Daily Expenses': '#1f3b4d',
}
const FALLBACK_COLORS = ['#3d6d87', '#f5d976', '#7fb8d9', '#1f3b4d', '#a9d6f5']

export default function BudgetCalculator() {
    const [programId, setProgramId] = useState<number | null>(null)
    const [programName, setProgramName] = useState<string>('')
    const [budgetItems, setBudgetItems] = useState<BackendBudgetItem[]>([])
    const [receivedScholarships, setReceivedScholarships] = useState<BackendScholarship[]>([])
    const [loading, setLoading] = useState<boolean>(true)
    const [error, setError] = useState<string>('')

    useEffect(() => {
        async function loadData() {
            try {
                const profile = await getProfile()
                if (!profile.favorite_program) {
                    setLoading(false)
                    return
                }
                setProgramId(profile.favorite_program.id)
                setProgramName(profile.favorite_program.title)

                const [budget, scholarships] = await Promise.all([
                    getBudget(profile.favorite_program.id),
                    getScholarships(profile.favorite_program.id),
                ])
                setBudgetItems(budget)
                setReceivedScholarships(scholarships.filter((s) => s.status === 'RECEIVED'))
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load budget.')
            } finally {
                setLoading(false)
            }
        }
        loadData()
    }, [])

    if (loading) return <div className="budget-page"><p>Loading budget...</p></div>

    if (!programId) {
        return (
            <div className="budget-page">
                <p className="empty-note">Select a program in the Programs List first.</p>
                <Link to="/programs" className="back-button">Select</Link>
            </div>
        )
    }

    if (error) {
        return (
            <div className="budget-page">
                <p className="auth-error">{error}</p>
                <Link to="/dashboard" className="back-button">← Dashboard</Link>
            </div>
        )
    }

    const budgetTotal = budgetItems.reduce((sum, item) => sum + Number(item.amount), 0)
    const receivedTotal = receivedScholarships.reduce((sum, s) => sum + Number(s.amount), 0)
    const outOfPocket = Math.max(budgetTotal - receivedTotal, 0)

    let cumulative = 0
    const slices = budgetItems.map((item, index) => {
        const amount = Number(item.amount)
        const color = CATEGORY_COLORS[item.label] ?? FALLBACK_COLORS[index % FALLBACK_COLORS.length]
        const start = budgetTotal === 0 ? 0 : (cumulative / budgetTotal) * 100
        cumulative += amount
        const end = budgetTotal === 0 ? 0 : (cumulative / budgetTotal) * 100
        return { label: item.label, amount, color, start, end }
    })

    const gradient = slices.map((s) => `${s.color} ${s.start}% ${s.end}%`).join(', ')

    return (
        <div className="budget-page">
            <h2 className="page-title">Budget Calculator</h2>
            <p className="program-subtitle">Estimate for {programName}</p>

            {budgetItems.length === 0 ? (
                <p className="empty-note">No budget breakdown has been entered for this program yet.</p>
            ) : (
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
                                    <li key={s.id}>{s.name} — ${Number(s.amount).toLocaleString()}</li>
                                ))}
                            </ul>
                        )}
                        <div className="summary-row out-of-pocket-row">
                            <span>Out of Pocket</span>
                            <span>${outOfPocket.toLocaleString()}</span>
                        </div>
                    </div>
                </div>
            )}

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}