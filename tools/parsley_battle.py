"""Artful Slash and Knee Split at party position 154C on the Monika opening."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import re
import sqlite3
from . import parsley as p, oregano_battle as o, parsley_battle_frames as frames
from .remaster import check

r=p.r
ROOT=r.WORK/'parsley-battle'
PROOF=ROOT/'proof'
SHA='9d0c0ee244f5fa2ae2eb2b12185737e3e6f73f30caeed852d5cbd31ebca6f04b'
PARAMS=(30366,21882)
SIDES=('control','trial')
h=bytes.fromhex


def recipe(image,params=PARAMS):
    # 5E:EA04 is reached for another actor after Thyme's bank+origin checks.
    # Reject other sources at EA14 and other actors or widths at DB6D.
    # D929 already means Knee Split at width four after Basil's guards.
    edits=[(0x5eea04,h('12')),(0x5eea17,h('e06a28d0f85c00ea60')),
           (0x5ed929,h('07')),(0x5ed931,h('c94c15d0f75c60eb60'))]
    for knee,(pc,limit) in enumerate(((0x60ea00,103),(0x60eb60,96))):
        pre=h('ab7afa6828') if knee else h('c94c15d007a580c90500f0045c6ddb5e6828')
        # Draw the trailing glyphs natively. Only the first kana is skipped.
        # Restore the pointer, origin and count before copying the old lettering.
        block=pre+h('e6aa e67e e67e 22daaafe 08 e664 c6aa c67e c67e c230 48da5a8b')
        block+=image[0x5ed940:0x5ed96a] if knee else image[0x5edc83:0x5edc9b]
        block+=o.m.q.s.c.q.wait(params[knee])+h('cad0fdab7afa68a6aa286b')
        check(len(block)<=limit,'Party title overlap')
        edits.append((pc,block))
    return sorted(edits)


def edits(image):
    base=p.read()
    for start,end in ((0x3d2860,0x3d2874),(0x2cc78,0x2cc80),(0x2d5e7d,0x2d5ec6),
                      (0xeffb0,0xeffe8),(0x5ed920,0x5ed9a0),(0x5edb00,0x5edcfc),
                      (0x5eea00,0x5eea40),(0x5ee200,0x5ee360),(0x3a5e16,0x3a5e7a),
                      (0x1dffc0,0x1e0000),(0x18edd0,0x18ee00),(0x20ffc0,0x210000),
                      (0x2f4750,0x2f4780)):
        check(image[start:end]==base[start:end],'Changed party title at '+hex(start))
    for start,data in o.recipe(o.PARAMS):
        check(image[start:start+len(data)]==data,'Rapid Volley changed')
    check(image[0x5eea17:0x5eea20]==bytes(9) and image[0x5eea04]==15 and image[0x5ed929]==3,
          'Different rejection path')
    original=r.rom_bytes()
    for start,end in ((0x5ed931,0x5ed93a),(0x5eea17,0x5eea20),(0x60ea00,0x60ea67),(0x60eb60,0x60ebc0)):
        if start!=0x5eea17:  # EA17 is zero padding inside the installed Sage code.
            low=start-0x400000
            check(original[low:low+end-start]==image[low:low+end-start]==image[start:end],
                  'Party storage occupied')
        check(not any(start<=int.from_bytes(image[m.start():m.start()+3],'little')<end
                      for m in re.finditer(rb'(?=..'+bytes([start>>16])+b')',image,re.S)),
              'Existing long address in new party title space')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for slot,pc,jp,title in ((16,0x3d2860,'なぎ払い','Knee Split'),(17,0x3d286a,'かすみ二段','Artful Slash')):
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                           "WHERE category='skills' AND slot=?",(slot,)).fetchone()
            check(row==(pc,jp,jp,title,image[pc:pc+10]),'Changed mapping for '+title)
    return recipe(image)


def apply(image):
    return o.m.q.s.anise.join(image,p.read(),edits(image))


def replay(root,control,trial,*,workers=2):
    check(apply(control)==trial,'Unrelated party title trial')
    with ThreadPoolExecutor(workers)as pool:
        jobs=[]
        for label,image in zip(SIDES,(control,trial)):
            jobs.append(pool.submit(frames.capture,root/label,image))
            for hero in ('ellen','sarah'):
                jobs.append(pool.submit(o.v.capture,root/label,image,hero))
        for job in jobs:
            job.result()


def wide(root,image,*,workers=2):
    from . import camp_original as camp
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(camp.trial,root,image,hero,camp.WIDE,candidate=r.sha(image))for hero in o.SHOTS]
        for job in jobs:
            job.result()


ACTION={
    17797:('Artful Slash',0x286a,17,80,168,(9,10),17820),
    19861:('Rapid Volley',0x2cde,131,80,168,(9,9),19880),
    22777:('Knee Split',0x2860,16,64,184,(3,10),22800),
}
RAW=tuple(t for first in ACTION for t in range(first-10,first+100))
CHANGED=(*range(17801,17835),*range(22781,22815))
MEMORY=(*range(17798,18177),*range(22778,22814))
DELTA='55b8db541326c6c31140a4e122ec3d0b77f0f507ad3a49d4d16ebc204f080ff6'


def _picture(first,before,after):
    title,_,_,width,x,gaps,_=ACTION[first]
    margins,ink=o.battle_response.layout(title,width)
    check(margins==gaps,'Changed placement')
    outline={(i+u,j+v)for i,j in ink for u,v in ((1,0),(0,1),(-1,0),(0,-1))}-ink
    for color,points in ((h('fbde'),ink),(h('c318'),outline)):
        pixels={(i,j) for i in range(width) for j in range(16)
                if after[512*(7+j)+2*(x+i):512*(7+j)+2*(x+i)+2]==color}
        check(pixels==points,'Unexpected ink or outline for '+title)
    out=bytearray(after)
    for row in range(7,23):
        start=512*row+2*(x-1)
        end=512*row+2*240
        out[start:end]=before[start:end]
    check(out==before,'Pixels outside the title changed')


def _video(pair,write):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    logs=[]
    for folder in pair:
        rows={}
        for t,line in enumerate((folder/'video.tsv').read_text().splitlines(),8700):
            frame,w,height,digest=line.split()
            check((frame,w,height)==(str(t),'256','224'),'Changed video format')
            rows[t]=digest
        check(len(rows)==28301,'Missing video frames')
        logs.append(rows)
    check(tuple(t for t in logs[0]if logs[0][t]!=logs[1][t])==CHANGED,'Visible schedule changed')
    streams=[o.m.q.n.z.stream(folder/'screens.z',114688,RAW)for folder in pair]
    for t in RAW:
        (i,x),(j,y)=[next(z) for z in streams]
        check(t==i==j and logs[0][t]==r.sha(x)and logs[1][t]==r.sha(y),'Stale action video')
        for first,entry in ACTION.items():
            if first+4<=t<first+38:
                _picture(first,x,y)
            if t==entry[-1]:
                with TemporaryDirectory()as tmp:
                    temp=Path(tmp)/f'{t}.png'
                    for raw,folder in zip((x,y),pair):
                        o.m.q.n.z.gate.a.CORE.png(temp,raw,256,224,512,2)
                        if write:
                            (folder/temp.name).write_bytes(temp.read_bytes())
                        check((folder/temp.name).read_bytes()==temp.read_bytes(),'Unexpected action picture')
    check(all(next(z,None)is None for z in streams),'Extra video data')


def _phase(pair,rows,image):
    for first,(_,source,skill,width,*_)in ACTION.items():
        for tick in (first-7,first+16,first+28):
            left,right=[(d/f'cpu{tick}.bin').read_bytes()for d in pair]
            check(len(left)==len(right)==823407,'Missing core state')
            if tick<first or first==19861:
                check(left==right,'Divergence before action or in Rapid Volley')
            for tag,n in ((b'VRA:065536:',65536),(b'RAM:131072:',131072)):
                pos=left.index(tag)+len(tag)
                check(pos==right.index(tag)+len(tag),'Different CPU format')
                x,y=left[pos:pos+n],right[pos:pos+n]
                if n==65536:
                    video=o.m.q.n.z.changes(x,y)
                else:
                    check((r.sha(x),r.sha(y))==rows[tick],'Detached CPU record')
                    dif=o.m.q.n.z.changes(x,y)
                    check(video=={i-0x4200:ab for i,ab in dif.items()if 0x8400<=i<0x8800},
                          'Unexpected VRAM changes')
                    if tick>first:
                        actor=0x156a if first==19861 else 0x154c
                        check(x[0x942]==skill and x[0x980]==width//16 and
                              x[0x99e:0x9a0]==actor.to_bytes(2,'little')and
                              x[0x9aa:0x9ad]==(0xfd0000+source).to_bytes(3,'little'),'Wrong action')
                        for j in (0,1):
                            if skill==16:
                                addr1,addr2=((0x1dffc0,0x18edd0),(0x20ffc0,0x2f4750))[j]
                                start=0x8440+512*j
                                tiles=image[addr1:addr1+64]+image[addr2:addr2+48]
                            else:
                                src=(0x5ee200 if skill==17 else 0x5e66a0)+j*176
                                start=0x8430+512*j
                                tiles=image[src:src+176]
                            check(y[start:start+len(tiles)]==tiles,'Incorrect tile transfer')
                left=left[:pos]+left[pos+n:]
                right=right[:pos]+right[pos+n:]
            check(left==right and b'SND:066560:' in left,'CPU or audio drift')


def _memory(pair,image):
    from hashlib import sha256
    from struct import pack
    rows={}
    logs=[(folder/'state.tsv').read_text().splitlines()for folder in pair]
    check(len(logs[0])==len(logs[1])==28301,'Missing draw records')
    partial=[]
    for t,(a,b) in enumerate(zip(*logs),8700):
        x,y=a.split(),b.split()
        check(len(x)==len(y)==6 and x[0]==y[0]==str(t) and x[2]==y[2]and x[4]==y[4],'Actor or RNG drift')
        if x[:5]!=y[:5]:
            partial.append(t)
        rows[t]=(x[5],y[5])
    check(partial==[17798,22778]and tuple(t for t,(x,y)in rows.items()if x!=y)==MEMORY,
          'Changed interrupted draw schedule')
    _phase(pair,rows,image)
    data=[(folder/'remains.bin').read_bytes()for folder in pair]
    streams=[o.m.q.n.z.stream(folder/'memory.z',131072,RAW)for folder in pair]
    digest=sha256()
    windows=set(RAW)
    pos=0
    for t in range(RAW[0],37001):
        if t in windows:
            (i,x),(j,y)=[next(z)for z in streams]
            check(t==i==j and rows[t]==(r.sha(x),r.sha(y)),'Detached work RAM')
            diff=o.m.q.n.z.changes(x,y)
            allowed=set(range(0x1f00,0x1f90))
            for start,size in frames.old.retained('monika',t):
                allowed.update(range(start,start+size))
            if t in (17798,22778):
                allowed.update(range(0x91d,0x9ae))
                allowed.update(range(0xa77,0xa97))
            if t in (17799,22779):
                allowed.update((0x9fa,0x9fb))
            if t==22778:
                # The same scroll offset is ready one blanking interval earlier.
                check(x[0x1920:0x1922]==bytes(2)and y[0x1920:0x1922]==h('68ff'),'Unexpected scroll')
                allowed.update((0x1920,0x1921))
            if t==22779:
                check(x[0x1920:0x1922]==y[0x1920:0x1922]==h('68ff'),'Scroll not restored')
            check(set(diff)<=allowed,'Unrelated WRAM change at '+str(t))
            for addr,(a,b) in sorted(diff.items()):
                digest.update(pack('<IIBB',t,addr,a,b))
            if t+1 not in windows:
                stale=diff
        else:
            changed={}
            for start,n in frames.old.retained('monika',t):
                x,y=[s[pos:pos+n]for s in data]
                if x!=y:
                    for offset,(a,b) in enumerate(zip(x,y)):
                        if a!=b:
                            changed[start+offset]=(a,b)
                pos+=n
            check(data[0][pos:pos+32]==data[1][pos:pos+32]and (rows[t][0]!=rows[t][1])==bool(changed)
                  and all(stale.get(i)==ab for i,ab in changed.items()),'Changed stale buffer at '+str(t))
            stale=changed
            pos+=32
    check(digest.hexdigest()==DELTA and not stale and len(data[0])==len(data[1])==pos and
          all(next(z,None)is None for z in streams),'Unexpected action RAM residue')


def verify_wide(root,image):
    from . import camp_original as camp
    result={}
    for hero in o.SHOTS:
        old=p.FINAL/'keyboard/camp'/hero/camp.WIDE
        folder=root/hero/camp.WIDE
        check((old/'sha256.txt').read_text().strip()==p.SHA and
              (folder/'sha256.txt').read_text().strip()==r.sha(image),'Wrong wide-name image')
        files=[{f.name for f in z.iterdir()if f.suffix in ('.z','.tsv','.png','.json')} for z in (folder,old)]
        check(files[0]==files[1] and {'states.z','trace.tsv','profile.png'}<=files[0],'Missing wide route')
        for name in files[0]:
            o.m.q.a.SAME((folder,old),name)
        result[hero]=sum(k.endswith('.png')for k in files[0])
    return result


def gallery(root,report):
    from base64 import b64encode
    lines=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Monika’s opening · Party titles</title>
<style>body{max-width:1080px;margin:4% auto;padding:1em;color:#e8f1eb;background:#12222a;font:17px/1.55 system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}figcaption{margin-bottom:.5em}
img{display:block;width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}h2{color:#92d8bf}
@media(max-width:580px){section{grid-template-columns:1fr}}</style>
<h1>Monika’s opening</h1><p>Controller replays recorded from power-on in Snes9x. Artful Slash and Knee Split
reuse the existing English graphics in a new party position. The middle pair shows the unchanged Rapid Volley panel.</p>''']
    for t,(title,_,_,_,_,(a,b),tick)in ACTION.items():
        lines.append(f'<h2>{title}</h2><p>Frame {tick:,}. Visible from {t+4:,} through {t+37:,}. '
                     f'Left and right margins measure {a} and {b} pixels.</p><section>')
        for key,label in zip(SIDES,('Before','After')):
            payload=b64encode((root/key/'monika'/f'{tick}.png').read_bytes()).decode()
            lines.append(f'<figure><figcaption>{label}</figcaption><img alt="{label} · {title}" src="data:image/png;base64,{payload}"></figure>')
        lines.append('</section>')
    lines.append(f'''<p>Across 84,903 video frames from Monika, Ellen and Sarah, only the two new 34-frame titles differ.
All 107,190 sampled party states match. The temporary scroll value for Knee Split appears one frame earlier in memory.
Both pictures stay identical until the title appears.</p>
<p>Control <code>{report["control"]}</code></p><p>Trial <code>{report["trial"]}</code></p></html>''')
    return '\n'.join(lines)


def verify(root,control,trial,*,write=False):
    import zlib
    check(apply(control)==trial,'Wrong party title pair')
    result={'control':r.sha(control),'trial':r.sha(trial)}
    for hero in o.SHOTS:
        pair=[root/side/hero for side in SIDES]
        previous=o.PARSLEY/'trial'/hero
        check((previous/'sha256.txt').read_text().strip()==p.SHA,'Wrong Parsley reference')
        for side,d in zip(SIDES,pair):
            check((d/'sha256.txt').read_text().strip()==result[side],'Wrong title ROM')
            for src in previous.iterdir():
                if src.suffix not in ('.bin','.tsv','.json','.z','.png'):
                    continue
                if src.suffix=='.png' and src.stem.isdecimal() and int(src.stem)in o.SHOTS[hero]:
                    continue
                if hero=='monika' and (src.name in ('memory.z','screens.z','remains.bin')
                        or (side=='trial'and src.name in ('state.tsv','video.tsv'))):
                    continue
                o.m.q.a.SAME((previous,d),src.name)
            if root!=PROOF:
                ref=PROOF/side/hero
                check((ref/'sha256.txt').read_text().strip()==(p.SHA if side=='control'else SHA),
                      'Wrong evidence image')
                for src in ref.iterdir():
                    if src.suffix in ('.bin','.tsv','.json','.z'):
                        o.m.q.a.SAME((ref,d),src.name)
        n=len(zlib.decompress((pair[0]/'states.z').read_bytes()))
        check(n==1283*(37000-o.p.route.FIRST[hero]),'Incomplete route')
        check(r.sha(o.m.q.a.SAME(pair,'keys.bin',37000))==o.INPUTS[hero],'Changed controls')
        if hero=='monika':
            _memory(pair,trial)
            _video(pair,write)
        result[hero]=dict(party=n//1283,video=28301,visible=len(CHANGED)if hero=='monika'else 0)
    result.update(cpu=9,sampled=len(RAW),memory=len(MEMORY),delta=DELTA)
    html=gallery(root,result)
    report=json.dumps(result,indent=2)+'\n'
    if write:
        (root/'index.html').write_text(html)
        (root/'results.json').write_text(report)
    check((root/'index.html').read_text()==html and (root/'results.json').read_text()==report,
          'Stale party report')
    return result


def standalone(*,write=False):
    base=p.read()
    edited=apply(base)
    check(r.sha(edited)==SHA,'Changed Parsley trial')
    result=verify(PROOF,base,edited,write=write)
    return dict(result,wide=verify_wide(ROOT/'wide',edited))
