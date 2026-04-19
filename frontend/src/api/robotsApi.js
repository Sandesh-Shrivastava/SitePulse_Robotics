const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function req(path, options = {}) {
  const res = await fetch(`${BASE}/api${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) throw new Error(`API ${path} → ${res.status}`)
  return res.json()
}

export const robotsApi = {
  list: () => req('/robots/'),
  get: (id) => req(`/robots/${id}`),
}

export const commandsApi = {
  dispatch: (body) => req('/commands/', { method: 'POST', body: JSON.stringify(body) }),
  history: (robotId, limit = 20) => req(`/commands/${robotId}?limit=${limit}`),
}

export const tasksApi = {
  list: (robotId) => req(`/tasks/${robotId ? `?robot_id=${robotId}` : ''}`),
}

export const telemetryApi = {
  history: (robotId, limit = 100) => req(`/telemetry/history?robot_id=${robotId}&limit=${limit}`),
}
