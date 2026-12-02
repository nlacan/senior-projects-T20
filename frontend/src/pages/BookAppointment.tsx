import { Link } from 'react-router'
import './BookAppointment.css'

export default function BookAppointment() {
    return (
        <div className="book-appointment-page">
            <h2 className="book-appointment-header">Book Appointment</h2>
            <p className="book-appointment-description">
               Welcome to the Book Appointment! Here you can find information about booking appointments for different services.
               Use the filters to narrow down your search based on your destination and other criteria.
            </p>
            <a 
                href="https://www.unr.edu/oiss"
                target="_blank"
                rel="noopener noreferrer"
                className="book-appointment-button"
                >
                    Book Appointment
            </a>
            <Link to="/dashboard" className="back-link">
                Back to dashboard
            </Link>
        </div>
    )
}