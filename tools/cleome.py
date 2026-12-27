"""Validate the private army notice build against Arnica."""
from html import escape
from . import army_notices as t, checkpoint
from .remaster import check
base,r=t.base,t.r
ROOT=r.WORK/'cleome'
SHA='19eede1ec0450fbbece8682abb1b938146d3ec1d14b984d44fe6113c2fcb0ef5'


def read():
    return checkpoint.staged('Cleome',SHA)


def folders(key,root=t.ROOT,hashes=(base.SHA,SHA)):
    paths=[root/h[:8]/key for h in hashes]
    for folder,h in zip(paths,hashes):
        check((folder/'sha256.txt').read_text()==h,'Wrong notice recording '+key)
    check((paths[0]/'core.json').read_bytes()==(paths[1]/'core.json').read_bytes(),'Playback '+key)
    return paths


def samples(key,n,shifts,hashes=(base.SHA,SHA),root=t.ROOT):
    paths=folders(key,root,hashes)
    before,after=[(p/'samples.tsv').read_text().splitlines()for p in paths]
    check(len(before)==len(after)==n,'Missing samples '+key)
    states={}
    for a,b in zip(before,after):
        x,y=a.split(),b.split()
        check(len(x)==len(y)==10 and x[:5]==y[:5] and x[6:]==y[6:],'State '+key+' '+a[:12])
        # The window resets X before advancing the script during a clear.
        if x[5]!=y[5]:
            check(int(y[5])-int(x[5])==shifts.get(int(x[2],16)), 'Unexpected shift '+a[:12])
        states[int(y[0]),int(y[1])]=y
    check(len(states)==n,'Repeated samples')
    return states


def shared(cart,hashes=(base.SHA,SHA)):
    inherited=base.inherited(cart,*hashes)
    for key,shots,trace,n,root in [
            ('battle',['decision','orders','start'],'trace.tsv',1869,t.m.ROOT),
            ('prompts',['4-0','58-0'],'samples.tsv',118,t.ROOT)]:
        paths=folders(key,root,hashes)
        for name in shots:
            a,b=[(d/(name+'.png')).read_bytes()for d in paths]
            check(a==b,'Changed '+name)
        left,right=[(d/trace).read_text().splitlines()for d in paths]
        check(len(left)==len(right)==n,'Missing samples '+key)
        for a,b in zip(left,right):
            if a!=b:
                x,y=a.split(),b.split()
                check(key=='battle' and x[:5]==y[:5] and x[6:]==y[6:],'Changed '+key)
        inherited.append(n)
    return inherited


def verify(cart):
    check(r.sha(cart)==SHA,'Wrong notice build')
    rows=t.src.roster(cart)
    items=t.src.direct(cart,rows)
    masks=t.placements(cart,items)
    shifts={pc+0xc00000:s for _,run,_,s,_ in masks.values() for pc in run}
    times=t.schedule()
    survey=samples('survey',15168,shifts)
    check({i for i,k in survey}==set(t.cases('survey')),'Incomplete static coverage')
    states=samples('direct',2451,shifts)
    paths=folders('direct')
    verify_masks(paths,states,times,masks)
    return dict(messages=len(items),distinct=len({t.src.clean(rows[i]['target'])for i in items}),
                local=sorted(items.keys()&t.src.LOCAL.keys()),lines=len(masks),
                survey=len(survey),direct=len(states),inherited=shared(cart))


def verify_masks(paths,states,times,masks):
    from PIL import Image,ImageChops
    for (i,k),(text,run,x,shift,points) in masks.items():
        last=states[i,times[i][k]-1]
        check(int(last[2],16)==run[-1]+0xc00000,'Wrong text cursor')
        y=int(last[6])*8-1
        old,new=[Image.open(p/f'{i}-{k}.png').convert('RGB')for p in paths]
        check(old.size==new.size==(256,224),'Wrong screen size')
        seen={(u,j)for u in range(256)for j in range(16)if new.getpixel((u,y+j))==(255,255,255)}
        check(seen=={(x+u,j)for u,j in points},f'Ink {i}-{k}')
        delta=ImageChops.difference(old,new)
        delta.paste((0,0,0),(8,159,248,175) if y==159 else (64,23,192,71))
        check(delta.getbbox() is None,f'Changed outside text {i}-{k}')


def review(cart):
    proof=verify(cart)
    rows=t.src.roster(cart)
    items=t.src.direct(cart,rows)
    paths=folders('direct')
    records=[]
    for i,runs in items.items():
        source='SFC draft' if i in t.src.LOCAL else 'Steam'
        links=' '.join(f'<a href="../army-notices/{SHA[:8]}/direct/{i}-{j}.png">{escape(name)}</a>'
                       for j,(name,_,_) in enumerate(runs))
        records.append(f'<tr><td>{i}</td><td>{links}</td><td>{source}</td></tr>')
    pairs=[(f'{i} · {items[i][k][0]}',*(p/f'{i}-{k}.png'for p in paths))
            for i,k in [(10,0),(12,0),(5,0),(27,1),(37,0),(77,0),(89,1),(104,2),
                        (104,4),(107,3),(117,0),(200,2),(210,2)]]
    body="""<p>Arnica on the left, Cleome on the right. These 62 army messages contain 54
    distinct English texts. Fifty slots use Steam wording. Twelve use draft translations
    where the English column still had Japanese. Open the table to view any of the 87 lines.</p>
    <p>These Snes9x captures use the same saved encounter with a test message selected in memory.
    The game keeps the original pauses, page changes and battle controls. Party, troop and random
    state agreed in a survey of all 103 fixed messages. The victory, formation and matchup
    panels also matched. The 41 longer fixed messages and the other message types are still open.</p>"""
    body+=checkpoint.search_table('Search 62 messages',['ID','English · click a line to view','Source'],records)
    return 'Army notices',body,pairs,[('Arnica',base.ROOT/'index.html'),('Original inventory',t.src.ROOT/'index.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Cleome',ROOT,base,t.changes,SHA,review))
