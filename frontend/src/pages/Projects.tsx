import { useState } from "react"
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
import { api, type Project } from "@/services/api"

const categories = [
  "General LLM Evaluation",
  "Coding Evaluation",
  "Mathematical Reasoning",
  "Question Answering",
  "Summarization",
  "Translation",
  "Multilingual Evaluation",
  "Instruction Following",
]

export default function Projects() {
  const { toast } = useToast()
  const projects = useAsync(() => api.projects.list())
  const [name, setName] = useState("")
  const [description, setDescription] = useState("")
  const [category, setCategory] = useState(categories[0])
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")

  const create = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError("")
    try {
      await api.projects.create({ name, description, category })
      setName("")
      setDescription("")
      toast("Project created", "success")
      projects.reload()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create project")
    } finally {
      setSaving(false)
    }
  }

  const remove = async (project: Project) => {
    if (!window.confirm(`Delete project "${project.name}"?`)) return
    try {
      await api.projects.remove(project.id)
      toast("Project deleted", "success")
      projects.reload()
    } catch (err) {
      toast(err instanceof Error ? err.message : "Delete failed", "error")
    }
  }

  return (
    <div>
      <PageHeader title="Projects" subtitle="Organise evaluations into focused workspaces" />

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <h2 className="mb-4 font-semibold text-white">Create project</h2>
          <form onSubmit={create} className="space-y-4">
            {error && <ErrorBanner message={error} />}
            <Field label="Name">
              <Input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Customer support quality"
                required
              />
            </Field>
            <Field label="Description">
              <Input
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="What are you evaluating?"
              />
            </Field>
            <Field label="Category">
              <Select value={category} onChange={(e) => setCategory(e.target.value)}>
                {categories.map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </Select>
            </Field>
            <Button type="submit" className="w-full" disabled={saving}>
              {saving ? "Creating..." : "Create project"}
            </Button>
          </form>
        </Card>

        <div className="lg:col-span-2">
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-semibold text-white">All projects</h2>
              <Badge tone="neutral">{projects.data?.length ?? 0}</Badge>
            </div>

            {projects.loading ? (
              <Spinner label="Loading projects..." />
            ) : projects.error ? (
              <ErrorBanner message={projects.error} />
            ) : !projects.data || projects.data.length === 0 ? (
              <EmptyState
                title="No projects yet"
                message="Create a project to start uploading datasets and running evaluations."
              />
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Project</th>
                      <th>Category</th>
                      <th>Status</th>
                      <th>Created</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    {projects.data.map((project) => (
                      <tr key={project.id}>
                        <td>
                          <p className="font-medium text-white">{project.name}</p>
                          {project.description && (
                            <p className="max-w-sm truncate text-xs text-muted">
                              {project.description}
                            </p>
                          )}
                        </td>
                        <td className="text-muted">{project.category}</td>
                        <td>
                          <Badge tone={project.status === "active" ? "success" : "neutral"}>
                            {project.status}
                          </Badge>
                        </td>
                        <td className="text-muted">
                          {project.created_at
                            ? new Date(project.created_at).toLocaleDateString()
                            : "—"}
                        </td>
                        <td className="text-right">
                          <Button variant="danger" onClick={() => remove(project)}>
                            Delete
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </div>
      </div>
    </div>
  )
}
