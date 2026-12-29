const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000'
).replace(/\/+$/, '');

async function request(path, options = {}) {
  let response;

  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      }
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error(
      'Cannot connect to PulseStack API. Check the backend server.'
    );
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const detail = data?.detail;

    throw new Error(
      Array.isArray(detail)
        ? detail.map(item => item.msg).join(', ')
        : detail || `Request failed (${response.status})`
    );
  }

  return data;
}

export const api = {
  monitoringStatus: (signal) =>
    request('/api/monitoring/status', { signal }),

  incidents: (signal) =>
    request('/api/incidents/?limit=100', { signal }),

  health: (signal) =>
    request('/health', { signal }),

  endpoints: (signal) =>
    request('/api/endpoints/', { signal }),

  create: (data) =>
    request('/api/endpoints/', {
      method: 'POST',
      body: JSON.stringify(data)
    }),

  setActive: (id, isActive) =>
    request(`/api/endpoints/${id}/state`, {
      method: 'PATCH',
      body: JSON.stringify({ is_active: isActive })
    }),

  remove: (id) =>
    request(`/api/endpoints/${id}`, {
      method: 'DELETE'
    }),

  check: (id) =>
    request(`/api/endpoints/${id}/check`, {
      method: 'POST'
    }),

  history: (id, signal) =>
    request(`/api/endpoints/${id}/history`, {
      signal
    })
};



