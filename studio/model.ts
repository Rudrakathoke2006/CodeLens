export type Source={
 path:string;language:string;revision:string
 routes:{method:string;url:string;line:number;handler?:string;framework:string}[]
 imports:{name:string;target:string|null;line:number}[]
 symbols:{name:string;line:number}[]
 reads?:{target:string;owner:string;line:number}[]
 tables?:{name:string;line:number;fields:{name:string;type:string}[];keys:string[];refs:{column:string;table:string;key:string}[]}[]
}
export type Scan={id:number;stamp:string;files:Source[];errors:string[];cycles?:string[][]}
export type HistoryData={project:string;rows:Scan[];events:unknown[]}
export type Item={id:string;label:string;type:string;note:string;source:Source;line:number;lines:string[];x:number;y:number;group?:boolean}
export type Link={from:string;to:string;label:string}
export const colors:Record<string,string>={Route:'#137e74',Source:'#5956c5',Imports:'#b4651a',Table:'#0d849e',Package:'#a3508f',Cluster:'#546f96'}
export function changes(a:Scan|undefined,b:Scan){
 const old=new Map(a?.files.map(f=>[f.path,f.revision]))
 const now=new Set(b.files.map(f=>f.path))
 return [...b.files.filter(f=>old.get(f.path)!==f.revision).map(f=>(old.has(f.path)?'Edited ':'Added ')+f.path),
 ...Array.from(old.keys()).filter(p=>!now.has(p)).map(p=>'Removed '+p)]
}
export function graph(files:Source[],mode:string,expanded:Set<string>){
 const items:Item[]=[],links:Link[]=[]
 const put=(id:string,label:string,type:string,note:string,source:Source,line:number,lines:string[],x:number,y:number,group=false)=>{
   items.push({id,label,type,note,source,line,lines,x,y,group});return id
 }
 const edge=(from:string,to:string,label:string)=>links.push({from,to,label})
 const file=(f:Source,x:number,y:number)=>put('f:'+f.path,f.path.split('/').pop()!,'Source',f.language,f,1,
  (f.symbols||[]).map(a=>a.name+' · L'+a.line),x,y)
 if(mode==='Schema'){
  const all=files.flatMap(f=>(f.tables||[]).map(t=>({f,t,id:'t:'+f.path+':'+t.line+':'+t.name})))
  all.reverse()
  all.forEach(({f,t,id},i)=>{
   const keys=t.keys||[]
   const lines=t.fields.map(a=>(keys.includes(a.name)?'PK  ':t.refs.some(r=>r.column===a.name)?'FK  ':'')+a.name+'   '+a.type)
   put(id,t.name,'Table',t.fields.length+' columns',f,t.line,lines.concat(t.refs.map(r=>r.column+' → '+r.table+'.'+r.key)),(i%3)*310,Math.floor(i/3)*305+(i%3)*48)
   t.refs.forEach(r=>{const matches=all.filter(a=>a.t.name===r.table)
    if(matches.length===1)edge(id,matches[0].id,r.column+' → '+r.key)})
  })
 }else if(mode==='Dependencies'){
  const paths=new Set(files.map(f=>f.path))
  const incoming=new Set(files.flatMap(f=>f.imports.map(i=>i.target)))
  let left=0,right=0
  files.forEach(f=>{const dest=incoming.has(f.path)
   const y=dest?right:left
   const id=file(f,dest?370:0,y)
   const outside=f.imports.filter(i=>!i.target||!paths.has(i.target))
   f.imports.filter(i=>i.target&&paths.has(i.target)).forEach(i=>edge(id,'f:'+i.target,'Import · L'+i.line))
   if(outside.length){
    const pack=put('p:'+f.path,outside.length+' unresolved','Package','External or ambiguous',f,outside[0].line,outside.map(i=>i.name+' · L'+i.line),dest?670:-300,y)
    edge(id,pack,'Unresolved imports')
   }
   if(dest)right+=120;else left+=120
  })
 }else if(mode==='Clusters'){
  const groups=new Map<string,Source[]>()
  files.forEach(f=>{const k=f.path.includes('/')?f.path.split('/')[0]:f.language||'Other'
   groups.set(k,[...(groups.get(k)||[]),f])})
  let y=0
  groups.forEach((group,name)=>{
   const id=put('g:'+name,name,'Cluster',group.length+' files',group[0],1,group.map(f=>f.path),0,y,true)
   if(expanded.has(id)){
    for(const f of group){edge(id,file(f,310,y),'Contains');y+=105}
   }else y+=110
  })
 }else{
  let y=0
  const routes=files.filter(f=>f.routes.length)
  for(const f of routes.length?routes:files){
   const height=Math.max(1,f.routes.length)*118
   const id=file(f,310,y+(height-118)/2)
   f.routes.forEach((r,i)=>{
    const route=put('r:'+f.path+':'+r.line+':'+i,r.url,'Route',r.method+' · '+r.framework,f,r.line,[r.method+' '+r.url,r.handler||r.framework],0,y+i*118)
    edge(route,id,'Declared in')
   })
   if(f.imports.length){
    const pack=put('i:'+f.path,f.imports.length===1?f.imports[0].name:f.imports.length+' imports','Imports',f.imports.filter(i=>i.target).length+' local',f,f.imports[0].line,f.imports.map(i=>i.name+' · L'+i.line),620,y+(height-118)/2,true)
    edge(id,pack,'Imports')
    if(expanded.has(pack))f.imports.forEach((i,n)=>{
     const dep=put(pack+':'+n,i.name,'Package',i.target?'Local':'Unresolved',f,i.line,[i.target||'No local match'],930,y+n*105)
     edge(pack,dep,'Contains')
    })
   }
   y+=expanded.has('i:'+f.path)?Math.max(height,105*f.imports.length):height
  }
 }
 return {items,links}
}
