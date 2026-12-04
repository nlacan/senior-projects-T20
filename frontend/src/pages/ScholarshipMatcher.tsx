/**
 * ScholarshipMatcher.tsx shows scholarships for the user's selected program,
 * split into a Saved section (with a status dropdown) and an All section
 * (with fake Apply + Save buttons). Saving moves a scholarship out of the
 * All section and into Saved, same move-not-copy pattern as ProgramsList.
 */

import { useState } from 'react'
import { Link } from 'react-router'
import { mockPrograms, type Scholarship } from '../mockData'
import './ScholarshipMatcher.css'

type ScholarshipStatus = 'Applied' | 'Rejected' | 'Received'
type SavedScholarships = Record<string, ScholarshipStatus>

function getSelectedProgram() {
    const selectedId = localStorage.getItem('selected_program')
    return mockPrograms.find((p) => p.id === selectedId) ?? null
}

export default function ScholarshipMatcher() {
    const program = getSelectedProgram()

    const [saved, setSaved] = useState<SavedScholarships>(() => {
        const stored = localStorage.getItem('saved_scholarships')
        return stored ? JSON.parse(stored) : {}
    })

    if (!program) {
        return (
            <div className="scholarship-page">
                <p className="empty-note">Select a program in the Programs List to be matched for scholarships.</p>
                <Link to="/dashboard" className="back-button">← Dashboard</Link>
            </div>
        )
    }

    function persist(updated: SavedScholarships) {
        setSaved(updated)
        localStorage.setItem('saved_scholarships', JSON.stringify(updated))
    }

    function saveScholarship(id: string) {
        persist({ ...saved, [id]: 'Applied' })
    }

    function removeScholarship(id: string) {
        const updated = { ...saved }
        delete updated[id]
        persist(updated)
    }

    function updateStatus(id: string, status: ScholarshipStatus) {
        persist({ ...saved, [id]: status })
    }

    function handleApply(scholarship: Scholarship) {
        alert(`Applying to ${scholarship.name}... (placeholder)`)
    }

    const programScholarships = program.scholarships
    const savedScholarships = programScholarships.filter((s) => saved[s.id])
    const availableScholarships = programScholarships.filter((s) => !saved[s.id])

    return (
        <div className="scholarship-page">
            <h2 className="page-title">Scholarship Matcher</h2>
            <p className="program-subtitle">Matches for {program.name}</p>

            <div className="section-box">
                <div className="section-header-bar">Saved Scholarships</div>
                <div className="scholarship-list">
                    {savedScholarships.length === 0 ? (
                        <p className="empty-note">No saved scholarships yet.</p>
                    ) : (
                        savedScholarships.map((s) => (
                            <div className="scholarship-card" key={s.id}>
                                <div className="scholarship-info">
                                    <h3>{s.name}</h3>
                                    <p className="scholarship-description">{s.description}</p>
                                    <p className="scholarship-meta">${s.amount.toLocaleString()} — Due {s.deadline}</p>
                                </div>
                                <div className="scholarship-actions">
                                    <select
                                        value={saved[s.id]}
                                        onChange={(e) => updateStatus(s.id, e.target.value as ScholarshipStatus)}
                                    >
                                        <option value="Applied">Applied</option>
                                        <option value="Rejected">Rejected</option>
                                        <option value="Received">Received</option>
                                    </select>
                                    <button className="remove-button" onClick={() => removeScholarship(s.id)}>Remove</button>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            <div className="section-box">
                <div className="section-header-bar">All Scholarships</div>
                <div className="scholarship-list">
                    {availableScholarships.length === 0 ? (
                        <p className="empty-note">You've saved every scholarship for this program!</p>
                    ) : (
                        availableScholarships.map((s) => (
                            <div className="scholarship-card" key={s.id}>
                                <div className="scholarship-info">
                                    <h3>{s.name}</h3>
                                    <p className="scholarship-description">{s.description}</p>
                                    <p className="scholarship-meta">${s.amount.toLocaleString()} — Due {s.deadline}</p>
                                </div>
                                <div className="scholarship-actions">
                                    <button className="apply-button" onClick={() => handleApply(s)}>Apply</button>
                                    <button className="save-button" onClick={() => saveScholarship(s.id)}>Save</button>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}