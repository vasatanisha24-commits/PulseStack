function csvCell(value) {
  let text = value == null ? '' : String(value);

  if (
    typeof value === 'string' &&
    (
      /^[\s\uFEFF]*[=+\-@]/.test(text) ||
      /^[\t\r\n]/.test(text)
    )
  ) {
    text = "'" + text;
  }

  return `"${text.replace(/"/g, '""')}"`;
}

export function createMonitoringCsv(checks) {
  const columns = [
    'Endpoint ID',
    'Service',
    'HTTP Status',
    'Response Time (ms)',
    'Availability',
    'Checked At',
    'Error'
  ];

  const rows = checks.map(check => [
    check.endpoint_id,
    check.endpointName,
    check.status_code,
    check.response_time,
    check.is_available ? 'Available' : 'Unavailable',
    check.checked_at,
    check.error_message
  ]);

  return [columns, ...rows]
    .map(row => row.map(csvCell).join(','))
    .join('\r\n');
}
