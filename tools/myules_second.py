"""Tatyana's second encounter and all eight player replies at Myules."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

from . import myules_chase as chase
from .remaster import check

g,a,p,r=chase.g,chase.a,chase.p,chase.r
ROOT=r.WORK/"myules-second"
SOURCE=chase.SOURCE
PARENT=g.JOINED
START=0x535a00
LINES=(17833,18027,18039,18051,18054,18061,18064)
CATCH="But I caught you!"
ACTORS=("Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Katarina","Monika")
REPLIES=(("Kid, find somewhere else","to play."),
         ("I really can't spare","any time for you."),
         ("I don't have time","to play with you."),
         ("I don't do playtime, kid.",),
         ("I'm sorry. I don't","have time to play."),
         ("Why don't you go find a","puddle to jump in."),
         ("Please, I don't","have time to play."),
         ("I'm afraid I don't","have time to play."))
EVENT=(0x8d8,0x8d9,0x8da,0x8db,0x8d6,0x8d7,0x8d7,0x8d6)
NATIVE={0x8ce:(0x3c4fdd,0x3c5004),0x8d6:(0x3c514e,0x3c5178),0x8d7:(0x3c5178,0x3c518a),
        0x8d8:(0x3c518a,0x3c5194),0x8d9:(0x3c5194,0x3c51ac),0x8da:(0x3c51ac,0x3c51be),
        0x8db:(0x3c51be,0x3c51d1)}


def source():
    b=r.rom_bytes()
    check(r.sha(b[0x3c4fdd:0x3c5004]+b[0x3c514e:0x3c51d1])==
          "19ccb7a6e8c52f4687f24a4a87b73b81c5229763d0778e2326c0afa45ff9006f","Wrong original")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT line,label,ja_cells,en_cells FROM messages WHERE "
                        "line IN (17833,18027,18039,18051,18054,18061,18064) ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check(tuple(n for n,_,_,_ in rows)==LINES and [v for _,v,_,_ in rows]==
          ["tatj001"]+[f"tatjm1{i}"for i in range(6)],"Wrong dialogue labels")
    rev["べ"]=b"\xdd"
    def pack(cells):
        return b"".join(a.sfc.control(c)or rev[c]for c in a.sfc.symbols(cells))
    for i,(_,_,j,e)in enumerate(rows):
        jp,en=json.loads(j),json.loads(e)
        if not i:
            check(pack(jp)==b[0x3c4fe3:0x3c4ff3]and en==[CATCH,"*pause","",""],"Changed chase")
            continue
        for actor in ((4,7),(5,6),(0,),(1,),(2,),(3,))[i-1]:
            def part(cells):
                if i>2:
                    return [s for s in cells if s]
                name={4:"sarah",7:"monica",5:"ellen",6:"catalina"}[actor]
                return cells[cells.index("*"+name)+1:cells.index("*end"+name)]
            lo,hi=NATIVE[EVENT[actor]]
            if i==1:
                lo+=25
            check(pack(part(jp))==b[lo:hi]and part(en)==[" ".join(REPLIES[actor])],"Wrong "+ACTORS[actor])
    return b


def compile_event(base):
    b=source()
    check(base[START:0x535cc0]==base[0x135a00:0x135cc0]==b[0x135a00:0x135cc0] and
          r.sha(base[START:0x535cc0])=="69741bafe6bb98ff4f4ee34a291ad0e90b12ffcb7fdf50bae52cd7563e904388"
          and not any(base[0x540b40:0x540b98]),"Occupied second encounter")
    bits=p.x.markers(base)
    check(len(bits)==1832,"Wrong parent markers")
    def words(lines,steps):
        parts=[]
        for i,text in enumerate(lines):
            n=(a.batch.width(text)+15)//16
            check(n<=9,"Row overflow")
            if i and a.batch.width(lines[i-1])<=128:
                parts.append(b"\x24")
            parts.extend(a.cartridge.encode_blocks(text,n,a.batch.FONT,limit=14))
        return parts+[bytes.fromhex("4e0150")]*(steps-len(parts))
    def split(actor,left,right):
        length=sum(map(len,left))
        return [bytes([0x33,0xa9,actor*17,0x4e,length+2]),*left,bytes([0x4e,sum(map(len,right))]),*right]
    bodies=[words(row,n)for row,n in zip(REPLIES,(9,22,17,17,15,15,15,15))]
    scripts={0x8ce:[b[0x3c4fdd:0x3c4fe3],*words((CATCH,),15),b[0x3c4ff2:0x3c5004]],
             0x8d6:[b[0x3c514e:0x3c5167],*split(7,bodies[4],bodies[7])],
             0x8d7:split(6,bodies[5],bodies[6]),
             **{EVENT[i]:bodies[i]for i in range(4)}}
    script=bytearray()
    events={}
    marks=[]
    for n,parts in scripts.items():
        lo,hi=NATIVE[n]
        slot=g.f.TABLE+5*n
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==b[lo:hi],"Wrong chase slot")
        start=START+len(script)
        for block in parts:
            if 0x50<=block[0]<=0x5f:
                marks.append(START+len(script))
            script.extend(block)
        events[n]=(start,START+len(script))
        script.append(0)
    check(START+len(script)<=0x535cc0,"Chase overflow")
    return dict(script=bytes(script),events=events,bits=sorted(bits+marks),marks=marks)


def build(base):
    check(r.sha(base)==PARENT,"Expected Dogwood gate")
    info=compile_event(base)
    out=bytearray(base)
    out[START:START+len(info["script"])]=info["script"]
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for pc in info["marks"]:
        i,bit=divmod(pc-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="baa7c3f37736669ee085c6711457e96a523caa92e5aad9af9c6ddd1355214431"
AREAS=((g.f.TABLE+5*0x8ce,g.f.TABLE+5*0x8cf),(g.f.TABLE+5*0x8d6,g.f.TABLE+5*0x8dc),
       (START,0x535c96),(0x540b40,0x540b8f))
PULSES=range(19925,19936)
ENTRY=19812
SHOTS={19100:"map",19576:"steps",19668:"first",19776:"response",19882:"again",
       19994:"reply",20130:"done",20220:"third"}


def keys(tick,old):
    if tick<=ENTRY:
        return chase.keys(tick,old)
    if 19910<=tick<19913 or 20050<=tick<20053:
        return a.CORE.A
    return None


def worker(digest,mode="cold",checkpoint=None):
    lib=a.library()
    run=a.CORE.run
    shift=ENTRY if checkpoint else 0
    actor=int(mode) if checkpoint and not mode.startswith("tap")else 0
    pulse=int(mode[3:])if mode.startswith("tap")else None
    def buttons(tick,old):
        if pulse and tick>19914:
            return a.CORE.A if tick==pulse else None
        return keys(tick,old)
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            tick=frame+shift
            if tick==ENTRY+1:
                if checkpoint:
                    data=Path(checkpoint).read_bytes()
                    check(lib.retro_unserialize(data,len(data)),"Wrong chase checkpoint")
                else:
                    data=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(data,len(data)),"Missing checkpoint")
                    Path("entry.bin").write_bytes(data.raw)
            if tick in (19814,19965):
                ram=lib.retro_get_memory_data(2)
                val=ctypes.string_at(ram+0xf4be,1)[0]
                check(val&15==(6 if tick==19814 or not checkpoint else actor),"Wrong speaker")
                if checkpoint:
                    ctypes.memmove(ram+0xf4be,bytes([(val&240)|(actor if tick==19814 else 6)]),1)
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    photos={20000:"end"}if pulse else SHOTS
    with patch.object(p,"keys",buttons),patch.object(p,"KATARINA",{i-shift:v for i,v in photos.items()if i>shift}),\
         patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,mode="cold",checkpoint=None):
    g.h._capture(folder,image,r.sha(image),str(mode),*([str(checkpoint.resolve())]if checkpoint else []),
                 module="tools.myules_second")


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Wrong second encounter pair")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    def side(path,data):
        capture(path/"cold",data)
        checkpoint=path/"cold/entry.bin"
        for mode in (*range(8),*(f"tap{i}"for i in PULSES)):
            capture(path/str(mode),data,mode,checkpoint)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,root/"base",base),pool.submit(side,root/"edit",image),
              pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()


CHECKPOINT="c508a3494ea402674833ac23378e63cca6641c9ca5bfb251a2264e89e8817739"
WAITS=(19926,19939,19935,19936,19936,19932,19932,19936)
RANGES=((55,67),(67,80),(80,92),(92,100),(6,18),(30,44),(44,55),(18,30))


def read(folder,digest,mode):
    origin=0 if mode=="cold"else ENTRY
    pulse=int(mode[3:])if mode.startswith("tap")else None
    photos={20000:"end"}if pulse else SHOTS
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x"and
          core["route"]=="field-katarina"and core["frames"]==max(photos)-origin and
          core["captures"]=={str(t-origin):v for t,v in photos.items()if t>origin},"Wrong chase recording")
    def press(tick):
        if pulse and tick>19914:
            return a.CORE.A if tick==pulse else None
        return keys(tick,a.CORE.button)
    rows=[line.split()for line in (folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==core["frames"]and all(len(v)==15 and int(v[0])==i and v[14]==str(press(i+1))
          for i,v in enumerate(rows,origin)),"Changed input")
    return rows


def ink(folder,role):
    from . import grant_check,latin
    girl={(56+i,143+j)for i,j in latin.compose(CATCH,a.batch.FONT)[0]}
    both=girl|{(48+i,39+16*n+j)for n,line in enumerate(REPLIES[role])
               for i,j in latin.compose(line,a.batch.FONT)[0]}
    for key,expected in (("again",girl),("reply",both)):
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(folder/(key+".png")))if v}
        check(actual==expected,"Wrong second encounter ink "+str(folder/key))
    return len(both)


def compare(left,right,role,info,pulse=None):
    origin=int(left[0][0])
    check(len(left)==len(right)and left[:19814-origin]==right[:19814-origin]and
          all(u[:5]==v[:5]and u[9:11]==v[9:11]and u[13:]==v[13:]for u,v in zip(left,right)),
          "Changed input, event, position or RNG")
    # In the three pulse cases where only Japanese can advance, state AC
    # has already been incremented in that language. Other schedules must
    # preserve all flags and party bytes on each sample.
    if pulse not in (19929,19930,19931):
        check(all(u[11]==v[11]and u[7]==v[7]for u,v in zip(left,right)),"Changed party or activity")
    else:
        check(all(u[11]==v[11]for u,v in zip(left[:pulse+10-origin],right[:pulse+10-origin])),
              "Party changed before dismissal")
    waited=[]
    for rows,trial in ((left,False),(right,True)):
        def at(t):
            return rows[t-origin]
        def hold(pc,lo,hi):
            check([int(v[0])for v in rows if int(v[5],16)==pc]==list(range(lo,hi+1)),"Wrong pause")
        event=EVENT[role]
        limits=info["events"]if trial else {n:(lo+0xc00000,hi+0xc00000)for n,(lo,hi)in NATIVE.items()}
        lo,hi=limits[0x8ce]
        check(at(19814)[1:6]==["8CE","05F","328","328",f"{lo:06X}"],"Wrong second encounter")
        hold(hi-18,19833,19910)
        start=WAITS[role]+(3 if trial and role==0 else 0)
        waited.append(start)
        final=int(at(start-1)[5],16)
        if trial and final<limits[event][1]:
            # Ending on a skip executes it and returns in the same tick.
            offset=final-START
            check(info["script"][offset]==0x4e,"Missing terminal skip")
            final+=2+info["script"][offset+1]
        check(at(19914)[1]=="8D6"and int(at(19914)[5],16)==limits[0x8d6][0]and
              int(at(start-1)[1],16)==event and final==limits[event][1] and
              all(int(v[1],16)in (0x8d6,event)and v[8]=="1"and
                  limits[int(v[1],16)][0]<=int(v[5],16)<=limits[int(v[1],16)][1]and
                  int(v[6],16)==limits[int(v[1],16)][1]&65535 for v in rows[19914-origin:start-origin]),
              "Wrong nested actor")
        end=20050 if pulse is None else(pulse if pulse>=start+3 else 19999)
        hold(hi-14,start,end)
        check(all(v[8]=="0"for v in rows[start-origin:]),"Unreturned speaker")
        if pulse is None:
            check(at(20060)[7]=="0"and at(20135)[1]=="8BE"and int(at(20138)[5],16)==lo and
                  at(20139)[1:6]==["8CF","05F","328","328","FC5004"]and at(20219)[5]=="FC501D",
                  "Wrong third encounter")
        else:
            check(all(int(v[7])==(int(v[0])<end+10) for v in rows[start-origin:]),"Changed single press")
    marks=info["marks"]
    i,j=RANGES[role]
    seen=[int(v[5],16)for v in right[19814-origin:]if int(v[5],16)in marks]
    check(seen==[marks[0]]*2+marks[:6]+marks[i:j],"Changed actor lettering")
    return dict(actor=ACTORS[role],field=len(left),waits=waited,event=f"{EVENT[role]:03X}",markers=len(seen)-2)


def verify(root=ROOT/"evidence"):
    base=SOURCE.read_bytes()
    info=compile_event(base)
    image=build(base)
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong isolated image")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    records={}
    pulses={}
    for mode in ("cold",*map(str,range(8)),*(f"tap{i}"for i in PULSES)):
        before,after=root/"base"/mode,root/"edit"/mode
        left,right=read(before,PARENT,mode),read(after,SHA,mode)
        if mode=="cold":
            entry=left[ENTRY]
            check(r.sha((before/"entry.bin").read_bytes())==r.sha((after/"entry.bin").read_bytes())==CHECKPOINT and
                  (before/"field.tsv").read_text().splitlines()[:18940]==
                  (g.JOINED_ROOT/"Katarina-trial/field.tsv").read_text().splitlines(),"Wrong cold route")
        else:
            check(left[0]==right[0]==entry,"Wrong actor checkpoint")
        if mode.startswith("tap"):
            tick=int(mode[3:])
            compare(left,right,0,info,tick)
            pulses[str(tick)]=[v[-1][7]=="0"for v in (left,right)]
            if tick>=19932:
                check((before/"end.png").read_bytes()==(after/"end.png").read_bytes(),"Changed exit")
            continue
        role=6 if mode=="cold"else int(mode)
        data=compare(left,right,role,info)
        data["ink"]=ink(after,role)
        for t,key in SHOTS.items():
            if (mode=="cold"or t>ENTRY)and key not in ("again","reply"):
                check((before/(key+".png")).read_bytes()==(after/(key+".png")).read_bytes(),"Changed "+key)
        records[mode]=data
    return dict(parent=PARENT,sha256=SHA,steam=list(LINES),routing=routing,records=records,pulses=pulses)


def gallery(root,result):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · Tatyana catches up</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#121c23;color:#f4f0e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.4em 0}h2{margin-top:1.5em}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}nav{display:flex;gap:1.2em;flex-wrap:wrap}</style>
<small>MYULES · SECOND ENCOUNTER · SEPARATE EXPERIMENT</small>
<h1>Tatyana catches up</h1><p>Katarina heads down the steps from the tavern. When the girl catches her again, Katarina says she has no time to play. This isolated comparison changes only the second conversation.</p>
<nav><a href="#cast">All eight replies</a><a href="#input">Julian’s timing</a><a href="results.json">Measurements</a></nav>
<h2>Controller only · Katarina</h2>''']
    def shot(side,route,key,caption):
        data=b64encode((root/side/route/(key+".png")).read_bytes()).decode()
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    def pair(route,key,label):
        page.append("<section>")
        shot("base",route,key,"Japanese · "+str(next(n for n,k in SHOTS.items()if k==key)))
        shot("edit",route,key,"Steam · "+label)
        page.append("</section>")
    pair("cold","again","17833")
    pair("cold","reply","18039 · Katarina")
    page.append('<p>The same input dismisses both windows. The next encounter begins automatically and stays in Japanese here.</p><section>')
    shot("edit","cold","done","After the second encounter")
    shot("edit","cold","third","Third encounter · 8CF")
    page.append('''</section><h2 id="cast">All eight replies · Assisted</h2>
<p>These Snes9x replays start just before the second conversation. They change the speaker flag temporarily. The sprite on the map remains Katarina. Steam gives Sarah and Monika different replies, and does the same for Ellen and Katarina.</p>''')
    for i,name in enumerate(ACTORS):
        page.append(f'<h3>{name}</h3>')
        pair(str(i),"reply",name+" · "+result["records"][str(i)]["event"])
    page.append('''<h2 id="input">Julian’s timing</h2><p>Seven answers wait on the same frame as Japanese. Julian needs three more frames to finish his sentence. A single A press first works at 19,929 in Japanese and 19,932 in English. Both versions take the scheduled press at 20,050 and reach the third encounter at 20,139.</p>''')
    return "".join(page)+"<code>"+result["sha256"]+"</code></html>"


def write(root=ROOT/"evidence"):
    result=verify(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,result))
    return result


if __name__=="__main__":
    worker(*sys.argv[1:])
