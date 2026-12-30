import {useRef,useState} from 'react';
import {api} from '../lib/api.js';
import './StatusSettings.css';

export default function StatusSettings(){
  const dialog=useRef(null),pending=useRef(null);
  const [draft,setDraft]=useState(null),[dirty,setDirty]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
  function assign(data){setDraft(data);setDirty(false);}
  async function open(){
    dialog.current?.showModal();setDraft(null);setError('');setNotice('');setBusy(true);
    pending.current?.abort();const c=new AbortController();pending.current=c;
    try{const data=await api.statusSettings(c.signal);if(!c.signal.aborted)assign(data);}
    catch(err){if(!c.signal.aborted)setError(err.message);}
    finally{if(!c.signal.aborted)setBusy(false);}
  }
  function editTitle(value){setDraft(old=>({...old,title:value}));setDirty(true);}
  function editService(id,changes){setDraft(old=>({...old,services:old.services.map(s=>s.endpoint_id===id?{...s,...changes}:s)}));setDirty(true);}
  async function action(call,message){
    setBusy(true);setError('');setNotice('');
    try{assign(await call());setNotice(message);}catch(err){setError(err.message);}finally{setBusy(false);}
  }
  const selected=draft?.services.filter(s=>s.selected)??[];
  const valid=Boolean(draft?.title.trim())&&selected.length<=30&&selected.every(s=>s.label.trim());
  const link=draft?.slug?window.location.origin+window.location.pathname+'?status='+draft.slug:'';
  async function copy(){
    try{await navigator.clipboard.writeText(link);setNotice('Share link copied.');}
    catch{setNotice('Select the link field and copy it manually.');}
  }
  return <>
    <button className="button secondary-button" onClick={()=>void open()}>Status page</button>
    <dialog ref={dialog} className="status-settings-dialog" aria-labelledby="status-settings-title" onClose={()=>{pending.current?.abort();setBusy(false);}}>
      <div className="status-settings-shell">
        <header className="status-settings-head"><div><h2 id="status-settings-title">Shareable status page</h2><p>Choose the services and labels that may appear on a public read-only page.</p></div><button className="button secondary-button" onClick={()=>dialog.current?.close()}>Close</button></header>
        {error&&<p role="alert" className="status-settings-error">{error}</p>}{notice&&<p role="status" className="status-settings-notice">{notice}</p>}
        {busy&&!draft&&<p role="status">Loading settings...</p>}
        {draft&&<>
          <div className={'status-publication '+(draft.is_published?'live':'')}><strong>{draft.is_published?'Published':'Unpublished'}</strong><span>{draft.is_published?'Anyone with the link can view selected services.':'The page is not visible to visitors.'}</span></div>
          <label className="status-title-label">Page title<input maxLength={80} value={draft.title} disabled={busy} onChange={e=>editTitle(e.target.value)}/></label>
          <p className="status-settings-caption">{selected.length}/30 selected. Enter intentional public labels rather than private endpoint names.</p>
          <div className="status-selection">{draft.services.map(service=><div className="status-selection-row" key={service.endpoint_id}>
            <label><input type="checkbox" checked={service.selected} disabled={busy} onChange={e=>editService(service.endpoint_id,{selected:e.target.checked})}/><span>{service.name}</span></label>
            {service.selected&&<input aria-label={'Public label for '+service.name} placeholder="Public display label" maxLength={80} value={service.label} disabled={busy} onChange={e=>editService(service.endpoint_id,{label:e.target.value})}/>}
          </div>)}{!draft.services.length&&<p>No registered services.</p>}</div>
          <div className="status-settings-actions">
            <button className="button primary-button" disabled={busy||!valid||(!dirty&&!!draft.slug)} onClick={()=>void action(()=>api.saveStatusSettings({title:draft.title.trim(),services:selected.map(s=>({endpoint_id:s.endpoint_id,label:s.label.trim()}))}),'Draft settings saved.')}>Save settings</button>
            {draft.is_published?<button className="button secondary-button" disabled={busy} onClick={()=>void action(api.unpublishStatus,'Page unpublished.')}>Unpublish</button>:
              <button className="button secondary-button" disabled={busy||dirty||!draft.slug||!selected.length} onClick={()=>void action(api.publishStatus,'Page published.')}>Publish</button>}
          </div>
          {link&&draft.is_published&&<div className="status-share-url"><label>Share URL<input readOnly value={link} onFocus={event=>event.target.select()}/></label><button className="button secondary-button" onClick={()=>void copy()}>Copy</button><a className="button secondary-button" href={link} target="_blank" rel="noopener noreferrer">Open page</a><button className="button secondary-button" disabled={busy||dirty} onClick={()=>{if(window.confirm('Replace this link? The previous link will stop working.'))void action(api.rotateStatus,'Share link replaced.');}}>Replace link</button></div>}
          {dirty&&<p className="status-settings-caption">Save your changes before publishing.</p>}
        </>}
      </div>
    </dialog>
  </>;
}
