import { Link } from 'react-router'
import './VisaPlanner.css'

export default function VisaPlanner() {
     return (
        <div className="visa-planner-page">
            <header className="visa-top-bar">
                <Link to="/dashboard" className="header-back-btn">
                    ← Dashboard
                </Link>
                <span>Hello User</span>
                <div className="header-spacer" />
            </header>
             <p className="visa-description">
               Welcome to the Visa Planner! Here you can find information about visa requirements for different countries.
               Use the filters to narrow down your search based on your destination and other criteria.
            </p>
            <a 
                href="https://www.studyinjapan.go.jp/en/planning/immigration-procedures/"
                target="_blank"
                rel="noopener noreferrer"
                className="visa-planner-button"
                >
                    Visa Planner
            </a>
        </div>
    )
}