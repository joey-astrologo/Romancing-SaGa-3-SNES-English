"""Rapid Volley title in Sarah and Ellen's party, plus Sarah's victory notice."""
from concurrent.futures import ThreadPoolExecutor
from . import oregano_battle_frames as v, battle_response
from .remaster import check

p,r=v.p,v.r
ROOT=p.ROOT
m=p.j.f.mastery
BASE=p.j.SHA
h=bytes.fromhex
PARAMS=(29808,51698,110388)


def recipe(params):
    # At 5E:62E1 the previous dispatcher has tested X=2CDE and pushed P.
    # Nonmatches restore A and P, then rejoin after the PLP at 5E:6215.
    guard=h('c23048 a5ac29ff00 c9fd00 d01a a57ec90501 d013 a580c90500 d00c '
            'a59e c97915 f00b c96a15 f009 68285c16625e 4c80d2 4c80d3')
    # Existing mastery checks lead here only on a non-Knee Split entry.
    # Reject other skills and widths at 5E:EE67. RTL target is 5E:F810.
    mastery=h('c983 d09b c220a580c90700d092 a90ff8 4ce0f7')
    strip=m.rewards.battle_brook.tiles('Rapid Volley!',7,False)
    parts=[(0x5e62e1,h('5c00d260')),(0x60d200,guard),(0x5eee72,h('55')),
           (0x5eeec8,mastery),(0x5ef810,h('5c08d660')),(0x60d400,strip[:224]+strip[240:464])]
    for i,start in enumerate((0x60d280,0x60d380)):
        # Skip the single-byte first kana and draw the four remaining glyphs
        # at their usual positions. Restore count, pointer and coordinates.
        block=h('6828 e6aa e67e e67e 22daaafe 08 e664 c6aa c67e c67e c230 48da5a8b')
        for j in range(2):
            block+=m.q.transfer(0x66a0+176*j,0x8430+512*j,176,0x5e)
        block+=m.q.s.c.q.wait(params[i])+h('cad0fdab7afa68a6aa286b')
        check(len(block)<=128,'Rapid Volley action overlap')
        parts.append((start,block))
    block=h('c2205a8b')
    for j in range(2):
        block+=m.q.transfer(0xeff0+304*j,0x8a30+512*j,208,0x5e)
        block+=m.q.transfer(0xd400+224*j,0x8e30+512*j,224,0x60)
    block+=m.q.s.c.q.wait(params[2])+h('cad0fdab7a5c40f85e')
    check(len(block)<=128,'Mastery overlap')
    parts.append((0x60d608,block))
    return sorted(parts)


def guard(image):
    import re,sqlite3
    from contextlib import closing
    base=p.j.read()
    for lo,end in ((0x5e6200,0x5e6800),(0x5eee00,0x5ef900),(0x3d2cde,0x3d2ce8),
                   (0x3d9add,0x3d9ae8),(0x2d146,0x2d14a),(0x2cc78,0x2cc80)):
        check(image[lo:end]==base[lo:end],'Different battle reader at '+hex(lo))
    check(image[0x5e62e1:0x5e62e4]==h('4c1562') and image[0x5eee72]==0xf4 and
          image[0x5ef810:0x5ef814]==bytes(4) and image[0x5e66a0:0x5e6800]==battle_response.strip(0x2cde),
          'Different original action or placement')
    slots=((0x5e62e4,0x5e62e5),(0x5eeec8,0x5eeedb),(0x60d200,0x60d300),
           (0x60d380,0x60d5c0),(0x60d608,0x60d680))
    original=r.rom_bytes()
    for lo,end in slots:
        start=lo-0x400000
        check(original[start:start+end-lo]==image[start:start+end-lo]==image[lo:end],
              'Occupied action storage at '+hex(lo))
    for dest in (*[pos for pos,_ in recipe(PARAMS)],0x60d4e0,0x5e62e4):
        check(dest.to_bytes(3,'little')not in image,'Existing Rapid Volley reference '+hex(dest))
    for match in re.finditer(rb'(?=[\x22\x5c]..[\x5e\x60])',image,re.S):
        pos=match.start()
        dest=int.from_bytes(image[pos+1:pos+4],'little')
        check(not any(lo<=dest<end for lo,end in slots),'Existing code in action storage')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                       "WHERE category='skills' AND slot=131").fetchone()
        check(row==(0x3d2cde,'でたらめ矢','でたらめ矢','Rapid Volley',image[0x3d2cde:0x3d2ce8]),
              'Different Rapid Volley skill')
        check(db.execute("SELECT en FROM strings WHERE category='system' AND id=342").fetchone()==
              ('You acquire {ACTION}!',),'Different skill mastery line')


def edits(image):
    guard(image)
    return recipe(PARAMS)


def apply(image):
    return m.q.s.anise.join(image,p.j.read(),edits(image))


def replay(root,control,trial,*,workers=3):
    check(apply(control)==trial,'Unrelated battle comparison')
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(v.capture,root/side,image,hero)
              for side,image in (('control',control),('trial',trial))for hero in v.START]
        for job in jobs:
            job.result()


SHA='b63ceb1969b7da38afd1b7f365a9682a9e3dcca7339df328ea8daa60d121c47a'
PROOF=ROOT/'proof'
PARSLEY=r.WORK/'parsley/battle'
COMBINED=('22282c2508aab627b3519f1960995654eb1353d403852365aa9a394f78a5b64b',
          '01f462ea17fc84c39e3494b8e5686399b43e451b3b19bb8514ad42e02ae97d14')
SHOTS={'ellen':(19647,),'sarah':(15274,24902),'monika':(19877,)}
VISIBLE={'ellen':range(19635,19669),'sarah':(*range(15262,15296),*range(24890,24934)),'monika':()}
LIFETIME={'ellen':range(19632,20090),'sarah':(*range(15259,16009),*range(24887,37001)),
          'monika':range(19862,20667)}
DELTA={'ellen':'9f55b3f46f3d74568e1118e002fb6e1ea02f2c577978e1ecbd655df3019bce61',
       'sarah':'a9194d67c694ca82ac3a7f2dddd072931da31247a9c34630e69fd17db6750f34',
       'monika':'461b659a084ac2d27ba05543b2dc4a7c9a8f742f352f10826a5e67af25e75875'}
INPUTS={'ellen':'1a710cccaa30d3742fb7b279d40d2191afd8c714dea1c3b689b23486d6daff4d',
        'sarah':'c2b34f5d9e2932fd46f7953f0b1aae55cc0900ab87a4b1213fc0bbf9c6b4b99f',
        'monika':'2cb17c19ba388f94334a4007d3103104bcbd9fa48cfe620639a205186d74b9fd'}


def _phase(pair,hero,rows):
    strips=(dict(m.recipe(m.PARAMS))[0x5eeff0],dict(recipe(PARAMS))[0x60d400])
    for first in v.START[hero]:
        for tick in (first-7,first+16,first+28):
            left,right=[(folder/f'cpu{tick}.bin').read_bytes() for folder in pair]
            check(len(left)==len(right)==823407,'Missing CPU record')
            if tick<first:
                check(left==right,'Diverged before Rapid Volley')
            for tag,n in ((b'VRA:065536:',65536),(b'RAM:131072:',131072)):
                pos=left.index(tag)+len(tag)
                check(pos==right.index(tag)+len(tag),'Different CPU format')
                x,y=left[pos:pos+n],right[pos:pos+n]
                if n==65536:
                    video=m.q.n.z.changes(x,y)
                else:
                    check((r.sha(x),r.sha(y))==rows[tick],'Detached checkpoint')
                    changes=m.q.n.z.changes(x,y)
                    check(video=={i-0x4200:ab for i,ab in changes.items()if 0x8400<=i<0x9200},
                          'Unrelated video memory')
                    if tick>first:
                        check(x[0x942]==y[0x942]==131,'Unexpected skill')
                        if first==24887:
                            check(x[0x9aa:0x9ad]==h('dd9afd' if tick==24903 else '2007fe') and x[0x980]==7,'Wrong mastery template')
                            for j in range(4):
                                start=0x8a30+512*j
                                source=strips[j//2]
                                pos0=(j%2)*len(source)//2
                                size=208 if j<2 else 224
                                check(y[start:start+size]==source[pos0:pos0+size],'Bad mastery graphics')
                        else:
                            check(x[0x9aa:0x9ad]==h('de2cfd') and x[0x980]==5 and
                                  x[0x99e:0x9a0]==h('6a15' if hero=='monika' else '7915'),
                                  'Wrong action slot')
                            check(y[0x8430:0x84e0]+y[0x8630:0x86e0]==battle_response.strip(0x2cde),
                                  'Unexpected Rapid Volley transfer')
                left=left[:pos]+left[pos+n:]
                right=right[:pos]+right[pos+n:]
            check(left==right and b'SND:066560:'in left,'CPU or audio phase drift')


def _memory(pair,hero,rows):
    from hashlib import sha256
    from struct import pack
    delta=sha256()
    frames=set(v.ranges(hero))
    streams=[iter(m.q.n.z.stream(path/'memory.z',131072,v.ranges(hero))) for path in pair]
    data=[(path/'remains.bin').read_bytes()for path in pair]
    pos=0
    stale={}
    scratch={0x91d,0x91e,0x94b,0x962,0x963,0x964,0x966,0x967,0x96a,0x96b,0x96c,
             0x972,0x974,0x975,0x97e,0x9a8,0x9a9,0x9aa,0x9ad,*range(0x9fa,0x9fd),*range(0xa77,0xa97)}
    for t in range(min(frames),37001):
        spans=v.retained(hero,t)
        if t in frames:
            (i,x),(j,y)=[next(source)for source in streams]
            check(i==j==t and (r.sha(x),r.sha(y))==rows[t],'Detached battle memory')
            diff=m.q.n.z.changes(x,y)
            allowed=set(range(0x1f00,0x1f90))
            if any(0<=t-start<=4 for start in v.START[hero]):
                allowed.update(scratch)
            for start,n in spans:
                allowed.update(range(start,start+n))
            check(set(diff)<=allowed,'Unrelated memory change at '+str(t))
            for addr,(a,b)in sorted(diff.items()):
                delta.update(pack('<IIBB',t,addr,a,b))
            if t+1 not in frames:
                stale=diff
        else:
            changed={}
            for start,n in spans:
                x,y=[s[pos:pos+n]for s in data]
                if x!=y:
                    for offset,(a,b)in enumerate(zip(x,y)):
                        if a!=b:
                            changed[start+offset]=(a,b)
                pos+=n
            check(data[0][pos:pos+32]==data[1][pos:pos+32] and
                  (rows[t][0]!=rows[t][1])==bool(changed) and
                  all(stale.get(i)==ab for i,ab in changed.items()),'Changed residue at '+str(t))
            pos+=32
            stale=changed
    check(len(data[0])==len(data[1])==pos and all(next(s,None)is None for s in streams),
          'Incomplete battle samples')
    check(delta.hexdigest()==DELTA[hero],'Changed scratch or title bytes')
    return len(stale)


def _records(pair,hero):
    import json,zlib
    reference=p.j.FINAL/'routes'/hero
    check((reference/'sha256.txt').read_text().strip()==BASE,'Missing Marjoram route')
    for file in reference.iterdir():
        if file.suffix in ('.tsv','.z','.png','.json'):
            m.q.a.SAME((reference,pair[0]),file.name)
            m.q.a.SAME(pair,file.name)
    check(json.loads((pair[0]/'core.json').read_text())['frames']==37000 and
          r.sha(m.q.a.SAME(pair,'keys.bin',37000))==INPUTS[hero],'Changed controller inputs')
    n=len(zlib.decompress((pair[0]/'states.z').read_bytes()))
    check(n==1283*(37000-p.route.FIRST[hero]),'Incomplete party records')
    old,new=[(path/'state.tsv').read_text().splitlines()for path in pair]
    check(len(old)==len(new)==28301,'Missing RAM observations')
    interrupts=[]
    rows={}
    for t,(before,after)in enumerate(zip(old,new),8700):
        x,y=before.split(),after.split()
        check(len(x)==len(y)==6 and x[0]==y[0]==str(t) and x[2]==y[2] and x[4]==y[4],
              'Changed actor or RNG')
        if x[1:4]!=y[1:4]:
            interrupts.append(t)
        rows[t]=(x[-1],y[-1])
    check(interrupts==([15259,24887,24888]if hero=='sarah' else [v.START[hero][0]+1])and
          [t for t,(a,b)in rows.items()if a!=b]==list(LIFETIME[hero]),'Changed draw schedule')
    _phase(pair,hero,rows)
    return dict(party=n//1283,memory=len(LIFETIME[hero]),interrupts=interrupts,
                final_bytes=_memory(pair,hero,rows),delta=DELTA[hero])


def _picture(before,after,mastery,partial,*,full=False):
    if mastery:
        x,width,y0,y1=30,97,31,55 if partial else 63
        labels=[(32,31,m.rewards.latin.compose('You acquire',m.rewards.batch.FONT)[0]),
                (32,47,m.rewards.latin.compose('Rapid Volley!',m.rewards.batch.FONT)[0])]
        ref=36*512+64
    else:
        x,width,y0,y1=167,73,7,23
        margins,ink=battle_response.layout('Rapid Volley',80)
        check(margins==(9,9),'Rapid Volley placement changed')
        labels=[(168,7,ink)]
        ref=7*512+328
    masked=bytearray(after)
    for row in range(y0,y1):
        start=512*row+2*x
        masked[start:start+2*width]=before[start:start+2*width]
    check(masked==before,'Unrelated changes outside Rapid Volley')
    edge=ref-512 if mastery else ref+2
    expected={ref:set(),edge:set()}
    for start,top,ink in labels:
        outline={(i+dx,j+dy)for i,j in ink for dx,dy in ((1,0),(0,1),(-1,0),(0,-1))}-ink
        for loc,mask in ((ref,ink),(edge,outline)):
            expected[loc].update((top+j)*512+2*(start+i) for i,j in mask if top+j<y1)
    for loc,points in expected.items():
        shade=before[loc:loc+2]
        pixels={offset for row in range(y0,y1) for offset in range(row*512+x*2,row*512+2*(x+width),2)
                if after[offset:offset+2]==shade}
        # During fading, background shades can equal the outline. Require every
        # foreground and outline pixel throughout, plus exact sets in the gallery.
        check((pixels==points if full else points<=pixels),'Changed lettering or fade')


def _video(pair,hero,write):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    counts=[]
    for folder in pair:
        rows={}
        for t,line in enumerate((folder/'video.tsv').read_text().splitlines(),8700):
            frame,w,height,digest=line.split()
            check((frame,w,height)==(str(t),'256','224'),'Changed video format')
            rows[t]=digest
        check(t==37000,'Short recording')
        counts.append(rows)
    check([t for t in counts[0]if counts[0][t]!=counts[1][t]]==list(VISIBLE[hero]),'Changed visible frames')
    frames=v.ranges(hero)
    streams=[m.q.n.z.stream(p/'screens.z',114688,frames)for p in pair]
    for tick in frames:
        (i,x),(j,y)=[next(z)for z in streams]
        check(tick==i==j and counts[0][tick]==r.sha(x) and counts[1][tick]==r.sha(y),'Stale video')
        if x!=y or hero=='monika' and 19865<=tick<=19898:
            _picture(x,y,tick>=24890,tick==24890,full=tick in SHOTS[hero])
        if tick in SHOTS[hero]:
            with TemporaryDirectory()as tmp:
                file=Path(tmp)/f'{tick}.png'
                for raw,folder in zip((x,y),pair):
                    m.q.n.z.gate.a.CORE.png(file,raw,256,224,512,2)
                    if write:
                        (folder/file.name).write_bytes(file.read_bytes())
                    check((folder/file.name).read_bytes()==file.read_bytes(),'Wrong Rapid Volley picture')
    check(all(next(z,None)is None for z in streams),'Extra frames')
    return dict(visible=len(VISIBLE[hero]),video=len(counts[0]),sampled=len(frames))


def gallery(root,result):
    from base64 import b64encode
    rows=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Rapid Volley · Two new openings</title><style>
body{max-width:1080px;margin:4% auto;padding:1em;color:#e5eeec;background:#12222a;font:17px/1.55 system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}figcaption{margin-bottom:.5em}
img{display:block;width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}h2{color:#92d8bf}
@media(max-width:580px){section{grid-template-columns:1fr}}
</style><h1>Rapid Volley</h1>
<p>Controller replays from power-on in Snes9x. Both action panels reuse the existing Rapid Volley title,
with nine pixels of space on each side. Sarah also learns the technique. Her victory notice
keeps the single clear pixel before the exclamation mark.</p>''']
    for hero,label,t,first,last in (('ellen','Ellen · action',19647,19635,19668),
                                    ('sarah','Sarah · action',15274,15262,15295),
                                    ('sarah','Sarah · mastery',24902,24890,24933),
                                    ('monika','Monika · existing title',19877,19865,19898)):
        rows.append(f'<h2>{label}</h2><p>Frame {t:,}. Visible from {first:,} through {last:,}.</p><section>')
        for key,caption in (('control','Before'),('trial','After')):
            payload=b64encode((root/key/hero/f'{t}.png').read_bytes()).decode()
            rows.append(f'<figure><figcaption>{caption}</figcaption><img src="data:image/png;base64,{payload}" alt="{label} {caption}"></figure>')
        rows.append('</section>')
    rows.append(f'''<p>All 107,190 recorded party samples agree. Of 84,903 observed frames,
112 differ within the two action panels and the victory notice. Monika’s route has identical pictures throughout.</p>
<p>Control <code>{result["control"]}</code></p><p>Trial <code>{result["trial"]}</code></p></html>''')
    return '\n'.join(rows)


def verify(root,control,trial,*,write=False):
    import json
    check(apply(control)==trial,'Wrong Rapid Volley trial')
    result=dict(control=r.sha(control),trial=r.sha(trial))
    for hero in v.START:
        pair=[root/side/hero for side in ('control','trial')]
        for folder,key in zip(pair,('control','trial')):
            check((folder/'sha256.txt').read_text().strip()==result[key],'Wrong capture cartridge')
            if root!=PROOF:
                ref=PROOF/key/hero
                check((ref/'sha256.txt').read_text().strip()==(BASE if key=='control' else SHA),
                      'Different standalone cartridge')
                for path in ref.iterdir():
                    if path.suffix in ('.tsv','.bin','.json','.z'):
                        m.q.a.SAME((ref,folder),path.name)
        result[hero]=dict(_records(pair,hero),**_video(pair,hero,write))
    html=gallery(root,result)
    out=json.dumps(result,indent=2)+'\n'
    if write:
        (root/'index.html').write_text(html)
        (root/'results.json').write_text(out)
    check((root/'index.html').read_text()==html and (root/'results.json').read_text()==out,
          'Stale Rapid Volley gallery or report')
    return result


def standalone(*,write=False):
    image=p.j.read()
    trial=apply(image)
    check(r.sha(trial)==SHA,'Different standalone image')
    return verify(PROOF,image,trial,write=write)


def parsley(*,write=False):
    from . import oregano,oregano_escape
    image=oregano_escape.apply(oregano.read())
    trial=apply(image)
    check((r.sha(image),r.sha(trial))==COMBINED,'Different Parsley pair')
    return verify(PARSLEY,image,trial,write=write)
