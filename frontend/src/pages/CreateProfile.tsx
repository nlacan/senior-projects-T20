/**
 * CreateProfile.tsx collects basic profile info after registration. On
 * submit, saves it via the API and redirects to /dashboard.
 */

import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router'
import { createProfile, updateProfile } from '../api'
import './AuthForm.css'

export default function CreateProfile() {
    const navigate = useNavigate()
    const [firstName, setFirstName] = useState<string>('')
    const [lastName, setLastName] = useState<string>('')
    const [dob, setDob] = useState<string>('')
    const [major, setMajor] = useState<string>('')
    const [gpa, setGpa] = useState<string>('')
    const [homeCountry, setHomeCountry] = useState<string>('')
    const [error, setError] = useState<string>('')
    const [loading, setLoading] = useState<boolean>(false)

    async function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            const payload = {
                first_name: firstName,
                last_name: lastName,
                major,
                preferences: {
                    dob,
                    gpa: gpa ? Number(gpa) : null,
                    home_country: homeCountry,
                },
            }

            try {
                await createProfile(payload)
            } catch {
                await updateProfile(payload)
            }

            navigate('/dashboard')
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to save profile')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="auth-page">
            <div className="auth-card">
                <h2>Create Your Profile</h2>
                {error && <p className="auth-error">{error}</p>}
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
                    <button type="submit" className="auth-button" disabled={loading}>
                        {loading ? 'Saving...' : 'Continue to Dashboard'}
                    </button>
                </form>
            </div>
        </div>
    )
}
