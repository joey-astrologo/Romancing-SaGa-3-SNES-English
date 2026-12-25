"""Thomas's formation warning, Cudgel pickup and outer-row health gains."""
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
import json
import re
import sqlite3
from . import action_birch, aspen_hp, reward_willow as w, rosemary as parent
from . import rosemary_battle_frames as frames, rowan_audit
from .remaster import check

q,r=frames.q,frames.r
ROOT=frames.probe.ROOT
PROOF=ROOT/'exact'
SHA='9b3bf470519647938eec11632f4bd859912c808b10e76f575f03e45b939d1f22'
h=bytes.fromhex
SIDES=('control','trial')
TEXT={295:('陣形を乱された！','Formation broke!'),325:('ＨＰがアップ！','HP Increased!'),
      339:('{I_NAME}を\n手に入れた','You receive\n{I_NAME}!')}


def _notice(size):
    # The original renderer counts a whole system string. For the temporary
    # draw use byte count mode and omit its first two-byte ideograph.
    return (h('a910141ea54b48a9')+bytes([size])+
            h('854be6aae6aae67ee67e22daaafe68854ba910041ea5ac08e664c6aac6aac67ec67ec23048da5a8b'))


def _health(image):
    # Select row 05 or 15 at the fixed HP call. For other rows, the source
    # index is known, so load 005E directly and resume the pointer calculation
    # at C2:0714. The normal JSL to FD:A88C and its return stack stay intact.
    entry=h('a57b29efc905d0045c00c261c220a95e004c1407')
    # Reject other columns via C2:0707. Pop the local JSR when handling a
    # match. Prepare the standard HP suffix, eliding one temporary glyph.
    code=h('a57ac90ff0045c0707c26868')+image[0x20707:0x20726]
    code+=h('a910141ea54b48a904854be6aae67ee67e22daaafe68854ba910041ea5ac08e664c6aac67ec67ec23048da5a8b')
    # 8200 + row * 512 + C0. The column-15 offset is guarded below.
    code+=h('a57b29ff00eb0a1869c082a8a200c8a9cf00547e61 9818693001a8 a9cf00547e61')
    top,bottom=map(q.s.c.q.wait,(2646,2654))
    code+=h('a57b891000f0')+bytes([len(bottom)+2])+bottom+bytes((128,len(top)))+top
    code+=h('cad0fdab7afa68a6aa285ca2cdc2')
    return [(0x2cd9b,h('20ceff')),(0x2ffce,entry),(0x61c200,code),(0x61c800,b''.join(aspen_hp.strips()))]


def recipe(image):
    # Only the broken formation case enters the copy. Preserve the original
    # local return address, table lookup and panel setup, then reuse cleanup.
    opening=h('f4330ca9168565')+image[0x20707:0x20726]+image[0x2cca8:0x2ccd2]+_notice(9)
    for j in range(2):
        opening+=q.transfer(0xdb00+j*272,0x8a30+j*512,272,0x61)
    opening+=q.s.c.q.wait(51356)+h('cad0fdab7afa68a6aa285cd6ccc2')
    art=b''.join(h('fc85fc86')*4+row[:240]+h('fc84')*8
                 for row in w.text_strips(TEXT[295][1],128,14,speech=False))
    # The Cudgel call uses system slot 13h. All other item IDs go back to
    # the previous D8:DE70 handler with A and P restored.
    drop=h('0848a546c929f00668285c70ded86828')+_notice(5)
    for j in range(4):
        drop+=q.transfer(0xde40+j*176,0x8a30+j*512,176,0x61)
    drop+=q.s.c.q.wait(41616)+h('cad0fdab7afa68a6aa286b')
    item=b''.join(w.battle_brook.tiles(line,5,False)for line in TEXT[339][1].replace('{I_NAME}','Cudgel').splitlines())
    return sorted([(0x20c23,h('5c80d661')),(0x61d680,opening),(0x61db00,art),
                   (0x2cee6,h('2230d861')),(0x61d830,drop),(0x61de40,item),*_health(image)])


def edits(image):
    base=parent.read()
    original=r.rom_bytes()
    for start,end in ((0x20707,0x20727),(0x20c00,0x20c35),(0x2cca5,0x2ceeb),(0x3da88c,0x3da8e6),
                      (0x18de70,0x18def0),(0x3d9800,0x3d9ab0),(0x3eaada,0x3eab45),(0x3eb585,0x3eb640),
                      (0x17e5e3,0x17e607),(0x2ff6e,0x30000),(0x3d03c8,0x3d03d0)):
        check(image[start:end]==base[start:end],'Changed notice source at '+hex(start))
    check(image[0x2ff6e:0x2ffce]==action_birch.strips('Mirage Blade',80)[0][:96] and
          image[0x2ffce:0x2ffe2]==image[0x42ffce:0x42ffe2]==original[0x2ffce:0x2ffe2]==b'\xff'*20 and
          image[0x17e5f1:0x17e5f3]==h('c000'),'Changed local guard or tile offset')
    # The 02:FFCE sequence belongs to F7 compressed data. Confirm the packed
    # directory, original stream bytes and mirror, and reject any new match.
    rowan_audit.transfers(image[:0x400000])
    check([m.start()for m in re.finditer(h('ceff02'),image)]==[0x370ac4,0x770ac4] and
          original[0x370180:0x370b00]==image[0x370180:0x370b00]==image[0x770180:0x770b00]and
          all(h(k)not in image[0x20000:0x30000]for k in ('20ceff','4cceff')),'Unexpected local reference')
    parts=recipe(image)
    check([len(v)for _,v in parts]==[4,3,4,20,175,416,174,127,544,704],'Unexpected notice footprint')
    for start,data in parts:
        if start<0x610000:
            continue
        lo=start-0x400000
        check(original[lo:lo+len(data)]==image[lo:lo+len(data)]==image[start:start+len(data)],
              'Occupied notice mirror at '+hex(start))
        for match in re.finditer(rb'(?=[\x22\x5c]..\x61)',image,re.S):
            dest=int.from_bytes(image[match.start()+1:match.start()+4],'little')
            check(not start<=dest<start+len(data),'Existing code in notice storage')
    for dest in (0xc2ffce,0x61c200,0x61c800,0x61c8d0,0x61d680,0x61d830,0x61db00,0x61dc10,
                 0x61de40,0x61def0,0x61dfa0,0x61e050):
        check(dest.to_bytes(3,'little')not in image,'Existing notice reference at '+hex(dest))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for key,line in TEXT.items():
            check(db.execute("SELECT ja,en FROM strings WHERE category='system' AND id=?",(key,)).fetchone()==line,
                  'Changed Steam system line '+str(key))
        check(db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                         "WHERE category='items' AND slot=41").fetchone()==
              (0x3d03c8,'棍棒','棍棒','Cudgel',image[0x3d03c8:0x3d03d0]),'Changed Cudgel record')
    return parts


def apply(image):
    return q.s.anise.join(image,parent.read(),edits(image))


def replay(root,control,trial,*,workers=2):
    return _replay(root,control,trial,apply,workers)


def _replay(root,control,trial,builder,workers):
    check(builder(control)==trial,'Unrelated notice comparison')
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(frames.capture,root/label,image) for label,image in zip(SIDES,(control,trial))]
        for job in jobs:
            job.result()

# Representative frame, visible interval, differing RAM interval and style.
SHOTS=(
    (40186,40180,40200,40179,40200,'top'),
    (41750,41747,41760,41743,41760,'bottom'),
    (56269,56266,56273,56261,56296,'formation'),
    (57878,57870,57890,57869,57890,'top'),
    (61058,61053,61070,61049,61103,'bottom'),
    (61150,61140,61163,61138,61169,'item'),
    (77597,77594,77664,77589,77685,'formation'),
    (89270,89266,89280,89262,89280,'bottom'),
    (92158,92156,92160,92152,92160,'bottom'),
    (100943,100940,101346,100935,101367,'formation'),
)
MEMORY={t:kind for _,_,_,lo,hi,kind in SHOTS for t in range(lo,hi+1)}
VIDEO={t:kind for _,lo,hi,_,_,kind in SHOTS for t in range(lo,hi+1)}
PNG={s[0]for s in SHOTS}
DELTA='fcfebf4740983e0a24bf850a0d073d4731ee3cf6501b83e644ef0850bb9e9a64'
FIELD=('016a404c4a7a9a46d5a44daa640cb008d96dc0143f774a6b35708f36d738841d',
       '183a7e666001f8fdfd8d9d3b2e0f3828f86f1ba6e50fe26175cd9746931706b6')
TRACE='f12a6aa0a7930131728e4eb8d36068d9cb7e83ce594b644079974811e312c4d4'
TURN=('1b58d45d51a7c0a663fb60f59aeb59215159332cfb70e9746753435779cb9206',
      '3348792f05ff606f3da530eef2278d3f1aee9d5b39993e024c7cc13106b7c983')
FRONT=('99e346a1cf9bcf773fc29ce910d94332ac1df0520150faeb9b938f8090430e72',
       'd414b2b44b129ad0c155c7046b36e1edd516d814224985d77c331a627914b360')


def _field(pair,field=FIELD):
    import itertools
    samples={}
    for name,pins in (('field.tsv',field),('turns.tsv',TURN),('frames.tsv',FRONT)):
        check(tuple(r.sha((d/name).read_bytes())for d in pair)==pins,'Unexpected Thomas '+name)
    with (pair[0]/'field.tsv').open()as old,(pair[1]/'field.tsv').open()as new:
        for t,(a,b)in enumerate(itertools.zip_longest(old,new)):
            x,y=a.split(),b.split()
            check(x[0]==str(t) and len(x)==len(y)==16 and x[:-2]==y[:-2] and x[-1]==y[-1]
                  and (x[-2]!=y[-2])==(t in MEMORY),'Different journey at '+str(t))
            if t in MEMORY:
                samples[t]=(x[-2],y[-2])
        check(t==137414 and x[11]=='2620','Incomplete Thomas journey')
    interrupts=[]
    with (pair[0]/'turns.tsv').open()as old,(pair[1]/'turns.tsv').open()as new:
        for t,(a,b)in enumerate(itertools.zip_longest(old,new),8000):
            x,y=a.split(),b.split()
            check(x[0]==y[0]==str(t)and len(x)==len(y)==8 and x[2]==y[2]and x[5]==y[5],
                  'Actor or RNG changed at '+str(t))
            if x[1:5]!=y[1:5]:
                interrupts.append(t)
        check(t==137415 and interrupts==[56263,56264,61138,77591,77592,100937,100938],'Changed draw phase')
    return samples


def _strips(kind):
    if kind=='item':
        return tuple((0x8a30+j*512,176) for j in range(4))
    if kind=='formation':
        return ((0x8a30,272),(0x8c30,272))
    start=0x8cc0 if kind=='top'else 0xacc0
    return ((start,208),(start+512,208))


def _memory(pair,samples,trial,delta=DELTA):
    from hashlib import sha256
    from struct import pack
    from . import oregano_battle as o
    z=o.m.q.n.z
    digest=sha256()
    streams=[z.stream(d/'memory.z',131072,frames.STEPS)for d in pair]
    for t in frames.STEPS:
        (i,x),(j,y)=[next(stream)for stream in streams]
        check(i==j==t and (x!=y)==(t in MEMORY),'Different WRAM interval')
        if x==y:
            continue
        check(samples[t]==(r.sha(x),r.sha(y)),'Unlinked field memory')
        kind=MEMORY[t]
        allowed={i for start,n in _strips(kind)for i in range(start,start+n)}
        if kind in ('formation','item'):
            allowed.update(range(0x1f00,0x1f90))
            if t in (61138,61139)or any(f<=t<=f+3 for f in (56262,77590,100936)):
                allowed.update((0x91d,0x91e,0x94b,0x962,0x964,0x966,0x967,0x96a,0x96b,0x96c,
                                0x972,0x974,0x97e,0x9a8,0x9a9,0x9aa,0x9ad,0x9fa,0x9fb))
                allowed.update(range(0xa77,0xa97))
        diff=z.changes(x,y)
        check(set(diff)<=allowed,'Unrelated RAM at '+str(t))
        for addr,(a,b)in sorted(diff.items()):
            digest.update(pack('<IIBB',t,addr,a,b))
        if t in PNG:
            src={'formation':0x61db00,'item':0x61de40}.get(kind,0x61c800)
            for start,n in _strips(kind):
                check(y[start:start+n]==trial[src:src+n],'Title graphics transfer mismatch')
                src+=n
            if kind=='item':
                check(x[0x946]==41 and x[0x965]==19 and x[0x9aa:0x9ad]==h('729afd'),'Wrong Cudgel')
            elif kind=='formation':
                check(x[0x965]==22 and x[0x9aa:0x9ad]==h('999afd'),'Wrong formation message')
            else:
                check(x[0x965]==17 and x[0x9aa:0x9ad]==h('5e9afd')and x[0x97a:0x97c]==
                      h('0f05' if kind=='top'else '0f15'),'Wrong HP window')
    check(digest.hexdigest()==delta and all(next(s,None)is None for s in streams),'Unexpected changed bytes')
    for t in frames.SNAPS:
        a,b=[(d/f'cpu{t}.bin').read_bytes()for d in pair]
        check(len(a)==len(b)==823407 and (a!=b)==(t in MEMORY),'Wrong CPU snapshot at '+str(t))
        for tag,n in ((b'VRA:065536:',65536),(b'RAM:131072:',131072)):
            off=a.index(tag)+len(tag)
            check(off==b.index(tag)+len(tag),'Wrong checkpoint layout')
            x,y=a[off:off+n],b[off:off+n]
            if n==65536:
                vram=z.changes(x,y)
                if t==61064:
                    prior=vram
            elif t in MEMORY:
                check(samples[t]==(r.sha(x),r.sha(y)),'Detached checkpoint')
                # The following WP notice has started clearing the shared RAM
                # before the last HP graphic is replaced in video memory.
                expected=prior if t in (61084,61101)else {i-0x4200:v for i,v in z.changes(x,y).items()if i>=0x8000}
                check(vram==expected,'Unexpected video memory at '+str(t))
            a,b=a[:off]+a[off+n:],b[:off]+b[off+n:]
        check(a==b and b'SND:066560:'in a,'CPU or audio drift')


def _picture(t,before,after):
    kind=VIDEO[t]
    if kind=='formation':
        rect=(30,31,152,47)
        labels=[('Formation broke!',46,31)]
    elif kind=='item':
        rect=(30,31,112,55 if t==61140 else 63)
        labels=[('You receive',32,31),('Cudgel!',32,47)]
    else:
        y=39 if kind=='top'else 167
        rect=(96,y,200,y+16)
        labels=[('HP Increased!',110,y)]
    l,u,rgt,v=rect
    outside=bytearray(after)
    for y in range(u,v):
        lo,hi=512*y+l*2,512*y+rgt*2
        outside[lo:hi]=before[lo:hi]
    check(outside==before,'Outside notice at '+str(t))
    ink={(x+i,y+j)for title,x,y in labels for i,j in w.latin.compose(title,w.batch.FONT)[0]if y+j<v}
    edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))if y+j<v}-ink
    hp=kind in ('top','bottom')
    palette={h('c318'):ink,h('4b7b'):None} if hp else {h('fbde'):ink,h('c318'):edge}
    seen={c:set()for c in palette}
    for y in range(u,v):
        for x in range(l,rgt):
            k=y*512+x*2
            shade=after[k:k+2]
            if shade in seen:
                seen[shade].add((x,y))
    for shade,mask in palette.items():
        if mask is not None:
            check(seen[shade]==mask,'Changed lettering at '+str(t))
    if hp:
        check(sum(map(len,seen.values()))==(rgt-l)*(v-u),'Unrelated HP graphic')


def _video(pair,write):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from . import oregano_battle as o
    z=o.m.q.n.z
    streams=[z.stream(d/'screens.z',114688,frames.STEPS)for d in pair]
    logs=[(d/'frames.tsv').read_text().splitlines()for d in pair]
    check(len(logs[0])==len(logs[1])==len(frames.STEPS),'Short notice video')
    for n,t in enumerate(frames.STEPS):
        shots=[]
        for col,stream in enumerate(streams):
            i,raw=next(stream)
            check(i==t and logs[col][n].split()==[str(t),'256','224',r.sha(raw)],'Detached picture')
            shots.append(raw)
        check((shots[0]!=shots[1])==(t in VIDEO),'Changed visible frame '+str(t))
        if t in VIDEO:
            _picture(t,*shots)
        if t in PNG:
            with TemporaryDirectory()as tmp:
                path=Path(tmp)/f'notice{t}.png'
                for raw,d in zip(shots,pair):
                    z.gate.a.CORE.png(path,raw,256,224,512,2)
                    if write:
                        (d/path.name).write_bytes(path.read_bytes())
                    check((d/path.name).read_bytes()==path.read_bytes(),'Stale notice picture')
    check(all(next(s,None)is None for s in streams),'Extra video')


def gallery(root,proof):
    from base64 import b64encode
    titles={'top':'HP Increased! · top row','bottom':'HP Increased! · bottom row',
            'formation':'Formation broke!','item':'You receive Cudgel!'}
    html=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Thomas · Ten battle notices</title>
<style>body{max-width:1060px;margin:4% auto;padding:1em;color:#e8f1eb;background:#11212a;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}figcaption{margin-bottom:.5em}
img{display:block;width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}h2{color:#92d8bf}
@media(max-width:580px){section{grid-template-columns:1fr}}</style>
<h1>Thomas · Ten battle notices</h1><p>Snes9x controller replays from power-on. The formation warning
has 17 pixels on its left and 18 on its right. The Cudgel follows the left-aligned two-line award style.
The HP messages reuse the original English health graphic at two more party positions.</p>''']
    for stamp,lo,hi,_,_,style in SHOTS:
        title=titles[style]
        html.append(f'<h2>{title}</h2><p>Frame {stamp:,}. Visible from {lo:,} through {hi:,}.</p><section>')
        for name,label in zip(SIDES,('Before','After')):
            png=b64encode((root/name/f'notice{stamp}.png').read_bytes()).decode()
            html.append(f'<figure><figcaption>{label}</figcaption><img src="data:image/png;base64,{png}" alt="{label} · {title}"></figure>')
        html.append('</section>')
    html.append(f'''<p>All 137,415 field observations agree on controls and gameplay. The panels differ
on {proof["visible"]} sampled frames. The comparisons include all seven earlier HP cases.</p>
<p>Before <code>{proof["control"]}</code></p><p>After <code>{proof["trial"]}</code></p></html>''')
    return '\n'.join(html)


def verify(root,control,trial,*,write=False):
    return _verify(root,control,trial,write,apply,FIELD,DELTA)


def _verify(root,control,trial,write,builder,field,delta):
    check(builder(control)==trial,'Unrelated battle changes')
    pair=[root/k for k in SIDES]
    for folder,image in zip(pair,(control,trial)):
        check((folder/'sha256.txt').read_text().strip()==r.sha(image),'Unexpected Thomas image')
    samples=_field(pair,field)
    _memory(pair,samples,trial,delta)
    _video(pair,write)
    prior=parent.FINAL/'route'
    names={f't{t}.png'for t in q.n.th.SHOTS}
    check(all({f.name for f in d.glob('t*.png')}==names for d in pair),'Changed Thomas picture list')
    for name in names:
        a,b=[(d/name).read_bytes()for d in pair]
        check(a==b and (not (prior/name).exists() or a==(prior/name).read_bytes()),'Changed route image '+name)
    for name in ('core.json',*(f'w{k}.bin'for k in q.n.th.RAM)):
        check((pair[0]/name).read_bytes()==(pair[1]/name).read_bytes(),'Changed Thomas sample '+name)
    report=dict(control=r.sha(control),trial=r.sha(trial),field=137415,battle=129416,video=len(frames.STEPS),
                cpu=len(frames.SNAPS),visible=len(VIDEO),memory=len(samples),changes=delta,
                notices=len(SHOTS),legacy=len(frames.LEGACY))
    text=json.dumps(report,indent=2)+'\n'
    html=gallery(root,report)
    if write:
        (root/'index.html').write_text(html)
        (root/'results.json').write_text(text)
    check((root/'index.html').read_text()==html and (root/'results.json').read_text()==text,
          'Stale notice gallery')
    return report


def route(root,session,digest):
    """Verify the shared Thomas recorder against the focused battle pair."""
    return _route(root,session,digest,FIELD,TRACE)


def _route(root,session,digest,field,trace):
    from itertools import zip_longest
    for name,folder,sha,pin in (('control',parent.FINAL/'route',parent.SHA,
                                 'e5c33693b97e2ac013ccc9717a8003d242bab6bdbd842261563d4cd9a1bec6e4'),
                                ('trial',session,digest,trace)):
        ref=root/name
        check((folder/'sha256.txt').read_text().strip()==sha and
              r.sha((folder/'field.tsv').read_bytes())==pin and
              r.sha((ref/'field.tsv').read_bytes())==field[SIDES.index(name)],'Different Thomas trace')
        if name=='trial':
            check((ref/'sha256.txt').read_text().strip()==digest,'Unrelated comparison')
        with (ref/'field.tsv').open()as a,(folder/'field.tsv').open()as b:
            for t,(x,y)in enumerate(zip_longest(a,b)):
                left,right=x.split(),y.split()
                check(left[:9]==right[:9]and left[11]==right[11]and left[-2:]==right[-2:]and int(left[0])==t,
                      'Changed Thomas state at '+str(t))
            check(t==137414,'Thomas route length changed')
    return trace


def standalone(*,write=False):
    image=parent.read()
    edited=apply(image)
    check(r.sha(edited)==SHA,'Different standalone trial')
    return verify(PROOF,image,edited,write=write)
