"""Inspect the packaged release offline by default. Publication requires explicit flags."""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
import argparse,json,hashlib,subprocess,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent

def inspect(path):
    expected=json.loads((ROOT/'extension/package.json').read_text(encoding='utf-8-sig'))
    with ZipFile(path) as z:
        if z.testzip():raise ValueError('Corrupt package')
        if len(set(z.namelist()))!=len(z.namelist()):raise ValueError('Duplicate entries')
        for name in z.namelist():
            p=PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or p.suffix in ('.sqlite','.safetensors') or any(s.startswith('.env') or s in ('.git','.models') for s in p.parts):
                raise ValueError('Unexpected entry')
        for entry in z.namelist():
            if entry.startswith('extension/') and entry.endswith(('.py','.js','.html','.css')):
                relative=entry[len('extension/'):]
                source=ROOT/relative
                if relative in ('sidebar.js','extension.js'):source=ROOT/'extension'/relative
                if not source.is_file() or z.read(entry)!=source.read_bytes():
                    raise ValueError('Unverified code in package: '+relative)
        info=json.loads(z.read('extension/package.json'))
        identity=ET.fromstring(z.read('extension.vsixmanifest')).find('.//{*}Identity')
        if identity is None or identity.get('TargetPlatform')!='win32-x64':raise ValueError('Wrong target')
        for k,attr in [('publisher','Publisher'),('version','Version'),('name','Id')]:
            if info[k]!=expected[k] or identity.get(attr)!=expected[k]:raise ValueError('Metadata mismatch')
        for field in ('main','contributes','capabilities','engines'):
            if info.get(field)!=expected.get(field):raise ValueError('Manifest differs from release source')
        for f in ['extension.js','sidebar.js']:
            if z.read('extension/'+f)!=(ROOT/'extension'/f).read_bytes():raise ValueError('Editor code changed')
        for f in ['baseline25.json','results25.json','transfer-old25.json','transfer-new25.json','scope24.py','baseline24.json','results24.json','baseline23.json','results23.json','transfer-old23.json','transfer-new23.json','baseline22.json','results22.json','verify21.py','baseline21.json','results21.json','activity.py','semantic20.py','minilm20.json','local20.json','baseline20.json','connect16.py','native15.py','describe19.py','rag.py','live.py','results19.json','baseline19.json']:
            if z.read('extension/'+f)!=(ROOT/f).read_bytes():raise ValueError('Rebuild required for '+f)
    return info['publisher'],hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--publisher')
    parser.add_argument('--publish',action='store_true')
    args=parser.parse_args()
    artifact=ROOT/'CodeLens-0.25.0.vsix'
    publisher,digest=inspect(artifact)
    print('Local release verified',publisher,digest,flush=True)
    if not args.publish and not args.publisher:return
    if args.publisher!=publisher:parser.error('The publisher must match the built package')
    tool=ROOT.parent/'vsce18/node_modules/@vscode/vsce/vsce'
    if not tool.is_file():parser.error('Install @vscode/vsce@4.1.1 in ../vsce18 as described in PHASE25.md.')
    cmd=['node',str(tool)]
    check=subprocess.run(cmd+['verify-pat',publisher],cwd=ROOT/'extension',capture_output=True)
    if check.returncode:
        parser.exit(2,'Publisher verification failed. Check network and VSCE login for '+publisher+'. No submission made.\n')
    if args.publish:
        if inspect(artifact)!=(publisher,digest):raise ValueError('Release changed')
        subprocess.run(cmd+['publish','--packagePath',str(artifact)],check=True,cwd=ROOT/'extension')
if __name__=='__main__':main()
