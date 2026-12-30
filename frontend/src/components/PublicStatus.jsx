import {useEffect,useState} from 'react';
import {api} from '../lib/api.js';
import './PublicStatus.css';

const summaryLabels={operational:'All listed services operational',degraded:'Some services unavailable',unknown:'Status not fully known',paused:'Monitoring paused'};
const labels={operational:'Operational',unavailable:'Unavailable',pending:'Awaiting check',paused:'Monitoring paused'};

export default function PublicStatus({slug}){
  const [page,setPage]=useState(null),[error,setError]=useState(''),[revision,setRevision]=useState(0);
  useEffect(()=>{
    const c=new AbortController();
    api.publicStatus(slug,c.signal).then(data=>{if(!c.signal.aborted){setPage(data);setError('');}})
      .catch(err=>{if(!c.signal.aborted){if(err.status===404)setPage(null);setError(err.message||'Unable to load page.');}});
    return()=>c.abort();
  },[slug,revision]);
  return <main className="public-status-page"><header className="public-status-brand"><span className="public-brand-mark">P</span><strong>PulseStack</strong><span className="public-brand-desc">Service status</span></header>
    {!page&&!error&&<p role="status">Loading current status...</p>}
    {error&&<p className="public-status-error" role="alert">{error}</p>}
    {page&&<><div className="public-status-head"><h1>{page.title}</h1><button type="button" className="button secondary-button" onClick={()=>setRevision(n=>n+1)}>Refresh</button></div>
      <section className={'public-status-hero '+page.overall_status}><span className="public-status-orb"/><div><strong>{summaryLabels[page.overall_status]}</strong><p>Based on the latest recorded checks for listed services.</p></div></section>
      <section className="public-services"><h2>Services</h2>{page.services.length===0?<p>No services are currently listed.</p>:page.services.map((service,index)=><article key={service.label+'-'+index}><div><h3>{service.label}</h3><p>{service.checked_at?'Last check '+new Date(service.checked_at).toLocaleString():'No recorded check'}</p></div><span className={'public-service-state '+service.status}><i/>{labels[service.status]}</span></article>)}</section>
      <section className="public-incidents"><h2>Recent incidents</h2>{!page.incidents.length?<p>No open or recently resolved incidents reported for these services.</p>:page.incidents.map((incident,index)=><article key={incident.label+'-'+incident.opened_at+'-'+index}><div><h3>{incident.label}</h3><p>Opened {new Date(incident.opened_at).toLocaleString()}</p>{incident.resolved_at&&<p>Resolved {new Date(incident.resolved_at).toLocaleString()}</p>}</div><span className={'public-service-state '+(incident.resolved_at?'operational':'unavailable')}>{incident.resolved_at?'Resolved':'Open'}</span></article>)}</section>
      <p className="public-footnote">Observed monitoring results, not a guarantee of uninterrupted availability.</p>
    </>}
  </main>;
}
