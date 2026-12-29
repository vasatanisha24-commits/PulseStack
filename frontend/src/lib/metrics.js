export function calculateMetrics(endpoints, histories) {
  const checks = endpoints.flatMap(endpoint =>
    (histories[endpoint.id] || []).map(check => ({
      ...check,
      endpointName: endpoint.name
    }))
  ).sort((a, b) =>
    new Date(b.checked_at) - new Date(a.checked_at) ||
    b.id - a.id
  );

  const latest = Object.fromEntries(
    endpoints.map(endpoint => [
      endpoint.id,
      histories[endpoint.id]?.[0] || null
    ])
  );

  const operational = endpoints.filter(endpoint =>
    endpoint.is_active &&
    latest[endpoint.id]?.is_available
  ).length;

  const down = endpoints.filter(endpoint =>
    endpoint.is_active &&
    latest[endpoint.id] &&
    !latest[endpoint.id].is_available
  ).length;

  const latencyChecks = checks.filter(check =>
    Number.isFinite(check.response_time)
  );

  const averageLatency = latencyChecks.length
    ? Math.round(
        latencyChecks.reduce(
          (total, check) => total + check.response_time, 0
        ) / latencyChecks.length
      )
    : null;

  const successRate = checks.length
    ? (
        checks.filter(check => check.is_available).length /
        checks.length * 100
      ).toFixed(1)
    : null;

  return {
    total: endpoints.length,
    operational,
    down,
    averageLatency,
    successRate,
    checks,
    latest
  };
}

export function formatTime(value) {
  if (!value) return 'Not checked';

  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? 'Unknown'
    : date.toLocaleString();
}
