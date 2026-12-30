import {useState} from 'react';

export default function TopologyScene({children}){
  const [view,setView]=useState('3d'),[tilt,setTilt]=useState(28),[angle,setAngle]=useState(-12);
  return <section className="top-scene" aria-label="Infrastructure view">
    <div className="top-scene-controls"><button type="button" className="button secondary-button" aria-pressed={view==='3d'} onClick={()=>setView(v=>v==='3d'?'flat':'3d')}>{view==='3d'?'Switch to flat view':'Switch to 3D view'}</button>
      {view==='3d'&&<><label>Tilt <input type="range" min="0" max="40" value={tilt} onChange={e=>setTilt(Number(e.target.value))}/></label><label>Rotate <input type="range" min="-20" max="20" value={angle} onChange={e=>setAngle(Number(e.target.value))}/></label></>}
    </div>
    <div className={'top-platform '+(view==='3d'?'isometric':'flat')} style={{'--tilt':tilt+'deg','--angle':angle+'deg'}}>{children}</div>
  </section>;
}
