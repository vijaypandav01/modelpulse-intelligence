import { useEffect, useState } from "react"
import {
  Badge,
  Button,
  Card,
  EmptyState,
  ErrorBanner,
  Field,
  Input,
  PageHeader,
  Select,
  Spinner,
  useToast,
} from "@/components/ui"
import { useAsync } from "@/hooks/useAsync"
import { useAuth } from "@/hooks/useAuth"
import { api } from "@/services/api"

export default function Evaluations() {
  const { toast } = useToast()
  const { user } = useAuth()
  const canEdit = user?.role !== "viewer"

  const projects = useAsync(() => api.projects.list())
  const models = useAsync(() => api.models.list())
  const criteria = useAsync(() => api.criteria.list())

  const [projectId, setProjectId] = useState("")
  const [criterionName, setCriterionName] = useState("")
  const [criterionWeight, setCriterionWeight] = useState("1")
  const [responseCaseId, setResponseCaseId] = useState("")
  const [responseModelId, setResponseModelId] = useState("")
  const [responseText, setResponseText] = useState("")
  const [responseTokens, setResponseTokens] = useState("")
  const [runName, setRunName] = useState("")
  const [runResponseId, setRunResponseId] = useState("")
  const [runId, setRunId] = useState("")
  const [scoreCriterion, setScoreCriterion] = useState("")
  const [scoreValue, setScoreValue] = useState("8")
  const [feedback, setFeedback] = useState("")
  const [annotationCaseId, setAnnotationCaseId] = useState("")
  const [annotationResponseId, setAnnotationResponseId] = useState("")
  const [annotationScore, setAnnotationScore] = useState("8")
  const [annotationComments, setAnnotationComments] = useState("")
  const [error, setError] = useState("")
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (!projectId && projects.data && projects.data.length > 0) {
      setProjectId(projects.data[0].id)
    }
  }, [projects.data, projectId])

  const testCases = useAsync(
    () => (projectId ? api.projects.testCases(projectId) : Promise.resolve([])),
    [projectId]
  )
  const responses = useAsync(
    () => api.responses.list(projectId || undefined),
    [projectId]
  )
  const annotations = useAsync(
    () => api.annotations.list(projectId || undefined),
    [projectId]
  )
  const runs = useAsync(() => api.runs.list(projectId || undefined), [projectId])

  useEffect(() => {
    setResponseCaseId("")
    setRunResponseId("")
    setRunId("")
    setAnnotationCaseId("")
    setAnnotationResponseId("")
  }, [projectId])

  useEffect(() => {
    if (!responseModelId && models.data && models.data.length > 0) {
      setResponseModelId(models.data[0].id)
    }
  }, [models.data, responseModelId])

  useEffect(() => {
    if (!scoreCriterion && criteria.data && criteria.data.length > 0) {
      setScoreCriterion(criteria.data[0].id)
    }
  }, [criteria.data, scoreCriterion])

  useEffect(() => {
    if (!runResponseId && responses.data && responses.data.length > 0) {
      setRunResponseId(responses.data[0].id)
    }
  }, [responses.data, runResponseId])

  useEffect(() => {
    if (!runId && runs.data && runs.data.length > 0) {
      setRunId(runs.data[0].id)
    }
  }, [runs.data, runId])

  useEffect(() => {
    if (!annotationCaseId && testCases.data && testCases.data.length > 0) {
      setAnnotationCaseId(testCases.data[0].id)
    }
  }, [testCases.data, annotationCaseId])

  const submit = async (action: () => Promise<void>) => {
    setSaving(true)
    setError("")
    try {
      await action()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed")
    } finally {
      setSaving(false)
    }
  }

  const addCriterion = (event: React.FormEvent) => {
    event.preventDefault()
    void submit(async () => {
      await api.criteria.create({
        name: criterionName,
        criterion_type: "numeric",
        min_score: 1,
        max_score: 10,
        weight: Number(criterionWeight) || 1,
      })
      setCriterionName("")
      toast("Criterion added", "success")
      criteria.reload()
    })
  }

  const addResponse = (event: React.FormEvent) => {
    event.preventDefault()
    if (!responseCaseId || !responseModelId) {
      setError("Select a test case and a model first.")
      return
    }
    void submit(async () => {
      const created = await api.responses.create({
        test_case_id: responseCaseId,
        model_id: responseModelId,
        response_text: responseText,
        tokens_used: responseTokens ? Number(responseTokens) : undefined,
      })
      setResponseText("")
      setResponseTokens("")
      setRunResponseId(created.id)
      toast("Model response saved", "success")
      responses.reload()
    })
  }

  const createRun = (event: React.FormEvent) => {
    event.preventDefault()
    if (!projectId) {
      setError("Create a project first.")
      return
    }
    void submit(async () => {
      const run = await api.runs.create({
        name: runName,
        project_id: projectId,
        model_response_id: runResponseId || undefined,
      })
      setRunName("")
      setRunId(run.id)
      toast("Evaluation run created", "success")
      runs.reload()
    })
  }

  const submitScore = (event: React.FormEvent) => {
    event.preventDefault()
    if (!runId || !scoreCriterion) {
      setError("Select a run and criterion.")
      return
    }
    void submit(async () => {
      await api.runs.score(runId, [
        {
          criterion_id: scoreCriterion,
          score: Number(scoreValue),
          feedback: feedback || undefined,
        },
      ])
      setFeedback("")
      toast("Score saved", "success")
      runs.reload()
    })
  }

  const addAnnotation = (event: React.FormEvent) => {
    event.preventDefault()
    if (!projectId || !annotationCaseId) {
      setError("Select a project and test case.")
      return
    }
    void submit(async () => {
      await api.annotations.create({
        project_id: projectId,
        test_case_id: annotationCaseId,
        model_response_id: annotationResponseId || undefined,
        overall_score: Number(annotationScore),
        comments: annotationComments || undefined,
        status: "submitted",
      })
      setAnnotationComments("")
      toast("Human review submitted", "success")
      annotations.reload()
    })
  }

  const annotationResponses = (responses.data || []).filter(
    (response) => response.test_case_id === annotationCaseId
  )

  return (
    <div>
      <PageHeader
        title="Evaluations"
        subtitle="Score criteria, add model responses, open runs and review outputs"
        actions={
          <div className="w-64">
            <Select
              value={projectId}
              onChange={(event) => setProjectId(event.target.value)}
            >
              <option value="">Select project</option>
              {projects.data?.map((project) => (
                <option key={project.id} value={project.id}>
                  {project.name}
                </option>
              ))}
            </Select>
          </div>
        }
      />

      {!canEdit && (
        <div className="mb-4 rounded-lg border border-warning/40 bg-warning/10 px-4 py-3 text-sm text-warning">
          You are signed in as a viewer. Sign in as admin or annotator to create runs,
          responses or reviews.
        </div>
      )}

      {error && (
        <div className="mb-4">
          <ErrorBanner message={error} />
        </div>
      )}

      <div className="grid gap-6 xl:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-semibold text-white">Scoring criteria</h2>
          <form onSubmit={addCriterion} className="space-y-3">
            <Field label="Criterion name">
              <Input
                value={criterionName}
                onChange={(event) => setCriterionName(event.target.value)}
                placeholder="Factual correctness"
                required
                disabled={!canEdit}
              />
            </Field>
            <Field label="Weight">
              <Input
                type="number"
                min="0"
                step="0.1"
                value={criterionWeight}
                onChange={(event) => setCriterionWeight(event.target.value)}
                disabled={!canEdit}
              />
            </Field>
            <Button type="submit" className="w-full" disabled={saving || !canEdit}>
              Add criterion
            </Button>
          </form>

          <div className="mt-5 space-y-2">
            {criteria.loading ? (
              <Spinner label="Loading..." />
            ) : criteria.data && criteria.data.length > 0 ? (
              criteria.data.map((criterion) => (
                <div
                  key={criterion.id}
                  className="flex items-center justify-between rounded-lg border border-border/70 bg-panel/40 px-3 py-2"
                >
                  <div>
                    <p className="text-sm font-medium text-white">{criterion.name}</p>
                    <p className="text-xs text-muted">
                      {criterion.min_score}–{criterion.max_score} · weight{" "}
                      {criterion.weight}
                    </p>
                  </div>
                  <Badge tone="info">{criterion.criterion_type}</Badge>
                </div>
              ))
            ) : (
              <p className="text-sm text-muted">No criteria defined yet.</p>
            )}
          </div>
        </Card>

        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-white">Model responses</h2>
            <Badge tone="neutral">{responses.data?.length ?? 0}</Badge>
          </div>

          <form onSubmit={addResponse} className="space-y-3">
            <Field label="Test case">
              <Select
                value={responseCaseId}
                onChange={(event) => setResponseCaseId(event.target.value)}
                disabled={!canEdit}
              >
                <option value="">Select a test case</option>
                {testCases.data?.map((testCase) => (
                  <option key={testCase.id} value={testCase.id}>
                    {testCase.prompt.slice(0, 70)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Model">
              <Select
                value={responseModelId}
                onChange={(event) => setResponseModelId(event.target.value)}
                disabled={!canEdit}
              >
                {models.data?.map((model) => (
                  <option key={model.id} value={model.id}>
                    {model.name} ({model.provider})
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Response text">
              <textarea
                className="input min-h-[96px]"
                value={responseText}
                onChange={(event) => setResponseText(event.target.value)}
                placeholder="Paste the model output here..."
                required
                disabled={!canEdit}
              />
            </Field>
            <Field label="Tokens used (optional)">
              <Input
                type="number"
                min="0"
                value={responseTokens}
                onChange={(event) => setResponseTokens(event.target.value)}
                disabled={!canEdit}
              />
            </Field>
            <Button type="submit" className="w-full" disabled={saving || !canEdit}>
              Save response
            </Button>
          </form>

          <div className="mt-5 max-h-64 space-y-2 overflow-y-auto pr-1">
            {responses.loading ? (
              <Spinner label="Loading responses..." />
            ) : responses.data && responses.data.length > 0 ? (
              responses.data.slice(0, 8).map((response) => (
                <div
                  key={response.id}
                  className="rounded-lg border border-border/70 bg-panel/40 px-3 py-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <p className="truncate text-xs font-medium text-white">
                      {response.model_name}
                    </p>
                    <Badge tone="neutral">{response.status}</Badge>
                  </div>
                  <p className="mt-1 truncate text-xs text-muted">{response.prompt}</p>
                </div>
              ))
            ) : (
              <p className="text-sm text-muted">
                No responses yet for this project.
              </p>
            )}
          </div>
        </Card>

        <Card>
          <h2 className="mb-4 font-semibold text-white">Create run & record score</h2>
          <form onSubmit={createRun} className="space-y-3">
            <Field label="Run name">
              <Input
                value={runName}
                onChange={(event) => setRunName(event.target.value)}
                placeholder="Baseline pass"
                required
                disabled={!canEdit}
              />
            </Field>
            <Field label="Model response" hint="Optional — links the score to a model.">
              <Select
                value={runResponseId}
                onChange={(event) => setRunResponseId(event.target.value)}
                disabled={!canEdit}
              >
                <option value="">No linked response</option>
                {responses.data?.map((response) => (
                  <option key={response.id} value={response.id}>
                    {response.model_name} — {response.prompt.slice(0, 40)}
                  </option>
                ))}
              </Select>
            </Field>
            <Button type="submit" className="w-full" disabled={saving || !canEdit}>
              Create run
            </Button>
          </form>

          <div className="mt-6 border-t border-border/60 pt-5">
            <h3 className="mb-3 text-sm font-semibold text-white">Record a score</h3>
            <form onSubmit={submitScore} className="space-y-3">
              <Field label="Run">
                <Select
                  value={runId}
                  onChange={(event) => setRunId(event.target.value)}
                  disabled={!canEdit}
                >
                  <option value="">Select a run</option>
                  {runs.data?.map((run) => (
                    <option key={run.id} value={run.id}>
                      {run.name}
                    </option>
                  ))}
                </Select>
              </Field>
              <Field label="Criterion">
                <Select
                  value={scoreCriterion}
                  onChange={(event) => setScoreCriterion(event.target.value)}
                  disabled={!canEdit}
                >
                  <option value="">Select a criterion</option>
                  {criteria.data?.map((criterion) => (
                    <option key={criterion.id} value={criterion.id}>
                      {criterion.name}
                    </option>
                  ))}
                </Select>
              </Field>
              <div className="grid grid-cols-2 gap-3">
                <Field label="Score (1–10)">
                  <Input
                    type="number"
                    min="1"
                    max="10"
                    value={scoreValue}
                    onChange={(event) => setScoreValue(event.target.value)}
                    disabled={!canEdit}
                  />
                </Field>
                <Field label="Feedback">
                  <Input
                    value={feedback}
                    onChange={(event) => setFeedback(event.target.value)}
                    placeholder="Optional"
                    disabled={!canEdit}
                  />
                </Field>
              </div>
              <Button
                type="submit"
                className="w-full"
                variant="ghost"
                disabled={saving || !canEdit}
              >
                Save score
              </Button>
            </form>
          </div>
        </Card>

        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-white">Human review workspace</h2>
            <Badge tone="neutral">{annotations.data?.length ?? 0}</Badge>
          </div>

          <form onSubmit={addAnnotation} className="space-y-3">
            <Field label="Test case">
              <Select
                value={annotationCaseId}
                onChange={(event) => {
                  setAnnotationCaseId(event.target.value)
                  setAnnotationResponseId("")
                }}
                disabled={!canEdit}
              >
                <option value="">Select a test case</option>
                {testCases.data?.map((testCase) => (
                  <option key={testCase.id} value={testCase.id}>
                    {testCase.prompt.slice(0, 70)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Linked response (optional)">
              <Select
                value={annotationResponseId}
                onChange={(event) => setAnnotationResponseId(event.target.value)}
                disabled={!canEdit}
              >
                <option value="">No linked response</option>
                {annotationResponses.map((response) => (
                  <option key={response.id} value={response.id}>
                    {response.model_name}
                  </option>
                ))}
              </Select>
            </Field>
            <div className="grid grid-cols-2 gap-3">
              <Field label="Overall score (0–10)">
                <Input
                  type="number"
                  min="0"
                  max="10"
                  step="0.5"
                  value={annotationScore}
                  onChange={(event) => setAnnotationScore(event.target.value)}
                  disabled={!canEdit}
                />
              </Field>
              <Field label="Comments">
                <Input
                  value={annotationComments}
                  onChange={(event) => setAnnotationComments(event.target.value)}
                  placeholder="Optional"
                  disabled={!canEdit}
                />
              </Field>
            </div>
            <Button type="submit" className="w-full" disabled={saving || !canEdit}>
              Submit review
            </Button>
          </form>

          <div className="mt-5 space-y-2">
            {annotations.loading ? (
              <Spinner label="Loading reviews..." />
            ) : annotations.data && annotations.data.length > 0 ? (
              annotations.data.slice(0, 6).map((annotation) => (
                <div
                  key={annotation.id}
                  className="flex items-center justify-between rounded-lg border border-border/70 bg-panel/40 px-3 py-2"
                >
                  <div>
                    <p className="text-sm font-medium text-white">
                      {annotation.annotator_name}
                    </p>
                    <p className="text-xs text-muted">
                      Score {annotation.overall_score ?? "—"}
                      {annotation.comments ? ` · ${annotation.comments}` : ""}
                    </p>
                  </div>
                  <Badge
                    tone={annotation.status === "approved" ? "success" : "info"}
                  >
                    {annotation.status}
                  </Badge>
                </div>
              ))
            ) : (
              <EmptyState
                title="No reviews yet"
                message="Submit the first human review for this project."
              />
            )}
          </div>
        </Card>
      </div>

      <Card className="mt-6">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-semibold text-white">Evaluation runs</h2>
          <Badge tone="neutral">{runs.data?.length ?? 0}</Badge>
        </div>
        {runs.loading ? (
          <Spinner label="Loading runs..." />
        ) : !runs.data || runs.data.length === 0 ? (
          <EmptyState
            title="No runs yet"
            message="Create a run to begin scoring model responses."
          />
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Run</th>
                  <th>Status</th>
                  <th>Weighted score</th>
                  <th>Scores</th>
                  <th>Created</th>
                </tr>
              </thead>
              <tbody>
                {runs.data.slice(0, 15).map((run) => (
                  <tr key={run.id}>
                    <td className="max-w-sm truncate font-medium text-white">
                      {run.name}
                    </td>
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
                    <td className="text-muted">{run.total_scores}</td>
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
    </div>
  )
}
