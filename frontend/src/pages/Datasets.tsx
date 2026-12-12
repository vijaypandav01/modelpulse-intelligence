import { useEffect, useRef, useState } from "react"
import {
  Badge,
  Button,
  Card,
  EmptyState,
  ErrorBanner,
  Field,
  PageHeader,
  Select,
  Spinner,
  Stat,
  useToast,
} from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { api, type Dataset } from "@/services/api"

export default function Datasets() {
  const { toast } = useToast()
  const projects = useAsync(() => api.projects.list())
  const datasets = useAsync(() => api.datasets.list())
  const inputRef = useRef<HTMLInputElement>(null)
  const [projectId, setProjectId] = useState("")
  const [selectedDatasetId, setSelectedDatasetId] = useState("")
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState("")

  useEffect(() => {
    if (!projectId && projects.data && projects.data.length > 0) {
      setProjectId(projects.data[0].id)
    }
  }, [projects.data, projectId])

  useEffect(() => {
    if (!selectedDatasetId && datasets.data && datasets.data.length > 0) {
      setSelectedDatasetId(datasets.data[0].id)
    }
  }, [datasets.data, selectedDatasetId])

  const testCases = useAsync(
    () =>
      selectedDatasetId
        ? api.datasets.testCases(selectedDatasetId)
        : Promise.resolve([]),
    [selectedDatasetId]
  )

  const totalRows = (datasets.data || []).reduce(
    (sum, dataset) => sum + (dataset.valid_records ?? 0),
    0
  )

  const selectDataset = (dataset: Dataset) => {
    setSelectedDatasetId(dataset.id)
  }

  const upload = async (file?: File) => {
    if (!file) return
    setUploading(true)
    setError("")
    try {
      const result = await api.datasets.upload(file, projectId || undefined)
      toast(
        `Uploaded ${result.name} — ${
          result.imported_test_cases ?? 0
        } test cases imported`,
        "success"
      )
      datasets.reload()
      setSelectedDatasetId(result.id)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Upload failed"
      setError(message)
      toast(message, "error")
    } finally {
      setUploading(false)
      if (inputRef.current) inputRef.current.value = ""
    }
  }

  return (
    <div>
      <PageHeader
        title="Datasets"
        subtitle="Upload CSV or JSON prompt files — rows are imported as project test cases"
      />

      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <Stat label="Datasets" value={datasets.data?.length ?? "—"} />
        <Stat label="Valid rows" value={totalRows} />
        <Stat
          label="Selected test cases"
          value={testCases.loading ? "…" : testCases.data?.length ?? 0}
          hint="Imported into the selected project"
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <h2 className="mb-2 font-semibold text-white">Upload dataset</h2>
          <p className="mb-4 text-sm text-muted">
            CSV files need a <code className="text-primary">prompt</code> column and can
            include <code className="text-primary">expected_answer</code> and{" "}
            <code className="text-primary">reference_context</code>. JSON files should be
            a list of objects.
          </p>

          {error && (
            <div className="mb-4">
              <ErrorBanner message={error} />
            </div>
          )}

          <div className="space-y-4">
            <Field label="Import into project">
              <Select
                value={projectId}
                onChange={(event) => setProjectId(event.target.value)}
              >
                <option value="">No project (metadata only)</option>
                {projects.data?.map((project) => (
                  <option key={project.id} value={project.id}>
                    {project.name}
                  </option>
                ))}
              </Select>
            </Field>

            <input
              ref={inputRef}
              type="file"
              accept=".csv,.json"
              className="block w-full cursor-pointer rounded-lg border border-dashed border-border bg-panel/50 px-3 py-6 text-sm text-muted file:mr-3 file:rounded-md file:border-0 file:bg-primary/20 file:px-3 file:py-1.5 file:text-primary"
              onChange={(event) => upload(event.target.files?.[0])}
              disabled={uploading}
            />

            <Button
              className="w-full"
              variant="ghost"
              onClick={() => inputRef.current?.click()}
              disabled={uploading}
            >
              {uploading ? "Uploading..." : "Choose file"}
            </Button>
          </div>

          <div className="mt-4 rounded-lg border border-border/70 bg-panel/40 p-3 text-xs text-muted">
            Max size 10 MB. Accepted: <span className="text-white">.csv</span>,{" "}
            <span className="text-white">.json</span>. Rows are validated and stored as
            test cases.
          </div>
        </Card>

        <div className="space-y-6 lg:col-span-2">
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-semibold text-white">Uploaded datasets</h2>
              <Badge tone="neutral">{datasets.data?.length ?? 0}</Badge>
            </div>

            {datasets.loading ? (
              <Spinner label="Loading datasets..." />
            ) : datasets.error ? (
              <ErrorBanner message={datasets.error} />
            ) : !datasets.data || datasets.data.length === 0 ? (
              <EmptyState
                title="No datasets uploaded"
                message="Upload a CSV or JSON file to get started."
              />
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Type</th>
                      <th>Rows</th>
                      <th>Valid</th>
                      <th>Status</th>
                      <th>Uploaded</th>
                    </tr>
                  </thead>
                  <tbody>
                    {datasets.data.map((dataset) => (
                      <tr
                        key={dataset.id}
                        className={`cursor-pointer transition ${
                          dataset.id === selectedDatasetId
                            ? "bg-primary/10"
                            : "hover:bg-white/5"
                        }`}
                        onClick={() => selectDataset(dataset)}
                      >
                        <td className="font-medium text-white">{dataset.name}</td>
                        <td className="uppercase text-muted">{dataset.file_type}</td>
                        <td>{dataset.row_count ?? 0}</td>
                        <td className="text-success">{dataset.valid_records ?? 0}</td>
                        <td>
                          <Badge
                            tone={dataset.status === "ready" ? "success" : "warning"}
                          >
                            {dataset.status}
                          </Badge>
                        </td>
                        <td className="text-muted">
                          {new Date(dataset.created_at).toLocaleDateString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>

          <Card>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-semibold text-white">Test cases</h2>
              <Badge tone="info">{testCases.data?.length ?? 0}</Badge>
            </div>

            {!selectedDatasetId ? (
              <p className="text-sm text-muted">Select a dataset to preview its rows.</p>
            ) : testCases.loading ? (
              <Spinner label="Loading test cases..." />
            ) : testCases.error ? (
              <ErrorBanner message={testCases.error} />
            ) : !testCases.data || testCases.data.length === 0 ? (
              <EmptyState
                title="No test cases"
                message="Upload this dataset with a project selected to import test cases."
              />
            ) : (
              <ul className="max-h-96 space-y-2 overflow-y-auto pr-1">
                {testCases.data.map((testCase, index) => (
                  <li
                    key={testCase.id}
                    className="rounded-lg border border-border/70 bg-panel/40 px-3 py-2"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <p className="text-sm text-white">
                        <span className="mr-2 text-xs text-muted">#{index + 1}</span>
                        {testCase.prompt}
                      </p>
                      <Badge tone="neutral">{testCase.difficulty_level ?? "medium"}</Badge>
                    </div>
                    {testCase.expected_answer && (
                      <p className="mt-1 text-xs text-muted">
                        Expected: {testCase.expected_answer}
                      </p>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      </div>
    </div>
  )
}
