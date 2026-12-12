import { useNavigate } from "react-router-dom"
import { Badge, Button, Card, ErrorBanner, PageHeader, Spinner } from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { useAuth } from "@/hooks/useAuth"
import { api } from "@/services/api"

export default function Settings() {
  const { logout, updateUser } = useAuth()
  const navigate = useNavigate()
  const me = useAsync(() => api.auth.me())

  const handleRefresh = async () => {
    try {
      const user = await api.auth.me()
      updateUser(user)
      me.reload()
    } catch {
      /* handled by useAsync */
    }
  }

  const handleLogout = () => {
    logout()
    navigate("/login")
  }

  return (
    <div>
      <PageHeader title="Settings" subtitle="Account and workspace configuration" />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-semibold text-white">Profile</h2>
          {me.loading ? (
            <Spinner label="Loading profile..." />
          ) : me.error ? (
            <ErrorBanner message={me.error} />
          ) : (
            <dl className="space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <dt className="text-muted">Full name</dt>
                <dd className="font-medium text-white">{me.data?.full_name || "—"}</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-muted">Email</dt>
                <dd className="font-medium text-white">{me.data?.email}</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-muted">Role</dt>
                <dd>
                  <Badge tone={me.data?.role === "admin" ? "success" : "info"}>
                    {me.data?.role}
                  </Badge>
                </dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-muted">Status</dt>
                <dd>
                  <Badge tone={me.data?.is_active ? "success" : "danger"}>
                    {me.data?.is_active ? "active" : "inactive"}
                  </Badge>
                </dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-muted">Member since</dt>
                <dd className="text-white">
                  {me.data?.created_at
                    ? new Date(me.data.created_at).toLocaleDateString()
                    : "—"}
                </dd>
              </div>
            </dl>
          )}

          <div className="mt-5 flex gap-2">
            <Button variant="ghost" onClick={handleRefresh}>
              Refresh profile
            </Button>
            <Button variant="danger" onClick={handleLogout}>
              Sign out
            </Button>
          </div>
        </Card>

        <Card>
          <h2 className="mb-4 font-semibold text-white">Workspace</h2>
          <div className="space-y-3 text-sm text-muted">
            <div className="flex items-center justify-between">
              <span>API endpoint</span>
              <code className="rounded bg-panel px-2 py-0.5 text-xs text-primary">
                /api/v1
              </code>
            </div>
            <div className="flex items-center justify-between">
              <span>Frontend</span>
              <span className="text-white">http://localhost:5173</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Backend</span>
              <span className="text-white">http://127.0.0.1:8001</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Database</span>
              <span className="text-white">SQLite (dev)</span>
            </div>
          </div>

          <div className="mt-5 rounded-lg border border-border/70 bg-panel/40 p-4 text-xs text-muted">
            <p className="font-semibold text-white">Roles</p>
            <p className="mt-1">
              <span className="text-primary">admin</span> manages projects, models and
              criteria. <span className="text-primary">annotator</span> records scores and
              exports. <span className="text-primary">viewer</span> can browse dashboards.
            </p>
          </div>
        </Card>
      </div>
    </div>
  )
}
