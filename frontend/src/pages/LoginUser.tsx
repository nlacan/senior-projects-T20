/**
 * LoginUser.tsx is the login form. Credential checks happen entirely inside
 * login(), so this component just reacts to success or failure.
 */

import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router'
import { login, saveTokens } from '../api'
import './AuthForm.css'

export default function LoginUser() {
    const navigate = useNavigate()
    const [email, setEmail] = useState<string>('')
    const [password, setPassword] = useState<string>('')
    const [error, setError] = useState<string>('')

    async function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault()
        setError('')

        try {
            // checks the email/password and throws if they don't match
            const tokens = await login(email, password)
            saveTokens(tokens)
            navigate('/dashboard')
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Something went wrong.')
        }
    }

    return (
        <div className="auth-page">
            <div className="auth-card">
                <h2>Log in</h2>
                <form onSubmit={handleSubmit}>
                    <div className="auth-field">
                        <input
                            type="email"
                            placeholder="Email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>
                    <div className="auth-field">
                        <input
                            type="password"
                            placeholder="Password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    {error && <p className="auth-error">{error}</p>}
                    <button type="submit" className="auth-button">Log in</button>
                </form>
                <p className="auth-footer">
                    Need an account? <Link to="/register">Register</Link>
                </p>
            </div>
        </div>
    )
}