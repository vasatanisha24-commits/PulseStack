import {useEffect,useState} from 'react';
import {api} from '../lib/api.js';

export default function TopologyDetail({node,revision=0}){
  const [data,setData]=useState(null),[error,setError]=useState('');
  useEffect(()=>{
    const c=new AbortController();
    api.topologyDetail(node.id,c.signal).then(result=>{if(!c.signal.aborted){setData(result);setError('');}}).catch(err=>{if(!c.signal.aborted)setError(err.message);});
    return ()=>c.abort();
  },[node.id,revision]);
  return <section className="top-detail"><h3>{node.name}</h3><p>{node.method} · {node.url}</p>
    {error&&<p role="alert" className="top-error">{error}</p>}
    {!data&&!error&&<p role="status">Loading recent monitoring history...</p>}
    {data&&<><p>{data.successful_checks} successful of {data.sample_count} latest recorded checks</p>
      <div className="top-checks">{data.checks.slice().reverse().map(c=><span key={c.id} className={c.available?'pass':'fail'} title={new Date(c.checked_at).toLocaleString()+' · '+(c.status_code??'No HTTP response')}/>)}</div>
      <h4>Recent incidents</h4>
      {!data.incidents.length?<p>No recorded incidents.</p>:<div className="top-incident-list">{data.incidents.map(i=><div key={i.id}><strong>{i.resolved_at?'Resolved':'Open'}</strong><span>{i.failure_count} failed checks · {new Date(i.opened_at).toLocaleString()}</span></div>)}</div>}
    </>}
  </section>;
}
