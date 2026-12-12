import { Badge, Card, ErrorBanner, PageHeader, Spinner, Stat } from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { api, type HallucinationAnalytics } from "@/services/api"

interface ModelAnalytics {
  models: Array<{
    model_id: string
    model_name: string
    provider: string
    average_score: number
    total_evaluations: number
  }>
  overall_average: number
  total_models_analyzed: number
}

interface Trends {
  trends: Array<{ date: string; average_score: number; evaluations_count: number }>
}

interface Annotators {
  annotators: Array<{
    annotator_id: string
    annotator_name: string
    role: string
    total_annotations: number
    total_scores_submitted: number
  }>
  total_annotators: number
}

interface Agreement {
  percentage_agreement: number
  total_test_cases_compared: number
  total_annotation_pairs: number
  agreeing_pairs: number
}

export default function Analytics() {
  const overview = useAsync(() => api.analytics.overview())
  const models = useAsync<ModelAnalytics>(() => api.analytics.models() as Promise<ModelAnalytics>)
  const trends = useAsync<Trends>(() => api.analytics.trends() as Promise<Trends>)
  const annotators = useAsync<Annotators>(
    () => api.analytics.annotators() as Promise<Annotators>
  )
  const agreement = useAsync<Agreement>(
    () => api.analytics.agreement() as Promise<Agreement>
  )
  const hallucination = useAsync<HallucinationAnalytics>(() =>
    api.analytics.hallucination()
  )

  const maxTrend = Math.max(10, ...(trends.data?.trends.map((t) => t.average_score) || [0]))
  const maxModel = Math.max(10, ...(models.data?.models.map((m) => m.average_score) || [0]))

  return (
    <div>
      <PageHeader title="Analytics" subtitle="Track quality, throughput and annotator activity" />

      {overview.error && <ErrorBanner message={overview.error} />}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Stat label="Projects" value={overview.data?.total_projects ?? "—"} />
        <Stat label="Evaluation runs" value={overview.data?.total_evaluation_runs ?? "—"} />
        <Stat label="Scores" value={overview.data?.total_evaluated_responses ?? "—"} />
        <Stat
          label="Average score"
          value={overview.data?.average_score ?? "—"}
          hint="Across all recorded scores"
        />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-semibold text-white">Model performance</h2>
          {models.loading ? (
            <Spinner label="Loading model analytics..." />
          ) : !models.data || models.data.models.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted">
              No scored model responses yet.
            </p>
          ) : (
            <div className="space-y-4">
              {models.data.models.map((model) => (
                <div key={model.model_id}>
                  <div className="mb-1 flex items-center justify-between text-sm">
                    <span className="font-medium text-white">{model.model_name}</span>
                    <span className="text-muted">{model.average_score}</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-panel">
                    <div
                      className="h-full rounded-full bg-primary"
                      style={{ width: `${(model.average_score / maxModel) * 100}%` }}
                    />
                  </div>
                  <p className="mt-1 text-xs text-muted">
                    {model.provider} · {model.total_evaluations} evaluations
                  </p>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card>
          <h2 className="mb-4 font-semibold text-white">Score trend by day</h2>
          {trends.loading ? (
            <Spinner label="Loading trends..." />
          ) : !trends.data || trends.data.trends.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted">No trend data yet.</p>
          ) : (
            <div className="flex h-48 items-end gap-3">
              {trends.data.trends.map((point) => (
                <div key={point.date} className="flex flex-1 flex-col items-center gap-2">
                  <div className="flex h-36 w-full items-end">
                    <div
                      className="w-full rounded-t-md bg-primary/80"
                      style={{ height: `${Math.max(4, (point.average_score / maxTrend) * 100)}%` }}
                      title={`${point.average_score} average`}
                    />
                  </div>
                  <span className="text-[10px] text-muted">{point.date.slice(5)}</span>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card>
          <h2 className="mb-4 font-semibold text-white">Annotator activity</h2>
          {annotators.loading ? (
            <Spinner label="Loading annotators..." />
          ) : !annotators.data || annotators.data.annotators.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted">No annotator activity yet.</p>
          ) : (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Annotator</th>
                    <th>Role</th>
                    <th>Annotations</th>
                    <th>Scores</th>
                  </tr>
                </thead>
                <tbody>
                  {annotators.data.annotators.map((annotator) => (
                    <tr key={annotator.annotator_id}>
                      <td className="font-medium text-white">{annotator.annotator_name}</td>
                      <td className="capitalize text-muted">{annotator.role}</td>
                      <td>{annotator.total_annotations}</td>
                      <td>{annotator.total_scores_submitted}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        <Card>
          <h2 className="mb-4 font-semibold text-white">Agreement</h2>
          {agreement.loading ? (
            <Spinner label="Loading agreement..." />
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted">Percentage agreement</span>
                <Badge tone={Number(agreement.data?.percentage_agreement) >= 70 ? "success" : "warning"}>
                  {agreement.data?.percentage_agreement ?? 0}%
                </Badge>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted">Test cases compared</span>
                <span className="text-white">{agreement.data?.total_test_cases_compared ?? 0}</span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted">Agreeing pairs</span>
                <span className="text-white">
                  {agreement.data?.agreeing_pairs ?? 0} / {agreement.data?.total_annotation_pairs ?? 0}
                </span>
              </div>
              <p className="rounded-lg border border-border/70 bg-panel/40 p-3 text-xs text-muted">
                Agreement is calculated from annotations that share a test case. Add
                annotations to populate this metric.
              </p>
            </div>
          )}
        </Card>

        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-white">Hallucination findings</h2>
            <Badge
              tone={
                (hallucination.data?.total_hallucination_flags ?? 0) > 0
                  ? "danger"
                  : "success"
              }
            >
              {hallucination.data?.total_hallucination_flags ?? 0} flagged
            </Badge>
          </div>

          {hallucination.loading ? (
            <Spinner label="Loading findings..." />
          ) : hallucination.error ? (
            <ErrorBanner message={hallucination.error} />
          ) : !hallucination.data ||
            hallucination.data.total_hallucination_flags === 0 ? (
            <p className="py-6 text-center text-sm text-muted">
              No hallucination findings recorded.
            </p>
          ) : (
            <div className="space-y-4">
              <div>
                <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">
                  By type
                </p>
                <div className="space-y-2">
                  {Object.entries(hallucination.data.type_breakdown).map(
                    ([type, count]) => {
                      const total = hallucination.data?.total_hallucination_flags || 1
                      return (
                        <div key={type}>
                          <div className="mb-1 flex items-center justify-between text-xs">
                            <span className="capitalize text-white">
                              {type.replaceAll("_", " ")}
                            </span>
                            <span className="text-muted">{count}</span>
                          </div>
                          <div className="h-1.5 overflow-hidden rounded-full bg-panel">
                            <div
                              className="h-full rounded-full bg-danger"
                              style={{ width: `${(count / total) * 100}%` }}
                            />
                          </div>
                        </div>
                      )
                    }
                  )}
                </div>
              </div>

              <div>
                <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">
                  By severity
                </p>
                <div className="flex flex-wrap gap-2">
                  {Object.entries(hallucination.data.severity_distribution).map(
                    ([severity, count]) => (
                      <Badge
                        key={severity}
                        tone={
                          severity === "high"
                            ? "danger"
                            : severity === "medium"
                              ? "warning"
                              : "neutral"
                        }
                      >
                        {severity}: {count}
                      </Badge>
                    )
                  )}
                </div>
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  )
}
