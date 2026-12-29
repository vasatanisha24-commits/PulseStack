import { useState } from 'react';

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts';

import { calculateLatency } from '../lib/latency.js';
import { formatTime } from '../lib/metrics.js';
import './ServiceAnalytics.css';

export default function ServiceAnalytics({
  endpoints,
  histories
}) {
  const [selectedId, setSelectedId] = useState('');

  const selected = endpoints.find(
    endpoint => String(endpoint.id) === selectedId
  ) || endpoints[0];

  if (!selected) return null;

  const checks = histories[selected.id] || [];

  const latency = calculateLatency(checks);

  const rate = checks.length
    ? (
      checks.filter(check => check.is_available).length /
      checks.length * 100
    ).toFixed(1)
    : null;

  const chartData = checks
    .filter(check => Number.isFinite(check.response_time))
    .slice(0, 24)
    .reverse();

  const stats = [
    {
      label: 'Check success rate',
      value: rate === null ? '--' : `${rate}%`
    },
    {
      label: 'p95 latency',
      value: latency.p95 === null
        ? '--'
        : `${Math.round(latency.p95)} ms`
    },
    {
      label: 'Maximum latency',
      value: latency.maximum === null
        ? '--'
        : `${Math.round(latency.maximum)} ms`
    },
    {
      label: 'Recorded checks',
      value: checks.length
    }
  ];

  return (
    <section className="panel">
      <div className="panel-heading service-analytics-heading">
        <div>
          <h2>Service performance</h2>
          <p>Analyze each monitored endpoint independently.</p>
        </div>

        <select
          className="service-selector"
          aria-label="Select endpoint for analytics"
          value={String(selected.id)}
          onChange={event => setSelectedId(event.target.value)}
        >
          {endpoints.map(endpoint => (
            <option
              key={endpoint.id}
              value={String(endpoint.id)}
            >
              {endpoint.name}
            </option>
          ))}
        </select>
      </div>

      <div className="service-performance-grid">
        {stats.map(stat => (
          <article key={stat.label}>
            <span>{stat.label}</span>
            <strong>{stat.value}</strong>
          </article>
        ))}
      </div>

      {chartData.length ? (
        <div className="chart-area">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid
                stroke="#26374a"
                strokeDasharray="4 4"
                vertical={false}
              />

              <XAxis
                dataKey="checked_at"
                stroke="#8fa1b6"
                fontSize={11}
                tickFormatter={value =>
                  new Date(value).toLocaleTimeString([], {
                    hour: '2-digit',
                    minute: '2-digit'
                  })
                }
              />

              <YAxis
                stroke="#8fa1b6"
                fontSize={11}
                width={45}
              />

              <Tooltip
                labelFormatter={formatTime}
                formatter={value => [`${value} ms`, 'Latency']}
                contentStyle={{
                  background: '#111c2c',
                  border: '1px solid #334155',
                  borderRadius: 10
                }}
              />

              <Line
                type="monotone"
                dataKey="response_time"
                stroke="#54c6ff"
                strokeWidth={2.5}
                dot={{ r: 3 }}
                activeDot={{ r: 5 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <div className="empty-state">
          No monitoring records for this service yet.
        </div>
      )}
    </section>
  );
}
