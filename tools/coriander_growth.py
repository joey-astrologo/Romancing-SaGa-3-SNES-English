"""Two reversible layouts for the remaining Thomas party growth notices."""
from concurrent.futures import ThreadPoolExecutor
import re
from . import coriander_battle_clock as clock, rosemary_battle_review as review
from .remaster import check

b,r,h=clock.b,clock.r,clock.h
ROOT=clock.ROOT
CART={'A':'e03c8f3270bfa9f4ef43e3ed27ca2d34036d526d373adc051ab1275534d179e2',
      'B':'22d562715a76fbab46682140a7935f30a84e4873b3fd5b1434432df687e907a3'}
HOOKS=((0x2cdd7,0x61e400),(0x2ce34,0x61e310))


def parent():
    img=clock.apply(clock.parent.read())
    check(r.sha(img)==clock.SHA,'Different corrected parent')
    return img


def _temporary(skip):
    # Print only the last glyphs in the temporary Japanese suffix. Account
    # for each skipped glyph when restoring the renderer's input and cursor.
    check(skip in (1,2),'Unexpected temporary suffix')
    return (h('a51e0910851ea910141ea54b48a9')+bytes([5-skip])+h('854b')+h('e6aa')*skip+
            h('e67ee67e')*skip+h('22daaafe68854ba910041ea5ac08')+h('e664')*skip+
            h('c6aa')*skip+h('c67ec67e')*skip+h('c23048da5a8b'))


def _finish(duration):
    return b.q.s.c.q.wait(duration)+h('cad0fdab7afa68a6aa286b')


def _ink(key,span,left):
    return b''.join(b.w.text_strips(review.SOURCE[key][1].replace('\n',' '),span,left,speech=True))


def recipe(layout):
    check(layout in CART,'Choose A for wide or B for tall')
    # The previous JSR loaded system slot 11h. Keep the same JSL address
    # and X, and set the low pointer and hidden B (9A) as the original did.
    hooks=[(offset,h('a9118565a2220022')+dest.to_bytes(3,'little'))for offset,dest in HOOKS]
    setup=h('a95e85aaa99a85abeba9fd85ac')
    # This entry is used by both skills. Reject non-outer rows before
    # distinguishing the top from the bottom. The normal return preserves
    # the old actor renderer at C0:FF0D.
    bow=setup+h('a57b491529eff00dea8900a51e0910851e5c0dffc0'
                'a57b8910f0045c00e561a57a4910d0e6a53d4903d0e0')+_temporary(1)
    sp=setup+h('a57b4915f00fea89008900a51e0910851e5c70dbd8a57a490ed0f0a53dd0ec')+_temporary(1)
    for j in range(2):
        bow+=b.q.transfer(0xe600+j*192,0x8ce0+j*512,192,0x61)
        sp+=b.q.transfer(0xe800+j*240,0xacc0+j*512,240,0x61)
    bow+=_finish(4560)
    sp+=_finish(24016)
    spear=h('a57a490cd006a53d4902f0045c28e361')+_temporary(2)
    if layout=='A':
        # Extend just the left end by 32 pixels. The original pointer sits
        # near the right edge and stays exactly where the game drew it.
        for addr in (0xaa90,0xb090):
            spear+=b.q.transfer(addr,addr-64,80,0x7e)
        for j in range(2):
            spear+=b.q.transfer(0xea00+j*352,0xac50+j*512,352,0x61)
        spear+=_finish(48940)
        rows=b.w.text_strips(review.SOURCE[330][1].replace('\n',' '),168,10,speech=True)
        art=b''.join(h('141f')*8+row for row in rows)
    else:
        # Raise the original border without running extra frame construction.
        spear+=b.q.transfer(0xaa90,0xa690,320,0x7e)
        for j in range(4):
            spear+=b.q.transfer(0xea00+j*320,0xa890+j*512,320,0x61)
        spear+=_finish(10596)
        art=b''.join(h('141f')*8+row+h('02ff')*8+h('8080')*8
                     for s in review.SOURCE[330][1].splitlines()
                     for row in b.w.text_strips(s,136,(140-b.w.batch.width(s))//2,speech=True))
    return [*hooks,(0x61e310,bow),(0x61e400,sp),(0x61e500,spear),
            (0x61e600,_ink(331,96,7)),(0x61e800,_ink(326,120,23)),(0x61ea00,art)]


def edits(image,layout):
    base=clock.parent.read()
    for a,z in ((0x20707,0x20727),(0x2ccb0,0x2ce70),(0x3d9800,0x3d9a64),(0x18db70,0x18dc00),
                (0xff0d,0xff85),(0x3eaada,0x3eab45),(0x2d5e40,0x2d5e7d)):
        check(base[a:z]==image[a:z],'Changed growth source '+hex(a))
    check(review.widths()=={326:(77,75,120,(75,)),330:(119,151,136,(98,50)),331:(44,76,96,(23,50))},
          'Different local Steam line or font')
    parts=recipe(layout)
    original=r.rom_bytes()
    for start,data in parts[2:]:
        low=start-0x400000
        check(image[start:start+len(data)]==image[low:low+len(data)]==original[low:low+len(data)],
              'Occupied growth space at '+hex(start))
    for ptr in (0x61e310,0x61e328,0x61e400,0x61e500,0x61e600,0x61e6c0,0x61e800,0x61e8f0,0x61ea00,
                *((0x61eb60,)if layout=='A'else (0x61eb40,0x61ec80,0x61edc0))):
        check(ptr.to_bytes(3,'little')not in image,'An existing pointer uses '+hex(ptr))
    for m in re.finditer(rb'(?=[\x22\x5c]..\x61)',image,re.S):
        check(not 0x61e310<=int.from_bytes(image[m.start()+1:m.start()+4],'little')<0x61ef00,
              'Unexpected long call in growth area')
    return parts


def apply(image,layout):
    return b.q.s.anise.join(image,image,edits(image,layout))


def replay(root,control,trial,layout,*,workers=2):
    check(trial==apply(control,layout),'Unrelated growth pair')
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(b.frames.capture,root/side,img) for side,img in zip(b.SIDES,(control,trial))]
        for job in jobs:
            job.result()


# (Frame for the gallery, first/last video change, first/last WRAM change, key).
CASES=((57825,57809,57830,57808,57863,331),(61125,61114,61130,61109,61169,326),
       (65275,65270,65280,65269,65280,331),(104694,104685,104700,104682,104700,330))
VIDEO={t:k for _,lo,hi,_,_,k in CASES for t in range(lo,hi+1)}
RAM={t:k for _,_,_,lo,hi,k in CASES for t in range(lo,hi+1)}
PICTURES={t for t,*_ in CASES}|{104685}
FIELD={'A':'36a44c0110290f28569bc211ba0945d4eb41fbe42e25b9cbb7a2abfedd820cf5',
       'B':'33b780d8a76ea4b4412c0b9fcdb8eaadaa43b671a318a000545bb08926e97767'}
TRACE={'A':'4e16f1ae35c9801f1208989f02e41738aeec53cb82cf6b6f48e19f35a54723e6',
       'B':'a7e0fc56d0235a3acbb8abd34a2c60d4ee0f98f4987f8dca2c42724f670e9d26'}
FRAMES={'A':'bc96a1bb11451f6de1170233684e1dc484e013dc734a5bb91a5ff36825a55f21',
        'B':'9a7bebf298689a6463eaaaf4c3c63350df358a846ec725c2d7e95f2dab6b3085'}
TURNS='a0a983d0f6fec85720e66ef887605f625b53c255349ed6fa79d84c722b24030e'
MEMORY={'A':'df778d2ae5054454ecc23c20e0fcf7502171ed7ae0357d71df7cde1bc5d0e4d6',
        'B':'2daab1029c19eb10262eaf390f29fde58e7cc271c4520d1469ed5af7d57cb13a'}


def _field(dirs,layout):
    from itertools import zip_longest
    for name,expected in (('field.tsv',(clock.guard.FIELD[1],FIELD[layout])),('frames.tsv',(b.FRONT[1],FRAMES[layout])),
                          ('turns.tsv',(b.TURN[1],TURNS))):
        check(tuple(r.sha((d/name).read_bytes())for d in dirs)==expected,'Different growth '+name)
    hashes={}
    with (dirs[0]/'field.tsv').open()as before,(dirs[1]/'field.tsv').open()as after:
        for t,(x,y)in enumerate(zip_longest(before,after)):
            a,d=x.split(),y.split()
            check(len(a)==len(d)==16 and a[0]==str(t)and a[:-2]==d[:-2]and a[-1]==d[-1]
                  and (a[-2]!=d[-2])==(t in RAM),'Changed Thomas state at '+str(t))
            if t in RAM:
                hashes[t]=(a[-2],d[-2])
        check(t==137414 and a[11]=='2620','Incomplete growth outcome')
    with (dirs[0]/'turns.tsv').open()as before,(dirs[1]/'turns.tsv').open()as after:
        for t,(x,y)in enumerate(zip_longest(before,after),8000):
            if t==61109:
                check((x.strip(),y.strip())==('61109 fd9a5f 1579 1514 0009 035d 43 8f9a',
                                             '61109 fd9a61 1579 1516 0009 035d 43 e446'),'Different SP draw phase')
            else:
                check(x==y,'Changed combat record '+str(t))
        check(t==137415,'Incomplete growth battle')
    return hashes


def _memory(dirs,layout,samples,image):
    from hashlib import sha256
    from struct import pack
    from . import oregano_battle as o
    z=o.m.q.n.z
    digest=sha256()
    streams=[z.stream(d/'memory.z',131072,b.frames.STEPS)for d in dirs]
    for t in b.frames.STEPS:
        (i,a),(j,d)=[next(v)for v in streams]
        check(i==j==t and (a!=d)==(t in RAM),'Wrong growth work RAM interval')
        if t not in RAM:
            continue
        check(samples[t]==(r.sha(a),r.sha(d)),'Detached growth work RAM')
        k=RAM[t]
        allowed={0x1f51}
        if k==326:
            allowed.update(range(0x1f32,0x1f67))
            if t==61110:
                allowed.add(0x9fa)
            if t==61109:
                allowed.update((0x91d,0x91e,0x94b,0x962,0x964,0x966,0x967,0x96a,0x96b,0x96c,
                                0x972,0x974,0x97e,0x9a8,0x9a9,0x9aa,0x9ad,0x9fa))
                allowed.update(range(0xa77,0xa93))
        if k==331:
            addr,n,gfx,rows=0x8ce0,192,0x61e600,2
        elif k==326:
            addr,n,gfx,rows=0xacc0,240,0x61e800,2
        elif layout=='B':
            addr,n,gfx,rows=0xa890,320,0x61ea00,4
            allowed.update(range(0xa690,0xa7d0))
        else:
            addr,n,gfx,rows=0xac50,352,0x61ea00,2
            for pos in (0xaa50,0xb050):
                allowed.update(range(pos,pos+80))
        for row in range(rows):
            start=addr+row*512
            allowed.update(range(start,start+n))
            if t in PICTURES:
                check(d[start:start+n]==image[gfx+n*row:gfx+n*(row+1)],'Wrong transferred growth strip')
        changes=z.changes(a,d)
        check(set(changes)<=allowed,'Unrelated work RAM at '+str(t))
        for pos,(x,y)in sorted(changes.items()):
            digest.update(pack('<IIBB',t,pos,x,y))
    check(digest.hexdigest()==MEMORY[layout] and all(next(s,None)is None for s in streams),'Changed growth bytes')
    for t in b.frames.SNAPS:
        x,y=[(d/f'cpu{t}.bin').read_bytes()for d in dirs]
        check(len(x)==len(y)==823407 and (x!=y)==(t in RAM),'Changed checkpoint at '+str(t))
        for tag,n in ((b'VRA:065536:',65536),(b'RAM:131072:',131072)):
            off=x.index(tag)+len(tag)
            check(off==y.index(tag)+len(tag),'Different CPU serialization')
            left,right=x[off:off+n],y[off:off+n]
            if n==65536:
                states=z.changes(left,right)
                if t==61124:
                    sp=states
            elif t in RAM:
                check((r.sha(left),r.sha(right))==samples[t],'Unlinked growth checkpoint')
                expected=sp if t==61131 else {i-0x4200:v for i,v in z.changes(left,right).items()if i>=0x8000}
                check(states==expected,'Different VRAM at '+str(t))
            x=x[:off]+x[off+n:]
            y=y[:off]+y[off+n:]
        check(x==y and b'SND:066560:'in x,'Different CPU or sound sample at '+str(t))


def _ink_check(before,after,t,layout):
    k=VIDEO[t]
    if k==331:
        clip=(106,39,208,55)
        inner=clip
        lines=[('Bow Level Up!',119,39)]
    elif k==326:
        clip=(92,167,222,183)
        inner=clip
        lines=[('SP Increased!',119,167)]
    elif layout=='A':
        clip=(43,162,225,188)
        inner=(46,167,222,183)
        lines=[('Spear/Shortsword Level Up!',58,167)]
    else:
        clip=(75,146,225,183)
        inner=(78,151,222,183)
        lines=[('Spear/Shortsword',101,151),('Level Up!',125,167)]
    l,u,e,v=clip
    restored=bytearray(after)
    for j in range(u,v):
        start=j*512+l*2
        end=j*512+e*2
        restored[start:end]=before[start:end]
    check(restored==before,'Changed pixel outside the growth panel')
    l,u,e,v=inner
    if t==104685:
        # The native panel draws its upper section before the next transfer.
        v=167
    expected={(x+i,y+j) for text,x,y in lines for i,j in b.w.latin.compose(text,b.w.batch.FONT)[0]if y+j<v}
    seen=set()
    for y in range(u,v):
        for x in range(l,e):
            pos=y*512+x*2
            pix=after[pos:pos+2]
            check(pix in (h('c318'),h('4b7b')),'Unexpected growth pixel')
            if pix==h('c318'):
                seen.add((x,y))
    check(seen==expected,'Unexpected Bold growth mask at '+str(t))


def _video(dirs,layout,write):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from . import oregano_battle as o
    z=o.m.q.n.z
    streams=[z.stream(d/'screens.z',114688,b.frames.STEPS) for d in dirs]
    logs=[(d/'frames.tsv').read_text().splitlines()for d in dirs]
    for n,t in enumerate(b.frames.STEPS):
        pair=[]
        for col,stream in enumerate(streams):
            stamp,raw=next(stream)
            check(stamp==t and logs[col][n].split()==[str(t),'256','224',r.sha(raw)],'Detached growth frame')
            pair.append(raw)
        check((pair[0]!=pair[1])==(t in VIDEO),'Different growth video interval')
        if t in VIDEO:
            _ink_check(*pair,t,layout)
        if t in PICTURES:
            with TemporaryDirectory()as tmp:
                path=Path(tmp)/f'growth{t}.png'
                for raw,d in zip(pair,dirs):
                    z.gate.a.CORE.png(path,raw,256,224,512,2)
                    if write:
                        (d/path.name).write_bytes(path.read_bytes())
                    check((d/path.name).read_bytes()==path.read_bytes(),'Stale growth picture')
    check(all(next(s,None)is None for s in streams),'Extra growth pictures')


def _figure(path,title):
    from base64 import b64encode
    png=b64encode(path.read_bytes()).decode()
    return f'<figure><figcaption>{title}</figcaption><img src="data:image/png;base64,{png}" alt="{title}"></figure>'


STYLE='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Thomas · Party growth</title><style>body{max-width:1100px;margin:3% auto;padding:1em;background:#13232a;color:#e2eceb;font:17px/1.55 system-ui}
h1,h2{color:#95e2c9}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}code{overflow-wrap:anywhere}
img{width:100%;image-rendering:pixelated}figcaption{margin:.4em 0}@media(max-width:620px){section{grid-template-columns:1fr}}</style>'''


def gallery(root,report):
    layout=report['layout']
    placement={'A':'The frame extends 32 pixels to the left. The new text has 13 pixels on its left and 14 on its right.',
               'B':'The border rises 16 pixels to keep the original Steam line break. The first row has 24 pixels on each side.'}
    html=[STYLE,'<h1>Thomas · Four party increases</h1><p>These are actual Snes9x controller captures from power-on. '
          +placement[layout]+' The pointer stays attached to the same fighter.</p>']
    for stamp,lo,hi,_,_,key in CASES:
        title=review.SOURCE[key][1].replace('\n',' ')
        html.append(f'<h2>{title}</h2><p>Steam system {key}. The picture changes on frames {lo:,} through {hi:,}.</p><section>')
        for side,label in zip(b.SIDES,('Japanese','English')):
            html.append(_figure(root/side/f'growth{stamp}.png',f'{label} · {stamp:,}'))
        html.append('</section>')
    html.append('<h2>First transfer</h2><p>The game fills the top of the window on frame 104,685 and completes the text on the next frame.</p><section>')
    for side in b.SIDES:
        html.append(_figure(root/side/'growth104685.png',side.capitalize()))
    html.append(f'''</section><p>All 137,415 field observations match for controls and game state. One of 129,416 battle samples
shows a different temporary glyph in the SP draw. All 63 CPU and sound checkpoints agree. The four windows contain
all {report["visible"]} changed frames.</p><p>Trial <code>{report["trial"]}</code></p></html>''')
    return '\n'.join(html)


def verify(root,control,trial,layout,*,write=False):
    import json
    check(apply(control,layout)==trial,'Unrelated growth image')
    dirs=[root/k for k in b.SIDES]
    for folder,img in zip(dirs,(control,trial)):
        check((folder/'sha256.txt').read_text().strip()==r.sha(img),'Different growth replay')
    _memory(dirs,layout,_field(dirs,layout),trial)
    _video(dirs,layout,write)
    for name in ('core.json',*(f'w{k}.bin'for k in b.q.n.th.RAM),*(f't{k}.png'for k in b.q.n.th.SHOTS)):
        check((dirs[0]/name).read_bytes()==(dirs[1]/name).read_bytes(),'Different campaign '+name)
    report=dict(control=r.sha(control),trial=r.sha(trial),layout=layout,field=137415,turns=129416,
                frames=len(b.frames.STEPS),visible=len(VIDEO),ram=len(RAM),cpu=len(b.frames.SNAPS),
                draw_phase=[61109],memory=MEMORY[layout],notices=len(CASES))
    for name,value in [('results.json',json.dumps(report,indent=2)+'\n'),('index.html',gallery(root,report))]:
        if write:
            (root/name).write_text(value)
        check((root/name).read_text()==value,'Changed growth '+name)
    return report


def route(root,session,digest,layout):
    """Check the shared Thomas run against the growth trial."""
    from itertools import zip_longest
    prior=clock.parent.FINAL/'route'
    for side,folder,key,pin in (('control',prior,clock.guard.FIELD[1],clock.guard.TRACE),
                                ('trial',session,FIELD[layout],TRACE[layout])):
        focus=root/side
        check(r.sha((folder/'field.tsv').read_bytes())==pin and r.sha((focus/'field.tsv').read_bytes())==key,
              'Unrelated growth route')
        if side=='trial':
            check((folder/'sha256.txt').read_text().strip()==(focus/'sha256.txt').read_text().strip()==digest,
                  'Unexpected growth route image')
        with (folder/'field.tsv').open()as a,(focus/'field.tsv').open()as d:
            for t,(x,y)in enumerate(zip_longest(a,d)):
                p,q=x.split(),y.split()
                check(p[:9]==q[:9]and p[11]==q[11]and p[-2:]==q[-2:]and int(p[0])==t,
                      'Changed growth route state at '+str(t))
            check(t==137414,'Incomplete growth route')
    return TRACE[layout]


def standalone(layout,*,write=False):
    control=parent()
    trial=apply(control,layout)
    check(r.sha(trial)==CART[layout],'Changed standalone growth overlay')
    return verify(ROOT/('single'if layout=='A'else 'second'),control,trial,layout,write=write)


def compare(*,write=False):
    for layout in CART:
        standalone(layout,write=write)
    wide,high=ROOT/'single',ROOT/'second'
    page=[STYLE,'''<h1>Spear/Shortsword Level Up!</h1>
<p>These are actual in-game pictures from the same controller replay. Both options use the exact Steam words and keep the pointer above the fighter in red.</p><section>''',
          _figure(wide/'trial/growth104694.png','A · One line, 32 pixels wider to the left'),
          _figure(high/'trial/growth104694.png','B · Steam line break, 16 pixels taller'),
          '</section><section>',_figure(high/'control/growth104694.png','Japanese · Same frame'),
          '''<p>A stays below the fighter above. B keeps the original width and comes up to the feet of that fighter.
The completed notice is shown at frame 104,694. Both layouts retain the battle outcome and journey.
See the full <a href="single/index.html">wide</a> or <a href="second/index.html">tall</a> replay proof.</p></section>
<h2>Other party increases</h2><p>Both options include these notices.</p><section>''',
          _figure(high/'trial/growth57825.png','Bow Level Up!'),_figure(high/'trial/growth61125.png','SP Increased!'),
          '</section></html>']
    path=ROOT/'comparison.html'
    text='\n'.join(page)
    if write:
        path.write_text(text)
    check(path.read_text()==text,'Stale layout comparison')
    return path
