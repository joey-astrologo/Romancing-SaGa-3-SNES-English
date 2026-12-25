"""Compare battle lettering, controller input, encounter timing and pub exits."""
import json
from PIL import Image,ImageChops
from . import caraway_clock as clock, caraway_replay as replay
from .fennel_preview import STYLE,pic
from .remaster import check

q,root=replay.q,replay.ROOT
L,I,S,K='Longbow','Id Break','Shadow Weave','Knee Split'
PANELS={
    'sarah':{104830:{0:L,1:I},105841:{0:L,1:I},170172:{1:I,2:S},184042:{2:K}},
    'thomas':{40853:{4:K},56315:{1:S,2:I}},
    'ellen':{15708:{2:K},18684:{3:K}},
    'return/river':{105883:{1:I},105943:{0:L,1:I},106003:{0:L,1:I},106063:{0:L},106123:{0:L,1:I}},
    'return/shadow':{170395:{0:L,1:I},170455:{0:L,1:I,2:S}},
    'return/knee':{184264:{2:K}},
}


def lettering(a,b,rows,*,limit=None):
    before,after=[Image.open(p).convert('RGB') for p in (a,b)]
    check(before.size==after.size and (not rows or before.size==(256,224)),'Unexpected battle screen')
    delta=ImageChops.difference(before,after)
    for row,title in rows.items():
        y=31+16*row
        right=limit or (96 if title==K and row==2 else 112 if title==K else 136)
        box=(30,y,right,y+16)
        check(delta.crop(box).getbbox(),'Missing label '+title)
        delta.paste((0,0,0),box)
        ink=q.brook.latin.compose(title,q.brook.batch.FONT)[0]
        for color in [(222,222,222),(156,157,156)]:
            if all(after.getpixel((32+i,y+j))==color for i,j in ink):
                pixels={(i,j)for i in range(right-32)for j in range(16)if after.getpixel((32+i,y+j))==color}
                check(pixels==ink,'Extra lettering '+title)
                break
        else:
            raise ValueError('Missing Bold pixels '+str(b)+' '+title)
    check(delta.getbbox()is None,'Unexpected change outside command '+str(b))


def compare(case):
    d=root/case
    if case.startswith('return/'):
        keys,shots,state=replay.resume(case.split('/')[-1])
        start=int(state.stem[1:])
    else:
        keys,shots=replay.route(case)
        start=0
    ref=None if start else q.walk.ROOT/case/'paired/trial/field.tsv'
    return compare_pair(d,keys,shots,start,ref,q.walk.travel.SHA,q.SHA,PANELS[case])


def compare_pair(d,keys,shots,start,ref,parent,trial,panels,*,limit=None):
    case=d.name
    end=len(keys)
    frames=sorted(set([*shots,end]))
    folders=[d/'control',d/'trial']
    hashes=[]
    for path,digest in zip(folders,(parent,trial)):
        data=json.loads((path/'core.json').read_text())
        check((path/'sha256.txt').read_text().strip()==digest and path.with_suffix('.keys').read_bytes()==keys
              and data['core']=='Snes9x' and data['frames']==end-start
              and data['captures']=={str(n-start):f't{n}'for n in frames}
              and {p.stem for p in path.glob('*.png')}=={f't{n}'for n in frames},'Different tape or capture '+case)
        hashes.append(q.r.sha((path/'field.tsv').read_bytes()))
    if not start:
        check(q.r.sha(ref.read_bytes())==hashes[0],'Unmatched parent route '+case)
    before,after=folders
    changed=0
    with (before/'field.tsv').open('rb')as a,(after/'field.tsv').open('rb')as b:
        for tick in range(start,end):
            u,v=a.readline(),b.readline()
            x=u.split()
            check(len(x)==15 and int(x[0])==tick and int(x[14])==keys[tick],'Lost controller sample')
            if u!=v:
                y=v.split()
                check(len(y)==15 and x[:13]+x[14:]==y[:13]+y[14:],f'Gameplay mismatch {case} at {tick}')
                changed+=1
        check(not a.read() and not b.read(),'Long replay')
    for tick in frames:
        f=f't{tick}.png'
        lettering(before/f,after/f,panels.get(tick,{}),limit=limit)
    return dict(frames=end-start,screens=len(frames),changed_ram=changed,fields=hashes,tape=q.r.sha(keys))


def verify():
    cart=q.build(q.walk.image())
    check(q.r.sha(cart)==q.SHA and cart==(root/'test.sfc').read_bytes(),'Different command trial')
    return dict(sha256=q.SHA,parent=q.walk.travel.SHA,clocks=clock.verify(),routes={k:compare(k)for k in PANELS})


def gallery(data):
    routes=data['routes']
    check(data['sha256']==q.SHA and set(routes)==set(PANELS)and len(data['clocks'])==15,'Missing command checks')
    cold=sum(routes[h]['frames']for h in ('sarah','thomas','ellen'))
    check(cold==541143,'Incomplete cold replays')
    page=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Caraway · Battle commands</title>
<style>{STYLE} figure{{margin-bottom:1rem}}</style><main><small>ROMANCING SAGA 3 / CARAWAY / EMULATOR TRIAL</small>
<h1>Four battle commands</h1>
<nav><a href="#bows">Bows</a><a href="#sword">Knee Split</a><a href="#return">Canceling shortcuts</a>
<a href="#checks">Test results</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>The screenshots show the same controller input in Snes9x. Luna is the name entered at character creation. Select a picture to see the original pixels.</p>
<aside>Watch the order of the two bow skills. Sarah learned Id Break first. On Thomas’s route, Shadow Weave comes first. The letters follow the command as it changes rows.</aside>
<h2 id="bows">Longbow, Id Break and Shadow Weave</h2>"""]
    def pair(case,n,title):
        page.append(f'<h3>{title}</h3><section>')
        for side,label in [('control','Before · travel trial'),('trial','After · Caraway')]:
            page.append(pic(root,root/case/side/f't{n}.png',f'{label} · frame {n:,}'))
        page.append('</section>')
    pair('sarah',105841,'Sarah · Longbow with Id Break')
    pair('sarah',170172,'Sarah · Shadow Weave below Id Break')
    pair('thomas',56315,'Thomas · the reverse order')
    page.append('<h2 id="sword">Knee Split in three positions</h2>')
    pair('sarah',184042,'Julian · third row')
    pair('ellen',18684,'Khalid · fourth row')
    pair('thomas',40853,'Julian · fifth row')
    page.append('''<p>The surrounding attacks still need work. The comparison only covers the four listed commands in the measured positions.</p>
<h2 id="return">After pressing B</h2><p>Defend and Flee temporarily replace the highlighted command. B uses a separate path to restore that row. These replays start at checkpoints from Sarah’s route.</p>''')
    for case,n,title in [('river',105943,'Longbow after Defend'),('river',106123,'Id Break after Flee'),
                         ('shadow',170455,'Shadow Weave after Defend'),('knee',184264,'Knee Split after Defend')]:
        pair('return/'+case,n,title)
    page.append(f'''<h2 id="checks">Checks on the same cartridge image</h2>
<aside>{cold:,} frames per image from power-on. All three protagonists reach Julian at the pub. Every recorded input, position, event pointer, random cursor, timer and party check agrees with the preceding trial.</aside>
<p>The 15 controlled Mesen cases cover eight placements, a second Longbow draw during a weapon change and six other inputs. The checks compare all 5,120 bytes of the drawing area, along with registers and return frames. Some CPU timings within a frame differ.</p>
<nav><a href="results.json">Measurements</a><a href="../../../docs/caraway-commands.md">Test notes</a>
<a href="../../cumin-walk/index.html">The three pub visits</a></nav></main></html>''')
    return ''.join(page)


if __name__=='__main__':
    results=verify()
    (root/'index.html').write_text(gallery(results))
    (root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
