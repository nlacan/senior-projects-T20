/**
 * Home.tsx is the first (static) page the user sees when they visit the app. It 
 * contains links to register or log in.
 */

import { Link } from 'react-router'

export default function Home() {
    return (
        <div>
            <h1>Welcome to PackAbroad!</h1>
            <p>
                {/* Link swaps in whichever page matches "to" without a full reload */}
                <Link to="/register">Register</Link>
            </p>
            <p>
                <Link to="/login">Login</Link>
            </p>
        </div>
    )
}
