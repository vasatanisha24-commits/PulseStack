const BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
let token = null;
let unauthorizedListener = null;

export function setAccessToken(value) {
  token = value || null;
}

export function onUnauthorized(listener) {
  unauthorizedListener = listener;
  return () => {
    if (unauthorizedListener === listener) unauthorizedListener = null;
  };
}

async function request(path, options = {}) {
  const requestToken = token;
  let response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(requestToken ? { Authorization: `Bearer ${requestToken}` } : {}),
        ...options.headers
      }
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('Cannot connect to PulseStack API. Check the backend server.');
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && requestToken && requestToken === token && path !== '/api/auth/login') {
      token = null;
      unauthorizedListener?.();
    }
    const detail = data?.detail;
    throw new Error(Array.isArray(detail)
      ? detail.map(item => item.msg).join(', ')
      : detail || `Request failed (${response.status})`);
  }
  return data;
}

async function publicStatus(slug,signal){
  const res=await fetch(BASE_URL+'/api/endpoints/status-page/public/'+encodeURIComponent(slug),{signal,cache:'no-store',referrerPolicy:'no-referrer'});
  if(!res.ok){
    const error=new Error(res.status===404?'This status page is unavailable or unpublished.':'Unable to load this status page.');
    error.status=res.status;
    throw error;
  }
  return res.json();
}

export const api = {
  publicStatus,
  statusSettings: signal => request('/api/endpoints/status-page/settings', { signal }),
  saveStatusSettings: data => request('/api/endpoints/status-page/settings', { method: 'PUT', body: JSON.stringify(data) }),
  publishStatus: () => request('/api/endpoints/status-page/publish', { method: 'POST' }),
  unpublishStatus: () => request('/api/endpoints/status-page/unpublish', { method: 'POST' }),
  rotateStatus: () => request('/api/endpoints/status-page/rotate', { method: 'POST' }),
  topology: signal => request('/api/endpoints/topology/snapshot', { signal }),
  topologyDetail: (id, signal) => request(`/api/endpoints/${id}/topology-detail`, { signal }),
  alertInbox: signal => request('/api/endpoints/alerts/inbox', { signal }),
  alertCount: signal => request('/api/endpoints/alerts/unread-count', { signal }),
  setAlertRule: (id, threshold) => request(`/api/endpoints/${id}/alert-rule`, { method: "PUT", body: JSON.stringify({ failure_threshold: threshold }) }),
  acknowledgeAlert: id => request(`/api/endpoints/alerts/${id}/acknowledge`, { method: "PUT" }),
  reliabilitySummary: (days, signal) => request(`/api/endpoints/reliability/summary?days=${days}`, { signal }),
  setReliabilityTarget: (id, target) => request(`/api/endpoints/${id}/reliability-target`, { method: "PUT", body: JSON.stringify({ target_basis_points: target }) }),
  register: data => request('/api/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  login: data => request('/api/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  profile: signal => request('/api/auth/me', { signal }),
  monitoringStatus: signal => request('/api/monitoring/status', { signal }),
  incidents: signal => request('/api/incidents/?limit=100', { signal }),
  health: signal => request('/health', { signal }),
  endpoints: signal => request('/api/endpoints/', { signal }),
  create: data => request('/api/endpoints/', { method: 'POST', body: JSON.stringify(data) }),
  setActive: (id, isActive) => request(`/api/endpoints/${id}/state`, { method: 'PATCH', body: JSON.stringify({ is_active: isActive }) }),
  remove: id => request(`/api/endpoints/${id}`, { method: 'DELETE' }),
  check: id => request(`/api/endpoints/${id}/check`, { method: 'POST' }),
  history: (id, signal) => request(`/api/endpoints/${id}/history`, { signal })
};
