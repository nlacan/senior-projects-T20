/**
 * CreateProfile.tsx collects basic profile info after registration. On
 * submit, saves it to localStorage (mocked) and
 * redirects to /dashboard.
 */

import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router'
import './AuthForm.css'

export default function CreateProfile() {
    const navigate = useNavigate()
    const [firstName, setFirstName] = useState<string>('')
    const [lastName, setLastName] = useState<string>('')
    const [dob, setDob] = useState<string>('')
    const [major, setMajor] = useState<string>('')
    const [gpa, setGpa] = useState<string>('')
    const [homeCountry, setHomeCountry] = useState<string>('')

    function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault()

        // mocked — just stash it locally for now, no real backend call yet
        localStorage.setItem('profile', JSON.stringify({
            firstName, lastName, dob, major, gpa, homeCountry,
        }))

        navigate('/dashboard')
    }

    return (
        <div className="auth-page">
            <div className="auth-card">
                <h2>Create Your Profile</h2>
                <form onSubmit={handleSubmit}>
                    <div className="auth-field">
                        <input
                            type="text"
                            placeholder="First Name"
                            value={firstName}
                            onChange={(e) => setFirstName(e.target.value)}
                            required
                        />
                    </div>
                    <div className="auth-field">
                        <input
                            type="text"
                            placeholder="Last Name"
                            value={lastName}
                            onChange={(e) => setLastName(e.target.value)}
                            required
                        />
                    </div>
                    <div className="auth-field">
                        <input
                            type="date"
                            value={dob}
                            onChange={(e) => setDob(e.target.value)}
                            required
                        />
                    </div>
                    <div className="auth-field">
                        <input
                            type="text"
                            placeholder="Major"
                            value={major}
                            onChange={(e) => setMajor(e.target.value)}
                            required
                        />
                    </div>
                    <div className="auth-field">
                        <input
                            type="number"
                            step="0.1"
                            placeholder="GPA"
                            value={gpa}
                            onChange={(e) => setGpa(e.target.value)}
                        />
                    </div>
                    <div className="auth-field">
                        <input
                            type="text"
                            placeholder="Home Country"
                            value={homeCountry}
                            onChange={(e) => setHomeCountry(e.target.value)}
                        />
                    </div>
                    <button type="submit" className="auth-button">Continue to Dashboard</button>
                </form>
            </div>
        </div>
    )
}
