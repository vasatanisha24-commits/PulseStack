import ServiceAnalytics from './ServiceAnalytics.jsx';
import LatencyInsights from './LatencyInsights.jsx';
import { Activity, Server, Clock, CheckCircle } from 'lucide-react';

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer
} from 'recharts';

import { formatTime } from '../lib/metrics.js';

export default function Overview({ metrics, endpoints, histories }) {
  const cards = [
    {
      title: 'Monitored endpoints',
      value: metrics.total,
      description: 'Registered services',
      icon: Server
    },
    {
      title: 'Operational',
      value: metrics.operational,
      description: `${metrics.down} unavailable`,
      icon: Activity
    },
    {
      title: 'Average latency',
      value: metrics.averageLatency === null
        ? '--'
        : `${metrics.averageLatency} ms`,
      description: 'Recorded response times',
      icon: Clock
    },
    {
      title: 'Check success rate',
      value: metrics.successRate === null
        ? '--'
        : `${metrics.successRate}%`,
      description: `${metrics.checks.length} recorded checks`,
      icon: CheckCircle
    }
  ];

  const chartData = metrics.checks
    .filter(check => Number.isFinite(check.response_time))
    .slice(0, 24)
    .reverse();

  return (
    <>
      <div className="metric-grid">
        {cards.map(({ icon: Icon, ...card }) => (
          <article className="metric-card" key={card.title}>
            <div className="metric-top">
              <span>{card.title}</span>
              <div className="metric-icon">
                <Icon size={18} />
              </div>
            </div>

            <strong>{card.value}</strong>
            <p>{card.description}</p>
          </article>
        ))}
      </div>

      <div className="panel chart-panel">
        <div className="panel-heading">
          <div>
            <h2>Response latency</h2>
            <p>Latest recorded checks across your services</p>
          </div>

          <span className="chart-unit">Milliseconds</span>
        </div>

        {chartData.length ? (
          <div className="chart-area">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient
                    id="latencyGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor="#46deb1" stopOpacity={0.3} />
                    <stop offset="100%" stopColor="#46deb1" stopOpacity={0} />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#26374a"
                  strokeDasharray="4 4"
                  vertical={false}
                />

                <XAxis
                  dataKey="checked_at"
                  tickFormatter={value =>
                    new Date(value).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit'
                    })
                  }
                  stroke="#8fa1b6"
                  fontSize={11}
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

                <Area
                  type="monotone"
                  dataKey="response_time"
                  stroke="#46deb1"
                  strokeWidth={2.5}
                  fill="url(#latencyGradient)"
                  dot={{ r: 3, fill: '#46deb1' }}
                  activeDot={{ r: 5 }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="empty-state chart-empty">
            <Activity size={32} />
            <h3>No monitoring history yet</h3>
            <p>Run an endpoint check to populate this chart.</p>
          </div>
        )}
      </div>
      <LatencyInsights checks={metrics.checks} />

      <ServiceAnalytics
        endpoints={endpoints}
        histories={histories}
      />
    </>
  );
}


