const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Erreur API");
  }
  return response.json();
}

export function startConsultation(patient) {
  return request("/consultation/start", {
    method: "POST",
    body: JSON.stringify({ patient }),
  });
}

export function resumeConsultation(payload) {
  return request("/consultation/resume", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchReport(threadId) {
  return request(`/consultation/${threadId}/report`);
}

