/**
 * App.tsx is the actual main component for the app. It defines the routes for the 
 * app and which components to render for each URL. It uses ProtectedRoute to 
 * protect certain routes from being accessed by users who are not logged in. 
 * It does not reload the page when navigating between routes. Instead it 
 * renders the new component in place of the old one.
 */

import { Navigate, Route, Routes } from 'react-router'
import ProtectedRoute from './components/ProtectedRoute'
import CreateProfile from './pages/CreateProfile'
import Dashboard from './pages/Dashboard'
import Home from './pages/Home'
import LoginUser from './pages/LoginUser'
import RegisterUser from './pages/RegisterUser'
import ProgramsList from './pages/ProgramsList'
import VisaPlanner from './pages/VisaPlanner'
import BookAppointment from './pages/BookAppointment'
import PackingList from './pages/PackingList'
import ScholarshipMatcher from './pages/ScholarshipMatcher'
import BudgetCalculator from './pages/BudgetCalculator'
import DiscussionBoard from './pages/DiscussionBoard'
import ExportSummary from './pages/ExportPDF'
import ComparePrograms from './pages/ComparePrograms'

export default function App() {
  return (
    <Routes>
      {/* anyone can see these, no login required */}
      <Route path="/" element={<Home />} />
      <Route path="/register" element={<RegisterUser />} />
      <Route path="/login" element={<LoginUser />} />

      {/* only logged-in users can see these (others are sent to /login) */}
      {/* the ProtectedRoute component checks if the user is logged in, and if not, redirects to /login */}
      <Route element={<ProtectedRoute />}>
        {/* child routes protected by ProtectedRoute */}
        <Route path="/create-profile" element={<CreateProfile />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/programs" element={<ProgramsList />} />
        <Route path="/visa-planner" element={<VisaPlanner />} />
        <Route path="/book-appointment" element={<BookAppointment />} />
        <Route path="/packing-list" element={<PackingList />} />
        <Route path="/scholarship-matcher" element={<ScholarshipMatcher />} />
        <Route path="/budget-calculator" element={<BudgetCalculator />} />
        <Route path="/discussion-board" element={<DiscussionBoard />} />
        <Route path="/export-summary" element={<ExportSummary />} />
        <Route path="/compare-programs" element={<ComparePrograms />} />
      </Route>

      {/* catcher for any other address goes back to the home page */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
