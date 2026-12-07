import { Link } from 'react-router'
import { mockPrograms } from '../mockData'
import './ExportPDF.css'

interface UserProfile {
    firstName: string
    lastName: string
    dob: string
    major: string
    gpa: string
    homeCountry: string
}

interface PackingItem {
    id: number
    name: string
    checked: boolean
}

interface PackingSection {
    id: string
    title: string
    items: PackingItem[]
}

type ScholarshipStatus = 'Applied' | 'Rejected' | 'Received'
type SavedScholarships = Record<string, ScholarshipStatus>

function loadProfile(): UserProfile | null {
    const saved = localStorage.getItem('profile')
    if (!saved) return null
    try {
        return JSON.parse(saved)
    } catch {
        return null
    }
}

function loadSavedScholarships(): SavedScholarships {
    const stored = localStorage.getItem('saved_scholarships')
    if (!stored) return {}
    try {
        return JSON.parse(stored)
    } catch {
        return {}
    }
}

function loadPackingSections(programId: string | null): PackingSection[] {
    const storageKey = programId
        ? `packing_list_sections_${programId}`
        : 'packing_list_sections_default'
    const stored = localStorage.getItem(storageKey)
    if (!stored) return []
    try {
        return JSON.parse(stored)
    } catch {
        return []
    }
}

export default function ExportSummary() {
    const profile = loadProfile()

    const selectedId = localStorage.getItem('selected_program')
    const selectedProgram = mockPrograms.find((p) => p.id === selectedId) ?? null

    const wishlistRaw = localStorage.getItem('wishlist_programs')
    const wishlistIds: string[] = wishlistRaw ? JSON.parse(wishlistRaw) : []
    const wishlistedPrograms = mockPrograms.filter(
        (p) => wishlistIds.includes(p.id) && p.id !== selectedId
    )

    const savedScholarships = loadSavedScholarships()
    const programScholarships = selectedProgram ? selectedProgram.scholarships : []
    const trackedScholarships = programScholarships.filter((s) => savedScholarships[s.id])
    const receivedScholarships = programScholarships.filter(
        (s) => savedScholarships[s.id] === 'Received'
    )

    const budgetTotal = selectedProgram
        ? selectedProgram.budget.reduce((sum, item) => sum + item.amount, 0)
        : 0
    const receivedTotal = receivedScholarships.reduce((sum, s) => sum + s.amount, 0)
    const outOfPocket = Math.max(budgetTotal - receivedTotal, 0)

    const packingSections = loadPackingSections(selectedId)
    const totalPackingItems = packingSections.reduce((sum, sec) => sum + sec.items.length, 0)
    const packedItemsCount = packingSections.reduce(
        (sum, sec) => sum + sec.items.filter((i) => i.checked).length,
        0
    )

    const todayFormatted = new Date().toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
    })

    function handlePrintPDF() {
        window.print()
    }

    return (
        <div className="export-page">
            {/* Screen-only Top Bar */}
            <header className="export-top-bar no-print">
                <Link to="/dashboard" className="header-back-btn">
                    ← Dashboard
                </Link>
                <span>Export Study Abroad Summary</span>
                <button type="button" className="print-pdf-btn" onClick={handlePrintPDF}>
                    Save / Print PDF
                </button>
            </header>

            {/* Printable Document Sheet */}
            <main className="summary-sheet">
                {/* Document Header */}
                <div className="doc-header">
                    <div>
                        <h1 className="doc-title">Study Abroad Summary Report</h1>
                        <p className="doc-subtitle">Prepared for {profile ? `${profile.firstName} ${profile.lastName}` : 'Student'}</p>
                    </div>
                    <div className="doc-meta">
                        <span>Generated on</span>
                        <strong>{todayFormatted}</strong>
                    </div>
                </div>

                {/* 1. Student Profile */}
                <section className="doc-section">
                    <h2 className="doc-section-title">1. Student Profile</h2>
                    {profile ? (
                        <div className="info-grid">
                            <div className="info-item">
                                <span className="info-label">Full Name</span>
                                <span className="info-value">{profile.firstName} {profile.lastName}</span>
                            </div>
                            <div className="info-item">
                                <span className="info-label">Date of Birth</span>
                                <span className="info-value">{profile.dob || 'Not provided'}</span>
                            </div>
                            <div className="info-item">
                                <span className="info-label">Major</span>
                                <span className="info-value">{profile.major || 'Not provided'}</span>
                            </div>
                            <div className="info-item">
                                <span className="info-label">GPA</span>
                                <span className="info-value">{profile.gpa || 'Not provided'}</span>
                            </div>
                            <div className="info-item">
                                <span className="info-label">Home Country</span>
                                <span className="info-value">{profile.homeCountry || 'Not provided'}</span>
                            </div>
                        </div>
                    ) : (
                        <p className="doc-empty">No profile details saved yet.</p>
                    )}
                </section>

                {/* 2. Selected & Wishlisted Programs */}
                <section className="doc-section">
                    <h2 className="doc-section-title">2. Program Selection</h2>
                    {selectedProgram ? (
                        <div className="selected-program-banner">
                            <div>
                                <span className="badge-planned">Selected Program</span>
                                <h3>{selectedProgram.name}</h3>
                                <p>{selectedProgram.country} — {selectedProgram.term}</p>
                            </div>
                            <div className="program-cost-highlight">
                                <span>Base Program Cost</span>
                                <strong>${selectedProgram.cost.toLocaleString()}</strong>
                            </div>
                        </div>
                    ) : (
                        <p className="doc-empty">No primary program selected yet.</p>
                    )}

                    {wishlistedPrograms.length > 0 && (
                        <div className="wishlist-summary">
                            <h4>Wishlisted Alternatives</h4>
                            <ul>
                                {wishlistedPrograms.map((p) => (
                                    <li key={p.id}>
                                        <strong>{p.name}</strong> ({p.country}, {p.term}) — ${p.cost.toLocaleString()}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </section>

                {/* 3. Budget & Financial Summary */}
                <section className="doc-section">
                    <h2 className="doc-section-title">3. Budget & Financial Estimate</h2>
                    {selectedProgram ? (
                        <div className="finance-two-col">
                            <table className="doc-table">
                                <thead>
                                    <tr>
                                        <th>Expense Category</th>
                                        <th className="text-right">Estimated Amount</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {selectedProgram.budget.map((item) => (
                                        <tr key={item.label}>
                                            <td>{item.label}</td>
                                            <td className="text-right">${item.amount.toLocaleString()}</td>
                                        </tr>
                                    ))}
                                    <tr className="table-total-row">
                                        <td>Total Estimated Cost</td>
                                        <td className="text-right">${budgetTotal.toLocaleString()}</td>
                                    </tr>
                                </tbody>
                            </table>

                            <div className="net-cost-card">
                                <div className="net-row">
                                    <span>Gross Estimated Cost</span>
                                    <span>${budgetTotal.toLocaleString()}</span>
                                </div>
                                <div className="net-row discount">
                                    <span>Scholarships Received</span>
                                    <span>− ${receivedTotal.toLocaleString()}</span>
                                </div>
                                <div className="net-row final">
                                    <span>Net Out-of-Pocket</span>
                                    <span>${outOfPocket.toLocaleString()}</span>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <p className="doc-empty">Select a program to generate a budget breakdown.</p>
                    )}
                </section>

                {/* 4. Scholarships */}
                <section className="doc-section">
                    <h2 className="doc-section-title">4. Tracked Scholarships</h2>
                    {trackedScholarships.length > 0 ? (
                        <table className="doc-table">
                            <thead>
                                <tr>
                                    <th>Scholarship Name</th>
                                    <th>Status</th>
                                    <th className="text-right">Award Amount</th>
                                </tr>
                            </thead>
                            <tbody>
                                {trackedScholarships.map((s) => (
                                    <tr key={s.id}>
                                        <td>{s.name}</td>
                                        <td>
                                            <span className={`status-pill status-${savedScholarships[s.id].toLowerCase()}`}>
                                                {savedScholarships[s.id]}
                                            </span>
                                        </td>
                                        <td className="text-right">${s.amount.toLocaleString()}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p className="doc-empty">No scholarships saved or tracked for the selected program.</p>
                    )}
                </section>

                {/* 5. Packing Checklist Progress */}
                <section className="doc-section">
                    <div className="doc-section-header-row">
                        <h2 className="doc-section-title">5. Packing Checklist</h2>
                        {totalPackingItems > 0 && (
                            <span className="packing-progress-tag">
                                {packedItemsCount} / {totalPackingItems} Packed
                            </span>
                        )}
                    </div>

                    {packingSections.length > 0 ? (
                        <div className="packing-summary-grid">
                            {packingSections.map((sec) => (
                                <div key={sec.id} className="packing-summary-col">
                                    <h4>{sec.title}</h4>
                                    {sec.items.length === 0 ? (
                                        <p className="doc-empty-small">No items</p>
                                    ) : (
                                        <ul>
                                            {sec.items.map((item) => (
                                                <li key={item.id} className={item.checked ? 'item-packed' : ''}>
                                                    <span className="check-symbol">{item.checked ? '☑' : '☐'}</span>
                                                    <span>{item.name}</span>
                                                </li>
                                            ))}
                                        </ul>
                                    )}
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="doc-empty">Open the Packing Checklist page to initialize your items.</p>
                    )}
                </section>

                {/* 6. Next Steps & Immigration Reminder */}
                <section className="doc-section">
                    <h2 className="doc-section-title">6. Pre-Departure Action Items</h2>
                    <ul className="action-list">
                        <li>
                            <strong>Visa & Immigration:</strong>{' '}
                            {selectedProgram?.country === 'Japan'
                                ? 'Coordinate with host university for Certificate of Eligibility (COE), submit Student Visa application at Japanese consulate, and register residence card within 14 days of arrival.'
                                : selectedProgram
                                ? `Verify student visa requirements and entry documentation for ${selectedProgram.country}.`
                                : 'Select a destination country to review visa steps.'}
                        </li>
                        <li>
                            <strong>Advisor Appointment:</strong> Confirm academic credit transfer and pre-departure clearance with your study abroad advisor.
                        </li>
                    </ul>
                </section>
            </main>
        </div>
    )
}
