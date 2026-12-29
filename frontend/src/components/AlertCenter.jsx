import { useEffect, useRef, useState } from 'react';
import { api } from '../lib/api.js';
import './AlertCenter.css';

function Rule({ rule, busy, save }) {
  const [threshold, setThreshold] = useState(String(rule.failure_threshold));
  return <form className="alert-rule" onSubmit={event => {
    event.preventDefault();
    const n = Number(threshold);
    if (Number.isInteger(n) && n >= 1 && n <= 10) void save(rule.endpoint_id, n);
  }}>
    <label>{rule.name}<select value={threshold} onChange={event => setThreshold(event.target.value)} disabled={busy}>
      {Array.from({length:10}, (_, i) => i + 1).map(n => <option key={n} value={n}>{n} failed {n === 1 ? 'check' : 'checks'}</option>)}
    </select></label>
    <button className="button secondary-button" disabled={busy || Number(threshold) === rule.failure_threshold}>Save</button>
  </form>;
}

export default function AlertCenter() {
  const dialog = useRef(null);
  const pending = useRef(null);
  const [count, setCount] = useState(null);
  const [inbox, setInbox] = useState(null);
  const [filter, setFilter] = useState('all');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let active = true;
    let request;
    async function poll() {
      request?.abort();
      request = new AbortController();
      try {
        const result = await api.alertCount(request.signal);
        if (active) setCount(result.unread_open);
      } catch (err) {
        if (active && err.name !== 'AbortError') setCount(null);
      }
    }
    void poll();
    const timer = setInterval(() => void poll(), 30000);
    return () => { active = false; clearInterval(timer); request?.abort(); pending.current?.abort(); };
  }, []);

  async function load() {
    pending.current?.abort();
    const controller = new AbortController();
    pending.current = controller;
    setError('');
    setBusy(true);
    try {
      const data = await api.alertInbox(controller.signal);
      if (!controller.signal.aborted) setInbox(data);
      const result = await api.alertCount(controller.signal);
      if (!controller.signal.aborted) setCount(result.unread_open);
    } catch (err) {
      if (!controller.signal.aborted) setError(err.message);
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  async function mutate(action) {
    setBusy(true); setError('');
    try { await action(); if (dialog.current?.open) await load(); }
    catch (err) { setError(err.message); setBusy(false); }
  }

  const alerts = (inbox?.alerts ?? []).filter(alert => filter === 'all' ||
    (filter === 'open' && !alert.resolved_at) ||
    (filter === 'unread' && !alert.resolved_at && !alert.acknowledged_at));
  return <>
    <button className="button secondary-button alert-trigger" onClick={() => {
      dialog.current?.showModal(); setInbox(null); void load();
    }}>Alerts{count > 0 && <span className="alert-count" aria-label={count + ' unread open alerts'}>{count}</span>}</button>
    <dialog ref={dialog} className="alert-dialog" aria-labelledby="alert-title"
      onClose={() => { pending.current?.abort(); setBusy(false); }}>
      <div className="alert-shell">
        <header className="alert-header"><div><h2 id="alert-title">Alert inbox</h2><p>Review repeated failures and acknowledge active incidents.</p></div>
          <button className="button secondary-button" onClick={() => dialog.current?.close()}>Close</button></header>
        <div className="alert-toolbar">
          <label>Filter <select value={filter} onChange={event => setFilter(event.target.value)}>
            <option value="all">Latest alerts</option><option value="open">Open incidents</option><option value="unread">Unread open</option>
          </select></label>
          <button className="button secondary-button" disabled={busy} onClick={() => void load()}>Refresh</button>
        </div>
        {error && <p role="alert" className="alert-error">{error}</p>}
        {busy && !inbox && <p role="status">Loading alerts...</p>}
        {inbox && <>
          <section className="alert-list" aria-label="Latest 50 alerts">
            {!alerts.length && <p className="alert-empty">No matching alerts. Repeated monitoring failures will appear here.</p>}
            {alerts.map(alert => <article key={alert.id} className="alert-item">
              <span className={'alert-light ' + (alert.resolved_at ? 'resolved' : '')}/>
              <div className="alert-detail"><strong>{alert.name}</strong><p>{alert.failure_count} failed checks · {alert.last_status_code ?? 'No HTTP response'}</p>
                <small>{new Date(alert.created_at).toLocaleString()} · {alert.resolved_at ? 'Resolved' : 'Open'}</small></div>
              {alert.acknowledged_at ? <span className="alert-acknowledged">Acknowledged</span> :
                <button className="button secondary-button" disabled={busy} onClick={() => void mutate(() => api.acknowledgeAlert(alert.id))}>Acknowledge</button>}
            </article>)}
          </section>
          <section className="alert-rules"><h3>Failure thresholds</h3><p>Changes apply to future failed checks. One alert is created per incident.</p>
            {inbox.rules.map(rule => <Rule key={rule.endpoint_id + ':' + rule.failure_threshold} rule={rule} busy={busy}
              save={(id, n) => mutate(() => api.setAlertRule(id, n))}/>)}
          </section>
        </>}
      </div>
    </dialog>
  </>;
}
