import { useState } from "react"
import { Link, Navigate, useNavigate } from "react-router-dom"
import { Button, ErrorBanner, Field, Input, useToast } from "@/components/ui"
import { useAuth } from "@/hooks/useAuth"
import { api } from "@/services/api"

const demoAccounts = [
  { label: "Admin", email: "admin@modelpulse.ai", password: "admin123" },
  { label: "Annotator", email: "annotator@modelpulse.ai", password: "annotator123" },
  { label: "Viewer", email: "viewer@modelpulse.ai", password: "viewer123" },
]

export default function Login() {
  const { login, isAuthenticated } = useAuth()
  const { toast } = useToast()
  const navigate = useNavigate()
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  if (isAuthenticated) return <Navigate to="/" replace />

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setLoading(true)
    try {
      const data = await api.auth.login({ email, password })
      login(data.access_token, data.user)
      toast(`Welcome back, ${data.user.full_name || data.user.email}!`, "success")
      navigate("/")
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="mb-8 text-center">
          <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/15 text-3xl text-primary">
            ⚡
          </div>
          <h1 className="text-3xl font-bold text-white">ModelPulse Intelligence</h1>
          <p className="mt-1 text-sm text-muted">AI Model Evaluation & Benchmarking</p>
        </div>

        <form onSubmit={submit} className="card space-y-4">
          <h2 className="text-lg font-semibold text-white">Sign in</h2>
          {error && <ErrorBanner message={error} />}

          <Field label="Email">
            <Input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              autoComplete="email"
              required
            />
          </Field>

          <Field label="Password">
            <Input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              autoComplete="current-password"
              required
            />
          </Field>

          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? "Signing in..." : "Sign in"}
          </Button>

          <p className="text-center text-sm text-muted">
            No account?{" "}
            <Link to="/register" className="font-medium text-primary hover:underline">
              Create one
            </Link>
          </p>
        </form>

        <div className="mt-4 rounded-xl border border-border/70 bg-panel/40 p-4">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">
            Demo accounts
          </p>
          <div className="grid gap-2 sm:grid-cols-3">
            {demoAccounts.map((account) => (
              <button
                key={account.email}
                type="button"
                className="rounded-lg border border-border px-3 py-2 text-left text-xs text-muted transition hover:border-primary/60 hover:text-white"
                onClick={() => {
                  setEmail(account.email)
                  setPassword(account.password)
                }}
              >
                <span className="block font-semibold text-white">{account.label}</span>
                <span className="block truncate">{account.email}</span>
              </button>
            ))}
          </div>
          <p className="mt-2 text-[11px] text-muted">
            Passwords: admin123 / annotator123 / viewer123
          </p>
        </div>
      </div>
    </div>
  )
}
