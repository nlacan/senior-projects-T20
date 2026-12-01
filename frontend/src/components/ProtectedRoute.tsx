/**
 * ProtectedRoute.tsx wraps pages that need a logged-in user. If the user is 
 * not logged in, it sends them to /login.
 */

import { Navigate, Outlet } from 'react-router'

export default function ProtectedRoute() {

    // checks if there is a token in localStorage, which means the user is logged in
    const isLoggedIn = Boolean(localStorage.getItem('token'))

    // if logged in, render the requested page (via Outlet), otherwise send them to /login
    // Navigate redirects browser to the url
    // the replace prop prevents the user from going back to the protected page with the back button
    return isLoggedIn ? <Outlet /> : <Navigate to="/login" replace />
}
