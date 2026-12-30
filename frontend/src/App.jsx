import StatusSettings from './components/StatusSettings.jsx';
import Topology from './components/Topology.jsx';
import AlertCenter from './components/AlertCenter.jsx';
import Reliability from './components/Reliability.jsx';
import { useState, useEffect, useCallback, lazy, Suspense } from 'react';

import {
  Activity,
  LayoutDashboard,
  Globe,
  Plus,
  RefreshCw
} from 'lucide-react';

import Infrastructure from './components/Infrastructure.jsx';

import EndpointForm from './components/EndpointForm.jsx';
import EndpointTable from './components/EndpointTable.jsx';
import RecentActivity from './components/RecentActivity.jsx';

import { api } from './lib/api.js';
import { calculateMetrics } from './lib/metrics.js';

import LiveStatus from './components/LiveStatus.jsx';
import AvailabilityHistory from './components/AvailabilityHistory.jsx';
import Incidents from './components/Incidents.jsx';
import ReportExport from './components/ReportExport.jsx';
import './App.css';

const Overview = lazy(() => import('./components/Overview.jsx'));



export default function App({ user, onLogout }) {
  const [endpoints, setEndpoints] = useState([]);
  const [histories, setHistories] = useState({});
  const [loading, setLoading] = useState(true);
  const [action, setAction] = useState('');
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [connected, setConnected] = useState(false);
  const [scheduler, setScheduler] = useState(null);
  const [incidents, setIncidents] = useState([]);
  const [lastSync, setLastSync] = useState(null);

  const fetchWorkspace = useCallback(async (signal) => {
    const [services, schedulerStatus, incidentData] = await Promise.all([
      api.endpoints(signal),
      api.monitoringStatus(signal),
      api.incidents(signal)
    ]);

    const entries = await Promise.all(
      services.map(async endpoint => [
        endpoint.id,
        await api.history(endpoint.id, signal)
      ])
    );

    return {
      endpoints: services,
      histories: Object.fromEntries(entries),
      scheduler: schedulerStatus,
      incidents: incidentData
    };
  }, []);

  const applyWorkspace = useCallback((data) => {
    setEndpoints(data.endpoints);
    setHistories(data.histories);
    setConnected(true);
    setScheduler(data.scheduler);
    setIncidents(data.incidents);
    setLastSync(Date.now());
    setError('');
  }, []);

  const handleLoadError = useCallback((err) => {
    setConnected(false);
    setError(err.message);
  }, []);

  const load = useCallback(async () => {
    try {
      const data = await fetchWorkspace();
      applyWorkspace(data);
    } catch (err) {
      handleLoadError(err);
    } finally {
      setLoading(false);
    }
  }, [fetchWorkspace, applyWorkspace, handleLoadError]);

  useEffect(() => {
    const controller = new AbortController();

    fetchWorkspace(controller.signal)
      .then(data => {
        if (!controller.signal.aborted) {
          applyWorkspace(data);
        }
      })
      .catch(err => {
        if (!controller.signal.aborted) {
          handleLoadError(err);
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [fetchWorkspace, applyWorkspace, handleLoadError]);

  // Background dashboard synchronization
  useEffect(() => {
    if (loading || action) return undefined;

    let current = null;

    const timer = window.setInterval(() => {
      if (current || document.hidden) return;

      const controller = new AbortController();
      current = controller;

      fetchWorkspace(controller.signal)
        .then(data => {
          if (!controller.signal.aborted) {
            applyWorkspace(data);
          }
        })
        .catch(err => {
          if (!controller.signal.aborted) {
            handleLoadError(err);
          }
        })
        .finally(() => {
          if (current === controller) {
            current = null;
          }
        });

    }, 15000);

    return () => {
      window.clearInterval(timer);
      current?.abort();
    };

  }, [loading, action, fetchWorkspace, applyWorkspace, handleLoadError]);

  async function perform(message, operation) {
    setAction(message);
    setError('');

    try {
      await operation();
      await load();
      return true;

    } catch (err) {
      setError(err.message);
      return false;

    } finally {
      setAction('');
    }
  }

  const metrics = calculateMetrics(endpoints, histories);
  const busy = loading || Boolean(action);

  return (
    <div className="workspace">
      <aside className="sidebar">
        <a className="brand" href="#overview">
          <div className="brand-icon">
            <Activity size={23} />
          </div>
          <div>
            <strong>PulseStack</strong>
            <small>Observability</small>
          </div>
        </a>

        <nav aria-label="Workspace navigation">
          <span className="nav-label">WORKSPACE</span>

          <a href="#overview">
            <LayoutDashboard size={18} />
            Overview
          </a>

          <a href="#endpoints">
            <Globe size={18} />
            Endpoints
          </a>

          <a href="#incidents">
            <Activity size={18} />
            Incidents
          </a>

          <a href="#activity">
            <Activity size={18} />
            Activity
          </a>
        </nav>

        <div className="sidebar-footer">
          <div className="connection-status">
            <span className={`connection-dot ${connected ? 'online' : ''}`} />

            <div>
              <strong>
                {connected
                  ? 'API connected'
                  : loading
                    ? 'Connecting'
                    : 'API disconnected'}
              </strong>
              <small>Monitoring backend</small>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content" id="overview">
        <header className="page-header">
          <div>
            <div className="auth-userline">{user.display_name}</div>
            <div className="breadcrumb">
              Workspace / Overview
            </div>
            <h1>Infrastructure overview</h1>
            <p>Monitor service health and performance.</p>
          </div>

          <div className="header-actions">
            <Reliability />
            <AlertCenter />
            <Topology />
            <StatusSettings />
            <button className="button secondary-button" onClick={onLogout} aria-label={`Sign out ${user.display_name}`}>Sign out</button>
            <ReportExport checks={metrics.checks} />
            <button
              className="button secondary-button"
              onClick={() => { setLoading(true); setError(''); load(); }}
              disabled={busy}
            >
              <RefreshCw
                size={17}
                className={loading ? 'spinning' : ''}
              />
              Refresh
            </button>

            <button
              className="button primary-button"
              onClick={() => setShowForm(value => !value)}
              disabled={busy}
              aria-expanded={showForm}
            >
              <Plus size={19} />
              Add endpoint
            </button>
          </div>
        </header>

        {error && (
          <div className="error-banner" role="alert">
            {error}
          </div>
        )}

        {(loading || action) && (
          <div className="loading-banner" role="status">
            <RefreshCw className="spinning" size={15} />
            {action || 'Synchronizing monitoring data'}
          </div>
        )}

        <Infrastructure metrics={metrics} />

        <LiveStatus
          scheduler={scheduler}
          connected={connected}
          lastSync={lastSync}
        />

        {showForm && (
          <EndpointForm
            disabled={busy}
            onClose={() => setShowForm(false)}
            onCreate={data =>
              perform('Registering endpoint...', () => api.create(data))
            }
          />
        )}

        <Suspense fallback={<div className="panel empty-state">Loading analytics...</div>}><Overview metrics={metrics} endpoints={endpoints} histories={histories} /></Suspense>

        <EndpointTable
          onToggle={(id, isActive) =>
            perform(
              isActive ? 'Resuming endpoint...' : 'Pausing endpoint...',
              () => api.setActive(id, isActive)
            )
          }
          endpoints={endpoints}
          latest={metrics.latest}
          busy={busy}
          onCheck={id =>
            perform('Running monitoring check...', () => api.check(id))
          }
          onRemove={id =>
            perform('Removing endpoint...', () => api.remove(id))
          }
        />

        <AvailabilityHistory
          endpoints={endpoints}
          histories={histories}
        />

        <Incidents incidents={incidents} />

        <RecentActivity checks={metrics.checks} />

        <footer className="page-footer">
          PulseStack &middot; Monitoring workspace
        </footer>
      </main>
    </div>
  );
}
