export default function Infrastructure({ metrics }) {
  const operational = metrics.operational;
  const down = metrics.down;
  const total = metrics.total;

  const state = down > 0
    ? 'degraded'
    : total > 0 && operational === total
      ? 'operational'
      : 'pending';

  return (
    <section className={`infrastructure ${state}`}>
      <div className="infrastructure-copy">
        <div className="system-label">
          <span className="signal-dot" />
          Monitoring workspace
        </div>

        <h2>Know your<br />infrastructure.</h2>

        <p>
          Track the availability, performance and reliability
          of your connected services.
        </p>

        <div className="hero-stats">
          <div>
            <strong>{total}</strong>
            <span>Endpoints</span>
          </div>
          <div>
            <strong>{operational}</strong>
            <span>Operational</span>
          </div>
          <div>
            <strong>{down}</strong>
            <span>Unavailable</span>
          </div>
        </div>
      </div>

      <div className="scene" aria-hidden="true">
        <div className="scene-glow" />
        <div className="iso-platform">
          <div className="connection connection-one" />
          <div className="connection connection-two" />

          {[0, 1, 2, 3].map(index => (
            <div className={`server server-${index}`} key={index}>
              <div className="server-top" />
              <div className="server-front">
                <i /><i /><i />
              </div>
              <div className="server-side" />
            </div>
          ))}

          <div className="platform-ring" />
        </div>

        <div className="floating-indicator">
          <span className="signal-dot" />
          {state === 'operational'
            ? 'Services operational'
            : state === 'degraded'
              ? 'Service issue detected'
              : 'Awaiting monitoring data'}
        </div>
      </div>
    </section>
  );
}

