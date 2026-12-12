import { useState } from "react"
import {
  Badge,
  Button,
  Card,
  EmptyState,
  ErrorBanner,
  PageHeader,
  Spinner,
  useToast,
} from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { api, type ModelInfo } from "@/services/api"

interface ComparisonModel {
  id: string
  name: string
  provider: string
  model_identifier: string
  average_score: number
  total_evaluations: number
  total_responses: number
}

interface CriterionRow {
  criterion_id: string
  criterion_name: string
  average_score: number
  sample_size: number
}

interface ModelCriterionRow {
  model_id: string
  model_name: string
  criterion_name: string
  average_score: number
  sample_size: number
}

interface ComparisonResult {
  models: ComparisonModel[]
  criterion_breakdown: CriterionRow[]
  model_criterion_scores: ModelCriterionRow[]
  winner: string | null
  status: string
}

export default function Compare() {
  const { toast } = useToast()
  const models = useAsync(() => api.models.list())
  const [selected, setSelected] = useState<string[]>([])
  const [result, setResult] = useState<ComparisonResult | null>(null)
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  const toggle = (model: ModelInfo) => {
    setSelected((prev) =>
      prev.includes(model.id)
        ? prev.filter((id) => id !== model.id)
        : [...prev, model.id]
    )
  }

  const compare = async () => {
    if (selected.length < 2) {
      setError("Select at least two models to compare.")
      return
    }
    setLoading(true)
    setError("")
    try {
      const data = (await api.comparisons.create(selected)) as unknown as ComparisonResult
      setResult(data)
      toast("Comparison generated", "success")
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed")
    } finally {
      setLoading(false)
    }
  }

  const criterionNames = Array.from(
    new Set((result?.model_criterion_scores || []).map((row) => row.criterion_name))
  )

  const scoreFor = (modelId: string, criterionName: string) =>
    result?.model_criterion_scores.find(
      (row) => row.model_id === modelId && row.criterion_name === criterionName
    )?.average_score

  return (
    <div>
      <PageHeader
        title="Compare models"
        subtitle="Side-by-side performance from every recorded score"
      />

      {error && (
        <div className="mb-4">
          <ErrorBanner message={error} />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <h2 className="mb-4 font-semibold text-white">Select models</h2>
          {models.loading ? (
            <Spinner label="Loading models..." />
          ) : !models.data || models.data.length === 0 ? (
            <p className="text-sm text-muted">Register models first.</p>
          ) : (
            <div className="space-y-2">
              {models.data.map((model) => (
                <label
                  key={model.id}
                  className={`flex cursor-pointer items-center gap-3 rounded-lg border px-3 py-2 transition ${
                    selected.includes(model.id)
                      ? "border-primary/60 bg-primary/10"
                      : "border-border/70 bg-panel/40 hover:border-primary/40"
                  }`}
                >
                  <input
                    type="checkbox"
                    className="h-4 w-4 accent-[#6d8bff]"
                    checked={selected.includes(model.id)}
                    onChange={() => toggle(model)}
                  />
                  <span className="min-w-0">
                    <span className="block truncate text-sm font-medium text-white">
                      {model.name}
                    </span>
                    <span className="block truncate text-xs text-muted">
                      {model.provider} · {model.model_identifier}
                    </span>
                  </span>
                </label>
              ))}
            </div>
          )}

          <div className="mt-4 flex gap-2">
            <Button className="flex-1" onClick={compare} disabled={loading}>
              {loading ? "Comparing..." : `Compare (${selected.length})`}
            </Button>
            <Button
              variant="ghost"
              onClick={() => {
                setSelected(models.data?.map((model) => model.id) ?? [])
                setResult(null)
              }}
            >
              All
            </Button>
          </div>
        </Card>

        <div className="space-y-6 lg:col-span-2">
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-semibold text-white">Leaderboard</h2>
              {result?.winner && <Badge tone="success">Leader: {result.winner}</Badge>}
            </div>

            {!result ? (
              <EmptyState
                title="No comparison yet"
                message="Pick two or more models and generate a comparison."
              />
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Provider</th>
                      <th>Average score</th>
                      <th>Evaluations</th>
                      <th>Responses</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[...result.models]
                      .sort((a, b) => b.average_score - a.average_score)
                      .map((model) => (
                        <tr key={model.id}>
                          <td className="whitespace-nowrap font-medium text-white">{model.name}</td>
                          <td className="text-muted">{model.provider}</td>
                          <td>
                            <Badge
                              tone={
                                result.winner === model.name && model.average_score > 0
                                  ? "success"
                                  : "neutral"
                              }
                            >
                              {model.average_score}
                            </Badge>
                          </td>
                          <td>{model.total_evaluations}</td>
                          <td>{model.total_responses}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>

          {result && criterionNames.length > 0 && (
            <Card>
              <h2 className="mb-4 font-semibold text-white">
                Per-model criterion scores
              </h2>
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Model</th>
                      {criterionNames.map((name) => (
                        <th key={name}>{name}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {result.models.map((model) => (
                      <tr key={model.id}>
                        <td className="whitespace-nowrap font-medium text-white">{model.name}</td>
                        {criterionNames.map((name) => {
                          const value = scoreFor(model.id, name)
                          return (
                            <td key={name} className="text-muted">
                              {value === undefined ? "—" : value}
                            </td>
                          )
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}

          {result && result.criterion_breakdown.length > 0 && (
            <Card>
              <h2 className="mb-4 font-semibold text-white">Criterion averages</h2>
              <div className="space-y-3">
                {result.criterion_breakdown.map((item) => (
                  <div key={item.criterion_id}>
                    <div className="mb-1 flex items-center justify-between text-sm">
                      <span className="text-white">{item.criterion_name}</span>
                      <span className="text-muted">
                        {item.average_score} · {item.sample_size} samples
                      </span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-panel">
                      <div
                        className="h-full rounded-full bg-primary"
                        style={{
                          width: `${Math.min(100, (item.average_score / 10) * 100)}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
