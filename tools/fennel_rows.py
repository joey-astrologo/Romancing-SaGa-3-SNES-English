"""Loanne commands in the later palace fights."""
from unittest.mock import patch
from functools import lru_cache
from struct import pack
from . import dill as d, name_entry, battle_brook as brook
from .remaster import check

r=d.r
q=d.battle.q
ROOT=r.WORK/'fennel-rows'
META=(
    (0x2860,0x153d,0x0a04,5,"Knee Split",16,10,128),
    (0x28ec,0x153d,0x0c04,5,"Demilune",30,10,160),
    (0x0410,0x154c,0x0404,9,"Estoc",50,8,160),
    (0x2b6c,0x154c,0x0604,9,"Lightspeed",94,10,272),
    (0x2b8a,0x154c,0x0804,9,"Snake Shot",97,10,240),
    (0x2b62,0x154c,0x0a04,9,"Feint",93,10,160),
    (0x04e8,0x155b,0x0404,8,"Masquerade",77,8,192),
    (0x2950,0x155b,0x0604,8,"Blunt Strike",40,10,160),
    (0x29c8,0x155b,0x0604,8,"Moulin Rouge",52,10,240),
    (0x29c8,0x155b,0x0804,8,"Moulin Rouge",52,10,240),
    (0x0420,0x155b,0x0404,9,"Masquerade",52,8,192),
    (0x2b6c,0x155b,0x0604,9,"Lightspeed",94,10,272),
    (0x2bd0,0x155b,0x0804,9,"Alarm",104,10,240),
)

def mask(text,width,n):
    raw=brook.tiles(text,width,False)
    h=len(raw)//2
    check(n<=h,'Exceeded command window')
    return raw[:n]+raw[h:h+n]



REGIONS=((0x688600,0x689500),(0x68a400,0x68a900))
READERS=(
    (0x5d4100,127,'822e47f06f47b47338d2cc1634a3020baef6e84b35d37a80c8ea3faca5505b13'),
    (0x2a0ee0,141,'d3ba5df4327e0dce92d766bf23a356578a1e7f31196c9c251db44132c32c132c'),
    (0x3fe140,123,'a8279e9ce54a2306957d2a27169df97e1fc836182b847248002a65436f657759'),
    (0x23800,48,'d92cc3c080c81d776de510f41a971d3d47ca723ad7a4963947653fe0f169345d'),
    (0x3eaada,106,'8bf6d8f8797880173567892bc3773a733434cf5c387bfe562671dd34df38a13f'))


def guard(image):
    import re
    import sqlite3
    from contextlib import closing
    stock=r.rom_bytes()
    check(len(image)==8<<20,'Expected the expanded image')
    for pc,n,digest in READERS:
        check(r.sha(image[pc:pc+n])==digest,f'Unexpected command reader at {pc:06x}')
    for a,b in REGIONS:
        lo,hi=a-0x400000,b-0x400000
        check(image[a:b]==image[lo:hi]==stock[lo:hi],'Occupied Loanne command mirror')
    for match in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].[\x86-\x94\xa4-\xa8]\x68)',image,re.S):
        addr=int.from_bytes(image[match.start()+1:match.start()+4],'little')
        check(not any(a<=addr<b for a,b in REGIONS),'Existing reference to command storage')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for src,_,_,_,label,slot,length,_ in META:
            pc=0x3d0000+src
            raw=stock[pc:pc+length]
            check(raw==image[pc:pc+length] and raw[0]>0x50 and src&255!=255,
                  'Changed command source or first glyph')
            result=db.execute("""SELECT category,slot,decoded=archive_ja,archive_en,raw
                                  FROM slots WHERE offset=?""",(pc,)).fetchall()
            check(result==[('items'if length==8 else 'skills',slot,1,label,raw)],
                  'Changed SFC or remaster title '+label)


def edits(image):
    guard(image)
    masks={}
    pos=0x688900
    code=name_entry.assemble('fennel_sync')
    out=[(0x5d4177,bytes.fromhex('5c008668')),(0x688600,code)]
    lut=bytearray(256)
    rows=b'\0'
    for src,actor,origin,width,label,slot,length,n in sorted(META):
        raw=mask(label,width,n)
        if raw not in masks:
            if pos<0x68a400 and pos+len(raw)>0x689500:
                pos=0x68a400
            masks[raw]=pos
            out.append((pos,raw))
            pos+=len(raw)
        if not lut[src&255]:
            lut[src&255]=len(rows)
        dst=0x8a30+2*(origin-0x0404)
        rows+=pack('<9H',src,actor,origin,width,n-1,dst,masks[raw]&65535,length,2100-round(n*104/36))
    check(pos<=0x68a900,'Artwork overflow')
    out+=[(0x688700,bytes(lut)),(0x688800,rows+b'\0'*4)]
    check(r.sha(b''.join(raw for _,raw in sorted(out)))==
          '5297c6ae15a9e47cd67d82ca9167705be261e52cda2c752a62c0a7eedd3d0ffa',
          'Unexpected Loanne command graphics or timing')
    return sorted(out)

def apply(image):
    return q.s.anise.join(image,d.read(),edits(image))

STEPS=tuple(range(65344,76481))
SHA='eda79fe621021e4ad0e15e98a52da9e8a9dc65e4c171f474a774fd0bd15e2043'

def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(control)==trial,'Other differences in command trial')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,[root/k for k in ('control','trial')],(control,trial)))


def worker(digest):
    with patch.object(q,'TURNS',{'khalid':(52728,59170,65350,66524)}),patch.object(q,'FRAMES',{'khalid':STEPS}):
        q.worker(digest,'khalid')

def capture(folder,image):
    q.n.th.loanne_gate.h._capture(folder,image,r.sha(image),module='tools.fennel_rows')

if __name__=='__main__':
    import sys
    worker(sys.argv[1])


# Visibility is inclusive. The first frame of a taller list can be a partial
# reveal. The cursor palette changes later with the player's selection.
K=(0,1)
M=(2,3,4,5)
WINDOWS=(
    (65377,65402,K),(65486,65562,M),(65645,65722,(10,11,12)),
    (66798,66802,K),(66886,66922,M),(67002,67006,(6,8)),
    (67758,67762,K),(67846,67882,M),(67963,68002,(6,7,9)),
    (68918,68922,K),(69006,69042,M),(69760,69763,K),(69846,69882,M),
    (70402,70406,M),(70918,70922,M))
VISIBLE={t:ids for lo,hi,ids in WINDOWS for t in range(lo,hi+1)}
EXAMPLES={
    66800:"Khalid after learning Knee Split",
    66896:"Mikhail with Estoc",
    67005:"Katarina before learning Blunt Strike",
    67978:"Katarina after learning Blunt Strike",
    65650:"Katarina before transforming Masquerade"}
# The complete controller run includes the earlier fights and reunion. The
# standalone and joined captures produced identical evidence for each side.
RECORDS=('core.json','address.bin','cpu66518.bin','boss.tsv','boss.z','field.tsv',
         'turns.tsv','frames.tsv','memory.z','screens.z')
MANIFEST=('4264901b7be8d87e78561003ec9aabc4f31cfb923c407b3c05c0c97ce8e4c571',
          'f8f48a62bcada77416300b843e36b5a90956ebf26f8b75f04d3286fdbeb170da')


def digest(folder):
    from hashlib import sha256
    out=sha256()
    for k in RECORDS:
        with (folder/k).open('rb')as f:
            for data in iter(lambda:f.read(1<<20),b''):
                out.update(data)
    return out.hexdigest()


def _logs(pair):
    from itertools import zip_longest
    import json
    q.a.SAME(pair,'entry.bin')
    for k in ('trace.tsv','points.tsv','battle.tsv','cpu52722.bin','cpu59164.bin','cpu65344.bin'):
        q.a.SAME(pair,k)
    info=json.loads(q.a.SAME(pair,'core.json'))
    check(info['frames']==76480 and len(info['captures'])==54,'Changed campaign length')
    for line in info['captures'].values():
        if line not in ('khalid','mikhail','katarina'):
            q.a.SAME(pair,line+'.png')
    def lines(name):
        return zip_longest(*([s.split()for s in (p/name).read_text().splitlines()]for p in pair))
    for t,(x,y)in enumerate(lines('turns.tsv'),8000):
        check(x and y and len(x)==len(y)==8 and x[0]==y[0]==str(t)
              and x[2]==y[2] and x[5:7]==y[5:7],'Changed turn or combat state at '+str(t))
        if t in VISIBLE:
            check(int(x[2],16)==META[VISIBLE[t][0]][1],'Unexpected command owner')
        if t<65369 or t>71739:
            check(x==y,'Changed turn outside the fight')
    check(t==76480,'Incomplete turns')
    changed=0
    for t,(x,y)in enumerate(lines('field.tsv'),51629):
        check(x and y and len(x)==len(y)==14 and x[0]==str(t)and x[:12]==y[:12]
              and x[13]==y[13],'Changed party, encounter or field state at '+str(t))
        if x[12]!=y[12]:
            check(t>=65366,'Unexpected difference before B4A')
            changed+=1
    check((t,changed)==(76479,5974)and x[1]=='B69','Incomplete field replay')
    for x,y in lines('boss.tsv'):
        check(x and y and x[:3]==y[:3] and x[5]==y[5] and
              (x[3]!=y[3])==(int(x[0])in VISIBLE),'Unexpected battle graphics or party')
    return changed


@lru_cache(None)
def _points(label):
    return brook.latin.compose(label,brook.batch.FONT)[0]


def _ink(data,i,height=16):
    origin,width,label=META[i][2:5]
    y=31+(origin-0x404)//32
    # The nine- and eight-cell panels finish with half a cell at the rail.
    w=16*width-(8 if width>5 else 0)
    visible={(u,v)for v in range(height)for u in range(w)
             if data[(y+v)*512+64+2*u:(y+v)*512+66+2*u]==b'\xfb\xde'}
    pts={p for p in _points(label)if p[1]<height}
    check(visible==pts,'Incorrect command lettering or residue on '+label)


def _pictures(pair):
    from itertools import zip_longest
    from pathlib import Path
    from tempfile import TemporaryDirectory
    first={lo for lo,_,ids in WINDOWS if ids!=K}
    shots={65401:'khalid.png',65561:'mikhail.png',65721:'katarina.png'}
    seen=set()
    for (t,a),(u,b)in zip_longest(*(q.n.z.stream(p/'screens.z',114688,STEPS)for p in pair)):
        check(t==u and (a!=b)==(t in VISIBLE),'Changed reveal or unrelated screen at '+str(t))
        if t not in VISIBLE:
            continue
        ids=VISIBLE[t]
        left=31
        top=31+(META[ids[0]][2]-0x404)//32
        end=top+len(ids)*16
        right={5:112,8:152,9:168}[META[ids[0]][3]]
        check(a[:top*512]==b[:top*512] and a[end*512:]==b[end*512:]
              and all(a[y*512:y*512+2*left]==b[y*512:y*512+2*left] and
                      a[y*512+2*right:(y+1)*512]==b[y*512+2*right:(y+1)*512]
                      for y in range(top,end)),'Unrelated pixels at '+str(t))
        for j,i in enumerate(ids):
            if t in first and j>=2:
                continue
            _ink(b,i,8 if t in first and j==1 else 16)
            seen.add(i)
        if t in shots:
            with TemporaryDirectory()as directory:
                path=Path(directory)/'frame.png'
                for folder,raw in zip(pair,(a,b)):
                    q.n.z.gate.a.CORE.png(path,raw,256,224,512,2)
                    check(path.read_bytes()==(folder/shots[t]).read_bytes(),'Mismatched menu PNG')
    check(seen==set(range(len(META))),'Missing a row variant')


def verify(root,control,trial):
    pair=[root/k for k in ('control','trial')]
    check(apply(control)==trial,'Unexpected command overlay')
    for p,cart,digest0 in zip(pair,(control,trial),MANIFEST):
        check((p/'sha256.txt').read_text().strip()==r.sha(cart),'Different command image')
        check(digest(p)==digest0,'Changed campaign evidence at '+str(p))
    ram=_logs(pair)
    _pictures(pair)
    return dict(titles=len({v[4]for v in META}),rows=len(META),menus=len(WINDOWS),
                visible=len(VISIBLE),video=len(STEPS),field=24851,memory=ram,frames=76480)


def gallery(root):
    """Export paired full-size emulator frames to one portable HTML file."""
    from base64 import b64encode
    from html import escape
    from tempfile import TemporaryDirectory
    tags=('Before','English commands')
    page="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne palace · Battle commands</title>
<style>
body{background:#10222e;color:#e8f1ec;margin:2em auto;padding:0 1em;max-width:1080px;font:17px/1.5 system-ui}
h1,h2{color:#ffdc9b;line-height:1.2}h2{margin:2em 0 .2em}p{max-width:75ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}
figcaption{color:#83dbce;padding:.4em 0;font-weight:650}
img{width:100%;height:auto;image-rendering:pixelated;border:1px solid #36505e}
footer{margin-top:2rem;color:#b3ccd2;font-size:90%}
@media(max-width:670px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><h1>Battle commands in Loanne palace</h1>
<p>These paired Snes9x frames follow the same controller inputs in the throne room.
Ten Steam titles appear in the existing command boxes. The cursor, hit points and background stay in place.</p>"""
    shots={}
    hashes=[]
    with TemporaryDirectory()as tmp:
        from pathlib import Path
        png=Path(tmp)/'frame.png'
        for side in ('control','trial'):
            path=root/side
            hashes.append((path/'sha256.txt').read_text().strip()[:12])
            for t,raw in q.n.z.stream(path/'screens.z',114688,STEPS):
                if t not in EXAMPLES:
                    continue
                q.n.z.gate.a.CORE.png(png,raw,256,224,512,2)
                shots.setdefault(t,[]).append(b64encode(png.read_bytes()).decode())
    for t,title in EXAMPLES.items():
        labels=' · '.join(META[i][4]for i in VISIBLE[t])
        page+=f'<h2>{escape(title)}</h2><p>{escape(labels)}</p><section>'
        for tag,raw in zip(tags,shots[t]):
            page+=f'<figure><figcaption>{tag} · frame {t:,}</figcaption>'
            page+=f'<img alt="{tag}, {escape(title)}" src="data:image/png;base64,{raw}"></figure>'
        page+='</section>'
    page+=f"""<footer>Controller replay · Snes9x 1.63 · {hashes[0]} → {hashes[1]}<br>
The check covers 15 menu openings and 403 frames with changed lettering.
Earlier fights outside the throne room retain their existing text.</footer></html>"""
    result=root/'index.html'
    result.write_text(page)
    return result
