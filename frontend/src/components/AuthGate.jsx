import { useState, useEffect } from 'react';
import { Activity, ArrowRight, Eye, EyeOff } from 'lucide-react';
import App from '../App.jsx';
import { api, setAccessToken, onUnauthorized } from '../lib/api.js';
import './AuthGate.css';

export default function AuthGate() {
  const [user, setUser] = useState(null);
  const [mode, setMode] = useState('login');
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [visible, setVisible] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => onUnauthorized(() => {
    setAccessToken(null);
    setUser(null);
    setError('Your session expired. Sign in again to continue.');
  }), []);

  function logout() {
    setAccessToken(null);
    setUser(null);
    setPassword('');
    setError('');
  }

  async function submit(event) {
    event.preventDefault();
    setError('');
    setBusy(true);
    try {
      const credentials = { email: email.trim(), password };
      if (mode === 'register') {
        await api.register({ ...credentials, display_name: name.trim() });
      }
      const result = await api.login(credentials);
      setAccessToken(result.access_token);
      const profile = await api.profile();
      setUser(profile);
      setPassword('');
    } catch (err) {
      setAccessToken(null);
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (user) return <App user={user} onLogout={logout} />;

  return (
    <main className="auth-shell">
      <section className="auth-visual" aria-hidden="true">
        <div className="auth-orbit auth-orbit-outer" />
        <div className="auth-orbit auth-orbit-inner" />
        <div className="auth-grid-plane" />
        <div className="auth-stack">
          {[0,1,2,3].map(index => (
            <div className="auth-layer" key={index} style={{ '--layer': index }}>
              <div className="auth-layer-lights"><i/><i/><i/></div>
            </div>
          ))}
          <div className="auth-core"><Activity size={56} /></div>
        </div>
        <div className="auth-visual-copy">
          <h2>Monitor what matters.</h2>
          <p>Availability, latency, and incidents in one workspace.</p>
        </div>
      </section>
      <section className="auth-panel">
        <div className="auth-form-wrap">
          <div className="auth-brand"><div><Activity size={26}/></div><strong>PulseStack</strong></div>
          <h1>{mode === 'login' ? 'Welcome back' : 'Create your workspace'}</h1>
          <p className="auth-intro">{mode === 'login' ? 'Sign in to your monitoring workspace.' : 'Start monitoring your services.'}</p>
          {error && <div className="error-banner" role="alert">{error}</div>}
          <form className="auth-form" onSubmit={submit}>
            {mode === 'register' && <label>Display name<input required maxLength={80} value={name} onChange={e=>setName(e.target.value)} autoComplete="name" placeholder="Your name" disabled={busy}/></label>}
            <label>Email address<input required type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com" disabled={busy}/></label>
            <label>Password
              <div className="auth-password">
                <input required type={visible ? 'text' : 'password'} autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={mode === 'register' ? 12 : 1} maxLength={128} value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter your password" disabled={busy}/>
                <button type="button" className="icon-button" onClick={()=>setVisible(old=>!old)} aria-label={visible ? 'Hide password' : 'Show password'}>{visible ? <EyeOff size={17}/> : <Eye size={17}/>}</button>
              </div>
              {mode === 'register' && <small>Use at least 12 characters.</small>}
            </label>
            <button className="button primary-button auth-submit" type="submit" disabled={busy || !email.trim() || !password || (mode === 'register' && !name.trim())}>
              {busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'} <ArrowRight size={17}/>
            </button>
          </form>
          <div className="auth-switch">
            {mode === 'login' ? 'New to PulseStack?' : 'Already have an account?'}
            <button type="button" disabled={busy} onClick={()=>{setMode(old=>old === 'login' ? 'register' : 'login'); setError(''); setPassword('');}}>{mode === 'login' ? 'Create an account' : 'Sign in'}</button>
          </div>
        </div>
      </section>
    </main>
  );
}
