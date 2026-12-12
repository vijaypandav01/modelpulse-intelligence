const API_BASE = "/api/v1"

export interface User {
  id: string
  email: string
  full_name: string | null
  role: "admin" | "annotator" | "viewer"
  is_active: boolean
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export interface Project {
  id: string
  name: string
  description?: string | null
  category: string
  status: string
  owner_id: string
  created_at?: string
}

export interface Dataset {
  id: string
  name: string
  file_type: string
  status: string
  import_status: string
  row_count?: number
  valid_records?: number
  invalid_records?: number
  imported_test_cases?: number
  created_at: string
}

export interface TestCase {
  id: string
  prompt: string
  expected_answer?: string | null
  reference_context?: string | null
  evaluation_category?: string | null
  difficulty_level?: string | null
  status: string
  created_at: string
}

export interface ModelInfo {
  id: string
  name: string
  provider: string
  model_identifier: string
  category: string
  status: string
}

export interface Criterion {
  id: string
  name: string
  description?: string | null
  criterion_type: string
  min_score: number
  max_score: number
  weight: number
  is_mandatory: boolean
}

export interface Run {
  id: string
  project_id: string
  name: string
  description?: string | null
  status: string
  overall_weighted_score?: number | null
  total_criteria_evaluated: number
  total_scores: number
  created_at: string
}

export interface ModelResponseItem {
  id: string
  test_case_id: string
  model_id: string
  model_name: string
  project_id?: string | null
  prompt: string
  response_text: string
  tokens_used?: number | null
  cost_estimate?: number | null
  status: string
  created_at: string
}

export interface AnnotationItem {
  id: string
  project_id: string
  test_case_id: string
  annotator_id: string
  annotator_name: string
  model_response_id?: string | null
  status: string
  overall_score?: number | null
  comments?: string | null
  annotated_at: string
}

export interface HallucinationAnalytics {
  total_hallucination_flags: number
  type_breakdown: Record<string, number>
  severity_distribution: Record<string, number>
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem("token")
  const headers: Record<string, string> = {
    ...(options.body && !(options.body instanceof FormData)
      ? { "Content-Type": "application/json" }
      : {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...((options.headers as Record<string, string>) || {}),
  }

  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })

  if (response.status === 401) {
    localStorage.removeItem("token")
    localStorage.removeItem("user")
  }

  if (!response.ok) {
    let detail = `Request failed (${response.status})`
    try {
      const body = await response.json()
      if (typeof body.detail === "string") detail = body.detail
      else if (Array.isArray(body.detail)) detail = body.detail.map((d: any) => d.msg).join(", ")
      else if (typeof body.error === "string") detail = body.error
    } catch {
      /* ignore */
    }
    throw new Error(detail)
  }

  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export const api = {
  auth: {
    register: (data: { email: string; password: string; full_name?: string }) =>
      request<User>("/auth/register", { method: "POST", body: JSON.stringify(data) }),
    login: (data: { email: string; password: string }) =>
      request<AuthResponse>("/auth/login", { method: "POST", body: JSON.stringify(data) }),
    me: () => request<User>("/auth/me"),
  },
  projects: {
    list: () => request<Project[]>("/projects/"),
    create: (data: Record<string, unknown>) =>
      request<Project>("/projects/", { method: "POST", body: JSON.stringify(data) }),
    remove: (id: string) => request<void>(`/projects/${id}`, { method: "DELETE" }),
    testCases: (id: string) => request<TestCase[]>(`/projects/${id}/test-cases`),
  },
  datasets: {
    list: () => request<Dataset[]>("/datasets/"),
    upload: (file: File, projectId?: string) => {
      const form = new FormData()
      form.append("file", file)
      if (projectId) form.append("project_id", projectId)
      return request<Dataset>("/datasets/upload", { method: "POST", body: form })
    },
    testCases: (datasetId: string) =>
      request<TestCase[]>(`/datasets/${datasetId}/test-cases`),
  },
  models: {
    list: () => request<ModelInfo[]>("/models/"),
    create: (data: Record<string, unknown>) =>
      request<ModelInfo>("/models/", { method: "POST", body: JSON.stringify(data) }),
    remove: (id: string) => request<void>(`/models/${id}`, { method: "DELETE" }),
  },
  criteria: {
    list: () => request<Criterion[]>("/evaluations/criteria"),
    create: (data: Record<string, unknown>) =>
      request<Criterion>("/evaluations/criteria", { method: "POST", body: JSON.stringify(data) }),
  },
  responses: {
    list: (projectId?: string) =>
      request<ModelResponseItem[]>(
        `/responses/${projectId ? `?project_id=${projectId}` : ""}`
      ),
    create: (data: Record<string, unknown>) =>
      request<ModelResponseItem>("/responses/", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  annotations: {
    list: (projectId?: string) =>
      request<AnnotationItem[]>(
        `/annotations/${projectId ? `?project_id=${projectId}` : ""}`
      ),
    create: (data: Record<string, unknown>) =>
      request<AnnotationItem>("/annotations/", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    flagHallucination: (annotationId: string, data: Record<string, unknown>) =>
      request<unknown>(`/annotations/${annotationId}/hallucinations`, {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  runs: {
    list: (projectId?: string) =>
      request<Run[]>(`/evaluations/${projectId ? `?project_id=${projectId}` : ""}`),
    create: (data: Record<string, unknown>) =>
      request<Run>("/evaluations/", { method: "POST", body: JSON.stringify(data) }),
    score: (runId: string, data: Record<string, unknown>[]) =>
      request<unknown>(`/evaluations/${runId}/score`, {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  analytics: {
    overview: () => request<Record<string, number>>("/analytics/overview"),
    models: () => request<Record<string, any>>("/analytics/models"),
    annotators: () => request<Record<string, any>>("/analytics/annotators"),
    agreement: () => request<Record<string, any>>("/analytics/agreement"),
    hallucination: () =>
      request<HallucinationAnalytics>("/analytics/hallucination"),
    trends: () => request<Record<string, any>>("/analytics/trends"),
  },
  comparisons: {
    create: (modelIds: string[]) =>
      request<Record<string, any>>("/comparisons/", {
        method: "POST",
        body: JSON.stringify({ model_ids: modelIds }),
      }),
  },
  exports: {
    create: (exportType: "csv" | "json") =>
      request<{ filename: string; content_type: string; data: string }>("/exports/", {
        method: "POST",
        body: JSON.stringify({ export_type: exportType }),
      }),
  },
}

export function downloadText(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}
