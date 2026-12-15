import { createContext, useContext, useEffect, useState } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('mlflow_user')
    const token = localStorage.getItem('mlflow_token')
    return saved && token ? JSON.parse(saved) : null
  })
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem('mlflow_token')))

  useEffect(() => {
    const token = localStorage.getItem('mlflow_token')
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }

    api
      .get('/auth/profile')
      .then((res) => {
        setUser(res.data)
        localStorage.setItem('mlflow_user', JSON.stringify(res.data))
      })
      .catch(() => {
        localStorage.removeItem('mlflow_token')
        localStorage.removeItem('mlflow_user')
        setUser(null)
      })
      .finally(() => setLoading(false))
  }, [])

  const login = async (email, password) => {
    const res = await api.post('/auth/login', { email, password })
    localStorage.setItem('mlflow_token', res.data.access_token)
    localStorage.setItem('mlflow_user', JSON.stringify(res.data.user))
    setUser(res.data.user)
    return res.data.user
  }

  const register = async (payload) => {
    const res = await api.post('/auth/register', payload)
    localStorage.setItem('mlflow_token', res.data.access_token)
    localStorage.setItem('mlflow_user', JSON.stringify(res.data.user))
    setUser(res.data.user)
    return res.data.user
  }

  const updateProfile = async (payload) => {
    const res = await api.put('/auth/profile', payload)
    localStorage.setItem('mlflow_user', JSON.stringify(res.data))
    setUser(res.data)
    return res.data
  }

  const logout = () => {
    localStorage.removeItem('mlflow_token')
    localStorage.removeItem('mlflow_user')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, updateProfile, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuthContext = () => useContext(AuthContext)
