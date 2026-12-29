import { useState } from 'react';

import {
  Globe,
  RefreshCw,
  Trash2,
  Pause,
  Play,
  Search
} from 'lucide-react';

import { formatTime } from '../lib/metrics.js';
import './EndpointTable.css';

function endpointStatus(endpoint, check) {
  if (!endpoint.is_active) return 'Inactive';
  if (!check) return 'Pending';

  return check.is_available
    ? 'Operational'
    : 'Unavailable';
}

export default function EndpointTable({
  endpoints,
  latest,
  onCheck,
  onRemove,
  onToggle,
  busy
}) {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');

  const query = search.trim().toLowerCase();

  const visible = endpoints.filter(endpoint => {
    const status = endpointStatus(
      endpoint,
      latest[endpoint.id]
    ).toLowerCase();

    const matchesSearch = (
      endpoint.name.toLowerCase().includes(query) ||
      endpoint.url.toLowerCase().includes(query)
    );

    return matchesSearch &&
      (filter === 'all' || status === filter);
  });

  return (
    <section className="panel" id="endpoints">
      <div className="panel-heading">
        <div>
          <h2>Monitored endpoints</h2>
          <p>Manage connected services and monitoring activity.</p>
        </div>

        <span className="count-badge">
          {endpoints.length}
        </span>
      </div>

      <div className="endpoint-toolbar">
        <div className="endpoint-search">
          <Search size={17} />

          <input
            aria-label="Search endpoints"
            placeholder="Search by service name or URL..."
            value={search}
            onChange={event => setSearch(event.target.value)}
          />
        </div>

        <select
          aria-label="Filter by endpoint status"
          value={filter}
          onChange={event => setFilter(event.target.value)}
        >
          <option value="all">All statuses</option>
          <option value="operational">Operational</option>
          <option value="unavailable">Unavailable</option>
          <option value="pending">Pending</option>
          <option value="inactive">Paused</option>
        </select>
      </div>

      {!visible.length ? (
        <div className="empty-state">
          <Globe size={32} />

          <h3>
            {endpoints.length
              ? 'No matching endpoints'
              : 'No connected services'}
          </h3>

          <p>
            {endpoints.length
              ? 'Try a different search or filter.'
              : 'Register an endpoint to begin monitoring.'}
          </p>
        </div>
      ) : (
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Service</th>
                <th>Status</th>
                <th>Latency</th>
                <th>HTTP</th>
                <th>Last checked</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {visible.map(endpoint => {
                const check = latest[endpoint.id];

                const status = endpointStatus(
                  endpoint, check
                );

                return (
                  <tr key={endpoint.id}>
                    <td>
                      <div className="service-cell">
                        <div className="service-icon">
                          <Globe size={18} />
                        </div>

                        <div>
                          <strong>{endpoint.name}</strong>
                          <small>{endpoint.url}</small>
                        </div>
                      </div>
                    </td>

                    <td>
                      <span className={`status-pill ${status.toLowerCase()}`}>
                        <span />
                        {status === 'Inactive' ? 'Paused' : status}
                      </span>
                    </td>

                    <td>
                      {check?.response_time != null
                        ? `${Math.round(check.response_time)} ms`
                        : '--'}
                    </td>

                    <td>{check?.status_code ?? '--'}</td>

                    <td className="timestamp">
                      {formatTime(check?.checked_at)}
                    </td>

                    <td>
                      <div className="table-actions">
                        <button
                          className="icon-button"
                          title="Run monitoring check"
                          aria-label={`Check ${endpoint.name}`}
                          disabled={busy || !endpoint.is_active}
                          onClick={() => onCheck(endpoint.id)}
                        >
                          <RefreshCw size={17} />
                        </button>

                        <button
                          className="icon-button"
                          title={
                            endpoint.is_active
                              ? 'Pause monitoring'
                              : 'Resume monitoring'
                          }
                          aria-label={
                            `${endpoint.is_active ? 'Pause' : 'Resume'} ${endpoint.name}`
                          }
                          disabled={busy}
                          onClick={() => onToggle(
                            endpoint.id,
                            !endpoint.is_active
                          )}
                        >
                          {endpoint.is_active
                            ? <Pause size={17} />
                            : <Play size={17} />}
                        </button>

                        <button
                          className="icon-button delete-button"
                          title="Delete endpoint"
                          aria-label={`Delete ${endpoint.name}`}
                          disabled={busy}
                          onClick={() => {
                            if (window.confirm(
                              `Delete ${endpoint.name} and its monitoring history?`
                            )) {
                              onRemove(endpoint.id);
                            }
                          }}
                        >
                          <Trash2 size={17} />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      <div className="endpoint-table-footer">
        Showing {visible.length} of {endpoints.length} endpoints
      </div>
    </section>
  );
}
