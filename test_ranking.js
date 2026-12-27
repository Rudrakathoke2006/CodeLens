const test=require('node:test')
const assert=require('node:assert/strict')
const {evaluateChoices,sweep,signals}=require('./ranking')
const catalog=require('./knowledge.json')
const db=catalog.Database, ratings=db.options.map(x=>x.ratings)
const none=[false,false,false]
const run=(w=db.weights,r=none,m=ratings)=>evaluateChoices(db,w,r,m)
test('catalog and normalized contributions',()=>{
 assert.equal(Object.keys(catalog).length,4)
 for(const g of Object.values(catalog)){
  assert.equal(g.options.length,3)
  const out=evaluateChoices(g,g.weights,none,g.options.map(x=>x.ratings))
  for(const x of out.ranked){
   assert.ok(x.url.startsWith('https://')&&x.reason&&x.test&&x.limit)
   assert.ok(Math.abs(x.score-x.parts.reduce((a,b)=>a+b))<1e-8)
  }
 }
})
test('hand calculation and scale invariance',()=>{
 assert.deepEqual(run().ranked.map(x=>x.score),[90,76,62])

 assert.deepEqual(run([4,2,3,1]).ranked,run().ranked)
})
test('hard gate overrides higher score',()=>assert.equal(run(undefined,[false,true,false]).leaders[0].name,'SQLite'))
test('conflicting gates',()=>assert.equal(run(undefined,[false,true,true]).leaders.length,0))
test('unknown capability never passes',()=>{
 const g=catalog.Architecture
 const x=evaluateChoices(g,g.weights,[false,false,true],g.options.map(x=>x.ratings))
 assert.equal(x.ranked.find(x=>x.name==='Web + worker').score,null)
 assert.equal(x.leaders[0].name,'Microservices')
})
test('all zero weights',()=>assert.equal(run([0,0,0,0]).leaders.length,0))
test('tie never hidden',()=>assert.equal(run([100,0,0,0]).leaders.length,2))
test('edited ratings rerank',()=>assert.equal(run(undefined,none,[[1,3,5,4],...ratings.slice(1)]).leaders[0].name,'SQLite'))
test('bad values rejected',()=>{
 for(const w of [[NaN,1,2,3],[1000,0,1,1],[-1,0,1,1],[2]])assert.throws(()=>run(w))
 assert.throws(()=>run(undefined,none,[[0,0,1,1],...ratings.slice(1)]))
})
test('sensitivity bands include every integer and exact tie',()=>{
 const bands=sweep(db,db.weights,none,ratings,1)
 assert.deepEqual(bands.map(b=>[b.start,b.end]),[[0,54],[55,55],[56,100]])
 for(let n=0;n<=100;n++)assert.equal(bands.filter(b=>b.start<=n&&n<=b.end).length,1)
})
test('scan evidence binds to exact package and line only',()=>{
 const files=[{path:'main.py',language:'Python',imports:[{name:'psycopg',line:3},{name:'psycopgx',line:7}]}]
 assert.deepEqual(signals(db.options[0],files),['main.py · L3'])
 assert.deepEqual(signals(catalog.Architecture.options[0],files),[])
})
