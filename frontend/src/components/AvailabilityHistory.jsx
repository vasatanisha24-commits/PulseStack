import { formatTime } from '../lib/metrics.js';
import './AvailabilityHistory.css';

export default function AvailabilityHistory({
  endpoints,
  histories
}) {
  return (
    <section className="panel availability-panel">
      <div className="panel-heading">
        <div>
          <h2>Service availability</h2>
          <p>Latest 30 recorded checks per endpoint</p>
        </div>
      </div>

      {!endpoints.length ? (
        <div className="empty-state">
          Register an endpoint to view availability.
        </div>
      ) : (
        <div className="availability-list">
          {endpoints.map(endpoint => {
            const checks = (
              histories[endpoint.id] || []
            ).slice(0, 30).reverse();

            const successful = checks.filter(
              check => check.is_available
            ).length;

            const rate = checks.length
              ? (successful / checks.length * 100).toFixed(1)
              : null;

            return (
              <article
                className="availability-service"
                key={endpoint.id}
              >
                <div className="availability-heading">
                  <div>
                    <strong>{endpoint.name}</strong>
                    <small>
                      {checks.length} recorded checks
                    </small>
                  </div>

                  <span className="availability-rate">
                    {rate === null ? '--' : `${rate}%`}
                  </span>
                </div>

                {checks.length ? (
                  <div className="availability-bars">
                    {checks.map(check => (
                      <span
                        key={check.id}
                        className={
                          `availability-bar ${check.is_available ? 'up' : 'down'}`
                        }
                        title={[
                          formatTime(check.checked_at),
                          check.is_available ? 'Successful' : 'Failed',
                          `HTTP ${check.status_code ?? 'N/A'}`,
                          check.response_time == null
                            ? 'No latency recorded'
                            : `${check.response_time} ms`
                        ].join(' | ')}
                        aria-hidden="true"
                      />
                    ))}
                  </div>
                ) : (
                  <p className="availability-empty">
                    Awaiting first monitoring check
                  </p>
                )}

                <small className="availability-summary">
                  {successful} successful, {checks.length - successful} failed
                </small>
              </article>
            );
          })}
        </div>
      )}

      <div className="availability-legend">
        <span><i className="up" /> Successful</span>
        <span><i className="down" /> Failed</span>
      </div>
    </section>
  );
}
