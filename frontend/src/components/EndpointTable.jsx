import { Globe, RefreshCw, Trash2 } from 'lucide-react';
import { formatTime } from '../lib/metrics.js';

export default function EndpointTable({
  endpoints,
  latest,
  onCheck,
  onRemove,
  busy
}) {
  return (
    <section className="panel" id="endpoints">
      <div className="panel-heading">
        <div>
          <h2>Monitored endpoints</h2>
          <p>Manage services and execute availability checks.</p>
        </div>
        <span className="count-badge">{endpoints.length}</span>
      </div>

      {!endpoints.length ? (
        <div className="empty-state">
          <Globe size={32} />
          <h3>No connected services</h3>
          <p>Register an endpoint to begin monitoring.</p>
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
              {endpoints.map(endpoint => {
                const check = latest[endpoint.id];

                const status = !endpoint.is_active
                  ? 'Inactive'
                  : !check
                    ? 'Pending'
                    : check.is_available
                      ? 'Operational'
                      : 'Unavailable';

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
                        {status}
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
                          aria-label={`Check ${endpoint.name}`}
                          title="Run monitoring check"
                          disabled={busy || !endpoint.is_active}
                          onClick={() => onCheck(endpoint.id)}
                        >
                          <RefreshCw size={17} />
                        </button>

                        <button
                          className="icon-button delete-button"
                          aria-label={`Delete ${endpoint.name}`}
                          title="Delete endpoint"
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
    </section>
  );
}
