import { useState } from 'react';
import { Activity, CheckCircle, Clock } from 'lucide-react';
import { formatTime } from '../lib/metrics.js';
import './Incidents.css';

function durationText(seconds) {
  if (seconds < 60) return `${seconds}s`;

  const minutes = Math.floor(seconds / 60);

  if (minutes < 60) return `${minutes}m`;

  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
}

export default function Incidents({ incidents }) {
  const [filter, setFilter] = useState('all');

  const visible = incidents.filter(incident =>
    filter === 'all' || incident.status === filter
  );

  const active = incidents.filter(incident =>
    incident.status === 'open'
  ).length;

  const resolved = incidents.filter(incident =>
    incident.status === 'resolved'
  ).length;

  return (
    <section className="panel" id="incidents">
      <div className="panel-heading">
        <div>
          <h2>Incident management</h2>
          <p>Detected failures and service recovery events</p>
        </div>
      </div>

      <div className="incident-metrics">
        <div className="incident-metric">
          <Activity size={20} />
          <strong>{active}</strong>
          <span>Open incidents</span>
        </div>

        <div className="incident-metric resolved">
          <CheckCircle size={20} />
          <strong>{resolved}</strong>
          <span>Resolved incidents</span>
        </div>
      </div>

      <div className="incident-filters">
        {['all', 'open', 'resolved'].map(value => (
          <button
            key={value}
            className={
              `incident-filter ${filter === value ? 'selected' : ''}`
            }
            aria-pressed={filter === value}
            onClick={() => setFilter(value)}
          >
            {value.charAt(0).toUpperCase() + value.slice(1)}
          </button>
        ))}
      </div>

      {!visible.length ? (
        <div className="empty-state">
          <CheckCircle size={32} />
          <h3>No incidents in this view</h3>
          <p>Detected failures and recoveries will appear here.</p>
        </div>
      ) : (
        <div className="incident-list">
          {visible.map(incident => (
            <article
              className={`incident-entry ${incident.status}`}
              key={incident.id}
            >
              <div className="incident-entry-icon">
                {incident.status === 'open'
                  ? <Activity size={20} />
                  : <CheckCircle size={20} />}
              </div>

              <div className="incident-details">
                <div className="incident-title">
                  <strong>{incident.endpoint_name}</strong>

                  <span className="incident-tag">
                    {incident.status === 'open'
                      ? 'Open'
                      : 'Resolved'}
                  </span>
                </div>

                <p>
                  {incident.last_error ||
                    `Last failure: HTTP ${incident.last_status_code ?? 'N/A'}`}
                </p>

                <small>
                  Started: {formatTime(incident.opened_at)}
                </small>

                {incident.resolved_at && (
                  <small>
                    Recovered: {formatTime(incident.resolved_at)}
                  </small>
                )}
              </div>

              <div className="incident-duration">
                <Clock size={15} />

                <strong>
                  {durationText(incident.duration_seconds)}
                </strong>

                <small>
                  {incident.failure_count} failed checks
                </small>
              </div>
            </article>
          ))}
        </div>
      )}

      <p className="incident-footnote">
        Showing up to 100 incidents. Duration is measured from the first
        detected failure to recovery or the latest synchronization.
      </p>
    </section>
  );
}
