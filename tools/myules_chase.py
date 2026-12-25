"""Tatyana's first contact on the way down from Myules pub."""
import ctypes
import json
from pathlib import Path
import sqlite3
import sys
from contextlib import closing
from unittest.mock import patch

from . import loanne_gate as g
from .remaster import check

a,p,r=g.a,g.p,g.r
ROOT=r.WORK/"myules-chase/matched"
SOURCE=g.JOINED_ROOT/"test.sfc"
START=0x535900
LINES=(17355,17995,18004,18008)
WORDS=("Got you!","Eeep!","Wait! What?","What's with you, kid?","Who is this child?")
BANDS=((0x8be,0x3c47ab,0x3c47d7),(0x8d3,0x3c5126,0x3c5138),
       (0x8d4,0x3c5138,0x3c5143),(0x8d5,0x3c5143,0x3c514e))


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute('SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN (17355,17995,18004,18008) ORDER BY line').fetchall()
        reverse=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
    check(tuple(row[0] for row in rows)==LINES and [row[1]for row in rows]==['tatj000','tatjm00','tatjm01','tatjm02'],'Changed chase records')
    b=r.rom_bytes()
    check(r.sha(b[0x3c47ab:0x3c47d7]+b[0x3c5126:0x3c514e])=='1353bc802f48b7617836cf8a8bd8552b134c699eb7eb5b1dea4515146d944c83','Changed native branches')
    was=[b[0x3c47be:0x3c47c6],b[0x3c5130:0x3c5138],b[0x3c5138:0x3c5143],b[0x3c5143:0x3c514e]]
    for i,(_,_,ja,en)in enumerate(rows):
        ja,en=json.loads(ja),json.loads(en)
        def pack(cells):
            return b''.join(a.sfc.control(c)or reverse[c]for c in a.sfc.symbols(cells))
        if i==0:
            check(ja[0]=='*newline' and ja[-1]=='*pause' and en==['*newline',WORDS[0],'*pause'] and pack(ja[1:-1])==was[0],'Changed first line')
        elif i==2:
            check(pack(ja)==was[i] and en==[WORDS[2]],'Changed male reply')
        else:
            pair=('sarah','monica')if i==1 else ('ellen','catalina')
            for j,name in enumerate(pair):
                def actor(cells):
                    return cells[cells.index('*'+name)+1:cells.index('*end'+name)]
                check(pack(actor(ja))==was[i] and actor(en)==[WORDS[i+(j if i==3 else 0)]],'Wrong speaker '+name)
    return b


def compile_event(base):
    b=source()
    check(base[START:0x536000]==base[0x135900:0x136000]==b[0x135900:0x136000] and
          r.sha(base[START:0x536000])=='a653dd4929cd3a9837d07c209b4c6eabb44a16b51a9abe24ff30d29970d3d04c'
          and not any(base[0x540b20:0x540c00]),'Occupied chase storage')
    def blocks(i):
        w=a.batch.width(WORDS[i])
        check(w<=128,'Chase line overflow')
        return list(a.cartridge.encode_blocks(WORDS[i],(w+15)//16,a.batch.FONT,limit=14))
    def pad(parts,n):
        check(len(parts)<=n,'Too many dispatches')
        return parts+[bytes.fromhex('4e0150')]*(n-len(parts))
    def size(parts):
        return sum(map(len,parts))
    # The original combines Ellen and Katarina under 8D5. A9=6 skips
    # Ellen’s reply, while the other exit skips Katarina’s. The two
    # paths have the same number of interpreter steps as the original.
    ellen=pad(blocks(3),9)
    kat=pad(blocks(4),9)
    # Keep the three native blank cells outside the Latin dispatch list.
    opening=b[0x3c47ab:0x3c47be]+bytes([0x50])*3
    scenes=[
        [opening,*pad(blocks(0),5),b[0x3c47c6:0x3c47d7]],
        [b[0x3c5126:0x3c5130],*pad(blocks(1),9)],
        pad(blocks(2),11),
        [bytes.fromhex('33a9664e')+bytes([size(ellen)+2]),*ellen,bytes([0x4e,size(kat)]),*kat]]
    marks=[]; slots={}; script=bytearray()
    for (n,lo,hi),parts in zip(BANDS,scenes):
        addr=g.f.TABLE+5*n
        check(base[addr:addr+5]==bytes(5) and b[lo:hi]==base[lo:hi],'Changed chase event')
        start=START+len(script)
        for block in parts:
            if 0x50<=block[0]<=0x5f:
                marks.append(START+len(script))
            script.extend(block)
        slots[n]=(start,START+len(script))
        script.append(0)
    check(START+len(script)<=0x535a00,'Chase overflow')
    return dict(events=slots,script=bytes(script),marks=marks,bits=sorted(p.x.markers(base)+marks))


def build(base):
    check(r.sha(base)==g.JOINED,'Expected Dogwood')
    info=compile_event(base)
    out=bytearray(base)
    out[START:START+len(info['script'])]=info['script']
    for n,(lo,hi)in info['events'].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+5*n,lo&65535,0x53,hi&65535)
    for pc in info['marks']:
        i,bit=divmod(pc-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


PATH=((19070,13,a.CORE.LEFT),(19110,3,a.CORE.A),(19304,67,a.CORE.LEFT),(19371,112,a.CORE.DOWN),
      (19490,80,a.CORE.LEFT),(19570,106,a.CORE.DOWN),(19780,3,a.CORE.A),(19810,3,a.CORE.A))
SHOTS={19100:'map',19300:'pub',19576:'steps',19668:'girl',19776:'wait',19865:'again'}


def keys(t,old):
    if t<=18940:
        return g.q.keys(t,old)
    return next((button for start,length,button in PATH if start<=t<start+length),None)


def worker(digest,mode='cold',state=None):
    lib=a.library()
    run=a.CORE.run
    shift=19640 if state else 0
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            t=frame+shift
            if t==19641:
                if state:
                    data=Path(state).read_bytes()
                    check(lib.retro_unserialize(data,len(data)),'State failed')
                else:
                    data=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(data,len(data)),'Serialize failed')
                    Path('entry.bin').write_bytes(data.raw)
            if t==19668:
                ram=lib.retro_get_memory_data(2)
                val=ctypes.string_at(ram+0xf4be,1)[0]
                Path('actor.json').write_text(json.dumps(val))
                if mode!='cold':
                    ctypes.memmove(ram+0xf4be,bytes([(val&240)|int(mode)]),1)
            if t==19683 and mode!='cold':
                ram=lib.retro_get_memory_data(2)
                ctypes.memmove(ram+0xf4be,bytes([json.loads(Path('actor.json').read_text())]),1)
            return button(t,hero)
        with patch.object(a.CORE,'button',step):
            run(*args,**kwargs)
    frames={t-shift:k for t,k in SHOTS.items() if t>shift}
    with patch.object(p,'keys',keys),patch.object(p,'KATARINA',frames),patch.object(a.CORE,'run',record):
        p.cold(digest)


def capture(path,image,mode='cold'):
    args=[] if mode=='cold' else [str(mode),str((path.parent/'cold/entry.bin').resolve())]
    g.h._capture(path,image,r.sha(image),*args,module='tools.myules_chase')


SHA='655f543c798b9ae2eb9166e232ff9d2838a57c83b85e6593ce4543a5a02c6b71'
AREAS=tuple((g.f.TABLE+5*n,g.f.TABLE+5*n+5) for n,_,_ in BANDS)+(
    (START,0x5359e1),(0x540b20,0x540b3c))
MODES=('cold','0','1','2','3','4','5','7')
CHECKPOINT='5602e8822e8ee47017d4aaf2194b25e1d076233451e9534e71c5c656e9f417e8'
REPLIES=(2,2,2,2,1,3,4,1)


def record(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    def route(side,data):
        for mode in MODES:
            capture(root/side/mode,data,mode)
    with ThreadPoolExecutor(3) as pool:
        tasks=[pool.submit(route,'control',base),pool.submit(route,'trial',image),
               pool.submit(p.probes,root/'routing',image)]
        for task in tasks:
            task.result()


def read(folder,digest,mode):
    origin=0 if mode=='cold' else 19640
    core=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==digest and core['core']=='Snes9x'
          and core['route']=='field-katarina' and core['frames']==max(SHOTS)-origin
          and core['captures']=={str(k-origin):v for k,v in SHOTS.items() if k>origin}
          and json.loads((folder/'actor.json').read_text())==6,'Wrong chase recording')
    rows=[line.split() for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==core['frames'] and all(len(v)==15 and int(v[0])==i
          and v[14]==str(keys(i+1,a.CORE.button)) for i,v in enumerate(rows,origin)),
          'Wrong chase input')
    return rows


def ink(folder,reply):
    from . import grant_check,latin
    def points(i,x,y):
        return {(x+dx,y+dy)for dx,dy in latin.compose(WORDS[i],a.batch.FONT)[0]}
    first=points(0,104,159)
    both=first|points(reply,48,39)
    for key,mask in (('girl',first),('wait',both)):
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(folder/(key+'.png'))) if v}
        check(actual==mask,'Wrong chase lettering at '+str(folder/key))
    return len(both)


def compare(left,right,role,info):
    from itertools import groupby
    origin=int(left[0][0])
    check(len(left)==len(right) and left[:19651-origin]==right[:19651-origin] and
          all(x[:5]==y[:5] and x[7:12]==y[7:12] and x[13:]==y[13:] for x,y in zip(left,right)),
          'Changed input, party, location, progress, call depth or RNG')
    check(all(x[:12]==y[:12] for x,y in zip(left[19814-origin:],right[19814-origin:])),
          'Changed second contact')
    reply=REPLIES[role]
    event=(0,0x8d3,0x8d4,0x8d5,0x8d5)[reply]
    start=(0,19680,19681,19682,19682)[reply]
    for rows,wait in ((left,'FC47C9'),(right,'53592C')):
        def at(t):
            return rows[t-origin]
        check(at(19651)[1:5]==['8BE','05F','328','328'] and at(19669)[1]=='8D3'
              and int(at(19671)[1],16)==event and at(19790)[7:9]==['0','0']
              and at(19814)[1:6]==['8CE','05F','328','328','FC4FDD'],'Wrong chase continuation')
        check([int(v[0]) for v in rows if v[5]==wait]==list(range(start,19781)),
              'Changed pause or dismissal')
    marks=info['marks']
    lo,hi=((0,0),(3,5),(5,9),(9,16),(16,22))[reply]
    seen=[pc for pc,_ in groupby(int(v[5],16) for v in right[19651-origin:]) if pc in marks]
    check(seen==marks[:3]+marks[lo:hi],'Wrong speaker or lettering order')
    return dict(frames=len(left),wait=start,reply=WORDS[reply],markers=len(seen))


def verify(root=ROOT):
    base=SOURCE.read_bytes()
    image=build(base)
    info=compile_event(base)
    check(r.sha(image)==SHA,'Wrong trial')
    with patch.object(p,'compile_event',return_value=info):
        routing=p.verify_probes(root/'routing',base,image)
    records={}
    for mode in MODES:
        old,new=root/'control'/mode,root/'trial'/mode
        left,right=read(old,g.JOINED,mode),read(new,SHA,mode)
        role=6 if mode=='cold' else int(mode)
        if mode=='cold':
            entry=left[19640]
            check(r.sha((old/'entry.bin').read_bytes())==r.sha((new/'entry.bin').read_bytes())==CHECKPOINT
                  and (old/'field.tsv').read_text().splitlines()[:18940]==
                  (g.JOINED_ROOT/'Katarina-trial/field.tsv').read_text().splitlines(),'Changed Dogwood approach')
        else:
            check(left[0]==right[0]==entry,'Wrong chase checkpoint')
        data=compare(left,right,role,info)
        data['ink']=ink(new,REPLIES[role])
        for shot in (('map','pub','steps','again') if mode=='cold' else ('again',)):
            check((old/(shot+'.png')).read_bytes()==(new/(shot+'.png')).read_bytes(),'Changed '+shot)
        records[mode]=data
    return dict(sha256=SHA,parent=g.JOINED,steam=list(LINES),routing=routing,records=records)


def write(root=ROOT):
    from html import escape
    report=verify(root)
    rows=[]
    for mode,title in (('cold','Katarina · from power on'),('5','Ellen · assisted'),
                       ('4','Sarah and Monika · assisted'),('0','The four male leads · assisted')):
        details=report['records'][mode]
        rows.append(f'<section><h2>{title}</h2><p>{escape(details["reply"])} &nbsp; · &nbsp; Both versions wait at frame {details["wait"]:,}.</p>')
        for side,label in (('control','Dogwood'),('trial','English trial')):
            src=f'{side}/{mode}/wait.png'
            rows.append(f'<figure><figcaption>{label}</figcaption><a href="{src}"><img src="{src}" alt="{title} in {label}"></a></figure>')
        rows.append('</section>')
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · Tatyana catches up</title>
<style>body{background:#142329;color:#fff9ec;max-width:1050px;margin:auto;padding:4%;font:17px/1.55 system-ui}
h1{font:normal 2.4em Georgia}h2{margin-bottom:0}a,figcaption{color:#99e2cc}
section{border-top:1px solid #49616c;margin:2em 0}figure{display:inline-block;margin:0 1% 0 0;width:49%}
img{width:100%;image-rendering:pixelated}figcaption{margin:0 0 .5em}@media(max-width:680px){figure{width:100%}}</style>
<main><p>MYULES &nbsp; / &nbsp; FIRST CONTACT &nbsp; / &nbsp; PRIVATE TRIAL</p>
<h1>“Got you!”</h1><p>On the <a href="trial/cold/steps.png">stairs below the pub</a>, Tatyana catches Katarina.
Ellen shares her Japanese reply. Steam gives the two women different lines.</p>
<p>Only the first pair shows a full controller run. For seven additional checks, the test temporarily changed
the speaker flag. The sprite stays Katarina. One example illustrates each distinct reply.</p>'''
        +''.join(rows)+'''<p>Both versions close the first exchange on frame 19,790.
The <a href="trial/cold/again.png">next exchange</a> is still Japanese here.</p>
<p><a href="results.json">All eight tests</a> · <a href="../../loanne-west/evidence/index.html">Inside the pub</a></p></main></html>''')
    return report


if __name__=='__main__':
    worker(*sys.argv[1:])
