const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with ${response.status}`);
  }
  return response.json();
}

export function fetchStats() {
  return request("/api/stats");
}

export function troubleshoot(payload) {
  return request("/api/troubleshoot", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
