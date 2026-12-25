"""One controller case on fixed Fennel. Monika with eight typed capital Ws."""
from collections import Counter
from itertools import groupby
import zlib
from . import dill_weather, fennel as f, fennel_input
from .remaster import check

r=f.r
ROOT=r.WORK/'fennel-rows/wide'
ROUTE='keyboard/camp/monika/WWWWWWWW'
BEFORE=f.d.FINAL/ROUTE
FIXED='e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317'
STORY='64f0fc9128c747e76793f0f14fd6be2a03dff44681bf38a8bba5c5d4c9106f2a'
FIRST=1100
STOP=37000
SPLIT=34988
STRIDE=1283
# Exact old/new recordings, including all pixels of both end screens.
FILE_HASHES={
    'trace.tsv':('ac6e1b83233af24affed29eb3e64c4d37d6b284cf205fd7adba2bb0e6bdb6e4d',
                 '18d7a8fee3b0dd5bbdcefa3ccc322af17581ea9f06227366e9117f6eb0b0ab2c'),
    'states.z':('7dde8e5253eec02bf894c83c629adf1a1a26febeaa040ce3fcf7fd011c40a1e6',
                'cc202378117a36ec9ed17577ce58a4f9f16a62ee823c8ddce98efaac2ce1483d'),
    'end.png':('755a1504d89fcdd38e62216dece216d99d92fdfc5bba8e251d910d99536a1514',
               '7836b5c3cea65ae9b48b2c1d7e6880911c2520745c1f1ef9f015d715c2b4df5a')}
CHANGES={0x30b:193,0x30c:1998,0x30d:1995,0x329:1991,0x500:1989,0x501:1991}


def _programs():
    base=f.d.read()
    story=f.read('story')
    image=f.read()
    check(r.sha(image)==FIXED and r.sha(story)==STORY and f.palace.apply(base)==story,
          'Expected fixed Fennel and the 842-only comparison')
    check(base[0x733:0x748]==bytes.fromhex('a50a0a18650a18650b850ae60ba50bc90f9002640b')
          and base[:0xffdc]==story[:0xffdc]==image[:0xffdc]
          and base[0xffe0:0x30000]==story[0xffe0:0x30000],
          'Changed RNG or first three banks in story control')
    # The complete image adds a display call at C2:D146. Independently
    # reproduce its bytes and all command titles using the reviewed overlays.
    check(base[0xffe0:0x2d146]==image[0xffe0:0x2d146] and
          base[0x2d14a:0x30000]==image[0x2d14a:0x30000] and
          f.mastery.apply(f.rows.apply(story))==image,'Different battle code')
    return image


def _trace(old,new):
    x,y=[b.splitlines()for b in (old,new)]
    check(len(x)==len(y)==STOP-FIRST,'Incomplete Monika log')
    def path(rows):
        return [k for k,g in groupby(row.split()[1:5]for row in rows)]
    check(path(x)==path(y),'Different player route')
    for tick,(a,b)in enumerate(zip(x,y),FIRST):
        if a==b:
            continue
        aa,bb=a.split(),b.split()
        cols={k for k,(u,v)in enumerate(zip(aa,bb))if u!=v}
        check(len(aa)==len(bb)==12 and aa[0]==bb[0]==str(tick).encode()
              and 4613<=tick<=11500 and cols<={3,4,5,6,10,11}and (tick<6944 or cols=={10}),
              'Changed field at '+str(tick))
    check(y[-1].split()[1:5]==[b'B3E',b'253',b'96',b'1008'],'Unexpected final room')


def _samples(left,right,keys):
    check(len(left)==len(right)==(STOP-FIRST)*STRIDE,'Incomplete wide name replay')
    changed=Counter()
    for tick,pos in enumerate(range(0,len(left),STRIDE),FIRST):
        a,b=left[pos:pos+STRIDE],right[pos:pos+STRIDE]
        action=keys.get(tick,a[-1])
        check(b[-1]==(255 if action is None else action),'Changed button at '+str(tick))
        if tick<SPLIT:
            check(a[:-1]==b[:-1],'Unexpected early change at '+str(tick))
            continue
        check(a[:-1]!=b[:-1] and b[0x329]==0 and a[0x329]==int(tick>=35009)
              and b[0x500:0x502]==bytes.fromhex('6401'),'Unexpected encounter at '+str(tick))
        changed.update(i for i,(l,r0)in enumerate(zip(a[:-1],b[:-1]))if l!=r0)
    check(changed==CHANGES,'Different late clock, battle or party data')


def verify(folder):
    """Only replace the three specified comparisons for this exact recording."""
    check(folder.parts[-4:]==('keyboard','camp','monika','WWWWWWWW') and
          (folder/'sha256.txt').read_text().strip()==FIXED,'Wrong wide keyboard case')
    image=_programs()
    dill_weather.monika(BEFORE)
    for name,expected in FILE_HASHES.items():
        check(tuple(r.sha((p/name).read_bytes())for p in (BEFORE,folder))==expected,
              'Changed Monika evidence '+name)
    photos=lambda p:{v.name:v.read_bytes()for v in p.glob('*.png')if v.name!='end.png'}
    check(photos(BEFORE)==photos(folder)and (BEFORE/'core.json').read_bytes()==
          (folder/'core.json').read_bytes(),'Different keyboard or camp images')
    _trace(*[(p/'trace.tsv').read_bytes()for p in (BEFORE,folder)])
    keys=fennel_input.presses(image,'monika',510)
    _samples(*[zlib.decompress((p/'states.z').read_bytes())for p in (BEFORE,folder)],keys)
    return set(FILE_HASHES)


def inspect(path,image,reference):
    """Independent cold run of the stored buttons, sampling the roaming RNG."""
    import ctypes
    import os
    from pathlib import Path
    from unittest.mock import patch
    from . import camp_original
    core=camp_original.names.core
    lib=f.d.battle.q.n.z.gate.a.library()
    data=zlib.decompress((reference/'states.z').read_bytes())
    presses=data[STRIDE-1::STRIDE]
    keys,_=camp_original.names.keys('monika','WWWWWWWW',creation_delete=True)
    path=path.resolve()
    path.mkdir(parents=True)
    (path/'sha256.txt').write_text(r.sha(image))
    cart=path/'test.sfc'
    cart.write_bytes(image)
    def choose(frame,_):
        t=frame-1
        if t<FIRST:
            if frame<300:
                return core.START if frame>=120 and frame%30<4 else None
            return next((v for k,v in keys.items()if k<=frame<k+4),None)
        j=t-FIRST
        ptr=lib.retro_get_memory_data(2)
        raw=ctypes.string_at(ptr+0xf000,1280)+ctypes.string_at(ptr+0x914,2)
        check(raw==data[j*STRIDE:j*STRIDE+1282],'Different memory sample at '+str(t))
        if t>=16000:
            rng=ctypes.string_at(ptr+10,2)
            print(t,*rng,raw[0x329],int.from_bytes(raw[-2:],'little'),file=log)
        return None if presses[j]==255 else presses[j]
    shots={34300:'field',34986:'approach',35190:'after',37000:'end'}
    before=Path.cwd()
    try:
        os.chdir(path)
        with (path/'rng.tsv').open('w')as log,patch.object(core,'button',choose), \
                patch.dict(core.NATURAL,{'field-thomas':shots}):
            core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-thomas')
    finally:
        os.chdir(before)
    check((path/'end.png').read_bytes()==(reference/'end.png').read_bytes(),'Different endpoint')


def record(root):
    """Generate in a fresh directory, serially, with the verified controller tapes."""
    trial=f.FINAL/ROUTE
    verify(trial)
    inspect(root/'dill',f.d.read(),BEFORE)
    inspect(root/'story',f.read('story'),trial)
    inspect(root/'test',f.read(),trial)


def gallery(root=ROOT/'endpoints'):
    from base64 import b64encode
    old='9c4ec295c17b2471ed0b183a012d7e2115f7a90d72dc3bca482bfe0b1ef463c3'
    new='4766b03bdc41311141ad17d347ae6af0630bb184c78b23d23229e3465242a340'
    items=('rng.tsv','field.png','approach.png','after.png','end.png')
    samples=[]
    for k,sha,expected in (('dill',f.d.SHA,old),('story',STORY,new),('test',FIXED,new)):
        path=root/k
        check((path/'sha256.txt').read_text()==sha and
              r.sha(b''.join((path/key).read_bytes()for key in items))==expected,
              'Changed roaming evidence')
        samples.append((path/'rng.tsv').read_text().splitlines())
    a,b,c=samples
    check(len(a)==len(b)==21000 and b==c and next((x,y)for x,y in zip(a,b)if x!=y)==
          ('26522 223 5 0 356','26522 222 5 0 356'),'Different field sequence')
    html="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Monika · Forest encounter</title>
<style>
body{max-width:1060px;margin:2rem auto;padding:0 1rem;color:#e9f2ed;background:#10232e;font:17px/1.5 system-ui}
h1,h2{color:#ffda98;line-height:1.2}p{max-width:80ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}
figcaption{color:#85dcc9;font-weight:bold;padding:.4em 0}img{width:100%;image-rendering:pixelated}
@media(max-width:680px){section{grid-template-columns:1fr}}
</style><h1>Monika after camp</h1>
<p>Both Snes9x runs enter eight capital Ws at the keyboard. The changed bedroom dialogue
uses a different sequence of A presses. Every later control is the same. The player
follows the same route and stands still beside the gate while enemies roam.</p>
<p>The sampled party, inventory, flags, clock and battle counter match through
frame 34,987. The roaming random state at $000A already differs at frame 26,522.
The first difference in the clock arrives at 34,988. Dill enters a battle and
Fennel stays in the field for the rest of this recording.</p>"""
    for tag,frame,title in (('field',34300,'Near the gate'),('approach',34986,'Just before contact'),
                            ('after',35190,'A battle on Dill'),('end',37000,'End of the recording')):
        html+=f'<h2>{title}</h2><section>'
        for k,label in (('dill','Dill'),('test','Fennel')):
            src=b64encode((root/k/(tag+'.png')).read_bytes()).decode()
            html+=f'<figure><figcaption>{label} · {frame:,}</figcaption><img alt="{label} · {title}" src="data:image/png;base64,{src}"></figure>'
        html+='</section>'
    html+="""<h2>Isolating the change</h2>
<p>Replaying just the bedroom translation on Dill reproduces all four Fennel pictures,
the 21,000 random-state samples and the entire controller recording’s gameplay data.
The battle command and mastery overlays are absent from that control. The random routine is unchanged.
A different reading pace may lead to a different encounter.</p></html>"""
    path=root/'index.html'
    path.write_text(html)
    return path
