"""A controller route to the Traveling Myules, including the Pidona clue."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

from . import loanne_gate as gate
from .remaster import check

a,p,r,f,h=gate.a,gate.p,gate.r,gate.f,gate.h
ROOT=r.WORK/"loanne-west"
SOURCE=gate.JOINED_ROOT/"test.sfc"
PARENT=gate.JOINED
START=0x536550
MIRROR="3e1710965020810c3e667d636e0ad2240313c907703df751c011190ce547eaea"
LINES=(58254,58257,58259,58261,58338)
GREETING=("Welcome to the","Traveling Myules.")
CHOICES=("Anything to report?","Part with ally.","Banter.")
RUMOR=("There was an unusual fella","not from here who took a boat",
       "to Pidona. That short sword he","had with him was somethin' else!")
COPIES=(0x037,0x0f4,0x49a,0x4cd,0x501,0x59c,0x5c8,0x5ed,0x664,0x6f6,0x6fb,0x711)
NATIVE={0x4cd:(0x3b48b3,0x3b48fd),0x4d1:(0x3b498a,0x3b49be)}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT line,label,ja_cells,en_cells FROM messages WHERE "
                        "line BETWEEN 58254 AND 58338 ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check(tuple(n for n,_,_,_ in rows)==LINES and [v for _,v,_,_ in rows]==["mpbmas0"]*4+["mpbkat0"],
          "Changed Myules labels")
    # FB:4996 is the second character of 立派 in the original clue.
    rev["派"]=bytes.fromhex("22b0")
    jp={n:b"".join(a.sfc.control(c)or rev[c]for c in a.sfc.symbols(json.loads(j)))for n,_,j,_ in rows}
    expected=[[" ".join(GREETING)],[CHOICES[0],"*newline"],[CHOICES[1],"*newline"],[CHOICES[2]],
              [" ".join(RUMOR),"*pause","","","",""]]
    check([json.loads(e)for _,_,_,e in rows]==expected,"Wrong Steam town wording")
    speech=jp[58254]+bytes.fromhex("282526")+b"\x26".join(jp[n]for n in LINES[1:4])
    # SFC wraps on the fourteenth cell and waits at the event limit.
    clue=jp[58338].replace(b"\x24",b"",1)
    check(clue.endswith(b"\x2c"),"Wrong Steam stop")
    b=r.rom_bytes()
    check(speech==b[0x3b48be:0x3b48e7] and
          tuple(n for n,_,lo,hi in a.sfc.event_ranges(b)if speech in b[lo:hi])==COPIES,
          "Changed duplicate pub script")
    space=a.sfc.search_space(b)
    check(list(a.sfc.occurrences(speech+b[0x3b48e7:0x3b48fd],space))==[0x3b48be] and
          list(a.sfc.occurrences(clue[:-1],space))==[0x3b4994],"Wrong original town")
    return speech,clue[:-1]


def compile_event(base):
    source()
    orig=r.rom_bytes()
    check(base[0x3b48b3:0x3b49be]==orig[0x3b48b3:0x3b49be] and
          base[f.TABLE+5*0x4cd:f.TABLE+5*0x4d2]==bytes(25),"Changed tavern branches")
    check(base[0x536426:0x536800]==base[0x136426:0x136800]==orig[0x136426:0x136800] and
          r.sha(base[0x536426:0x536800])==MIRROR and base[0x536800:0x536810]==bytes.fromhex("2b010b4a4f34044101660117204f3407"),
          "Occupied Myules space")
    bits=p.x.markers(base)
    check(len(bits)==1832 and not any(base[0x540c7e:0x540d00])and
          a.event_direct.SLOT.unpack_from(base,gate.SLOT)==(0x63c0,0x53,0x6426),"Wrong gate or bitmap")
    script=bytearray(base[0x3b48b3:0x3b48be])
    marks=[]
    def pc():
        return START+len(script)
    def add(line,limit):
        count=(a.batch.width(line)+15)//16
        check(count<limit,"Myules line overflow")
        for block in a.cartridge.encode_blocks(line,count,a.batch.FONT,limit=14):
            marks.append(pc())
            script.extend(block)
    for i,line in enumerate(GREETING):
        if i:
            script.append(0x24)
        add(line,9)
    script.extend(bytes.fromhex("282526"))
    for i,line in enumerate(CHOICES):
        if i:
            script.extend(bytes.fromhex("2426"))
        add(line,9)
    menu=pc()
    script.extend(base[0x3b48e7:0x3b48fd])
    split=pc()
    script.extend(base[0x3b498a:0x3b4994])
    for i,line in enumerate(RUMOR):
        if i:
            script.append(0x24)
        add(line,14)
    limit=pc()
    # The renderer reads one byte ahead when decoding the last block. A high
    # bit there extends the block across the event boundary. Own a terminator
    # outside the exclusive limit so the native end-of-event wait still runs.
    script.append(0)
    check(pc()<=0x536800,"Myules overflow")
    return dict(script=bytes(script),menu=menu,marks=marks,bits=sorted(bits+marks),
                events={0x4cd:(START,split),0x4d1:(split,limit)})


def build(base):
    check(r.sha(base)==PARENT,"Expected Dogwood gate")
    info=compile_event(base)
    out=bytearray(base)
    out[START:START+len(info["script"])]=info["script"]
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for pc in info["marks"]:
        idx,bit=divmod(pc-0x530000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x540000+idx]&(1<<bit),"Duplicate marker")
        out[0x540000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="5fc54fa552cbec53d26af311fb00141734a51ca5111f601e2257d290cbc4d71a"
AREAS=((f.TABLE+5*0x4cd,f.TABLE+5*0x4ce),(f.TABLE+5*0x4d1,f.TABLE+5*0x4d2),
       (START,0x5366c5),(0x540cab,0x540cd9))
ENTRY=19924
SHOTS={18845:"gate",19100:"port",19300:"town",19574:"door",19835:"inside",20075:"menu",
       20179:"rumor",20390:"after",20540:"part",20680:"alone",20935:"banter",21090:"business",21240:"done"}
STEPS=((19070,13,a.CORE.LEFT),(19110,3,a.CORE.A),(19310,165,a.CORE.LEFT),
       (19480,23,a.CORE.UP),(19510,63,a.CORE.LEFT),(19575,33,a.CORE.UP),
       (19710,170,a.CORE.UP),(19900,15,a.CORE.RIGHT),(19918,4,a.CORE.UP))


def buttons(tick,mode,old):
    if tick<=18940:
        return gate.q.keys(tick,old)
    for start,length,key in STEPS:
        if start<=tick<start+length:
            return key
    if mode=="cold":
        if 20490<=tick<20493:
            return a.CORE.DOWN
        if 20890<=tick<20893:
            return a.CORE.UP
        taps=(19930,20100,20315,20400,20550,20715,20800,20950,21150)
    elif mode=="cancel":
        if 20070<=tick<20073:
            return 0  # libretro B
        taps=(19930,20315)
    elif mode=="other":
        taps=(19930,20100,20315)
    else:
        if tick==int(mode):
            return a.CORE.A
        taps=(19930,20100)
    return a.CORE.A if any(t<=tick<t+3 for t in taps)else None


def shots(mode):
    if mode=="cold":
        return SHOTS
    if mode in ("other","cancel"):
        return {20055:"menu",20250:"alternate",20390:"end"}
    return {20390:"end"}


def worker(digest,mode,checkpoint=None):
    lib=a.library()
    run=a.CORE.run
    shift=ENTRY if checkpoint else 0
    def instrument(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            tick=frame+shift
            if not checkpoint and tick==ENTRY+1:
                data=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(data,len(data)),"Could not save bartender approach")
                Path("entry.bin").write_bytes(data.raw)
            if checkpoint and frame==1:
                data=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(data,len(data)),"Bad approach")
            if mode=="other"and tick in (20109,20110):
                ram=lib.retro_get_memory_data(2)
                flag=ram+0xf4bd
                check(ctypes.string_at(flag,1)==bytes([4 if tick==20109 else 0]) and
                      (tick==20110 or ctypes.string_at(ram+0x78,3)==bytes.fromhex("fd48fb")),"Wrong info gate")
                ctypes.memmove(flag,bytes([0 if tick==20109 else 4]),1)
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    with patch.object(p,"keys",lambda tick,old:buttons(tick,mode,old)),patch.object(a.CORE,"run",instrument),\
         patch.object(p,"KATARINA",{n-shift:k for n,k in shots(mode).items()}):
        p.cold(digest)


def capture(folder,image,mode="cold",checkpoint=None):
    h._capture(folder,image,r.sha(image),str(mode),*([str(checkpoint.resolve())]if checkpoint else []),
               module="tools.myules_pub")


PULSES=range(20146,20172)
REFERENCE="dea72dbb6064c79565b4c97294bc1e265e83f1c55e12070d2d0295061c0b7909"


def record(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==SHA,"Wrong trial pair")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    def route(side,data):
        folder=root/("Katarina-"+side)
        capture(folder,data)
        for mode in ("other","cancel",*PULSES):
            capture(root/(str(mode)+"-"+side),data,mode,folder/"entry.bin")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(route,side,data)for side,data in (("control",base),("trial",image))]
        jobs.append(pool.submit(p.probes,root,image))
        for job in jobs:
            job.result()


def read(folder,digest,mode):
    origin=0 if mode=="cold"else ENTRY
    captures={str(t-origin):v for t,v in shots(mode).items()}
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x" and
          core["route"]=="field-katarina" and core["frames"]==max(shots(mode))-origin and
          core["captures"]==captures,"Wrong Myules recording")
    rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==core["frames"]and all(len(v)==15 and int(v[0])==i and
          v[14]==str(buttons(i+1,mode,a.CORE.button))for i,v in enumerate(rows,origin)),"Changed movie")
    return rows


def ink(folder,key,selected=None):
    from PIL import Image
    from . import latin
    def lines(rows,x,y,k=None):
        return {(x+i,y+16*j+v):j==k for j,line in enumerate(rows)
                for i,v in latin.compose(line,a.batch.FONT)[0]}
    expected=(lines(RUMOR,16,15)if selected is None else
              {**lines(GREETING,56,15),**lines(CHOICES,64,135,selected)})
    with Image.open(folder/(key+".png"))as im:
        check(im.size==(256,224)and im.format=="PNG","Wrong screen")
        actual={(i%256,i//256):g!=255 for i,(r,g,b)in enumerate(im.convert("RGB").getdata())
                if r==255 and abs(g-b)<=2}
    check(expected==actual,"Wrong Myules ink or selection "+key)
    return [len(actual),sum(actual.values())]


def check_scene(left,right,mode,info):
    cold=mode=="cold"
    origin=0 if cold else ENTRY
    pulse=mode in PULSES
    check(len(left)==len(right) and left[:19931-origin]==right[:19931-origin] and
          all(u[:5]==v[:5] and u[8:12]==v[8:12] and u[13:]==v[13:]
              and (u[7]==v[7]or pulse)for u,v in zip(left,right)),"Changed pub route, activity, party or RNG")
    def at(rows,tick):
        return rows[tick-origin]
    def window(rows,pc,first,last):
        hits=[int(v[0])for v in rows[first-origin-1:min(len(rows),last-origin+2)]if int(v[5],16)==pc]
        check(hits==list(range(first,last+1)),"Changed wait "+hex(pc))
    menus=[(19931,20070 if mode=="cancel"else 20100)]
    if cold:
        menus.extend(((20401,20550),(20801,20950)))
    clue=cold or pulse
    for rows,is_trial in ((left,False),(right,True)):
        for start,stop in menus:
            lo,hi=info["events"][0x4cd]if is_trial else (0xfb48b3,0xfb48fd)
            check(int(at(rows,start)[5],16)==lo+2 and
                  all(v[1]=="4CD" and lo<=int(v[5],16)<hi and int(v[6],16)==hi&65535 and
                      v[7:9]==["1","0"]for v in rows[start-origin:stop+8-origin]),"Wrong menu dispatch")
            window(rows,info["menu"]if is_trial else 0xfb48e7,start+41,stop)
        if clue:
            lo,hi=info["events"][0x4d1]if is_trial else (0xfb498a,0xfb49be)
            ready=20159 if is_trial else 20147
            end=20400 if cold else 20389
            release=20320 if cold else(mode+5 if mode>=ready+3 else 20390)
            check(at(rows,20108)[1:9]==["4CE","060","208","160","FB48FD","490C","1","0"]and
                  int(at(rows,20109)[5],16)==lo and all(v[1]=="4D1" and lo<=int(v[5],16)<=hi and
                  int(v[6],16)==hi&65535 and v[8]=="0"and int(v[7])==(int(v[0])<release)
                  for v in rows[20109-origin:end+1-origin]),"Wrong clue branch or input response")
            window(rows,hi,ready,end)
        if cold:
            for tick,event,pc in ((18845,"496","536412"),(19169,"43D","FB1C4C"),
                                  (20558,"4CF","FB490C"),(20559,"B30","FCC69E")):
                check(at(rows,tick)[1]==event and at(rows,tick)[5]==pc,"Lost town or parting branch")
            check(at(rows,19169)[2]=="05F"and at(rows,19617)[2]=="060"and
                  at(rows,20720)[7]=="0","Wrong arrival or dismissal")
            window(rows,0xfcc6b7,20574,20800)
        if mode=="other":
            check(at(rows,20109)[5]=="FB4902"and at(rows,20114)[1]=="8B9"and
                  at(rows,20114)[5]=="FC4702"and at(rows,20320)[7]=="0","Wrong common reply")
            window(rows,0xfc490c,20132,20389)
        if cold or mode=="cancel":
            tick=20960 if cold else 20080
            for delta,pc,depth in ((0,0xfcc705,1),(8,0xfcdeb0,2),(13,info["menu"]+12 if is_trial else 0xfb48f3,0),
                                   (18,0xfcc710,1)):
                check(int(at(rows,tick+delta)[5],16)==pc and int(at(rows,tick+delta)[8])==depth,"Bad banter return")
            window(rows,0xfc65f2 if is_trial else 0xfc48fd,tick+27,21239 if cold else 20389)
            check(at(rows,21159 if cold else 20324)[7]=="0","Banter never dismissed")
    marks=info["marks"]
    expected=marks[:27]+(marks[27:]if clue else [])+(marks[:27]*2 if cold else [])
    check([int(v[5],16)for v in right[19931-origin:]if int(v[5],16)in marks]==expected,
          "Wrong English block order")


def verify(root=ROOT/"evidence"):
    base=SOURCE.read_bytes()
    image=build(base)
    info=compile_event(base)
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong Myules trial")
    for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes()):
        if n in COPIES and n!=0x4cd:
            pos=f.TABLE+5*n
            check(base[pos:pos+5]==image[pos:pos+5]and base[lo:hi]==image[lo:hi],"Another pub changed")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    details={}
    pulses={}
    for mode in ("cold","other","cancel",*PULSES):
        key="Katarina"if mode=="cold"else str(mode)
        before,after=root/(key+"-control"),root/(key+"-trial")
        left,right=read(before,PARENT,mode),read(after,SHA,mode)
        check_scene(left,right,mode,info)
        if mode=="cold":
            start=left[ENTRY]
            check(r.sha((before/"entry.bin").read_bytes())==r.sha((after/"entry.bin").read_bytes())==REFERENCE,
                  "Wrong bartender checkpoint")
            check((before/"field.tsv").read_text().splitlines()[:18940]==
                  (gate.JOINED_ROOT/"Katarina-trial/field.tsv").read_text().splitlines(),"Wrong Dogwood arrival")
            screens={k:ink(after,k,j)for j,k in enumerate(("menu","part","banter"))}
            screens["rumor"]=ink(after,"rumor")
        else:
            check(left[0]==right[0]==start,"Wrong checkpoint replay")
        if mode in PULSES:
            pulses[key]=[v[-1][7]=="0"for v in (left,right)]
            if all(pulses[key]):
                check((before/"end.png").read_bytes()==(after/"end.png").read_bytes(),"Wrong dismissal")
            continue
        for name in shots(mode).values():
            if name not in ("menu","part","banter","rumor"):
                check((before/(name+".png")).read_bytes()==(after/(name+".png")).read_bytes(),
                      "Changed follow-up "+name)
        details[key]=dict(field=len(left),pictures=len(shots(mode)))
    return dict(parent=PARENT,sha256=SHA,steam=list(LINES),routing=routing,records=details,
                ink=screens,menu=[19972,20442,20842],clue=[20147,20159],pulses=pulses)


def gallery(root,report):
    from base64 import b64encode
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · A lead on the Masquerade</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#121c23;color:#f4f0e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.4em 0}h2{margin-top:1.5em}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}nav{display:flex;gap:1.2em;flex-wrap:wrap}</style>
<small>KATARINA · MYULES · PRIVATE STUDY</small>
<h1>A lead on the Masquerade</h1><p>After the gate at Loanne, Katarina travels west to Myules. The bartender has news about a traveler with a remarkable short sword.</p>
<nav><a href="#route">Journey</a><a href="#menu">Menu</a><a href="#rumor">Clue</a><a href="#outcomes">Other choices</a><a href="#time">Input timing</a><a href="results.json">Measurements</a></nav>
<h2 id="menu">The Traveling Myules · 4CD</h2><p>These Snes9x captures follow the same controller inputs from power-on. The five Steam lines keep the original spelling and punctuation.</p>''']
    def shot(key,label,side="Katarina-trial"):
        data=b64encode((root/side/(key+".png")).read_bytes()).decode()
        parts.append(f'<figure><img src="data:image/png;base64,{data}" alt="{label}"><figcaption>{label}</figcaption></figure>')
    def pair(key,label):
        parts.append("<section>")
        tick=next(i for i,v in SHOTS.items()if v==key)
        shot(key,f"Japanese · frame {tick:,}","Katarina-control")
        shot(key,label)
        parts.append("</section>")
    pair("menu","Steam 58254 · 58257 · 58259 · 58261")
    parts.append('<h2 id="rumor">A boat to Pidona · 4D1</h2>')
    pair("rumor","Steam 58338 · One window, one press")
    parts.append('<h2 id="outcomes">The other choices</h2>')
    pair("part","Down · Part with ally.")
    pair("banter","Up · Banter.")
    parts.append('<p>Katarina is traveling alone. The shared replies below remain in Japanese and match the original recording after each choice.</p><section>')
    shot("alone","The party check · B30")
    shot("business","Banter · B33, BE0 and B34")
    parts.append('''</section><h2 id="time">When can the player advance?</h2>
<p>All three menus become interactive on the original frames. The longer English clue takes 12 extra frames to draw, about a fifth of a second. In 26 checkpoint comparisons a single A press first works at 20,150 in Japanese and 20,162 in English. Both accept it three frames after the script reaches the wait.</p>
<h2 id="route">From Loanne to the tavern</h2><section>''')
    for key,label in (("gate","The gate at Loanne"),("port","Choosing Myules"),("town","Arrival in town"),
                      ("door","The tavern entrance"),("inside","Walking up to the counter"),("done","Back in the tavern")):
        shot(key,label)
    parts.append('''</section><h2>Additional checkpoint tests</h2><p>Pressing B takes the same banter path as before. The second test clears one story flag for one frame to see the generic information reply. Neither changes the text in those shared scenes.</p><section>''')
    shot("alternate","B · Original banter behavior","cancel-trial")
    shot("alternate","Assisted · 8B9 instead of 4D1","other-trial")
    return "".join(parts)+'</section><code>'+report["sha256"]+'</code></html>'


def write(root=ROOT/"evidence"):
    result=verify(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,result))
    return result


if __name__=="__main__":
    worker(*sys.argv[1:])
