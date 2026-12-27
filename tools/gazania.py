"""Army formation roster and shared award regression checks."""
from . import army_forms as f, checkpoint
from .remaster import check

r,base=f.r,f.base
ROOT=r.WORK/'gazania'
SHA='d42ee6f1083dfb0feb7c1099cfc0fc63f02534fe36954b018f3be0fb74706126'


def read():
    return checkpoint.staged('Gazania',SHA)


def verify(cart):
    from PIL import Image,ImageChops
    parent=base.read()
    check(r.sha(cart)==SHA,'Wrong roster build')
    rows=f.names(parent)
    folders=[f.ROOT/r.sha(b)[:8] for b in (parent,cart)]
    evidence={'slots':len(rows),'labels':len(set(rows.values()))}
    for key,n in [('first',1059),('matrix',2551),('awards',10910)]:
        left,right=(d/key for d in folders)
        path='samples.tsv' if key=='awards' else 'trace.tsv'
        trace=(left/path).read_bytes()
        check(trace==(right/path).read_bytes() and len(trace.splitlines())==n,'Army timing '+key)
        check((left/'core.json').read_bytes()==(right/'core.json').read_bytes(),'Army state '+key)
        evidence[key]=n
        for folder,b in zip((left,right),(parent,cart)):
            if key=='awards':
                check((folder/'test.sfc').read_bytes()==b,'Award fixture image')
            else:
                check((folder/'sha256.txt').read_text()==r.sha(b),'Formation fixture image')
    def pair(key,pic):
        return tuple(d/key/(pic+'.png') for d in folders)
    for name in ['prompt','select']:
        a,b=pair('first',name)
        check(a.read_bytes()==b.read_bytes(),'Changed opening '+name)
    for name in [*f.awards.NAMES,*('order-'+str(i) for i in f.awards.POOL),'end']:
        a,b=pair('awards',name)
        check(a.read_bytes()==b.read_bytes(),'Changed victory '+name)
    def compare(paths,box):
        a,b=[Image.open(p).convert('RGB') for p in paths]
        check(a.size==b.size==(256,224),'Unexpected image size')
        d=ImageChops.difference(a,b)
        d.paste((0,0,0),box)
        check(d.getbbox() is None,'Unexpected artwork '+str(paths[1]))
        return b
    def check_ink(img,k,y,color=(255,255,255)):
        ink={(u,w)for u in range(84)for w in range(16)if img.getpixel((u+64,w+y))==color}
        check(ink==f.lettering(rows[k]),'Formation pixels '+rows[k])
    pairs=[]
    for a,b in f.PAIRS:
        paths=pair('matrix',f'rows-{a}-{b}')
        img=compare(paths,(62,21,150,57))
        check_ink(img,a,23,(255,64,65))
        check_ink(img,b,39)
        pairs.append((f'{a} · {rows[a]} and {b} · {rows[b]}',*paths))
    decision=pair('first','decision')
    check_ink(compare(decision,(62,125,150,145)),2,127)
    pairs.append(('Enemy formation in the matchup',*decision))
    pairs.append(('Strategy award stays unchanged',*pair('awards','order-104')))
    return pairs,evidence


def review(cart):
    pairs,evidence=verify(cart)
    body="""<p>The two columns compare Camellia and Gazania. The selector now covers all 27 named
    army formations. Column and Echo Ctr already worked. Five test entries have no Steam translation
    and remain outside the roster.</p>
    <p>The first 14 pairs show the game drawing each row from a saved battle with the two available
    choices set in memory. Some enemy formations only appear here for inspection. The matchup panel
    uses the saved choices. Its captain names and soldier labels still need work.</p>
    <p>All 3,610 formation samples and 10,910 award samples matched, including four captain names.
    The last pair checks an award that uses the same formation with an extra word.</p>"""
    return 'Army formations',body,pairs,[('Commander Mode',base.ROOT/'index.html')],evidence


if __name__=='__main__':
    print(checkpoint.publish('Gazania',ROOT,base,f.changes,SHA,review))
