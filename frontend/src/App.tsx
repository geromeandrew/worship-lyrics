import { Navigate, Route, Routes } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Songs from './pages/Songs'
import Lineups from './pages/Lineups'
import Login from './pages/Login'
import Register from './pages/Register'
import { AuthProvider, useAuth } from './components/AuthContext'
import Layout from './components/Layout'

function PrivateRoute({ children }: { children: JSX.Element }) {
  const { token } = useAuth()
  if (!token) return <Navigate to="/login" replace />
  return children
}

export default function App() {
  return (
    <AuthProvider>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route
            path="/dashboard"
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            }
          />
          <Route
            path="/songs"
            element={
              <PrivateRoute>
                <Songs />
              </PrivateRoute>
            }
          />
          <Route
            path="/lineups"
            element={
              <PrivateRoute>
                <Lineups />
              </PrivateRoute>
            }
          />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
        </Routes>
      </Layout>
    </AuthProvider>
  )
}
