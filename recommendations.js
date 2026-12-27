let category='Database'
const work={}
function defaults(g){
 return {weights:g.weights.slice(),required:g.gates.map(()=>false),ratings:g.options.map(o=>o.ratings.slice()),selected:null,axis:1}
}
function recommendations(row,bar){
 const g=catalog[category],state=work[category]??=defaults(g)
 const tabs=add(bar,'div','','actions choiceTabs')
 for(const name of Object.keys(catalog))btn(tabs,name,()=>{category=name;draw()},category===name?'on':'')
 const shell=add(body,'div','','lab')
 const left=add(shell,'div','','preferences'),right=add(shell,'div','','results')
 const line=add(left,'div','','row')
 add(line,'h3','Your priorities')
 btn(line,'Reset',()=>{work[category]=defaults(g);draw()},'subtle')
 add(left,'p','Set relative importance from 0 to 100.')
 const sliders=[]
 g.criteria.forEach((title,i)=>{
   const group=add(left,'div','','priority'),head=add(group,'div','','row')
   add(head,'span',title)
   const value=add(head,'b',state.weights[i])
   const range=add(group,'input');range.type='range';range.ariaLabel=title;range.value=state.weights[i]
   sliders.push(range)
   range.oninput=()=>{state.weights[i]=Number(range.value);value.textContent=range.value;state.axis=i;state.selected=null;render()}
 })
 add(left,'h3','Mandatory requirements')
 add(left,'p','Options must meet every checked requirement.')
 g.gates.forEach((gate,i)=>{
   const label=add(left,'label','','gate')
   const box=add(label,'input');box.type='checkbox';box.checked=state.required[i];label.append(gate)
   box.onchange=()=>{state.required[i]=box.checked;state.selected=null;render()}
 })
 add(left,'p','Scenario settings stay in this tab until reload. Each category is evaluated separately.','footnote')
 function render(){
  right.replaceChildren()
  const {ranked,leaders,total}=evaluateChoices(g,state.weights,state.required,state.ratings)
  const leader=leaders[0],runner=ranked[1]
  const selected=ranked.find(x=>x.index===state.selected)||ranked[0]
  const hero=add(right,'div','','verdict')
  add(hero,'small',!leader?'Review priorities':leaders.length>1?'Equal fit':'Highest fit  /  '+category)
  const headline=add(hero,'div','','row')
  add(headline,'h2',leaders.map(x=>x.name).join(' + ')||(!total?'All weights are zero':'No eligible option'))
  if(leader)add(headline,'b',leader.score.toFixed(1)+' / 100')
  let why=!total?'Raise a priority to calculate a score.':'Check the required capabilities below. Missing evidence prevents a recommendation.'
  if(leader){
    if(leaders.length>1)why='The matrix gives these options the same score. Change a priority or test them before choosing.'
    else if(runner.score===null)why='Only one option meets all selected requirements. Check the excluded options before committing.'
    else{
      const gaps=leader.parts.map((v,i)=>v-runner.parts[i])
      const k=gaps.indexOf(Math.max(...gaps))
      why='Largest advantage: '+g.criteria[k].toLowerCase()+' over '+runner.name+' (+'+gaps[k].toFixed(1)+' points). Overall lead: '+(leader.score-runner.score).toFixed(1)+'.'
    }
  }
  add(hero,'p',why)
  const title=add(right,'div','','row');add(title,'h3','Suitability ranking');add(title,'small','Select to inspect')
  ranked.forEach(x=>{
   const b=btn(right,'',()=>{state.selected=x.index;render()},'scoreRow'+(selected===x?' chosen':''))
   const name=add(b,'div');add(name,'b',x.name)
   if(signals(x,row.files).length)add(name,'small','In scan')
   if(x.score!==null){
    const track=add(b,'div','','track')
    x.parts.forEach((part,j)=>{const segment=add(track,'span','','paint tone'+j);segment.style.width=part+'%';segment.title=g.criteria[j]+' · '+part.toFixed(1)})
    add(b,'b',x.score.toFixed(1))
   }else add(b,'span',x.missing.length?'Excluded · '+x.missing.join(', '):x.unknown.length?'Needs review · '+x.unknown.join(', '):'Unranked','blocked')
  })
  const key=add(right,'div','','keys')
  g.criteria.forEach((c,i)=>add(key,'span',c,'tone'+i))
  const note=add(right,'div','','rationale')
  const header=add(note,'div','','row')
  add(header,'h3',selected.name+' · Evidence')
  const link=add(header,'a','Reference ↗')
  link.href=selected.url;link.target='_blank';link.rel='noopener noreferrer'
  const evidence=signals(selected,row.files)
  add(note,'p',evidence.length?'Scan #'+row.id+' · '+evidence.slice(0,3).join(', '):'No matched signal in this scan. Compare as a design option.')
  for(const [heading,value] of [['Benefit',selected.reason],['Trade-off',selected.limit],['Verify',selected.test]]){
   const item=add(note,'div');add(item,'b',heading);add(item,'span',value)
  }
  if(selected.unknown.length)add(note,'p','Unverified: '+selected.unknown.join(', '))
  add(right,'h3','Weighted decision matrix')
  add(right,'p','Edit the 1–5 judgments. Higher is better. Scores reflect assumptions, not benchmark results.')
  const wrap=add(right,'div','','matrixWrap'),table=add(wrap,'table'),head=add(table,'tr')
  add(head,'th','Criterion');add(head,'th','Share')
  g.options.forEach(x=>add(head,'th',x.name))
  g.criteria.forEach((c,i)=>{
   const r=add(table,'tr');add(r,'td',c);add(r,'td',total?(state.weights[i]*100/total).toFixed(1)+'%':'—')
   g.options.forEach((x,j)=>{
     const field=add(add(r,'td'),'select');field.ariaLabel=x.name+' '+c
     for(let n=1;n<=5;n++)add(field,'option',n)
     field.value=state.ratings[j][i]
     field.onchange=()=>{state.ratings[j][i]=Number(field.value);state.selected=null;render();right.querySelectorAll('table select')[i*g.options.length+j].focus({preventScroll:true})}
   })
  })
  g.gates.forEach((gate,i)=>{
   const r=add(table,'tr');add(r,'td',gate);add(r,'td',state.required[i]?'Required':'Optional')
   g.options.forEach(x=>add(r,'td',({y:'Yes',n:'No','?':'Unknown'})[x.flags[i]]))
  })
  const sensitivity=add(right,'div','','row')
  add(sensitivity,'h3','Sensitivity analysis')
  const axis=add(sensitivity,'select');axis.ariaLabel='Sensitivity criterion'
  g.criteria.forEach(c=>add(axis,'option',c));axis.selectedIndex=state.axis
  axis.onchange=()=>{state.axis=axis.selectedIndex;render()}
  add(right,'p','Winner as this raw weight moves from 0 to 100. Other raw weights stay fixed.')
  for(const band of sweep(g,state.weights,state.required,state.ratings,state.axis)){
    const active=band.start<=state.weights[state.axis]&&band.end>=state.weights[state.axis]
    const b=btn(right,'',()=>{const r=sliders[state.axis];r.value=Math.floor((band.start+band.end)/2);r.oninput()},'band'+(active?' active':''))
    add(b,'b',band.start+' – '+band.end);add(b,'span',band.title);add(b,'small',active?'Current':'Try midpoint')
  }
  add(right,'p','An import indicates a possible choice. It cannot establish usage or the original agent’s reason. References open online only when clicked.','footnote')
 }
 render()
}
