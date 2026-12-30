import {useState} from 'react';
import {api} from '../lib/api.js';

export default function TopologyControls({node,onChanged}){
  const [busy,setBusy]=useState(false),[message,setMessage]=useState(''),[error,setError]=useState('');
  async function act(action,success){
    setBusy(true);setMessage('');setError('');
    try{await action();setMessage(success);await onChanged();}
    catch(err){setError(err.message);}
    finally{setBusy(false);}
  }
  return <div className="top-controls"><button className="button secondary-button" disabled={busy||!node.is_active} onClick={()=>void act(()=>api.check(node.id),'Check recorded')}>Run check</button>
    <button className="button secondary-button" disabled={busy} onClick={()=>void act(()=>api.setActive(node.id,!node.is_active),node.is_active?'Monitoring paused':'Monitoring resumed')}>{node.is_active?'Pause':'Resume'}</button>
    {message&&<span role="status">{message}</span>}{error&&<span role="alert" className="top-error">{error}</span>}
  </div>;
}
