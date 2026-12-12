import { Link } from "react-router-dom"
import { Badge, Card, ErrorBanner, PageHeader, Spinner, Stat } from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { api, type Run } from "@/services/api"

export default function Dashboard() {
  const overview = useAsync(() => api.analytics.overview())
  const runs = useAsync(() => api.runs.list())
  const projects = useAsync(() => api.projects.list())

  const stats = overview.data || {}

  return (
    <div>
      <PageHeader
        title="Dashboard"
        subtitle="A live snapshot of your evaluation workspace"
        actions={
          <>
            <Link to="/projects" className="btn-ghost">
              New project
            </Link>
            <Link to="/evaluations" className="btn-primary">
              Start evaluation
            </Link>
          </>
        }
      />

      {overview.error && <ErrorBanner message={overview.error} />}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Stat label="Projects" value={stats.total_projects ?? "—"} hint="Evaluation workspaces" />
        <Stat label="Models" value={stats.total_models ?? "—"} hint="Registered AI models" />
        <Stat
          label="Evaluation runs"
          value={stats.total_evaluation_runs ?? "—"}
          hint={`${stats.recent_activity_runs ?? 0} in the last 7 days`}
        />
        <Stat
          label="Average score"
          value={stats.average_score ?? "—"}
          hint={`${stats.total_evaluated_responses ?? 0} scores submitted`}
        />
      </div>

      <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Stat
          label="Annotators"
          value={stats.total_annotators ?? "—"}
          hint="Human reviewers on the team"
        />
        <Stat
          label="Hallucination flags"
          value={stats.hallucination_flags ?? "—"}
          hint="Claims flagged as unsupported"
        />
        <Stat
          label="Test users"
          value={stats.total_users ?? "—"}
          hint="Admin, annotators and viewers"
        />
        <Stat
          label="Evaluated responses"
          value={stats.total_evaluated_responses ?? "—"}
          hint="Scores recorded against responses"
        />
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-white">Recent evaluation runs</h2>
            <Link to="/evaluations" className="text-xs text-primary hover:underline">
              View all
            </Link>
          </div>

          {runs.loading ? (
            <Spinner label="Loading runs..." />
          ) : runs.error ? (
            <ErrorBanner message={runs.error} />
          ) : !runs.data || runs.data.length === 0 ? (
            <p className="py-8 text-center text-sm text-muted">
              No evaluation runs yet. Create one from the Evaluations page.
            </p>
          ) : (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Run</th>
                    <th>Status</th>
                    <th>Score</th>
                    <th>Created</th>
                  </tr>
                </thead>
                <tbody>
                  {runs.data.slice(0, 6).map((run: Run) => (
                    <tr key={run.id}>
                      <td className="font-medium text-white">{run.name}</td>
                      <td>
                        <Badge
                          tone={
                            run.status === "completed"
                              ? "success"
                              : run.status === "failed"
                                ? "danger"
                                : "warning"
                          }
                        >
                          {run.status}
                        </Badge>
                      </td>
                      <td>{run.overall_weighted_score ?? "—"}</td>
                      <td className="text-muted">
                        {new Date(run.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        <Card>
          <h2 className="mb-4 font-semibold text-white">Projects</h2>
          {projects.loading ? (
            <Spinner label="Loading..." />
          ) : !projects.data || projects.data.length === 0 ? (
            <p className="text-sm text-muted">
              No projects yet.{" "}
              <Link to="/projects" className="text-primary hover:underline">
                Create your first project
              </Link>
              .
            </p>
          ) : (
            <ul className="space-y-3">
              {projects.data.slice(0, 5).map((project) => (
                <li
                  key={project.id}
                  className="flex items-center justify-between rounded-lg border border-border/70 bg-panel/50 px-3 py-2"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-white">{project.name}</p>
                    <p className="truncate text-xs text-muted">{project.category}</p>
                  </div>
                  <Badge tone="neutral">{project.status}</Badge>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  )
}
