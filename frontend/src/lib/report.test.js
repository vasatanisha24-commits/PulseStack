import test from 'node:test';
import assert from 'node:assert/strict';

import { createMonitoringCsv } from './report.js';

test('empty report includes headers', () => {
  const csv = createMonitoringCsv([]);

  assert.ok(csv.includes('Endpoint ID'));
  assert.equal(csv.split('\r\n').length, 1);
});

test('exports real numeric monitoring data', () => {
  const csv = createMonitoringCsv([{
    endpoint_id: 1,
    endpointName: 'GitHub API',
    status_code: 200,
    response_time: 120.5,
    is_available: true,
    checked_at: '2026-12-29T09:00:00Z'
  }]);

  assert.ok(csv.includes('"120.5"'));
  assert.ok(csv.includes('"Available"'));
  assert.equal(csv.split('\r\n').length, 2);
});

test('escapes quotes in service names', () => {
  const csv = createMonitoringCsv([{
    endpointName: 'API "Primary", Production'
  }]);

  assert.ok(
    csv.includes('"API ""Primary"", Production"')
  );
});

test('neutralizes spreadsheet formula-like names', () => {
  const csv = createMonitoringCsv([{
    endpointName: '=1+1'
  }]);

  assert.ok(csv.includes("\"'=1+1\""));
});
