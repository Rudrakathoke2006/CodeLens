"""Download the pinned local model without executing repository code."""
import hashlib,urllib.request,shutil,tempfile
from local14 import ROOT
base='https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct/resolve/12fd25f77366fa6b3b4b768ec3050bf629380bac/'
checks={'config.json':'8EB740E8BBE4CFF95EA7B4588D17A2432DEB16E8075BC5828FF7BA9BE94D982A',
'model.safetensors':'5AF571CBF074E6D21A03528D2330792E532CA608F24AC70A143F6B369968AB8C',
'tokenizer_config.json':'4EC77D44F62EFEB38D7E044A1DB318F6A939438425312DFA333B8382DBAD98DF',
'tokenizer.json':'9CA9ACDDB6525A194EC8AC7A87F24FBBA7232A9A15FFA1AF0C1224FCD888E47C'}
def verify(path,expected):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest().upper()!=expected:
            raise ValueError('Unexpected model file '+path.name)
if __name__=='__main__':
    import sys
    if '--qwen' in sys.argv:
        from grounded15 import ROOT
        base='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/'
        checks={'config.json':'18E18AFCACCAFADE98DAF13A54092927904649E1DD4EBA8299AB717D5D94FF45',
                'tokenizer.json':'C0382117EA329CDF097041132F6D735924B697924D6F6FC3945713E96CE87539',
                'tokenizer_config.json':'5B5D4F65D0ACD3B2D56A35B56D374A36CBC1C8FA5CF3B3FEBBBFABF22F359583',
                'model.safetensors':'FDF756FA7FCBE7404D5C60E26BFF1A0C8B8AA1F72CED49E7DD0210FE288FB7FE'}
    ROOT.mkdir(parents=True,exist_ok=True)
    for name,expected in checks.items():
        path=ROOT/name
        if not path.exists():
            with tempfile.TemporaryDirectory(dir=ROOT) as folder:
                tmp=ROOT/folder/name
                with urllib.request.urlopen(base+name,timeout=180) as response,tmp.open('wb') as out:
                    shutil.copyfileobj(response,out)
                verify(tmp,expected)
                tmp.rename(path)
        verify(path,expected)
        print('Verified',name)
    from sentence_transformers import SentenceTransformer
    SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',trust_remote_code=False,device='cpu')

