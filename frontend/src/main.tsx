/**
 * main.tsx is the entry point for the frontend React application.
 * It renders the App component inside a StrictMode and BrowserRouter, 
 * which enables routing in the app.
 */

import { StrictMode } from 'react'               // highlights problems in the app, not used in production
import { createRoot } from 'react-dom/client' 
import { BrowserRouter } from 'react-router'     // enables routing in the app, so we can use <Link> and <Route> components
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(    // render the app inside the root div in index.html
  // wrap the app in StrictMode and BrowserRouter so we can use routing and catch potential problems
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)