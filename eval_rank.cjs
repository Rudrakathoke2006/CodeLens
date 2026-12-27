const catalog=require('./knowledge.json'),{evaluateChoices}=require('./ranking.js')
// Fixed acceptance examples. Expectations are design constraints, not survey labels.
const cases=[
 ['Database',1,1,'SQLite'],['Database',2,2,'PostgreSQL'],['Database',3,null,'MongoDB'],
 ['Language',0,1,'Python'],['Language',3,2,'Go'],['Framework',0,2,'FastAPI'],
 ['Framework',1,1,'Django'],['Framework',2,null,'Express'],
 ['Architecture',0,0,'Modular monolith'],['Architecture',1,1,'Web + worker'],
 ['Architecture',2,2,'Microservices']]
const rows=cases.map(([group,i,j,expected])=>{
 const g=catalog[group]
 const weights=g.criteria.map((_,k)=>k===i?70:10)
 const gates=g.gates.map((_,k)=>k===j)
 const actual=evaluateChoices(g,weights,gates,g.options.map(o=>o.ratings)).leaders.map(o=>o.name)
 return {group,priority:g.criteria[i],required:g.gates[j]||null,expected,actual,pass:actual.length===1&&actual[0]===expected}
})
console.log(JSON.stringify(rows))
