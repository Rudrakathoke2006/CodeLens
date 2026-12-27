const exampleBrief='Users must view account balances. Users must transfer money. Require login. Support 10,000 concurrent users. Keep responses fast. Use Python and FastAPI.'
const reqState={prompt:'',draft:'',items:[],section:0,selected:'',before:null,auto:false,high:0,edits:{}}
function requirementsView(row,bar){
 const st=reqState
 if(!st.auto){
   st.auto=true
   if(data.project==='demo'){st.prompt=st.draft=exampleBrief;st.items=RE.extract(st.prompt)}
 }
 const panel=add(body,'div','','requirements')
 const result=RE.evaluate(st.items,row.files,catalog),changes=RE.impact(st.before,result)
 const active=result.active,issues=result.rows.flatMap(r=>r.questions.map(q=>r.id+' · '+q))
 const actions=add(bar,'div','','actions reqActions')
 const choose=n=>{st.section=n;draw()}
 btn(actions,'Load example',()=>{st.draft=exampleBrief;draw()})
 const save=btn(actions,'↓  Export SRS',()=>{
  const text=RE.report(data.project,row.id,st.prompt,result,changes)
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}))
  a.download='CodeLens-SRS-scan-'+row.id+'.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)
 },'on')
 const banner=add(panel,'div','','brief')
 const input=add(banner,'div')
 add(input,'small','01   /   Product brief')
 const area=add(input,'textarea',st.draft);area.ariaLabel='Product brief';area.maxLength=6000
 area.placeholder='Describe what users should do, quality targets and technology constraints. One sentence per requirement.'
 const bottom=add(input,'div','','row')
 const reminder=add(bottom,'span')
 const analyze=btn(bottom,'Analyze brief  →',()=>{
   if(!st.draft.trim())return
   const items=RE.extract(st.draft,st.items,st.high)
   if(!items.length){reminder.textContent='Enter a statement.';return}
   if(items.length>100){reminder.textContent='Use at most 100 clauses.';return}
   if(Object.keys(st.edits).length){reminder.textContent='Save open requirement edits first.';return}
   st.high=Math.max(st.high,...st.items.concat(items).map(r=>Number(r.id.slice(1))));st.items=items;st.prompt=st.draft;st.selected='';choose(0)
 },'analyze')
 const score=add(banner,'div','','coverage')
 const ring=add(score,'div','','meter');ring.style.setProperty('--share',(result.coverage||0)+'%')
 add(ring,'b',result.coverage===null?'—':Math.round(result.coverage)+'%')
 const caption=add(score,'div');add(caption,'b','Evidence coverage')
 add(caption,'p',result.linked+' of '+active.length+' in scope');add(caption,'p','Candidate links only')
 const dirty=()=>{
  const pending=st.draft!==st.prompt
  save.disabled=!st.items.length||pending||Object.keys(st.edits).length>0;analyze.disabled=!st.draft.trim()
  reminder.textContent=Object.keys(st.edits).length?'Save edited rows first: '+Object.keys(st.edits).join(', '):pending?'Unanalyzed edits · results below use the last brief':st.prompt===exampleBrief?'Example brief · editable · local only':'Local only · export before reloading'
 }
 area.oninput=()=>{st.draft=area.value;dirty()};dirty()
 const tabs=add(panel,'div','','reqTabs')
 const total=issues.length+result.gaps.length+result.warnings.length
 ;['Register  '+st.items.length,'Validation  '+total,'Traceability','Decision weights','Impact  '+changes.length].forEach((title,i)=>btn(tabs,title,()=>choose(i),i===st.section?'on':''))
 const view=add(panel,'div','','reqView')
 if(!st.items.length&&st.section!==4){add(view,'h2','Start with a project brief');add(view,'p','Paste an English prompt or load the example, then analyze it. No text is sent to a model.');return}
 if(st.section===0&&st.items.length){
   view.classList.add('register')
   const rows=add(view,'div','','reqRows')
   const current=result.rows.find(r=>r.id===st.selected)||result.rows[0]
   const head=add(rows,'div','','row')
   add(head,'h3','Requirement register');add(head,'small','Select to review')
   for(const r of result.rows){
    const b=btn(rows,'',()=>{st.selected=r.id;draw()},'reqItem'+(r===current?' current':''))
    add(b,'small',r.id+(st.edits[r.id]?' *':''))
    const text=add(b,'div');add(text,'b',r.text);add(text,'p',r.kind+' · '+r.topic+' · '+r.links.length+' links')
    add(b,'span',r.priority,'tag '+r.priority)
   }
   const edit=add(view,'div','','reqEditor')
   add(edit,'small',current.id+'   /   Review requirement')
   add(edit,'p','Source · '+current.source)
   const actual=st.items.find(r=>r.id===current.id)
   function field(label,value){
    const l=add(edit,'label',label),el=add(edit,'textarea',value)
    el.ariaLabel=label;el.maxLength=1000;return el
   }
   const statement=field('Requirement',actual.text)
   const pair=add(edit,'div','','actions')
   function pick(label,choices,value){
    const box=add(pair,'div')
    add(box,'label',label)
    const el=add(box,'select');el.ariaLabel=label;choices.forEach(c=>add(el,'option',c));el.value=value;return el
   }
   const kind=pick('Type',RE.kinds,actual.kind),priority=pick('Priority',RE.priorities,actual.priority)
   const acceptance=field('Verification plan',actual.test)
   const info=add(edit,'p','Review exclusions before relying on coverage.')
   const unsaved=st.edits[actual.id]
   if(unsaved){
    statement.value=unsaved.text;acceptance.value=unsaved.test;kind.value=unsaved.kind;priority.value=unsaved.priority
    info.textContent='Unsaved edits · save before export.'
   }
   edit.oninput=()=>{
     st.edits[actual.id]={text:statement.value,test:acceptance.value,kind:kind.value,priority:priority.value}
     save.disabled=true
     info.textContent='Save this requirement before navigating or exporting.'
   }
   btn(edit,'Save requirement',()=>{
     if(!statement.value.trim()){info.textContent='Enter a requirement.';return}
     delete st.edits[actual.id]
     Object.assign(actual,{...RE.classify(statement.value.trim()),kind:kind.value,priority:priority.value,test:acceptance.value.trim()});draw()
   },'on')
   add(edit,'small','Candidate evidence')
   for(const e of current.links.slice(0,4))add(edit,'code',e.path+' · L'+e.line+'   '+e.what)
   if(!current.links.length)add(edit,'p','No static match. Plan a test or manual review.')
 }else if(st.section===1){
   function group(title,items,empty){
     add(view,'h3',title+' · '+items.length)
     if(!items.length)add(view,'p',empty)
     for(const item of items)add(view,'div',item,'reviewLine')
   }
   group('Ambiguity and review',issues,'No rule fired. Confirm details with the stakeholder.')
   group('Possible gaps',result.gaps,'No extra prompts from the checklist.')
   group('Compatibility checks',result.warnings,'No supported conflict detected. Compatibility is unverified.')
   add(view,'p','Technologies mentioned · '+(result.techs.join(', ')||'None identified'))
 }else if(st.section===2){
   add(view,'h3','Requirement → code   /   scan '+row.id)
   add(view,'p','Open a path to inspect the file. Unlinked quality targets need benchmarks or other evidence.')
   for(const r of result.rows){
    const line=add(view,'div','','reviewLine')
    add(line,'b',r.id+'   '+r.text)
    for(const l of r.links)btn(line,l.path+' · L'+l.line+'   '+l.what,()=>visit(l.path))
    if(!r.links.length)add(line,'p',r.priority==='Excluded'?'Excluded from scope':'No candidate link')
   }
 }else if(st.section===3){
   add(view,'h3','Suggested raw priorities')
   add(view,'p','Start from catalog defaults. Applying a category replaces its four weights and preserves your gates and ratings.')
   for(const reason of result.reasons)add(view,'code',reason)
   if(!result.reasons.length)add(view,'p','No matching rules. Catalog defaults retained.')
   for(const [name,weights] of Object.entries(result.weights)){
    const g=catalog[name],line=add(view,'div','','reviewLine row')
    const col=add(line,'div');add(col,'b',name)
    add(col,'p',g.criteria.map((c,i)=>c+' '+g.weights[i]+' → '+weights[i]).join('   ·   '))
    btn(line,'Apply '+name,()=>{
      category=name
      const s=work[name]??=defaults(g);s.weights=weights.slice();s.selected=null;tab=9;draw()
    },'on')
   }
 }else if(st.section===4){
   const head=add(view,'div','','row')
   add(head,'h3',st.before?'Compared with scan '+st.before.scan:'No baseline yet')
   btn(head,st.before?'Replace baseline':'Set baseline',()=>{st.before={...result,scan:row.id};draw()},'on')
   add(view,'p','Set a baseline, edit requirements or code, then return here. Code changes flag whole linked files for review.')
   if(st.before){
    for(const c of changes){
     const line=add(view,'div','','reviewLine')
     add(line,'b',c.id+' · '+c.status);add(line,'p',c.from+' → '+c.to)
     add(line,'p',c.paths.join(', ')||'No linked files')
    }
    
    add(view,'code','In scope: '+st.before.active.length+' → '+active.length+'  |  Linked: '+st.before.linked+' → '+result.linked)
    for(const [key,weights] of Object.entries(result.weights))if(String(weights)!==String(st.before.weights[key]))add(view,'code',key+' · '+st.before.weights[key].join(', ')+' → '+weights.join(', '))
   }
 }
}

