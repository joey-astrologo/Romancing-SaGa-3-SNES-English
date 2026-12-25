"""Ellen's camp timing on the independent mastery and command builds."""
import sys
import zlib
from pathlib import Path
from unittest.mock import patch
from . import fennel as f,core_boot as core,yew_rumors as forest
from .remaster import check

r=f.r
ROOT=f.ROOT/'ellen-sync'


def worker(digest):
    run=core.run
    def stop(*args,**kwargs):
        frames=core.natural_shots.return_value
        frames[36999]=frames.pop(37000)
        run(*args,**kwargs)
    with patch.object(core,'run',stop):
        forest.worker('ellen','Luna',digest)


def record():
    from . import throne_hair
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3)as pool:
        calls=[pool.submit(forest.capture,ROOT/'commands',f.read('no_mastery')),
               pool.submit(forest.capture,ROOT/'mastery',f.mastery.apply(f.d.read())),
               pool.submit(throne_hair._capture,ROOT/'previous',f.read('no_mastery'),f.DIGESTS['no_mastery'],module='tools.fennel_ellen')]
        for call in calls:
            call.result()



if __name__=='__main__':
    worker(*sys.argv[1:])


def verify(folder):
    """The alternate camp route has a one-tick transition at 855."""
    wide=folder.name=='WWWWWWWW'
    prior=f.d.FINAL/folder.relative_to(f.FINAL)
    check((prior/'sha256.txt').read_text().strip()==f.d.SHA and
          (folder/'sha256.txt').read_text().strip()==f.SHA,'Wrong Ellen recording')
    before,after=[zlib.decompress((p/'states.z').read_bytes())for p in (prior,folder)]
    start=1430 if wide else 1490
    check(len(before)==len(after)==1283*(37000-start),'Short Ellen recording')
    def shifted(t):
        return t==29684 if wide else t==29323 or t>=29438
    for t in range(start,37000):
        i=1283*(t-start)
        j=i-1283*int(shifted(t))
        check(before[j:j+1282]==after[i:i+1282] and before[i+1280:i+1283]==after[i+1280:i+1283],
              f'Unexpected Ellen party, time, RNG or input at {t}')
    if wide:
        check((folder/'trace.tsv').read_bytes()==(prior/'trace.tsv').read_bytes(),'Changed long Ellen path')
        return {'states.z'}
    for kind in ('dialogue.tsv','trace.tsv'):
        a,b=[(p/kind).read_bytes().splitlines() for p in (prior,folder)]
        check(len(a)==len(b)==37000-start,'Missing Ellen steps')
        for i,v in enumerate(b):
            tick=start+i
            check(v.split()[0]==str(tick).encode() and
                  v.split()[1:]==a[i-int(shifted(tick))].split()[1:],'Changed Ellen steps')
    for tag,ref,digest in (('commands',prior,f.DIGESTS['no_mastery']),('mastery',folder,f.mastery.SHA)):
        check((ROOT/tag/'sha256.txt').read_text().strip()==digest,'Incorrect Ellen control')
        files={p.name for p in ref.iterdir() if p.suffix in ('.json','.tsv','.png','.z')}
        check(len(files)>40 and all((ROOT/tag/n).read_bytes()==(ref/n).read_bytes() for n in files),
              'Unrelated changes on Ellen route')
    previous=ROOT/'previous'
    check((previous/'sha256.txt').read_text().strip()==f.DIGESTS['no_mastery'] and
          zlib.decompress((previous/'states.z').read_bytes())==before[:-1283] and
          (previous/'end.png').read_bytes()==(folder/'end.png').read_bytes(),
          'Unexpected forest ending')
    return {'states.z','trace.tsv','dialogue.tsv','end.png'}
