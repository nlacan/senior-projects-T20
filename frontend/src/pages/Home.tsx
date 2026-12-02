/**
 * Home.tsx is the landing page. Just links to register and login, with no
 * state or logic of its own.
 */

import { Link } from 'react-router'
import './Home.css'

export default function Home() {
    return (
        // simply render a welcome message and links to register and login
        <div className="home-page">
            <div className="home-card">
                <h1>Welcome to PackAbroad!</h1>
                <div className="home-links">
                    {/* link swaps in whichever page matches "to" without a full reload */}
                    <Link to="/register" className="home-button">Register</Link>
                    <Link to="/login" className="home-button home-button-secondary">Login</Link>
                </div>
            </div>
        </div>
    )
}