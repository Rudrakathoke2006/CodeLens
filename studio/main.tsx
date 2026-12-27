import React,{useState,useEffect,useMemo,useRef} from 'react'
import {createRoot} from 'react-dom/client'
import {ReactFlow,Background,Controls,MiniMap,Handle,Position,MarkerType,useNodesState,ReactFlowProvider,useReactFlow,type Node,type NodeProps} from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import {Layers,LayoutGrid,Network,Boxes,Database,Box,Search,Sun,Moon,BookOpen,GitFork,FileCode2,Command,ChevronRight,PanelRight,ArrowUpRight,Plus,Minus,Play,Pause,SkipBack,SkipForward,Activity,SlidersHorizontal, X, ListTree, Route, Package, Workflow, Sparkles, ScanLine, Maximize2,Menu,AlertCircle,Check,Clock3} from 'lucide-react'
import {graph,colors,changes,type Item,type HistoryData,type Scan} from './model'
import {Space} from './space'
import './style.css'
declare global{
 interface Window{studioData:(d:HistoryData)=>void;studioConnection:(ok:boolean)=>void;openTool:(n:number,scan:number)=>void}
}
const modes=['System','Dependencies','Clusters','Schema']
const tools=['Dependencies','API map','Code map','Decisions','Agent timeline','Scale report','Architecture','Review','Git history','Recommendations','Requirements','Ask CodeLens']
const icons:Record<string,typeof Box>={Source:FileCode2,Route:Route,Imports:Layers,Package,Cluster:Boxes,Table:Database}
type CardNode=Node<{item:Item;active:boolean;expanded:boolean;toggle:()=>void},'card'>
function Card({data}:NodeProps<CardNode>){
 const {item:i,active,expanded,toggle}=data,Icon=icons[i.type]
 return <div className={'s-node'+(active?' active':'')} style={{'--accent':colors[i.type]} as React.CSSProperties}>
 <Handle type="target" position={Position.Left}/>
 <div className="s-flex"><span className="s-glyph"><Icon size={19}/></span><div className="s-clip"><div className="s-caption">{i.note}</div><strong title={i.label}>{i.label}</strong></div>
 {i.group&&<button className="nodrag" aria-label={(expanded?'Collapse ':'Expand ')+i.label} onClick={e=>{e.stopPropagation();toggle()}}>{expanded?<Minus size={14}/>:<Plus size={14}/>}</button>}</div>
 {i.type==='Table'&&i.lines.slice(0,5).map((line,n)=><div className="s-field" key={n}>{line}</div>)}
 <Handle type="source" position={Position.Right}/></div>
}
const nodeTypes={card:Card}
function Diagram({model,chosen,select,expanded,toggle}:{model:ReturnType<typeof graph>,chosen:string,select:(id:string)=>void,expanded:Set<string>,toggle:(id:string)=>void}){
 const api=useReactFlow()
 const [nodes,setNodes,onNodesChange]=useNodesState<CardNode>([])
 const [mini,setMini]=useState(true)
 const [fit,reset]=useState(0)
 const arrange=()=>{
   const el=parent.current
   if(!el||!model.items.length)return
   const xs=model.items.map(i=>i.x),ys=model.items.map(i=>i.y)
   const x=Math.min(...xs),y=Math.min(...ys)
   const width=Math.max(...xs)-x+218,height=Math.max(...ys)-y+(model.items[0].type==='Table'?220:68)
   const avail=el.clientHeight-(mini&&el.clientWidth>500?134:100)
   const zoom=Math.max(.08,Math.min((el.clientWidth-44)/width,avail/height,1.12))
   api.setViewport({x:(el.clientWidth-width*zoom)/2-x*zoom,y:42+(avail-height*zoom)/2-y*zoom,zoom})
 }
 useEffect(()=>{
  setNodes(model.items.map(i=>({id:i.id,type:'card',ariaLabel:i.label,position:{x:i.x,y:i.y},data:{item:i,active:false,expanded:expanded.has(i.id),toggle:()=>toggle(i.id)}})))
  const timer=setTimeout(arrange,70)
  return ()=>clearTimeout(timer)
 },[model,fit,mini])
 const view=useMemo(()=>nodes.map(n=>({...n,data:{...n.data,active:n.id===chosen}})),[nodes,chosen])
 const edges=useMemo(()=>model.links.map((l,i)=>({id:'e'+i,source:l.from,target:l.to,ariaLabel:l.label,
  style:{stroke:l.from===chosen||l.to===chosen?'#0eaf91':'#899bb4',strokeWidth:2},
  markerEnd:{type:MarkerType.ArrowClosed,color:'#7893ab',width:16,height:16}})),[model,chosen])
 const parent=useRef<HTMLDivElement>(null)
 useEffect(()=>{let t:number;const obs=new ResizeObserver(()=>{clearTimeout(t);t=window.setTimeout(arrange,160)})
 obs.observe(parent.current!);return()=>{obs.disconnect();clearTimeout(t)}},[api,model,mini])
 return <div className="s-flow" ref={parent}>
 <ReactFlow nodes={view} edges={edges} nodeTypes={nodeTypes} onNodesChange={onNodesChange} nodesConnectable={false} deleteKeyCode={null} onNodeClick={(_,n)=>select(n.id)} minZoom={.08} maxZoom={2.4} fitView>
 <Background gap={19} size={1.2} color="var(--dots)"/><Controls showInteractive={false} orientation="horizontal" onFitView={arrange}/>
 {mini&&<MiniMap zoomable pannable nodeColor={n=>colors[(n.data as CardNode['data']).item.type]} maskColor="#869bb633" style={{width:116,height:63,bottom:13,right:10}}/>}
 </ReactFlow>
 <div className="s-floating"><button title="Reset node positions" aria-label="Reset layout" onClick={()=>reset(n=>n+1)}><Maximize2 size={15}/></button><button aria-label="Toggle minimap" aria-pressed={mini} onClick={()=>setMini(!mini)}><LayoutGrid size={15}/></button></div></div>
}
function Modal({title,close,children}:{title:string,close:()=>void,children:React.ReactNode}){
 const ref=useRef<HTMLDialogElement>(null)
 useEffect(()=>{const el=ref.current!;el.showModal();return()=>el.close()},[])
 return <dialog ref={ref} className="s-dialog" onCancel={close}><div className="s-split"><h2>{title}</h2><button aria-label="Close" onClick={close}><X size={18}/></button></div>{children}</dialog>
}
const lessons=[
 ['Read the arrows','System follows a route declaration to its file, then the imports declared by that file. This is static evidence. A request might never execute every import.'],
 ['Inspect a dependency','Select a card to read its evidence. Expand an imports card with +, or use Dependencies for file-to-file matches. Unresolved names can be external libraries.'],
 ['Read a schema','PK identifies a primary key. FK identifies a foreign key. Arrows point to the referenced table. These are declarations from the scanned SQL.'],
 ['Replay and verify','Use the bottom slider to compare saved scans. Repeated saves with no detected changes may share one snapshot. Replay cannot identify the author of an edit.']
]
function App({d,online}:{d:HistoryData,online:boolean}){
 const [mode,setMode]=useState('System'),[space,setSpace]=useState(false),[dark,setDark]=useState(false)
 const [expanded,setExpanded]=useState(new Set<string>()),[selected,pick]=useState(''),[query,search]=useState(''),[lang,filter]=useState('')
 const [pin,setPin]=useState<number|null>(null),[playing,play]=useState(false),[speed,setSpeed]=useState(1200)
 const [modal,show]=useState(''),[cmd,setCmd]=useState(''),[step,setStep]=useState(0),[width,resize]=useState(275),[panel,togglePanel]=useState(true),[menu,toggleMenu]=useState(false)
 const rows=d.rows,idx=pin===null?rows.length-1:Math.max(0,rows.findIndex(r=>r.id===pin))
 const scan=rows[idx],all=scan.files,offline=location.protocol==='file:'
 const diff=changes(rows[idx-1],scan)
 const filtered=useMemo(()=>all.filter(f=>(!lang||f.language===lang)&&(!query||[f.path,...f.routes.map(r=>r.url),...f.imports.map(i=>i.name),...f.symbols.map(s=>s.name),...(f.tables||[]).map(t=>t.name)].some(x=>x.toLowerCase().includes(query.toLowerCase())))),[all,lang,query])
 const model=useMemo(()=>graph(filtered.slice(0,150),mode,expanded),[filtered,mode,expanded])
 const item=model.items.find(i=>i.id===selected)||model.items.find(i=>i.type==='Source')||model.items[0]
 const current=item?.id||''
 const select=(id:string)=>{pick(id);togglePanel(true)}
 function group(id:string){setExpanded(old=>{const n=new Set(old);n.has(id)?n.delete(id):n.add(id);return n});select(id)}
 function change(m:string){setMode(m);pick('');toggleMenu(false);show('')}
 function jump(n:number){play(false);setPin(rows[Math.max(0,Math.min(rows.length-1,n))].id)}
 function tool(n:number){play(false);toggleMenu(false);show('');window.openTool(n,scan.id)}
 function palette(){setCmd('');show('commands')}
 useEffect(()=>{
  function keys(e:KeyboardEvent){
   if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'&&!document.body.classList.contains('classic')){e.preventDefault();palette()}
   if(e.key==='Escape')toggleMenu(false)
  }
  window.addEventListener('keydown',keys);return()=>window.removeEventListener('keydown',keys)
 },[])
 useEffect(()=>{
  if(!playing)return
  if(idx===rows.length-1){play(false);return}
  const timer=setTimeout(()=>setPin(rows[idx+1].id),speed)
  return()=>clearTimeout(timer)
 },[idx,playing,speed,rows.length])
 const nums=[all.length,all.reduce((n,f)=>n+f.routes.length,0),all.reduce((n,f)=>n+f.imports.length,0),all.reduce((n,f)=>n+(f.tables?.length||0),0)]
 const navIcons=[Workflow,GitFork,Boxes,Database]
 const commands=[...modes.map(m=>({name:m+' map',action:()=>change(m)})),...tools.map((t,i)=>({name:t,action:()=>tool(i)})),{name:'Switch theme',action:()=>{setDark(!dark);show('')}},...model.items.map(i=>({name:'Inspect '+i.label,action:()=>{select(i.id);show('')}}))].filter(c=>c.name.toLowerCase().includes(cmd.toLowerCase()))
 const limit=(n:number)=>resize(Math.max(220,Math.min(460,n)))
 return <div className={'s-app'+(dark?' night':'')} style={{'--inspector':width+'px'} as React.CSSProperties}>
 <div className={'s-rail'+(menu?' open':'')}>
 <div className="s-brand"><span><Layers size={22}/></span>CodeLens</div>
 <div className="s-label">Workspace</div>
 {modes.map((m,i)=>{const Icon=navIcons[i];return <button key={m} className={mode===m?'s-current':''} onClick={()=>change(m)}><Icon/>{['Overview','Dependencies','Clusters','Database'][i]}</button>})}
 <div className="s-label">Analysis</div>
 {([['Ask CodeLens',11,Sparkles],['Requirements',10,ListTree],['Decisions',9,SlidersHorizontal],['Agent timeline',4,Activity],['Code review',7,ScanLine]] as const).map(([label,n,I])=><button key={label} onClick={()=>tool(n)}><I/>{label}</button>)}
 <button onClick={()=>window.dispatchEvent(new Event("proof-open"))}><ScanLine/>Validation lab</button>
 <button onClick={()=>window.dispatchEvent(new Event("pulse-open"))}><Activity/>Agent pulse</button>
 <button onClick={()=>window.dispatchEvent(new Event("reason-open"))}><SlidersHorizontal/>Decision lab</button>
 <button onClick={()=>window.dispatchEvent(new Event("viva-open"))}><BookOpen/>Study studio</button>
 <button onClick={()=>{(document.getElementById("lab9") as HTMLDialogElement).showModal()}}><Activity/>Performance</button>
 <button onClick={palette}><Command/>All tools</button>
 <div className="s-bottom"><button onClick={()=>{setStep(0);show('learn')}}><BookOpen/>Guided tour</button><div>CodeLens · v0.16</div></div>
 </div>
 {menu&&<button className="s-scrim" aria-label="Close navigation" onClick={()=>toggleMenu(false)}/>}
 <div className="s-page">
 <div className="s-top s-split"><div className="s-flex"><button className="s-burger" aria-label="Open navigation" onClick={()=>toggleMenu(true)}><Menu/></button><span>Projects</span><ChevronRight size={16}/><b>{d.project}</b></div>
 <div className="s-flex"><button onClick={palette} className="s-command" aria-label="Command palette"><Search size={16}/> <span>Find anything</span><kbd>Ctrl K</kbd></button>
 <button aria-label="Toggle theme" onClick={()=>setDark(!dark)}>{dark?<Sun/>:<Moon/>}</button></div></div>
 <div className="s-content">
 <div className="s-split s-title"><div><h1>{mode==='System'?'Project overview':mode==='Schema'?'Database schema':mode==='Clusters'?'Project clusters':'Dependency explorer'}</h1><p>{mode==='Schema'?'Inspect declared columns, keys and references.':mode==='Clusters'?'Expand folders and language groups. These are organizational hints.':'Explore the structure behind your build.'}</p></div>
 <div className="s-live" role="status"><i/>{offline?'Snapshot':!online?'Reconnecting':pin!==null?'Replay':'Live scan'}</div></div>
 {!online&&!offline&&<div className="s-alert" role="alert">Connection lost. Showing last scan. Retrying automatically. <button onClick={()=>location.reload()}>Reload</button></div>}
 {scan.errors.length>0&&<details className="s-alert"><summary>{scan.errors.length} scan warnings · view affected files</summary>{scan.errors.join(' · ')}</details>}
 <div className="s-stats">{[FileCode2,Route,GitFork,Database].map((Icon,i)=><button key={i} onClick={()=>i===3?change('Schema'):i===2?change('Dependencies'):tool(i===0?2:1)}>
 <span className={'s-statIcon c'+i}><Icon size={21}/></span><div><span>{['Source files','API routes','Imports','SQL tables'][i]}</span><b>{nums[i]}</b></div><ArrowUpRight size={15}/></button>)}</div>
 {filtered.length>150&&<div className="s-alert">Showing the first 150 matching files. Narrow the filter to inspect more.</div>}
 <div className="s-card">
 <div className="s-tools s-split"><div className="s-flex"><h2>{mode==='System'?'System map':mode+' map'}</h2><button aria-label="Explain this map" onClick={()=>{setStep(mode==='Schema'?2:0);show('learn')}}><BookOpen size={16}/></button></div>
 <div className="s-flex s-filters"><div className="s-search"><Search size={15}/><input aria-label="Filter map" placeholder="Filter map…" value={query} onChange={e=>search(e.target.value)}/></div>
 <select aria-label="Language" value={lang} onChange={e=>filter(e.target.value)}><option value="">All languages</option>{Array.from(new Set(all.map(f=>f.language))).map(l=><option key={l}>{l}</option>)}</select>
 <div className="s-toggle"><button aria-pressed={!space} onClick={()=>setSpace(false)}>2D</button><button aria-pressed={space} onClick={()=>setSpace(true)}><Box size={14}/>3D</button></div>
 <button aria-label="Toggle inspector" onClick={()=>togglePanel(!panel)}><PanelRight size={17}/></button></div></div>
 <div className={'s-work'+(panel&&item?' inspect':'')}>
 <div className="s-graph">
 {!item?<div className="s-empty"><Search/><b>No matching nodes</b><p>{mode==='Schema'?'Scan a SQL file with CREATE TABLE statements.':'Try a file, symbol, import or route.'}</p><button onClick={()=>{search('');filter('');change('System')}}>Reset view</button></div>:
 space?<Space items={model.items} links={model.links} select={select} exit={()=>setSpace(false)}/>:<ReactFlowProvider><Diagram model={model} chosen={current} select={select} expanded={expanded} toggle={group}/></ReactFlowProvider>}
 <div className="s-legend">{Array.from(new Set(model.items.map(i=>i.type))).map(k=><span key={k}><i style={{background:colors[k]}}/>{k}</span>)}<span>{model.links.length} links</span></div>
 </div>
 {panel&&item&&<><div role="separator" tabIndex={0} aria-label="Resize inspector" aria-orientation="vertical" aria-valuenow={width} aria-valuemin={220} aria-valuemax={460} className="s-resize" onPointerDown={e=>e.currentTarget.setPointerCapture(e.pointerId)} onPointerMove={e=>{if(e.currentTarget.hasPointerCapture(e.pointerId))limit(e.currentTarget.parentElement!.getBoundingClientRect().right-e.clientX)}} onKeyDown={e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();limit(width+(e.key==='ArrowLeft'?20:-20))}}}/>
 <div className="s-inspect" key={current} aria-live="polite">
 <div className="s-split"><div className="s-label">Inspector</div><button aria-label="Close inspector" onClick={()=>togglePanel(false)}><X size={16}/></button></div>
 <h2>{item.label}</h2><p>{item.type} · {item.note}</p>
 {item.type!=='Cluster'&&<div className="s-path">{item.source.path} · L{item.line}</div>}
 {item.group&&<button className="s-more" onClick={()=>group(item.id)}>{expanded.has(item.id)?'Collapse':'Expand'} group <ChevronRight size={15}/></button>}
 <div className="s-label">{item.type==='Table'?'Fields & references':item.type==='Source'?'Declared symbols':'Evidence'}</div>
 {item.lines.length?item.lines.map((l,i)=><div key={i} className="s-detail">{l}</div>):<p>No declarations found.</p>}
 <div className="s-label">Connected nodes</div>
 {model.links.filter(l=>l.from===current||l.to===current).map((l,n)=>{
 const dest=model.items.find(i=>i.id===(l.from===current?l.to:l.from))
 return dest&&<button key={n} className="s-related" onClick={()=>select(dest.id)}><b>{dest.label}</b><span>{l.from===current?'→':'←'} {l.label}</span></button>
 })}
 <p className="s-help">{mode==='Schema'?'References come from SQL declarations. Review constraints before assuming cardinality.':mode==='Clusters'?'Folders and languages are inferred groups, not verified services.':'Static evidence only. An import or route declaration does not prove execution.'}</p>
 </div></>}
 </div>
 </div>
 <div className="s-replay">
 <div className="s-flex"><Clock3 size={18}/><b>Build replay</b><span>Scan {scan.id} · {scan.stamp.slice(11)} UTC</span></div>
 <div className="s-flex"><button aria-label="Previous scan" disabled={idx===0} onClick={()=>jump(idx-1)}><SkipBack size={16}/></button><button className="s-play" aria-label={playing?'Pause replay':'Play replay'} disabled={rows.length<2} onClick={()=>{if(!playing&&idx===rows.length-1)setPin(rows[0].id);play(!playing)}}>{playing?<Pause size={17}/>:<Play size={17}/>}</button><button aria-label="Next scan" disabled={idx===rows.length-1} onClick={()=>jump(idx+1)}><SkipForward size={16}/></button></div>
 <input type="range" min={0} max={rows.length-1} value={idx} disabled={rows.length<2} aria-label="Build replay" onChange={e=>jump(+e.target.value)}/>
 <div className="s-flex"><select aria-label="Replay speed" value={speed} onChange={e=>setSpeed(+e.target.value)}><option value={2400}>0.5×</option><option value={1200}>1×</option><option value={600}>2×</option></select>
 <button onClick={()=>{play(false);setPin(null)}}>Latest</button></div>
 </div>
 <details className="s-diff"><summary>{idx===0?'Initial files':diff.length+' file changes'} · {rows.length} saved scan{rows.length===1?'':'s'} {offline&&d.project==='demo'?'· Demo stages':''}</summary>{diff.map(x=><div key={x}>{x}</div>)}</details>
 </div></div>
 {modal==='commands'&&<Modal title="Find tools and nodes" close={()=>show('')}>
 <input autoFocus value={cmd} placeholder="Search tools, routes and files" aria-label="Search commands" onKeyDown={e=>{if(e.key==='Enter')commands[0]?.action()}} onChange={e=>setCmd(e.target.value)}/>
 {commands.map((c,i)=><button key={i} className="s-option" onClick={c.action}>{c.name}<ChevronRight size={15}/></button>)}{!commands.length&&<p>No matches.</p>}</Modal>}
 {modal==='learn'&&<Modal title="Explore CodeLens" close={()=>show('')}><div className="s-label">Lesson {step+1} of {lessons.length}</div><h2>{lessons[step][0]}</h2><p>{lessons[step][1]}</p><div className="s-split"><button disabled={!step} onClick={()=>setStep(step-1)}>Back</button><button className="s-more" onClick={()=>step===lessons.length-1?show(''):setStep(step+1)}>{step===lessons.length-1?'Finish':'Next'}</button></div></Modal>}
 </div>
}
class Boundary extends React.Component<{children:React.ReactNode},{error:boolean}>{
 state={error:false}
 static getDerivedStateFromError(){return {error:true}}
 render(){return this.state.error?<div className="s-empty" role="alert">Map unavailable. <button onClick={()=>location.reload()}>Reload workspace</button><button onClick={()=>window.openTool(2,-1)}>Use code list</button></div>:this.props.children}
}
const mount=createRoot(document.getElementById('studio')!)
let historyData:HistoryData|undefined,connected=true
function refresh(){
 mount.render(historyData?.rows.length?<Boundary><App d={historyData} online={connected}/></Boundary>:<div className="s-empty" role="status">{connected?'Loading workspace…':'Waiting for the local server…'}<button onClick={()=>location.reload()}>Retry</button></div>)
}
window.studioData=d=>{historyData=d;connected=true;refresh()}
window.studioConnection=ok=>{if(connected!==ok){connected=ok;refresh()}}
refresh()





