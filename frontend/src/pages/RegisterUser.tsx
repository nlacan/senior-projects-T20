/**
 * RegisterUser.tsx is the registration form. On success, it logs the new
 * user in right away and sends them to /create-profile.
 */

import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router'
import { login, register, saveTokens } from '../api'

export default function RegisterUser() {
    const navigate = useNavigate()
    const [email, setEmail] = useState<string>('')
    const [password, setPassword] = useState<string>('')
    const [error, setError] = useState<string>('')

    async function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault()
        setError('')

        // checks password length before calling the api at all
        if (password.length < 8) {
            setError('Password must be at least 8 characters.')
            return
        }

        try {
            // creates the account, throws if the email is already taken
            await register(email, password)

            // logs in right after registering so the user doesn't type credentials twice
            const tokens = await login(email, password)
            saveTokens(tokens)
            navigate('/create-profile')
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Something went wrong.')
        }
    }

    return (
        <form onSubmit={handleSubmit}>
            <h2>Register</h2>
            <p>
                <input
                    type="email"
                    placeholder="Email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                />
            </p>
            <p>
                <input
                    type="password"
                    placeholder="Password (at least 8 characters)"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                />
            </p>
            {error && <p style={{ color: 'crimson' }}>{error}</p>}
            <button type="submit">Register</button>
            <p>
                Already have an account? <Link to="/login">Log in</Link>
            </p>
        </form>
    )
}