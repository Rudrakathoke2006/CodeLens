const test=require('node:test'),assert=require('node:assert/strict'),S=require('./study.js')
const file={path:'x.py',revision:'A',language:'Python',routes:[{method:'GET',url:'/users',line:3}],imports:[],symbols:[]}
const cards=S.deck([file]),a=cards[0],b=cards[1]
test('derived questions',()=>assert.equal(a.fact,'GET /users'))
test('changed source resets card identity',()=>assert.notEqual(S.deck([{...file,revision:'B'}])[0].id,a.id))
test('missed review',()=>assert.equal(S.record(null,false,0).due,600000))
test('spaced intervals',()=>{let r;for(const d of [1,3,7,14,30,30]){r=S.record(r,true,0);assert.equal(r.due,d*86400000)}})
test('due before unseen then upcoming',()=>{const q={[a.id]:S.record(null,false,0)};assert.equal(S.path(cards,q,1)[0],b);assert.equal(S.path(cards,q,600000)[0],a)})
test('accuracy and gaps',()=>{const s=S.stats(cards,{[a.id]:S.record(S.record(null,true),false)});assert.equal(s.score,50);assert.equal(s.gaps,1);assert.equal(s.seen,1)})
test('no assessment without evidence',()=>assert.equal(S.stats([],{}).score,null))
