import TopologyControls from './TopologyControls.jsx';
import TopologyScene from './TopologyScene.jsx';
import TopologyDetail from './TopologyDetail.jsx';
import {useRef,useState} from 'react';
import {api} from '../lib/api.js';
import './Topology.css';

const statuses=['all','operational','unavailable','pending','paused'];
const labels={operational:'Operational',unavailable:'Unavailable',pending:'Pending',paused:'Paused'};

function Node({node,selected,onSelect}){
  return <button type="button" className={'top-node '+node.status+(selected?' selected':'')} onClick={()=>onSelect(node.id)} aria-pressed={selected}>
    <span className="top-light"/><strong>{node.name}</strong><small>{labels[node.status]}</small><span className="top-latency">{node.response_time===null?'—':Math.round(node.response_time)+' ms'}</span>
  </button>;
}

export default function Topology(){
  const dialog=useRef(null),pending=useRef(null);
  const [revision,setRevision]=useState(0);
  const [nodes,setNodes]=useState(null),[filter,setFilter]=useState('all'),[search,setSearch]=useState(''),[selected,setSelected]=useState(null),[error,setError]=useState(''),[loading,setLoading]=useState(false);
  async function load(){
    pending.current?.abort();
    const c=new AbortController();pending.current=c;setLoading(true);setError('');
    try{const data=await api.topology(c.signal);if(!c.signal.aborted){setNodes(data.nodes);setRevision(n=>n+1);setSelected(old=>data.nodes.some(n=>n.id===old)?old:data.nodes[0]?.id??null);}}
    catch(err){if(!c.signal.aborted)setError(err.message);}
    finally{if(!c.signal.aborted)setLoading(false);}
  }
  const visible=(nodes??[]).filter(node=>(filter==='all'||node.status===filter)&&[node.name,node.url].some(v=>v.toLowerCase().includes(search.trim().toLowerCase())));
  const current=visible.find(node=>node.id===selected)??null;
  return <>
    <button className="button secondary-button" onClick={()=>{dialog.current?.showModal();setNodes(null);void load();}}>Infrastructure</button>
    <dialog ref={dialog} className="topology-dialog" aria-labelledby="topology-title" onClose={()=>{pending.current?.abort();setNodes(null);setLoading(false);}}>
      <div className="topology-shell"><header className="top-header"><div><h2 id="topology-title">Infrastructure explorer</h2><p>Inspect your services using their latest recorded monitoring results.</p></div><button className="button secondary-button" onClick={()=>dialog.current?.close()}>Close</button></header>
        <div className="top-toolbar"><label>Search<input type="search" value={search} onChange={e=>setSearch(e.target.value)} placeholder="Service name or URL"/></label><label>Status<select value={filter} onChange={e=>setFilter(e.target.value)}>{statuses.map(s=><option key={s} value={s}>{s==='all'?'All statuses':labels[s]}</option>)}</select></label><button className="button secondary-button" disabled={loading} onClick={()=>void load()}>Refresh</button></div>
        {error&&<p role="alert" className="top-error">{error}</p>}
        {loading&&!nodes&&<p role="status">Loading infrastructure...</p>}
        {nodes&&<><p className="top-caption">{visible.length} of {nodes.length} services · independent monitoring targets, not inferred dependency links</p>
          <TopologyScene><section className="top-grid" aria-label="Monitored services">{visible.map(node=><Node key={node.id} node={node} selected={current?.id===node.id} onSelect={setSelected}/>)}</section></TopologyScene>
          {!visible.length&&<p className="top-empty">No services match this view.</p>}
          {current&&<><TopologyControls key={current.id} node={current} onChanged={load}/><TopologyDetail key={current.id} node={current} revision={revision}/></>}
        </>}
      </div>
    </dialog>
  </>;
}
