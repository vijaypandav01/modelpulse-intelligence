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
import { api, type ModelInfo } from "@/services/api"

const categories = ["GPT-family", "Claude-family", "Gemini-family", "Llama-family", "Custom"]

export default function Models() {
  const { toast } = useToast()
  const models = useAsync(() => api.models.list())
  const [name, setName] = useState("")
  const [provider, setProvider] = useState("")
  const [identifier, setIdentifier] = useState("")
  const [category, setCategory] = useState(categories[0])
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")

  const create = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError("")
    try {
      await api.models.create({
        name,
        provider,
        model_identifier: identifier,
        category,
      })
      setName("")
      setProvider("")
      setIdentifier("")
      toast("Model registered", "success")
      models.reload()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to register model")
    } finally {
      setSaving(false)
    }
  }

  const remove = async (model: ModelInfo) => {
    if (!window.confirm(`Remove model "${model.name}"?`)) return
    try {
      await api.models.remove(model.id)
      toast("Model removed", "success")
      models.reload()
    } catch (err) {
      toast(err instanceof Error ? err.message : "Delete failed", "error")
    }
  }

  return (
    <div>
      <PageHeader
        title="Models"
        subtitle="Register the AI models you want to benchmark"
      />

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <h2 className="mb-4 font-semibold text-white">Register model</h2>
          <form onSubmit={create} className="space-y-4">
            {error && <ErrorBanner message={error} />}
            <Field label="Display name">
              <Input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="GPT-4o"
                required
              />
            </Field>
            <Field label="Provider">
              <Input
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                placeholder="OpenAI"
                required
              />
            </Field>
            <Field label="Model identifier">
              <Input
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="gpt-4o"
                required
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
              {saving ? "Registering..." : "Register model"}
            </Button>
          </form>
        </Card>

        <div className="lg:col-span-2">
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-semibold text-white">Registered models</h2>
              <Badge tone="neutral">{models.data?.length ?? 0}</Badge>
            </div>

            {models.loading ? (
              <Spinner label="Loading models..." />
            ) : models.error ? (
              <ErrorBanner message={models.error} />
            ) : !models.data || models.data.length === 0 ? (
              <EmptyState
                title="No models registered"
                message="Add the models you want to compare and evaluate."
              />
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Provider</th>
                      <th>Identifier</th>
                      <th>Category</th>
                      <th>Status</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    {models.data.map((model) => (
                      <tr key={model.id}>
                        <td className="font-medium text-white">{model.name}</td>
                        <td className="text-muted">{model.provider}</td>
                        <td>
                          <code className="rounded bg-panel px-2 py-0.5 text-xs text-primary">
                            {model.model_identifier}
                          </code>
                        </td>
                        <td className="text-muted">{model.category}</td>
                        <td>
                          <Badge tone={model.status === "active" ? "success" : "neutral"}>
                            {model.status}
                          </Badge>
                        </td>
                        <td className="text-right">
                          <Button variant="danger" onClick={() => remove(model)}>
                            Remove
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
