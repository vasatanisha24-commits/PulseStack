import { calculateLatency } from '../lib/latency.js';
import './LatencyInsights.css';

export default function LatencyInsights({ checks }) {
  const summary = calculateLatency(checks);

  const metrics = [
    {
      label: 'Minimum',
      value: summary.minimum,
      description: 'Fastest response'
    },
    {
      label: 'Maximum',
      value: summary.maximum,
      description: 'Slowest response'
    },
    {
      label: 'p95 latency',
      value: summary.p95,
      description: '95th percentile'
    },
    {
      label: 'p99 latency',
      value: summary.p99,
      description: '99th percentile'
    }
  ];

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <h2>Latency distribution</h2>
          <p>Performance metrics across {summary.count} recorded samples</p>
        </div>
      </div>

      <div className="latency-grid">
        {metrics.map(metric => (
          <article className="latency-stat" key={metric.label}>
            <span>{metric.label}</span>

            <strong>
              {metric.value === null
                ? '--'
                : Math.round(metric.value)}
              {metric.value !== null && <small> ms</small>}
            </strong>

            <p>{metric.description}</p>
          </article>
        ))}
      </div>

      {summary.count > 0 && summary.count < 20 && (
        <p className="latency-note">
          Limited sample size. Percentile estimates will become more
          informative as additional checks are recorded.
        </p>
      )}
    </section>
  );
}
