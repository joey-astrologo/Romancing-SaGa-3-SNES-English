"""Fifth-row shortcut correction isolated from the new command renderer."""
from concurrent.futures import ThreadPoolExecutor
import json
from PIL import Image,ImageChops
from . import caper_replay as m
from .remaster import check

c,r=m.c,m.r
ROOT=c.ROOT/'shortcut'
HOOK=0x5e69a6
CASES={'sword':('ellen','Defend'),'fifth':('thomas','Flee')}


def build(base):
    check(r.sha(base)==c.q.SHA and base[HOOK:HOOK+5]==bytes.fromhex('c90400b00c'),
          'Changed shortcut guard')
    return c.q.walk.travel.t.s.t.q.c.yew.join(base,base,[(HOOK+1,b'\x05')])


def record(root=ROOT):
    base=c.image()
    cart=build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(6)as pool:
        jobs=[]
        for hero in ('thomas','ellen','sarah'):
            jobs.append(pool.submit(m.walk.capture,root/hero,cart,*c.parent.route(hero)))
        for case in CASES:
            keys,shots,state=m.inputs(case)
            for side,img in [('control',base),('trial',cart)]:
                jobs.append(pool.submit(m.walk.capture,root/case/side,img,keys,shots,state=state))
        for job in jobs:
            job.result()


if __name__=='__main__':
    record()

SHA='109e5c368a08a62c2455299c220e4b874c36ef84b94b49c76380fa18d9ea6f20'


def compare(root,case):
    hero,label=CASES[case]
    keys,shots,state=m.inputs(case)
    low=int(state.stem[1:])
    paths=[root/case/side for side in ('control','trial')]
    logs=[]
    for p,digest in zip(paths,(c.q.SHA,SHA)):
        meta=json.loads((p/'core.json').read_text())
        check((p/'sha256.txt').read_text().strip()==digest and p.with_suffix('.keys').read_bytes()==keys and
              meta['frames']==len(keys)-low and meta['core']=='Snes9x' and
              meta['captures']=={str(n-low):f't{n}'for n in shots},'Wrong fifth-row recording')
        logs.append((p/'field.tsv').read_bytes().splitlines())
    check(len(logs[0])==len(logs[1])==len(keys)-low,'Missing shortcut samples')
    for tick,(a,b)in enumerate(zip(*logs),low):
        x,y=a.split(),b.split()
        check(len(x)==len(y)==15 and int(x[0])==tick and int(x[-1])==keys[tick]
              and x[:13]+x[14:]==y[:13]+y[14:],'Changed shortcut input or outcome')
    a,b=[Image.open(p/f't{shots[0]}.png').convert('RGB')for p in paths]
    diff=ImageChops.difference(a,b)
    check(diff.getbbox(),'Missing translation')
    diff.paste((0,0,0),(30,95,72,111))
    check(diff.getbbox()is None,'Changed panel, command or cursor')
    ink=c.q.brook.latin.compose(label,c.q.brook.batch.FONT)[0]
    edge={(x+i,y+j)for x,y in ink for i,j in ((-1,0),(1,0),(0,1),(0,-1))}-ink
    for tone,expected in ((222,ink),(24,edge)):
        found={(i,j)for i in range(80)for j in range(16)if b.getpixel((32+i,95+j))==(tone,)*3}
        check(found==expected,'Different fifth-row pixels '+label)
    restored=[(p/f't{shots[-1]}.png').read_bytes()for p in paths]
    check(restored[0]==restored[1],'B did not restore the original screen')
    return dict(hero=hero,label=label,frames=len(keys)-low,keys=r.sha(keys),state=r.sha(state.read_bytes()),
                shortcut=r.sha(b.tobytes()),restored=r.sha(restored[0]))


def verify(root=ROOT):
    base=c.image()
    cart=build(base)
    check(cart==(root/'test.sfc').read_bytes()and r.sha(cart)==SHA,'Wrong standalone image')
    check({i for i,(v,w)in enumerate(zip(base,cart))if v!=w}=={0xffdc,0xffde,0x40ffdc,0x40ffde,HOOK+1},
          'Unexpected changes outside fifth-row limit and checksums')
    data=dict(sha256=SHA,parent=c.q.SHA,cases={k:compare(root,k)for k in CASES},routes={})
    for hero in ('thomas','sarah','ellen'):
        d=root/hero
        ref=c.parent.ROOT/hero/'trial'
        keys,shots=c.parent.route(hero)
        check((d/'sha256.txt').read_text().strip()==SHA and d.with_suffix('.keys').read_bytes()==keys
              and ref.with_suffix('.keys').read_bytes()==keys,'Changed cold inputs')
        check((d/'field.tsv').read_bytes()==(ref/'field.tsv').read_bytes(),'Different cold samples '+hero)
        frames={*shots,len(keys)}
        check({p.stem for p in d.glob('*.png')}=={f't{n}'for n in frames},'Missing cold pictures')
        for n in frames:
            check((d/f't{n}.png').read_bytes()==(ref/f't{n}.png').read_bytes(),'Different cold picture')
        data['routes'][hero]=dict(frames=len(keys),screens=len(frames),fields=r.sha((d/'field.tsv').read_bytes()))
    return data
