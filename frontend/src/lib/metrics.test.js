import test from 'node:test';
import assert from 'node:assert/strict';
import { calculateMetrics } from './metrics.js';

test('empty monitoring workspace', () => {
  const result = calculateMetrics([], {});
  assert.equal(result.total, 0);
  assert.equal(result.averageLatency, null);
  assert.equal(result.successRate, null);
});

test('calculates metrics from recorded checks', () => {
  const result = calculateMetrics(
    [{ id: 1, name: 'API', is_active: true }],
    {
      1: [
        {
          id: 2,
          is_available: true,
          response_time: 100,
          checked_at: '2026-12-29T10:00:00Z'
        },
        {
          id: 1,
          is_available: false,
          response_time: 300,
          checked_at: '2026-12-29T09:00:00Z'
        }
      ]
    }
  );

  assert.equal(result.operational, 1);
  assert.equal(result.averageLatency, 200);
  assert.equal(result.successRate, '50.0');
});
