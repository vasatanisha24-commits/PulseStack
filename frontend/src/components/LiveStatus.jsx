import { Activity, Clock } from 'lucide-react';
import './LiveStatus.css';

export default function LiveStatus({
  scheduler,
  connected,
  lastSync
}) {
  const running = connected && scheduler?.running;

  const title = !connected
    ? 'Monitoring status unavailable'
    : running
      ? 'Automatic monitoring active'
      : scheduler?.enabled
        ? 'Monitoring worker not running'
        : 'Automatic monitoring paused';

  return (
    <section className="live-strip">
      <div className="live-strip-main">
        <div className={`live-symbol ${running ? 'active' : ''}`}>
          <Activity size={21} />
        </div>

        <div>
          <strong>{title}</strong>
          <p>
            {running
              ? `Scheduled checks every ${scheduler.interval_seconds} seconds`
              : 'Manual monitoring remains available'}
          </p>
        </div>
      </div>

      <div className="live-sync">
        <Clock size={16} />
        <div>
          <small>Last synchronized</small>
          <strong>
            {lastSync
              ? new Date(lastSync).toLocaleTimeString()
              : 'Not yet synchronized'}
          </strong>
        </div>
      </div>
    </section>
  );
}
