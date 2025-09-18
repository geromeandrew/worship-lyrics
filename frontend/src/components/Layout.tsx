import { Link, NavLink } from 'react-router-dom'
import { useAuth } from './AuthContext'

export default function Layout({ children }: { children: React.ReactNode }) {
  const { token, logout } = useAuth()
  return (
    <div className="min-h-screen">
      <nav className="bg-white border-b border-gray-200">
        <div className="container flex items-center justify-between h-14">
          <Link to="/" className="font-semibold text-lg">Worship Lyrics</Link>
          <div className="flex items-center gap-4">
            {token && (
              <>
                <NavLink to="/dashboard" className={({isActive}) => `px-3 py-2 rounded ${isActive ? 'text-primary font-medium' : 'text-gray-600'}`}>Dashboard</NavLink>
                <NavLink to="/songs" className={({isActive}) => `px-3 py-2 rounded ${isActive ? 'text-primary font-medium' : 'text-gray-600'}`}>Songs</NavLink>
                <NavLink to="/lineups" className={({isActive}) => `px-3 py-2 rounded ${isActive ? 'text-primary font-medium' : 'text-gray-600'}`}>Lineups</NavLink>
                <button className="text-red-500 ml-2" onClick={logout}>Logout</button>
              </>
            )}
            {!token && (
              <>
                <NavLink to="/login" className={({isActive}) => `px-3 py-2 rounded ${isActive ? 'text-primary font-medium' : 'text-gray-600'}`}>Login</NavLink>
                <NavLink to="/register" className={({isActive}) => `px-3 py-2 rounded ${isActive ? 'text-primary font-medium' : 'text-gray-600'}`}>Register</NavLink>
              </>
            )}
          </div>
        </div>
      </nav>
      <main className="container py-6">{children}</main>
    </div>
  )
}
