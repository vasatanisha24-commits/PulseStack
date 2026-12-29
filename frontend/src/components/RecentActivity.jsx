import { Activity } from 'lucide-react';
import { formatTime } from '../lib/metrics.js';

export default function RecentActivity({ checks }) {
  return (
    <section className="panel activity-panel" id="activity">
      <div className="panel-heading">
        <div>
          <h2>Recent activity</h2>
          <p>Latest monitoring events</p>
        </div>
      </div>

      {!checks.length ? (
        <div className="empty-state">
          <Activity size={28} />
          <p>No checks recorded.</p>
        </div>
      ) : (
        <div className="activity-list">
          {checks.slice(0, 6).map(check => (
            <article className="activity-item" key={check.id}>
              <span className={
                `event-dot ${check.is_available ? 'up' : 'down'}`
              } />

              <div>
                <strong>{check.endpointName}</strong>

                <p>
                  {check.is_available
                    ? `HTTP ${check.status_code} - Available`
                    : check.error_message ||
                      `HTTP ${check.status_code ?? 'unknown'} - Unavailable`}
                </p>

                <small>{formatTime(check.checked_at)}</small>
              </div>

              <span className="event-latency">
                {check.response_time != null
                  ? `${Math.round(check.response_time)} ms`
                  : '--'}
              </span>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
