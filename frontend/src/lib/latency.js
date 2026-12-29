export function calculateLatency(checks) {
  const values = checks
    .map(check => check.response_time)
    .filter(value =>
      Number.isFinite(value) && value >= 0
    )
    .sort((a, b) => a - b);

  if (!values.length) {
    return {
      count: 0,
      minimum: null,
      maximum: null,
      p95: null,
      p99: null
    };
  }

  function percentile(fraction) {
    const index = Math.ceil(
      fraction * values.length
    ) - 1;

    return values[Math.max(0, index)];
  }

  return {
    count: values.length,
    minimum: values[0],
    maximum: values[values.length - 1],
    p95: percentile(0.95),
    p99: percentile(0.99)
  };
}
