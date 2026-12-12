import { Navigate, Route, Routes } from "react-router-dom"
import Layout from "./components/Layout"
import { useAuth } from "./hooks/useAuth"
import Dashboard from "./pages/Dashboard"
import Projects from "./pages/Projects"
import Datasets from "./pages/Datasets"
import Models from "./pages/Models"
import Evaluations from "./pages/Evaluations"
import Compare from "./pages/Compare"
import Analytics from "./pages/Analytics"
import Reports from "./pages/Reports"
import Settings from "./pages/Settings"
import Login from "./pages/Auth/Login"
import Register from "./pages/Auth/Register"

function RequireAuth({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route path="/" element={<Dashboard />} />
        <Route path="/projects" element={<Projects />} />
        <Route path="/datasets" element={<Datasets />} />
        <Route path="/models" element={<Models />} />
        <Route path="/evaluations" element={<Evaluations />} />
        <Route path="/compare" element={<Compare />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
