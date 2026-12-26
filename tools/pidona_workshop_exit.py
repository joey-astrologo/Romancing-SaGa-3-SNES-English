"""Separate automatic 50A reply after declining to help Nora."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_workshop_check as q
from .remaster import check

u,w=q.u,q.w
r,f,h=w.r,w.f,w.h
ROOT=w.ROOT/'exit'
START,END=0x55bc38,0x55bcf8
TABLE=w.k.TABLE+(START-w.k.FIRST)//8
TIMES={'native':None,'quick':0x20,'read':0x70}
LINE="Some things are greater than one man or woman, Cain."


def event(base,delay=0x70):
    check(delay in (0x20,0x70),'Unexpected delay')
    native=base[0x3b5c2f:0x3b5c55]
    check(native==r.rom_bytes()[0x3b5c2f:0x3b5c55]and
          r.sha(native)=='7c9f9e1fd95bcfaf273e40fbaa0e9a93b1afb6fa737dc73b500fafd932b118a7',
          'Changed departure')
    check(base[START:END]==base[START-0x400000:END-0x400000]and
          r.sha(base[START:END])=='c66a1be8c297473264c195c70e997a5bf27363b03455159f4a1030b05e9a7a48'and
          not any(base[TABLE:TABLE+24])and not any(base[f.slot(0x50a):f.slot(0x50a)+5]),'Space occupied')
    for i in range(3072):
        lo,bank,hi=f.event_direct.SLOT.unpack_from(base,f.slot(i))
        check(bank!=0x55 or hi<START%65536 or lo>=END%65536,'Event overlaps reply')
    for image in (base,r.rom_bytes()):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x55))',image,re.S):
            check(not START<=int.from_bytes(m[1],'little')<END,'Referenced space')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        jp,en=db.execute('SELECT ja_cells,en_cells FROM messages WHERE line=64356').fetchone()
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
    rev['構']=h('214b')
    check(native[3:14]==b''.join(rev[z]for z in json.loads(jp)[0])and
          json.loads(en)==[LINE]and native[14:16]==h('2b20'),'Changed Steam reply')
    rows=f.wrap(LINE)
    raw=b'$'.join(h(f.batch.pack(row,9)['encoded'])for row in rows)
    script=native[:3]+raw+bytes([0x2b,delay])+native[16:]
    limit=START+len(script)
    marks=[START+3+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw)]
    bits=bytearray((len(script)+7)//8)
    for pc in marks:
        bits[(pc-START)//8]|=1<<(pc%8)
    check(limit<END,'Reply too long')
    slot=f.event_direct.SLOT.pack(START&65535,0x55,limit&65535)
    return dict(rows=rows,marks=marks,events={0x50a:(START,limit)},wait=limit-22,
                edits=[(START,script),(f.slot(0x50a),slot),(TABLE,bytes(bits))])


def build(base,delay=0x70):
    return f.yew.join(base,base,event(base,delay)['edits'])


def inputs(hold=False):
    lo,keys,_=u.inputs('decline')
    if hold:
        keys=keys[:31285]+b'\x08'*44+keys[31329:]
    return lo,keys


def record(folder,base,key,hold=False,root=u.ROOT):
    cart=base if key=='native'else build(base,TIMES[key])
    lo,tape=inputs(hold)
    shots=[31228,31300,31379,31435,31560,31700]
    u.c.capture(folder,cart,tape,shots,ram=shots,state=root/'trial'/f's{lo}.bin')


MOVIE=range(31230,31691)
SHOTS=(31228,31300,31379,31435,31560,31700)


def movie(folder,cart):
    lo,tape=inputs()
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str((u.ROOT/'trial/s31150.bin').resolve()),shots=[*SHOTS,len(tape)],checkpoints=[],
              ram=SHOTS,sha=r.sha(tape))
    u.c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                          module='tools.pidona_workshop_exit')


if __name__=='__main__':
    import ctypes
    from pathlib import Path
    import sys
    from unittest.mock import patch
    lib=u.c.road.a.library()
    seen={}
    order=[]
    class Monitor:
        tick=31150
        def __getattr__(self,k):
            return getattr(lib,k)
        def retro_set_video_refresh(self,original):
            @type(original)
            def collect(ptr,width,height,pitch):
                original(ptr,width,height,pitch)
                if ptr and self.tick in MOVIE and (width,height)==(256,224):
                    data=ctypes.string_at(ptr,pitch*height)
                    raw=b''.join(data[i*pitch:i*pitch+512]for i in range(height))
                    digest=r.sha(raw)
                    if digest not in seen:
                        seen[digest]=self.tick
                        u.c.road.core.png(Path('f'+str(self.tick)+'.png'),raw,width,height,512,2)
                    order.append((self.tick,seen[digest]))
            self.callback=collect
            lib.retro_set_video_refresh(collect)
        def retro_run(self):
            self.tick+=1
            lib.retro_run()
    with patch.object(ctypes,'CDLL',return_value=Monitor()):
        u.c.worker(*sys.argv[1:])
    check([n for n,i in order]==list(MOVIE),'Dropped departure frame')
    Path('movie.json').write_text(json.dumps([i for n,i in order]))


RELEASE={'native':31404,'quick':31415,'read':31575}
FULL={'native':(31261,31329),'quick':(31272,31340),'read':(31272,31500)}
SHA={'native':u.SHA,'quick':'ef4cc89fa7916a0197450fb641c9986cecfbc78fa099716a59b5d687dbeac751',
     'read':'bbe09b683c8c83518defe12566c6ef4b1e0ff9efbff58252d55d52d74927362d'}
BUTTONS=('down','before','late','after','hold')


def button_tape(key,case):
    lo,keys=inputs()
    t=RELEASE[key]
    start,end,button={'down':(t-20,t+44,5),'late':(t,t+1,5),'before':(t-1,t,5),
                      'after':(t+1,t+2,5),'hold':(31285,t+16,8)}[case]
    return keys[:start]+bytes([button])*(end-start)+keys[end:]


def capture(root,base):
    for key,delay in TIMES.items():
        cart=base if delay is None else build(base,delay)
        check(r.sha(cart)==SHA[key],'Different workshop source')
        record(root/key,base,key)
        record(root/(key+'A'),base,key,True)
        movie(root/'movie'/key,cart)
        release=RELEASE[key]
        for case in BUTTONS:
            shots=[release-1,release+55]
            u.c.capture(root/'buttons'/key/case,cart,button_tape(key,case),shots,
                        ram=shots,state=u.ROOT/'trial/s31150.bin')
    u.probes.record(root/'route',build(base))


def check_video(folder,key):
    from PIL import Image
    def mask(path):
        with Image.open(path)as img:
            check(img.size==(256,224)and img.format=='PNG','Wrong movie')
            return img.convert('RGB').point(lambda i:255 if i==255 else 0).convert('L').point(
                lambda i:255 if i==255 else 0).tobytes()
    expected=mask(folder/'t31300.png')
    if key!='native':
        ink={(x+48,y+135+16*i)for i,line in enumerate(f.wrap(LINE))for x,y in q.latin.compose(line,f.batch.FONT)[0]}
        check(ink=={(i%256,i//256)for i,v in enumerate(expected)if v},'Wrong reply')
    visible={int(path.stem[1:])for path in folder.glob('f*.png')if mask(path)==expected}
    order=json.loads((folder/'movie.json').read_text())
    check(len(order)==len(MOVIE)and set(order)=={int(p.stem[1:])for p in folder.glob('f*.png')},
          'Incomplete video')
    start,end=FULL[key]
    check([tick for tick,idx in zip(MOVIE,order)if idx in visible]==list(range(start,end+1))
          and end+75==RELEASE[key],'Wrong fully visible duration')
    return end-start+1


def proof(folder,cart,key='read'):
    lo,keys=inputs()
    release=RELEASE[key]
    digest=r.sha(cart)
    ref=q.kc.read(folder,digest,keys,list(SHOTS),lo)
    check(all(row[1]=='50A'and row[2:5]==['307','112','136'] and row[7]==str(int(int(row[0])<release))
              and row[9]=='560'and row[11]=='2100'for row in ref[31247-lo:]),'Changed departure')
    ram=(folder/'w32199.bin').read_bytes()
    check((ram[0xf100],ram[0xf319],ram[0xf48e])==(0,2,0x13),'Changed party')
    if key!='native':
        check(all(f'{at:06X}'in {row[5]for row in ref}for at in event_markers(cart)),
              'Unreached Nora glyph')
    return ref


def event_markers(cart):
    return [pos for pos in range(START,END)if cart[TABLE+(pos-START)//8]&(1<<(pos%8))]


def verify(root=ROOT):
    base=w.build(w.parent())
    results={}
    lo,_=inputs()
    for key,delay in TIMES.items():
        cart=base if delay is None else build(base,delay)
        check(r.sha(cart)==SHA[key],'Changed timer image')
        plain=proof(root/key,cart,key)
        other=q.kc.read(root/(key+'A'),SHA[key],inputs(True)[1],list(SHOTS),lo)
        film=root/'movie'/key
        check((root/key/'field.tsv').read_bytes()==(film/'field.tsv').read_bytes()
              and (film/'sha256.txt').read_text().strip()==SHA[key],'Wrong movie trace')
        check(all(a[:13]==b[:13]for a,b in zip(plain,other)),'Advance changed an automatic wait')
        results[key]=check_video(film,key)
        t=RELEASE[key]
        for case in BUTTONS:
            rows=q.kc.read(root/'buttons'/key/case,SHA[key],button_tape(key,case),[t-1,t+55],lo)
            check(all(a[1]==b[1]and a[7]==b[7]for a,b in zip(plain,rows)),'Action interrupted exit')
            moved=next((int(x[0])for x in rows if x[3:5]!=['112','136']),None)
            dest={'down':['104','176'],'after':['112','144']}.get(case,['112','136'])
            check(moved==(t+3 if case in ('down','after')else None)and rows[-1][3:5]==dest,
                  'Changed movement eligibility')
    old=u.probes.azalea_routes.evidence(u.ROOT/'route',u.SHA)
    actual=u.probes.azalea_routes.evidence(root/'route',SHA['read'])
    check(u.probes.expected(old,event(base))==actual,'Changed selector or marker')
    return results


def gallery(root=ROOT):
    labels=['Japanese · 69 frames','A · English · 69 frames','B · English · 229 frames']
    timelines=json.dumps([json.loads((root/'movie'/key/'movie.json').read_text())for key in TIMES])
    pictures=''.join(f'<figure><figcaption>{label}</figcaption><img src="{key}/t31300.png" alt="{label}"></figure>'
                     for key,label in zip(TIMES,labels))
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Nora’s departure</title>
<style>{q.STYLE}body{{max-width:1400px}}section{{grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr))}}
button,input{{font:inherit}}input{{width:min(100%,700px)}}button{{padding:.5em 1em}}output{{margin-left:1em}}</style>
<main><small>PIDONA WORKSHOP / 50A • AUTOMATIC DIALOGUE</small><h1>Nora leaves</h1>
<p>Katarina chooses “Stand back and watch.” These are actual Snes9x frames, without audio. All three replays start from the same choice. No button is pressed during Nora’s reply. The initial still shows the completed line.</p>
<section>{pictures}</section>
<p><button id="toggle">Play from start</button><output>Frame 31300</output><br>
<input aria-label="Frame" type="range" min="31230" max="31690" value="31300"></p>
<aside><strong>B is recommended.</strong> The 52 characters remain fully visible for 3.82 seconds at 60 frames per second. A leaves 1.15 seconds. Both keep the original automatic departure.</aside>
<p>Once the line disappears, Nora’s exit takes the same 75 ticks to hand back control. A single Down press moves Katarina if it arrives one tick after the event ends. Holding Down through that point also works. A press wholly inside the cutscene is ignored by all three versions.</p>
<script>
const series={timelines}, labels=['native','quick','read'], frames=[...document.querySelectorAll("figure img")];
const toggle=document.querySelector("button"), scale=document.querySelector("input"), out=document.querySelector("output");
let started=0,active=false,loaded=false;
const photos=series.map((row,i)=>new Map([...new Set(row)].map(k=>[k,"movie/"+labels[i]+"/f"+k+".png"])));
function show(t){{scale.value=t;out.value="Frame "+t;frames.forEach((image,i)=>image.src=photos[i].get(series[i][t-31230]))}}
function pause(){{active=false;toggle.textContent="Play from start"}}
function advance(t){{if(!active)return;const n=31230+Math.floor((t-started)*0.06);show(Math.min(31690,n));if(n<31690)requestAnimationFrame(advance);else pause()}}
toggle.onclick=async()=>{{if(active){{pause();return}}if(!loaded){{toggle.disabled=true;toggle.textContent="Loading…";
await Promise.all(photos.flatMap(seq=>[...seq.values()].map(src=>new Promise(resolve=>{{let i=new Image();i.onload=resolve;i.onerror=resolve;i.src=src}}))));
toggle.disabled=false;loaded=true}}toggle.textContent="Pause";active=true;started=performance.now();requestAnimationFrame(advance)}};
scale.oninput=()=>{{pause();show(Number(scale.value))}}
</script></main></html>'''
