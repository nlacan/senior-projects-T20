/**
 * Dashboard.tsx is the main page for the user after logging in. Displays a
 * welcome message, a grid of feature buttons, and a profile summary that
 * reflects whatever program the user has actually selected.
 */

import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router'
import { clearTokens, getProfile, type StudentProfileResponse } from '../api'
import './Dashboard.css'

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

export default function Dashboard() {
    const navigate = useNavigate()
    const [profile, setProfile] = useState<StudentProfileResponse | null>(null)

    useEffect(() => {
        getProfile()
            .then((data) => setProfile(data))
            .catch(() => {
                // If user hasn't created a profile yet, leave profile as null
            })
    }, [])

    const firstName = profile?.first_name || 'User'
    const selectedProgram = profile?.favorite_program ?? null

    function handleLogout() {
        clearTokens()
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
                                <button className="dashboard-card" onClick={() => window.location.assign("http://127.0.0.1:8000/programs/compare-page")}>Compare Programs</button>
                                <button className="dashboard-card" onClick={() => window.location.assign("http://127.0.0.1:8000/medical/planner")}>Medical Planner</button>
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
                            {selectedProgram ? (
                                <>
                                    <p>{selectedProgram.title}</p>
                                    <p>{selectedProgram.term}</p>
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
