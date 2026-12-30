import './demoNotice.js';
import PublicStatus from './components/PublicStatus.jsx';
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import AuthGate from './components/AuthGate.jsx'

const publicSlug = new URLSearchParams(window.location.search).get('status');

createRoot(document.getElementById('root')).render(
  <StrictMode>
    {publicSlug ? <PublicStatus slug={publicSlug} /> : <AuthGate />}
  </StrictMode>,
)
