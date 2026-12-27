const vscode = require('vscode')
const {spawn} = require('node:child_process')
const path = require('node:path')
const readline = require('node:readline')

function activate(context) {
  const output = vscode.window.createOutputChannel('CodeLens')
  const status = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left)
  const base = context.extensionPath
  const configuredPython = vscode.workspace.getConfiguration('buildExplorer').inspect('pythonPath')?.globalValue
  const python = configuredPython && path.isAbsolute(configuredPython) ? configuredPython : (process.platform === 'win32' ? 'python' : 'python3')
  let child, url, folder
  require('./sidebar').register(context,()=>url)
  function stop() {
    const current = child
    child = url = folder = undefined
    status.hide()
    if (current) current.kill()
  }
  function workspace() {
    const folders = vscode.workspace.workspaceFolders
    if (!vscode.workspace.isTrusted || folders?.length !== 1 || folders[0].uri.scheme !== 'file') {
      vscode.window.showWarningMessage('Open one trusted local folder first.')
      return
    }
    return folders[0]
  }
  function start() {
    if (child) {
      if (url) vscode.env.openExternal(vscode.Uri.parse(url))
      return
    }
    folder = workspace()
    if (!folder) return
    const proc = child = spawn(python,['-E','-s',path.join(base,'live.py'),folder.uri.fsPath,'--extension'],
      {cwd:base,windowsHide:true})
    status.text = '$(sync~spin) CodeLens'
    status.command = 'buildExplorer.start'
    status.show()
    proc.stdin.on('error',e=>output.appendLine(e.message))
    proc.stderr.on('data',chunk=>output.append(chunk.toString()))
    function failure(message) {
      if (child !== proc) return
      stop()
      output.appendLine(message)
      output.show()
      vscode.window.showErrorMessage('CodeLens stopped. Check Python 3.12+ and the CodeLens output.')
    }
    proc.on('error',e=>failure(e.message))
    proc.on('exit',code=>failure('Exit '+code))
    readline.createInterface({input:proc.stdout}).on('line',line=>{
      if(child !== proc || !/^http:\/\/127\.0\.0\.1:\d+\/$/.test(line)) return
      url=line
      output.appendLine(url)
      status.text='$(pulse) CodeLens'
      vscode.env.openExternal(vscode.Uri.parse(url))
    })
  }
  async function hooks() {
    const target=workspace()
    if(!target)return
    const paths={Codex:'.codex/hooks.json',Cursor:'.cursor/hooks.json',Antigravity:'.agents/hooks.json',Claude:'.claude/settings.local.json'}
    const choice=await vscode.window.showQuickPick([...Object.keys(paths),'Pause event recording','Resume event recording'],{title:'CodeLens | Workspace event tracking'})
    if(!choice)return
    const setup=paths[choice]
    const args=setup?['--config',choice.toLowerCase()]:[choice.startsWith('Pause')?'--pause':'--resume']
    require('node:child_process').execFile(python,['-I',path.join(base,'activity.py'),target.uri.fsPath,...args],{cwd:base,windowsHide:true},async(err,content)=>{
      if(err){output.appendLine(err.message);output.show();return}
      if(!setup){vscode.window.showInformationMessage(choice+' applied. File analysis continues.');return}
      const doc=await vscode.workspace.openTextDocument({language:'json',content})
      await vscode.window.showTextDocument(doc)
      if(!['Claude','Cursor'].includes(choice)){
        vscode.window.showInformationMessage('Merge into '+setup+' in this trusted project. Restart '+choice+'. Hooks run even when the dashboard is closed.')
        return
      }
      const file=path.join(target.uri.fsPath,setup)
      const exists=require('node:fs').existsSync(file)
      const button=exists?'Refresh version path':'Create hooks'
      const detail=exists?'Only a generated CodeLens file with an old version path can be refreshed. A local .bak is kept. Custom settings must be merged manually.':'Settings contain machine paths. Keep them out of Git.'
      const confirm=await vscode.window.showWarningMessage(button+' for '+choice+' in '+target.name+'?',{modal:true,detail:detail+' Review the preview. Hooks invoke Python even after the dashboard closes.'},button)
      if(confirm!==button||workspace()!==target)return
      if(vscode.workspace.textDocuments.some(d=>d.isDirty&&d.uri.fsPath.toLowerCase()===file.toLowerCase())){
        vscode.window.showErrorMessage('Save your settings before refreshing hooks.');return
      }
      const action=exists?'--refresh-hooks':'--install-hooks'
      require('node:child_process').execFile(python,['-I',path.join(base,'activity.py'),target.uri.fsPath,action,choice.toLowerCase()],{cwd:base,windowsHide:true},(error,stdout,stderr)=>{
        if(error){vscode.window.showErrorMessage(stderr.trim()||'Could not update settings.');return}
        vscode.window.showInformationMessage((stdout.trim()||'Created')+' · '+setup+'. Restart '+choice+' and use Verify an IDE edit.')
      })
    })
  }
  async function streams(){
    const target=workspace()
    if(!target)return
    const quote=s=>"'"+s.replaceAll("'","''")+"'"
    const pathToReceiver=quote(path.join(base,'native15.py'))
    const project=quote(target.uri.fsPath)
    const commands=['codex exec --json','claude -p --verbose --output-format stream-json','cursor-agent -p --output-format stream-json']
    const lines=['# PowerShell examples for this workspace','Review the task and choose one line. Each command invokes the agent account. Use either a stream or hooks to avoid duplicate activity.','']
    commands.forEach((cmd,i)=>lines.push('    '+cmd+" 'REPLACE WITH YOUR TASK' | & "+quote(python)+' -E -s '+pathToReceiver+' '+project+' '+['codex','claude','cursor'][i]))
    const doc=await vscode.workspace.openTextDocument({language:'markdown',content:lines.join('\n')})
    await vscode.window.showTextDocument(doc)
  }
  async function connect() {
    const project = workspace()
    if (!project) return
    const host = await vscode.window.showQuickPick(['Claude Code','Cursor Agent'],{title:'CodeLens - Select a local client'})
    if (!host) return
    const choice = await vscode.window.showQuickPick([
      {label:'$(pulse) Check connection',action:'status',detail:'Check CLI availability and account status'},
      {label:'$(verified) Sign in and verify a test edit',action:'login-probe',detail:'Uses agent allowance in a temporary project'},
      {label:'$(key) Sign in',action:'login',detail:'Use the official client login'},
      {label:'$(eye) Verify an IDE edit',action:'editor',detail:'Watch a new file and hook receipt without a separate CLI login'},
      {label:'$(beaker) Verify a CLI edit',action:'probe',detail:'Temporary project - consumes agent allowance'},
      {label:'$(play) Run a tracked task',action:'run',detail:'May edit the open project and consume agent allowance'}
    ],{title:host+' - '+project.name})
    if (!choice || workspace()!==project) return
    if (choice.action==='run') start()
    const args=['-E','-s',path.join(base,'terminal17.py'),host==='Claude Code'?'claude':'cursor',choice.action,'--project',project.uri.fsPath]
    const setting=host==='Claude Code'?'claudePath':'cursorPath'
    const configured=vscode.workspace.getConfiguration('buildExplorer').inspect(setting)?.globalValue
    if (configured) args.push('--client',configured)
    const terminal=vscode.window.createTerminal({name:'CodeLens - '+host,cwd:base,shellPath:python,shellArgs:args})
    terminal.show()
  }
  context.subscriptions.push(output,status,{dispose:stop},
    vscode.commands.registerCommand('buildExplorer.agent',connect),
    vscode.commands.registerCommand('buildExplorer.start',start),
    vscode.commands.registerCommand('buildExplorer.stop',stop),
    vscode.commands.registerCommand('buildExplorer.hooks',hooks),
    vscode.commands.registerCommand('buildExplorer.streams',streams),
    vscode.workspace.onDidChangeWorkspaceFolders(stop),
    vscode.workspace.onDidSaveTextDocument(doc=>{
      if(!child || doc.uri.scheme !== 'file' || vscode.workspace.getWorkspaceFolder(doc.uri)!==folder)return
      child.stdin.write(JSON.stringify({path:doc.uri.fsPath})+'\n')
    }))
}
module.exports={activate}

