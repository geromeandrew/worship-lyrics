import React, { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

interface AuthContextType {
  token: string | null
  login: (token: string) => void
  logout: () => void
}

const AuthContext = createContext<AuthContextType>({ token: null, login: () => {}, logout: () => {} })

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('token'))
  const navigate = useNavigate()

  const login = (t: string) => {
    setToken(t)
    localStorage.setItem('token', t)
    navigate('/dashboard')
  }
  const logout = () => {
    setToken(null)
    localStorage.removeItem('token')
    navigate('/login')
  }

  const value = useMemo(() => ({ token, login, logout }), [token])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
