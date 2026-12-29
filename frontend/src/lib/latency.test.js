import test from 'node:test';
import assert from 'node:assert/strict';

import { calculateLatency } from './latency.js';

test('empty samples return unavailable metrics', () => {
  const result = calculateLatency([]);

  assert.equal(result.count, 0);
  assert.equal(result.p95, null);
  assert.equal(result.p99, null);
});

test('calculates nearest-rank percentiles', () => {
  const checks = Array.from(
    { length: 100 },
    (_, index) => ({
      response_time: index + 1
    })
  );

  const result = calculateLatency(checks);

  assert.equal(result.minimum, 1);
  assert.equal(result.maximum, 100);
  assert.equal(result.p95, 95);
  assert.equal(result.p99, 99);
});

test('ignores missing and invalid latency samples', () => {
  const result = calculateLatency([
    { response_time: null },
    { response_time: -1 },
    { response_time: Infinity },
    { response_time: 120 }
  ]);

  assert.equal(result.count, 1);
  assert.equal(result.p95, 120);
});

test('handles real monitoring sample values', () => {
  const values = [
    497.14, 801.05, 353.03,
    289.07, 344.54, 308.46, 317.2
  ];

  const result = calculateLatency(
    values.map(response_time => ({ response_time }))
  );

  assert.equal(result.minimum, 289.07);
  assert.equal(result.maximum, 801.05);
  assert.equal(result.p95, 801.05);
});
