/**
 * Dashboard.tsx is the main page for the user after logging in. Displays a
 * welcome message, a grid of feature buttons, and a profile summary that
 * reflects whatever program the user has actually selected.
 */

import { useNavigate } from 'react-router'
import { mockPrograms } from '../mockData'
import './Dashboard.css'

// placeholder data standing in for what the backend will eventually provide
// (to-do list padded out with extra items so you can actually see the right column scroll)
const mockProfile = {
    upcomingMeetings: 'None scheduled',
    incompleteSections: [
        'Profile details',
        'Program selection',
        'Visa application',
        'Budget review',
        'Scholarship applications',
        'Housing arrangements',
        'Flight booking',
        'Health insurance form',
        'Packing checklist',
        'Orientation sign-up',
    ],
}

const daysUntilStudyAbroad = 0

// pulls the first name out of whatever CreateProfile saved, falls back if nothing's there yet
function getFirstName(): string {
    const saved = localStorage.getItem('profile')
    if (!saved) return 'User'

    try {
        const profile = JSON.parse(saved)
        return profile.firstName || 'User'
    } catch {
        return 'User'
    }
}

// looks up the real selected program (set in ProgramsList), or null if nothing's picked yet
function getSelectedProgramInfo(): { name: string; term: string } | null {
    const selectedId = localStorage.getItem('selected_program')
    const program = mockPrograms.find((p) => p.id === selectedId)
    return program ? { name: program.name, term: program.term } : null
}

export default function Dashboard() {
    const navigate = useNavigate()
    const firstName = getFirstName()
    const selectedProgramInfo = getSelectedProgramInfo()

    function goToFeature(path: string) {
        const selectedId = localStorage.getItem('selected_program')
        if (!selectedId) {
            alert('Select a program to view this.')
            return
        }
        navigate(path)
    }

    function handleLogout() {
        localStorage.removeItem('token')
        localStorage.removeItem('refresh')
        navigate('/')
    }

    return (
        <div className="dashboard-page">
            <header className="dashboard-header">
                <span className="header-spacer" />
                <span className="header-title">Welcome Back, {firstName}</span>
                <button className="logout-button" onClick={handleLogout}>Logout</button>
            </header>

            <div className="dashboard-body">
                <div className="dashboard-left">
                    <div className="dashboard-left-box">
                        <div className="box-header-bar">What would you like to do?</div>
                        <div className="dashboard-grid-area">
                            <div className="dashboard-grid">
                                <button className="dashboard-card" onClick={() => navigate('/programs')}>Programs</button>
                                <button className="dashboard-card" onClick={() => navigate('/visa-planner')}>Visa Planner</button>
                                <button className="dashboard-card" onClick={() => navigate('/budget-calculator')}>Budget Calculator</button>
                                <button className="dashboard-card" onClick={() => navigate('/book-appointment')}>Book Advisor Appointment</button>
                                <button className="dashboard-card" onClick={() => navigate('/scholarship-matcher')}>Scholarship Matcher</button>
                                <button className="dashboard-card" onClick={() => navigate('/packing-list')}>Packing Checklist</button>
                                <button className="dashboard-card" onClick={() => navigate('/discussion-board')}>Discussion Board</button>
                                <button className="dashboard-card" onClick={() => navigate('/export-summary')}>Export Summary PDF</button>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="dashboard-right">
                    <div className="dashboard-stack">
                        <div className="dashboard-box">
                            <div className="box-header-bar">Days Until Your Study Abroad</div>
                            <div className="counter-number">{daysUntilStudyAbroad}</div>
                        </div>

                        <div className="dashboard-box">
                            <div className="box-header-bar">Program and Term</div>
                            {selectedProgramInfo ? (
                                <>
                                    <p>{selectedProgramInfo.name}</p>
                                    <p>{selectedProgramInfo.term}</p>
                                </>
                            ) : (
                                <p>Not selected yet</p>
                            )}
                        </div>

                        <div className="dashboard-box">
                            <div className="box-header-bar">Upcoming Meetings</div>
                            <p>{mockProfile.upcomingMeetings}</p>
                        </div>

                        <div className="dashboard-box">
                            <div className="box-header-bar">To Do</div>
                            <ul>
                                {mockProfile.incompleteSections.map((item) => (
                                    <li key={item}>{item}</li>
                                ))}
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}