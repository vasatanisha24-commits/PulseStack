import { useEffect, useRef, useState } from 'react';
import { api } from '../lib/api.js';
import './Reliability.css';

const windows = [1, 7, 30];
const statusLabels = {
  no_data: 'No checks',
  meeting_target: 'Meeting target',
  below_target: 'Below target'
};
const number = new Intl.NumberFormat(undefined, { maximumFractionDigits: 3 });

function duration(seconds) {
  if (seconds < 60) return Math.round(seconds) + 's';
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return minutes + 'm';
  const hours = Math.floor(minutes / 60);
  return hours + 'h ' + (minutes % 60) + 'm';
}

function downloadReport(report) {
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'pulsestack-reliability-' + report.window_days + 'd.json';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function ServiceRow({ service, saving, onSave }) {
  const [target, setTarget] = useState((service.target_basis_points / 100).toFixed(2));
  const validTarget = target.trim() !== '' && Number.isFinite(Number(target))
      && Number(target) >= 90 && Number(target) <= 100;
  const bps = Math.round(Number(target) * 100);
  return (
    <article className="reliability-service">
      <div className="reliability-service-heading">
        <div>
          <h3>{service.name}</h3>
          <small>{service.is_active ? 'Monitoring enabled' : 'Monitoring paused'}</small>
        </div>
        <span className={'reliability-status ' + service.status}>{statusLabels[service.status]}</span>
      </div>
      <div className="reliability-rate">
        <strong>{service.success_rate === null ? '—' : number.format(service.success_rate) + '%'}</strong>
        <span>Observed check success</span>
      </div>
      <div className="reliability-meter" role="img"
        aria-label={service.success_rate === null ? 'No check data' : 'Check success ' + service.success_rate + ' percent, target ' + service.target_basis_points / 100 + ' percent'}>
        <div className={'reliability-meter-fill ' + service.status} style={{ width: (service.success_rate ?? 0) + '%' }} />
        <span className="reliability-meter-goal" style={{ left: (service.target_basis_points / 100) + '%' }} />
      </div>
      <div className="reliability-facts">
        <div><span>Checks</span><strong>{service.sample_count}</strong></div>
        <div><span>Failed / allowed</span><strong>{service.failed_checks} / {service.allowed_failed_checks}</strong></div>
        <div><span>Incident span</span><strong>{duration(service.observed_incident_seconds)}</strong></div>
        <div><span>Open / resolved</span><strong>{service.open_incidents} / {service.resolved_incidents}</strong></div>
      </div>
      {service.low_sample_count && <p className="reliability-note">Limited sample: fewer than 20 recorded checks.</p>}
      <form className="reliability-target" onSubmit={event => {
        event.preventDefault();
        if (validTarget && bps !== service.target_basis_points) onSave(service.endpoint_id, bps);
      }}>
        <label>
          Check-success target (%)
          <input type="number" min="90" max="100" step="0.01" required value={target}
            onChange={event => setTarget(event.target.value)} disabled={saving} />
        </label>
        <button className="button secondary-button" disabled={saving || !validTarget || bps === service.target_basis_points}>
          {saving ? 'Saving...' : 'Save target'}
        </button>
      </form>
    </article>
  );
}

export default function Reliability() {
  const dialog = useRef(null);
  const pending = useRef(null);
  const [days, setDays] = useState(7);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [savingId, setSavingId] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => () => pending.current?.abort(), []);

  async function load(windowDays) {
    pending.current?.abort();
    const controller = new AbortController();
    pending.current = controller;
    setLoading(true);
    setError('');
    setReport(null);
    try {
      const data = await api.reliabilitySummary(windowDays, controller.signal);
      if (!controller.signal.aborted) setReport(data);
    } catch (err) {
      if (!controller.signal.aborted) setError(err.message || 'Unable to load reliability report');
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }

  function open() {
    dialog.current?.showModal();
    void load(days);
  }

  function close() {
    pending.current?.abort();
    setLoading(false);
  }

  async function saveTarget(id, target) {
    setSavingId(id);
    setError('');
    try {
      await api.setReliabilityTarget(id, target);
      if (dialog.current?.open) await load(days);
    } catch (err) {
      setError(err.message || 'Unable to save target');
    } finally {
      setSavingId(null);
    }
  }

  const rows = report?.services ?? [];
  const measured = rows.filter(row => row.status !== 'no_data');
  const meeting = measured.filter(row => row.status === 'meeting_target').length;
  const below = measured.length - meeting;
  const checks = rows.reduce((sum, row) => sum + row.sample_count, 0);

  return (
    <>
      <button className="button secondary-button" type="button" onClick={open}>Reliability</button>
      <dialog ref={dialog} className="reliability-dialog" aria-labelledby="reliability-title" onClose={close}>
        <div className="reliability-shell">
          <header className="reliability-header">
            <div>
              <h2 id="reliability-title">Service reliability</h2>
              <p>Check-success objectives and observed incident spans.</p>
            </div>
            <button type="button" className="reliability-close" aria-label="Close reliability" onClick={() => dialog.current?.close()}>×</button>
          </header>
          <div className="reliability-toolbar">
            <div className="reliability-window" aria-label="Reporting window">
              {windows.map(windowDays => (
                <button key={windowDays} type="button" aria-pressed={days === windowDays}
                  disabled={savingId !== null} onClick={() => { setDays(windowDays); void load(windowDays); }}>
                  {windowDays}d
                </button>
              ))}
            </div>
            <div className="reliability-tools">
              <button className="button secondary-button" type="button" disabled={loading || savingId !== null} onClick={() => void load(days)}>Refresh</button>
              <button className="button secondary-button" type="button" disabled={!report || loading || savingId !== null} onClick={() => downloadReport(report)}>Export JSON</button>
            </div>
          </div>
          {error && <p className="reliability-error" role="alert">{error}</p>}
          {loading && <p className="reliability-empty" role="status">Calculating reliability...</p>}
          {report && <>
            <section className="reliability-totals" aria-label="Reliability overview">
              <div><span>Meeting target</span><strong className="reliability-green">{meeting}</strong></div>
              <div><span>Below target</span><strong className="reliability-amber">{below}</strong></div>
              <div><span>No check data</span><strong>{rows.length - measured.length}</strong></div>
              <div><span>Recorded checks</span><strong>{checks}</strong></div>
            </section>
            <p className="reliability-explainer">These objectives use recorded successful checks, not continuous uptime. Incident spans show time between observed failures and recovery (or the report end if unresolved).</p>
            {rows.length === 0 ? <p className="reliability-empty">Add a monitored endpoint to start tracking reliability.</p> :
              <section className="reliability-grid">
                {rows.map(service => <ServiceRow key={service.endpoint_id + ':' + service.target_basis_points}
                  service={service} saving={savingId !== null} onSave={saveTarget} />)}
              </section>}
          </>}
        </div>
      </dialog>
    </>
  );
}
