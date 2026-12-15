import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Notification from './components/common/Notification'
import ProtectedRoute from './components/common/ProtectedRoute'
import { AuthProvider } from './context/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import { ToastProvider } from './context/ToastContext'
import MainLayout from './layouts/MainLayout'
import Analytics from './pages/Analytics'
import Artifacts from './pages/Artifacts'
import CreateExperiment from './pages/CreateExperiment'
import Dashboard from './pages/Dashboard'
import Datasets from './pages/Datasets'
import ExperimentDetails from './pages/ExperimentDetails'
import Experiments from './pages/Experiments'
import Login from './pages/Login'
import ModelDetails from './pages/ModelDetails'
import ModelRegistry from './pages/ModelRegistry'
import Monitoring from './pages/Monitoring'
import NotFound from './pages/NotFound'
import Profile from './pages/Profile'
import Reports from './pages/Reports'
import RunComparison from './pages/RunComparison'
import RunDetailsPage from './pages/RunDetailsPage'
import Settings from './pages/Settings'

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route element={<ProtectedRoute />}>
                <Route element={<MainLayout />}>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/experiments" element={<Experiments />} />
                  <Route path="/experiments/create" element={<CreateExperiment />} />
                  <Route path="/experiments/:id" element={<ExperimentDetails />} />
                  <Route path="/runs/:runId" element={<RunDetailsPage />} />
                  <Route path="/compare" element={<RunComparison />} />
                  <Route path="/models" element={<ModelRegistry />} />
                  <Route path="/models/:name" element={<ModelDetails />} />
                  <Route path="/analytics" element={<Analytics />} />
                  <Route path="/datasets" element={<Datasets />} />
                  <Route path="/artifacts" element={<Artifacts />} />
                  <Route path="/monitoring" element={<Monitoring />} />
                  <Route path="/reports" element={<Reports />} />
                  <Route path="/settings" element={<Settings />} />
                  <Route path="/profile" element={<Profile />} />
                  <Route path="*" element={<NotFound />} />
                </Route>
              </Route>
            </Routes>
            <Notification />
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  )
}
