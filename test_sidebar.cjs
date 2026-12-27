// Unit-test the view provider against a stand-in for the VS Code API.
const test=require('node:test')
const assert=require('node:assert/strict')
const Module=require('node:module')
const http=require('node:http')
test('Explorer view uses the correct actions and displays live summary counts',async()=>{
 let tree,ready
 const changed=new Promise(resolve=>ready=resolve)
 const api={
  EventEmitter:class{fire(){ready()} dispose(){}},
  TreeItem:class{constructor(label){this.label=label}},
  ThemeIcon:class{},
  window:{createTreeView(id,config){
   assert.equal(id,'buildExplorer.workspace')
   tree=config.treeDataProvider
   return {visible:true,dispose(){},onDidChangeVisibility(fn){setImmediate(fn);return {dispose(){}}}}
  }}
 }
 const server=http.createServer((req,res)=>{
   assert.equal(req.url,'/summary')
   res.end(JSON.stringify({id:4,files:7,routes:4,tables:3,warnings:0,hookState:{Cursor:'missing'},agents:[{host:"Claude",id:7,stage:"PostToolUse",tool:"Edit",channel:"Hook"}]}))
 })
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve))
 const original=Module._load,context={subscriptions:[]}
 try{
  Module._load=function(name,...rest){return name==='vscode'?api:original.call(this,name,...rest)}
  const sidebar=require('./extension/sidebar')
  Module._load=original
  sidebar.register(context,()=> 'http://127.0.0.1:'+server.address().port+'/')
  await changed
  const items=tree.getChildren()
  assert.equal(items[0].command.command,'buildExplorer.start')
  assert.equal(items[1].command.command,'buildExplorer.agent')
  assert.equal(items[7].description,'#7')
  assert.match(items[7].label,/Claude.*Hook.*Edit/)
  assert.equal(items[8].description,'Hook: missing')
  assert.match(items[8].label,/Cursor.*No receipt/)
  assert.equal(items[5].label,'4 routes · 3 tables')
 }finally{
  Module._load=original
  for(const sub of context.subscriptions)sub.dispose()
  server.close()
 }
})
