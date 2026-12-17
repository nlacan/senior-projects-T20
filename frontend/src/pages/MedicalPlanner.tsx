import { Link } from 'react-router'
import './BookAppointment.css'

export default function MedicalPlanner() {
    return (
        <div className="book-appointment-page">
            <header className="book-appointment-top-bar">
                <Link to="/dashboard" className="header-back-btn">
                    ← Dashboard
                </Link>
                <span>Hello User</span>
                <div className="header-spacer" />
            </header>
             <p className="book-appointment-description">
               Welcome to the Medical Planner
            </p>
             <a
                href="http://127.0.0.1:8000/medical/planner"
                className="book-appointment-button"
            >
                View Medical Planner
            </a>
        </div>
    )
}