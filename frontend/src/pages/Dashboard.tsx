// Dashboard.tsx
import { useNavigate } from 'react-router'
import './Dashboard.css'

// placeholder data standing in for what the backend will eventually provide
const mockProfile = {
    selectedProgram: 'Not selected yet',
    selectedTerm: 'Not selected yet',
    upcomingMeetings: 'None scheduled',
    incompleteSections: ['Profile details', 'Program selection', 'Visa application'],
}

const daysUntilStudyAbroad = 0

export default function Dashboard() {
    const navigate = useNavigate()

    return (
        <div className="dashboard-page">
            <header className="dashboard-header">Hello User</header>

            <div className="dashboard-body">
                <div className="dashboard-left">
                    <div className="dashboard-grid">
                        <button className="dashboard-card" onClick={() => navigate('/programs')}>Programs</button>
                        <button className="dashboard-card" disabled>Visa Planner</button>
                        <button className="dashboard-card" disabled>Budget Calculator</button>
                        <button className="dashboard-card" disabled>Book Advisor Appointment</button>
                        <button className="dashboard-card" disabled>Scholarship Matcher</button>
                        <button className="dashboard-card" disabled>Packing Checklist</button>
                        <button className="dashboard-card" disabled>Discussion Board</button>
                        <button className="dashboard-card" disabled>Export Summary PDF</button>
                    </div>
                </div>

                <div className="dashboard-right">
                    <div className="dashboard-box counter-box">
                        <h3>Days Until Your Study Abroad</h3>
                        <div className="counter-number">{daysUntilStudyAbroad}</div>
                    </div>

                    <div className="dashboard-box profile-box">
                        <p>Selected Program: {mockProfile.selectedProgram}</p>
                        <p>Selected Term: {mockProfile.selectedTerm}</p>
                        <p>Upcoming Meetings: {mockProfile.upcomingMeetings}</p>
                        <p className="todo-label">TO DO:</p>
                        <ul>
                            {mockProfile.incompleteSections.map((item) => (
                                <li key={item}>{item}</li>
                            ))}
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    )
}