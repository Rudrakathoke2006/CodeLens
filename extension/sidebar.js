// A native Explorer view. It reads only the backend started by this extension.
const vscode = require('vscode')
const http = require('node:http')
exports.register = function(context, getUrl) {
  const changed = new vscode.EventEmitter()
  let stats, previous='', busy=false
  function item(label,icon,cmd){
    const row=new vscode.TreeItem(label)
    row.iconPath=new vscode.ThemeIcon(icon)
    if(cmd)row.command={title:label,command:cmd}
    return row
  }
  function rows(){
    const result=[item(getUrl()?'Open workspace':'Start tracking','dashboard','buildExplorer.start'),
                  item('Connect agent','plug','buildExplorer.agent'),
                  item('Agent tracking setup','settings-gear','buildExplorer.hooks')]
    if(getUrl()){
      result.push(item('Stop tracking','debug-stop','buildExplorer.stop'))
      if(stats){
        result.push(item('Scan '+stats.id+' · '+stats.files+' files','files'))
        result.push(item(stats.routes+' routes · '+stats.tables+' tables','database'))
        result.push(item(stats.warnings+' scan warnings','warning'))
      }else result.push(item('Waiting for scan…','clock'))
    }
    return result
  }
  const tree=vscode.window.createTreeView('buildExplorer.workspace',{treeDataProvider:{
    onDidChangeTreeData:changed.event,getTreeItem:x=>x,getChildren:rows
  }})
  function update(value){
    const id=JSON.stringify([getUrl(),value])
    if(id!==previous){stats=value;previous=id;changed.fire(undefined)}
  }
  function refresh(){
    const url=getUrl()
    if(!url){update(null);return}
    if(busy||!tree.visible)return
    busy=true
    const req=http.get(url+'summary',res=>{
      let text=''
      res.on('data',data=>text+=data)
      res.on('end',()=>{
        busy=false
        if(getUrl()!==url)return
        try{update(JSON.parse(text))}catch{update(null)}
      })
      res.on('error',()=>{busy=false;update(null)})
    })
    req.on('error',()=>{busy=false;update(null)})
    req.setTimeout(2500,()=>req.destroy())
  }
  const timer=setInterval(refresh,3000)
  context.subscriptions.push(tree,changed,tree.onDidChangeVisibility(refresh),{dispose:()=>clearInterval(timer)})
}
