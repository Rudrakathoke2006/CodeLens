// Pure decision functions. No network, DOM, model or source execution.
function evaluateChoices(group,weights,required,ratings){
 const valid=(xs,n,low,high)=>Array.isArray(xs)&&xs.length===n&&xs.every(x=>Number.isFinite(x)&&x>=low&&x<=high)
 if(!valid(weights,group.criteria.length,0,100)||required.length!==group.gates.length||
    required.some(x=>typeof x!=='boolean')||ratings.length!==group.options.length)
    throw new Error('Invalid preference dimensions')
 const total=weights.reduce((a,b)=>a+b,0)
 const ranked=group.options.map((option,index)=>{
   const values=ratings[index]
   if(!valid(values,weights.length,1,5)||option.flags.length!==required.length||/[^yn?]/.test(option.flags))throw new Error('Invalid option')
   const missing=[],unknown=[]
   required.forEach((active,j)=>{
     if(active&&option.flags[j]!=='y')(option.flags[j]==='n'?missing:unknown).push(group.gates[j])
   })
   const parts=values.map((v,j)=>total?20*v*weights[j]/total:0)
   const points=values.reduce((s,v,j)=>s+v*weights[j],0)
   const score=missing.length||unknown.length||!total?null:20*points/total
   return {...option,index,values,missing,unknown,score,parts}
 }).sort((a,b)=>(b.score??-1)-(a.score??-1)||a.index-b.index)
 return {total,ranked,leaders:ranked.filter(x=>x.score!==null&&x.score===ranked[0].score)}
}
function sweep(group,weights,required,ratings,index){
 const bands=[]
 for(let value=0;value<=100;value++){
  const w=weights.slice();w[index]=value
  const {leaders}=evaluateChoices(group,w,required,ratings)
  const title=leaders.map(x=>x.name).join(' + ')||'No ranking'
  if(bands.at(-1)?.title===title)bands.at(-1).end=value
  else bands.push({title,start:value,end:value})
 }
 return bands
}
function signals(option,files){
 if(!option.signal)return []
 const found=[]
 for(const f of files){
   if(f.language===option.signal)found.push(f.path)
   for(const i of f.imports||[])if(i.name.split('.')[0]===option.signal)found.push(f.path+' · L'+i.line)
 }
 return found
}
if(typeof module!=='undefined')module.exports={evaluateChoices,sweep,signals}

