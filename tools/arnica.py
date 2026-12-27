"""Private mass combat matchup and shared renderer checks."""
from . import army_match as match, checkpoint
from .remaster import check
r,base=match.r,match.base
ROOT=r.WORK/'arnica'
SHA='b2b33265c3df0c1cb5f53c4150bcaccf12ec22579c27902886d6f9beca970b92'


def read():
    return checkpoint.staged('Arnica',SHA)


def inherited(cart,parent=base.SHA,digest=SHA):
    check(r.sha(cart)==digest,'Wrong army playback image')
    folders=[match.f.ROOT/h[:8] for h in (parent,digest)]
    counts=[]
    for case,trace,n in [('matrix','trace.tsv',2551),('awards','samples.tsv',10910)]:
        before,after=[d/case for d in folders]
        for d,h in zip((before,after),(parent,digest)):
            saved=r.sha((d/'test.sfc').read_bytes()) if case=='awards' else (d/'sha256.txt').read_text()
            check(saved==h,'Fixture '+case)
        check(len((before/trace).read_text().splitlines())==n,'Incomplete '+case)
        pictures=sorted(p.name for p in before.glob('*.png'))
        check(len(pictures)==(16 if case=='awards' else 14),'Missing army pictures')
        for path in [trace,'core.json',*pictures]:
            check((before/path).read_bytes()==(after/path).read_bytes(),'Changed '+case+'/'+path)
        counts.append(n)
    return counts


def states(dirs):
    result={}
    for key,n in [('battle',1869),('matrix',5979),('zero',1059)]:
        left,right=(d/key for d in dirs)
        for folder,digest in zip((left,right),(base.SHA,SHA)):
            check((folder/'sha256.txt').read_text()==digest,'Wrong matchup '+key)
        check((left/'core.json').read_bytes()==(right/'core.json').read_bytes(),'Playback '+key)
        a,b=[(d/'trace.tsv').read_text().splitlines() for d in (left,right)]
        check(len(a)==len(b)==n,'Missing matchup samples')
        for t,(x,y) in enumerate(zip(a,b),2):
            l,h=x.split(),y.split()
            # Only the five bytes of glyph scratch can differ.
            check(len(l)==len(h)==8 and l[0]==str(t) and l[:5]==h[:5] and l[6:]==h[6:],
                  f'Changed army state {key} at {t}')
        result[key]=n
    return result


def verify(cart):
    from PIL import Image,ImageChops
    check(r.sha(cart)==SHA,'Different build')
    rows=match.names(cart)
    dirs=[match.ROOT/h[:8]for h in (base.SHA,SHA)]
    counts=states(dirs)
    seen=set()
    values=set()
    def pair(key,shot):
        return tuple(d/key/(shot+'.png') for d in dirs)
    def panel(key,shot,case,amounts):
        one,two,actor,name=case
        old,new=[Image.open(p).convert('RGB') for p in pair(key,shot)]
        check(old.size==new.size==(256,224),'Unexpected panel')
        delta=ImageChops.difference(old,new)
        def verify_row(y,ink):
            got={(x,j)for x in range(112)for j in range(16)
                 if new.getpixel((64+x,y+j))==(255,255,255)}
            check(got==ink,f'Wrong pixels in {key}/{shot} at {y}')
            delta.paste((0,0,0),(64,y,176,y+16))
        for idx,y,value in zip((one,two),(47,111),amounts):
            if idx in rows:
                label=rows[idx] if idx!=actor or not name else (name,len(name))
                verify_row(y,match.title(*label))
                seen.add(idx)
            # IDs outside the army roster are negative controls. No pixels
            # on these forced names may change.
            legend={(x-1,j)for x,j in match.a.ink('Soldiers:')}
            for i,ch in enumerate(f'{value*100:4d}'):
                if ch!=' ':
                    legend.update((x+50+10*i,j)for x,j in match.a.ink(ch))
            values.add(value)
            verify_row(y+32,legend)
        check(delta.getbbox() is None,'Changed other artwork '+shot)
    panel('battle','decision',(4,48,4,'Luna'),(40,40))
    panel('zero','decision',(4,48,4,'Luna'),(0,1))
    for i,case in enumerate(match.CASES):
        panel('matrix',f'panel-{i}',case,(i+1,99-i))
    check(seen==set(rows) and values==set(range(100)),'Roster or count gap')
    for shot in ['orders','start']:
        before,after=pair('battle',shot)
        check(before.read_bytes()==after.read_bytes(),'Troop positions changed')
    return dict(names=len(seen),amounts=len(values),matchups=len(match.CASES),samples=counts,
                inherited=inherited(cart),enemies=match.opponents(cart))


def review(cart):
    evidence=verify(cart)
    dirs=[match.ROOT/h[:8]for h in (base.SHA,SHA)]
    pairs=[]
    def add(caption,path):
        pairs.append((caption,*(d/(path+'.png')for d in dirs)))
    add('Luna and Godwin · saved encounter','battle/decision')
    add('One hundred and 9,900 soldiers','matrix/panel-0')
    add('Khalid and the Goblin King','matrix/panel-52')
    add('Mikhail and the Goblin King','matrix/panel-53')
    add('Eight wide letters','matrix/panel-63')
    add('Leaderless','matrix/panel-73')
    add('Zero and 100 · aligned units','zero/decision')
    add('Troop positions after closing the panel','battle/start')
    body="""<p>Gazania appears on the left and Arnica on the right. Battle 235 uses the
    remaster’s captain names and Soldiers label. Both sides keep the original formations and
    troop calculations. The SFC fallback for an absent commander reads “Leaderless”.</p>
    <p>The first and last examples replay one saved Snes9x encounter. The other examples use
    test values. The 74 paired panels and the separate zero test cover every displayed
    hundred from 0 to 9,900, eight protagonist defaults, 17 custom spellings and the 29 opposing
    captains found in 30 battle setups. Extra non-army names are controls for the original reader.</p>
    <p>The random cursor, selected text, party and army samples agree across 8,907 frames.
    Earlier selector and victory recordings also agree. Other army messages are still in progress.</p>"""
    return 'Army matchup',body,pairs,[('Formation gallery',base.ROOT/'index.html')],evidence


if __name__=='__main__':
    print(checkpoint.publish('Arnica',ROOT,base,match.changes,SHA,review))
