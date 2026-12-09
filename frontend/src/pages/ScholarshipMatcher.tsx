/**
 * ScholarshipMatcher.tsx shows scholarships for the user's selected program
 * (plus any standalone scholarships open to everyone), split into a Saved
 * section (with a status dropdown: Saved/Applied/Rejected/Received) and an
 * All section (with real Apply links + a Save button). Status is tracked
 * per-student on the backend, not in localStorage.
 */

import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import {
    getProfile,
    getScholarships,
    setScholarshipStatus,
    removeScholarshipStatus,
    type BackendScholarship,
    type ScholarshipStatus,
} from '../api'
import './ScholarshipMatcher.css'

const STATUS_OPTIONS: ScholarshipStatus[] = ['SAVED', 'APPLIED', 'REJECTED', 'RECEIVED']
const STATUS_LABELS: Record<ScholarshipStatus, string> = {
    SAVED: 'Saved',
    APPLIED: 'Applied',
    REJECTED: 'Rejected',
    RECEIVED: 'Received',
}

export default function ScholarshipMatcher() {
    const [programId, setProgramId] = useState<number | null>(null)
    const [programName, setProgramName] = useState<string>('')
    const [scholarships, setScholarships] = useState<BackendScholarship[]>([])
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

                const data = await getScholarships(profile.favorite_program.id)
                setScholarships(data)
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load scholarships.')
            } finally {
                setLoading(false)
            }
        }
        loadData()
    }, [])

    async function handleSave(id: number) {
        try {
            await setScholarshipStatus(id, 'SAVED')
            setScholarships((prev) => prev.map((s) => (s.id === id ? { ...s, status: 'SAVED' } : s)))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Could not save scholarship.')
        }
    }

    async function handleRemove(id: number) {
        try {
            await removeScholarshipStatus(id)
            setScholarships((prev) => prev.map((s) => (s.id === id ? { ...s, status: null } : s)))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Could not remove scholarship.')
        }
    }

    async function handleStatusChange(id: number, status: ScholarshipStatus) {
        try {
            await setScholarshipStatus(id, status)
            setScholarships((prev) => prev.map((s) => (s.id === id ? { ...s, status } : s)))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Could not update status.')
        }
    }

    function handleApply(scholarship: BackendScholarship) {
        if (scholarship.link) {
            window.open(scholarship.link, '_blank', 'noopener,noreferrer')
        } else {
            // no online application for this one, it's handled through a
            // department directly, so there's nothing to link to
            alert('This scholarship has no online application. Contact your department directly to apply.')
        }
    }

    if (loading) return <div className="scholarship-page"><p>Loading scholarships...</p></div>

    if (!programId) {
        return (
            <div className="scholarship-page">
                <p className="empty-note">Select a program in the Programs List first.</p>
                <Link to="/programs" className="back-button">Select</Link>
            </div>
        )
    }

    const savedScholarships = scholarships.filter((s) => s.status !== null)
    const availableScholarships = scholarships.filter((s) => s.status === null)

    return (
        <div className="scholarship-page">
            <h2 className="page-title">Scholarship Matcher</h2>
            <p className="program-subtitle">Matches for {programName}</p>
            {error && <p className="auth-error">{error}</p>}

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
                                    <p className="scholarship-meta">
                                        ${Number(s.amount).toLocaleString()}
                                        {s.deadline ? ` — Due ${s.deadline}` : ''}
                                    </p>
                                </div>
                                <div className="scholarship-actions">
                                    <select
                                        value={s.status ?? 'SAVED'}
                                        onChange={(e) => handleStatusChange(s.id, e.target.value as ScholarshipStatus)}
                                    >
                                        {STATUS_OPTIONS.map((opt) => (
                                            <option key={opt} value={opt}>{STATUS_LABELS[opt]}</option>
                                        ))}
                                    </select>
                                    <button className="remove-button" onClick={() => handleRemove(s.id)}>Remove</button>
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
                                    <p className="scholarship-meta">
                                        ${Number(s.amount).toLocaleString()}
                                        {s.deadline ? ` — Due ${s.deadline}` : ''}
                                    </p>
                                    {!s.link && <p className="scholarship-meta no-link-note">No online application — contact your department</p>}
                                </div>
                                <div className="scholarship-actions">
                                    <button className="apply-button" onClick={() => handleApply(s)}>
                                        {s.link ? 'Apply' : 'Details'}
                                    </button>
                                    <button className="save-button" onClick={() => handleSave(s.id)}>Save</button>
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