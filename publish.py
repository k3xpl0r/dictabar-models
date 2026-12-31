"""Copy only catalogued assets and verify each upload before publishing."""
import concurrent.futures, hashlib, json, os, pathlib, subprocess, sys, tempfile

tag = sys.argv[1]
repo = os.environ['GITHUB_REPOSITORY']
def gh(*args):
    return subprocess.check_output(['gh', *args], text=True)

files = json.load(open(tag + '.json'))
with tempfile.TemporaryDirectory() as tmp:
    def fetch(name):
        spec = files[name]
        path = pathlib.Path(tmp, name)
        with path.open('wb') as out:
            for url in spec['urls']:
                subprocess.run(['curl','-fsSL','--retry','4','--max-time','300',url],stdout=out,check=True)
        with path.open('rb') as src:
            if path.stat().st_size != spec['bytes'] or hashlib.file_digest(src,'sha256').hexdigest() != spec['sha256']:
                raise ValueError(name)
        print('Verified',name,flush=True)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, files))
    gh('release','create',tag,'--draft','--target',os.environ['GITHUB_SHA'],'--title',tag,
       '--notes',f'On-device models for Dictabar. [Checksums and sources](https://github.com/{repo}/blob/{tag}/{tag}.json) · [Credits and licenses](https://github.com/{repo}/tree/{tag})')
    gh('release','upload',tag,*map(str,pathlib.Path(tmp).iterdir()))
    release = json.loads(gh('release','view',tag,'--json','assets,isDraft'))
    actual = {a['name']:(a['size'],a['digest']) for a in release['assets']}
    expected = {n:(s['bytes'],'sha256:'+s['sha256']) for n,s in files.items()}
    if not release['isDraft'] or actual != expected:
        raise ValueError('Release metadata mismatch')
    gh('release','edit',tag,'--draft=false')
