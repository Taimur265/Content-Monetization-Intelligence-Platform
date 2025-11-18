import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './hooks/useAuthStore'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Revenue from './pages/Revenue'
import Sponsorships from './pages/Sponsorships'
import Affiliates from './pages/Affiliates'
import Merchandise from './pages/Merchandise'
import Memberships from './pages/Memberships'
import Financial from './pages/Financial'
import Login from './pages/Login'
import Register from './pages/Register'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/" element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }>
          <Route index element={<Dashboard />} />
          <Route path="revenue" element={<Revenue />} />
          <Route path="sponsorships" element={<Sponsorships />} />
          <Route path="affiliates" element={<Affiliates />} />
          <Route path="merchandise" element={<Merchandise />} />
          <Route path="memberships" element={<Memberships />} />
          <Route path="financial" element={<Financial />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
