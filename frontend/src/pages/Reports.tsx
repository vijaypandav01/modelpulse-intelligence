import { useState } from "react"
import {
  Badge,
  Button,
  Card,
  ErrorBanner,
  PageHeader,
  Stat,
  useToast,
} from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { api, downloadText } from "@/services/api"

export default function Reports() {
  const { toast } = useToast()
  const overview = useAsync(() => api.analytics.overview())
  const [busy, setBusy] = useState<"csv" | "json" | null>(null)
  const [error, setError] = useState("")

  const runExport = async (type: "csv" | "json") => {
    setBusy(type)
    setError("")
    try {
      const result = await api.exports.create(type)
      downloadText(result.filename, result.data, result.content_type)
      toast(`${type.toUpperCase()} export downloaded`, "success")
    } catch (err) {
      const message = err instanceof Error ? err.message : "Export failed"
      setError(message)
      toast(message, "error")
    } finally {
      setBusy(null)
    }
  }

  return (
    <div>
      <PageHeader
        title="Reports & exports"
        subtitle="Snapshot your evaluation coverage and download the raw scores"
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Stat label="Projects" value={overview.data?.total_projects ?? "—"} />
        <Stat label="Models" value={overview.data?.total_models ?? "—"} />
        <Stat label="Runs" value={overview.data?.total_evaluation_runs ?? "—"} />
        <Stat label="Scores" value={overview.data?.total_evaluated_responses ?? "—"} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card>
          <div className="mb-2 flex items-center justify-between">
            <h2 className="font-semibold text-white">CSV export</h2>
            <Badge tone="info">spreadsheet</Badge>
          </div>
          <p className="mb-4 text-sm text-muted">
            One row per score with model, criterion, feedback and response text. Formula
            injection is neutralised for safe opening in Excel.
          </p>
          <Button onClick={() => runExport("csv")} disabled={busy !== null}>
            {busy === "csv" ? "Preparing..." : "Download CSV"}
          </Button>
        </Card>

        <Card>
          <div className="mb-2 flex items-center justify-between">
            <h2 className="font-semibold text-white">JSON export</h2>
            <Badge tone="info">structured</Badge>
          </div>
          <p className="mb-4 text-sm text-muted">
            Full structured export of evaluation scores, ideal for downstream analytics or
            archiving.
          </p>
          <Button variant="ghost" onClick={() => runExport("json")} disabled={busy !== null}>
            {busy === "json" ? "Preparing..." : "Download JSON"}
          </Button>
        </Card>
      </div>

      <Card className="mt-6">
        <h2 className="mb-2 font-semibold text-white">Notes</h2>
        <ul className="list-inside list-disc space-y-1 text-sm text-muted">
          <li>Exports include every recorded score currently in the workspace.</li>
          <li>Every signed-in role can export the data it can already read.</li>
          <li>
            Raw data is also available from the API at{" "}
            <code className="text-primary">POST /api/v1/exports/</code>.
          </li>
        </ul>
      </Card>
    </div>
  )
}
