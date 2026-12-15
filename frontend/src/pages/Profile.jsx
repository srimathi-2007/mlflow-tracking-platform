import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { useToast } from '../hooks/useToast'

export default function Profile() {
  const { user, updateProfile } = useAuth()
  const { addToast } = useToast()
  const [fullName, setFullName] = useState(user?.full_name || '')
  const [role, setRole] = useState(user?.role || 'MLOps Engineer')
  const [saving, setSaving] = useState(false)

  if (!user) {
    return (
      <div className="card-surface p-8 max-w-md mx-auto text-center space-y-4">
        <h1 className="text-xl font-bold">Sign in to view your profile</h1>
        <p className="text-sm text-slate-500">
          Use the default account (admin@mlflowplatform.ai / Admin@123) or register a new user.
        </p>
        <Link
          to="/login"
          className="inline-block px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold"
        >
          Go to Sign In
        </Link>
      </div>
    )
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      await updateProfile({ full_name: fullName, role })
      addToast('Profile updated!', 'success')
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-6 max-w-xl">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">User Profile</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Manage your MLOps engineer profile information
        </p>
      </div>

      <form onSubmit={handleSave} className="card-surface p-6 space-y-4">
        <div>
          <label className="block text-xs font-medium text-slate-400 mb-1">Email</label>
          <input
            type="text"
            disabled
            value={user.email}
            className="w-full px-3.5 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 opacity-75"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-400 mb-1">Full Name</label>
          <input
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full px-3.5 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-400 mb-1">Role</label>
          <input
            type="text"
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="w-full px-3.5 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
          />
        </div>
        <button
          type="submit"
          disabled={saving}
          className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold disabled:opacity-50"
        >
          {saving ? 'Saving...' : 'Save Changes'}
        </button>
      </form>
    </div>
  )
}
