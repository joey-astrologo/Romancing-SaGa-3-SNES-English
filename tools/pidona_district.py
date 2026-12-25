"""Five conversations near the palace and inn in Pidona."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import re
import sqlite3
import sys
from unittest.mock import patch

from . import pidona_street as street
from .remaster import check

a,g,p,r=street.a,street.g,street.p,street.r
ROOT=r.WORK/"pidona-district"
SOURCE=street.ROOT/"paired/test.sfc"
PARENT=street.SHA
START=0x5325b0
GATE=bytes.fromhex("33ce33053f")
# Japanese pointers, Steam line, window opener and English rows between pauses.
DATA={
    0x535:(0x3b6950,0x3b6975,65722,GATE+b"\x4d",
           (("The port's to the east,","with the old town lying","to the west,"),
            ("and the new town","up the road ahead."))),
    0x536:(0x3b6975,0x3b6992,65731,GATE,(("Why can't Ludwig just","be king already?"),)),
    0x537:(0x3b6992,0x3b69aa,65740,GATE+b"\x4d",(("To the west of town is","the Archfiend Palace."),)),
    0x539:(0x3b69cb,0x3b69df,65756,b"\x4d",
           (("The Divine Order in","Pidona has started"),("some kind of","recruitment drive."))),
    0x53f:(0x3b6af5,0x3b6b0b,65822,b"\x4d",(("Mendicants of the","Divine Order headed","toward the port."),)),
}


def source():
    org=r.rom_bytes()
    events=tuple(a.sfc.event_ranges(org))
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        rev.update({"港":bytes.fromhex("22d8"),"徒":bytes.fromhex("2190"),"へ":bytes.fromhex("9e")})
        for event,(lo,hi,line,prefix,pages)in DATA.items():
            label,j,e=db.execute("SELECT label,ja_cells,en_cells FROM messages WHERE line=?",(line,)).fetchone()
            check(label==f"pimest{event-0x535:x}","Wrong Pidona label")
            jp=json.loads(j)
            if event in (0x535,0x539):
                check(jp[1]=="*newline","Wrong directions break")
                del jp[1]
            if event==0x53f:
                check(jp.pop()=="*pause","Wrong port ending")
            script=prefix+b"".join(a.sfc.control(s)or rev[s]for s in a.sfc.symbols(jp))
            check(events[event][2:]==(lo,hi)and org[lo:hi]==script,f"Wrong Japanese {line}")
            expected=[]
            for page in pages[:-1]:
                expected+=[" ".join(page)+" ","*pause"]
            expected.append(" ".join(pages[-1]))
            if event==0x53f:
                expected.append("*pause")
            check([s for s in json.loads(e)if s]==expected,f"Wrong Steam {line}")
    return org


def pages_for(event,wide=True):
    pages=DATA[event][-1]
    if event==0x536 and wide:
        return ((" ".join(pages[0]),),)
    return pages


def compile_event(base,*,wide=True):
    org=source()
    check(base[START:0x532800]==base[0x1325b0:0x132800]==org[0x1325b0:0x132800]and
          r.sha(base[START:0x532800])=="44babfd3f84f4ec9363ea8edd35dfb60b661c4e8f97bdf29edc34e655eb0d6ab",
          "District space occupied")
    operands=rb"[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](?:[\xb0-\xff]\x25|[\x00-\xff][\x26\x27])\x53"
    check(not re.search(operands,base)and not re.search(operands,org),"District range referenced")
    bits=p.x.markers(base)
    check(len(bits)==2525 and not any(base[0x5404b6:0x540500])and
          a.event_direct.SLOT.unpack_from(base,g.f.TABLE+0x538*5)==(0x252c,0x53,0x25ae),"Changed 538 or bitmap")
    marks=[]
    events={}
    pauses={}
    script=bytearray()
    for event,(lo,hi,_,prefix,_)in DATA.items():
        pages=pages_for(event,wide)
        slot=g.f.TABLE+5*event
        check(base[lo:hi]==org[lo:hi]and base[slot:slot+5]==bytes(5),"Changed district event")
        begin=START+len(script)
        script.extend(prefix)
        auto=False
        first=True
        for i,page in enumerate(pages):
            if i:
                pauses[event]=START+len(script)
                script.append(0x2c)
            for row in page:
                if not first and not auto:
                    script.append(0x24)
                count=(a.batch.width(row)+15)//16
                check(count<=(14 if event==0x536 else 9),"District row too long")
                auto=count==9
                first=False
                for block in a.cartridge.encode_blocks(row,count,a.batch.FONT,limit=14):
                    marks.append(START+len(script))
                    script.extend(block)
        events[event]=(begin,START+len(script))
        script.append(0)
    check(len(script)<=0x250,"District overflow")
    return dict(events=events,marks=marks,bits=sorted(bits+marks),script=bytes(script),pauses=pauses)


def build(base,*,wide=True):
    check(r.sha(base)==PARENT,"Expected Pidona street")
    info=compile_event(base,wide=wide)
    out=bytearray(base)
    out[START:START+len(info["script"])]=info["script"]
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for pc in info["marks"]:
        i,bit=divmod(pc-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="8d232d3896c781a8e0958ffb7f62c92dd79bdbbb2fc51265e5bdf8a9ff351011"
TWO_LINES="36289360c79d165f557be792dda2bfcbeee8326fab50cea1cd85f397d2b9bc27"
AREAS=tuple((g.f.TABLE+5*n,g.f.TABLE+5*n+5)for n in DATA)+((START,0x5327c0),(0x5404b6,0x5404f8))
ENTRY=27240
CHECKPOINT=28380
STEPS=((27250,191,"l"),(27441,16,"u"),(27462,4,"a"),(27580,3,"a"),
       (27604,188,"r"),(27792,340,"d"),(28250,135,"d"),(28385,4,"l"),
       (28389,3,"a"),(28630,3,"a"),(28651,28,"d"),(28679,4,"l"),
       (28687,3,"a"),(28820,3,"a"),(28840,1,"r"),(29211,32,"l"),
       (29243,70,"u"),(29320,3,"a"),(29510,3,"a"))
SHOTS=(25200,26930,27460,27515,27575,27850,28388,28485,28590,28686,28790,29310,29490,29545)
ALT_SHOTS=(28388,28590,28686,28790,29310,29490,29545)
TRIGGERS=(28389,28687,29320)


def keys(tick,old,english,alternate=False):
    if tick<=ENTRY:
        return street.keys(tick,old,True)
    if english and (27522<=tick<27525 or not alternate and 28505<=tick<28508):
        return a.CORE.A
    return next((street.port.ferry.PAD[key]for start,size,key in STEPS if start<=tick<start+size),None)


def worker(digest,side,checkpoint=None,origin=0):
    origin=int(origin)
    alternate=origin==CHECKPOINT
    photos=ALT_SHOTS if alternate else SHOTS
    lib=a.library()
    run=a.CORE.run
    def record(*args,**kwargs):
        button=a.CORE.button
        flags=[]
        def step(frame,hero):
            if frame==1 and checkpoint:
                raw=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),"Wrong Pidona checkpoint")
            tick=frame+origin
            if not origin and tick==CHECKPOINT+1:
                data=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(data,len(data)),"District checkpoint failed")
                Path("entry.bin").write_bytes(data.raw)
            if alternate:
                flag=lib.retro_get_memory_data(2)+0xf4d1
                for t in TRIGGERS:
                    if tick in (t,t+2):
                        val=ctypes.string_at(flag,1)[0]
                        new=(val&15)|0x30 if tick==t else flags[-1][1]
                        flags.append((tick,val,new))
                        ctypes.memmove(flag,bytes([new]),1)
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
        if alternate:
            Path("flags.json").write_text(json.dumps(flags))
    with patch.object(p,"keys",lambda tick,old:keys(tick,old,side=="edit",alternate)),\
         patch.object(p,"KATARINA",{t-origin:f"t{t}"for t in photos if t>origin}),patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,side,checkpoint=None,origin=0):
    g.h._capture(folder,image,r.sha(image),side,*([str(checkpoint.resolve()),str(origin)]if checkpoint else []),
                 module="tools.pidona_district")


def pair(root,side,image):
    capture(root/side,image,side)
    capture(root/("alt-"+side),image,side,root/side/"entry.bin",CHECKPOINT)


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Wrong district trial")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(pair,root,"base",base),pool.submit(pair,root,"edit",image),
              pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()


def read(root,digest,side,alternate=False):
    folder=root/(("alt-" if alternate else "")+side)
    origin=CHECKPOINT if alternate else 0
    shots=ALT_SHOTS if alternate else SHOTS
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x"and
          core["route"]=="field-katarina"and core["frames"]==shots[-1]-origin and
          core["captures"]=={str(t-origin):f"t{t}"for t in shots},"Wrong district movie")
    if alternate:
        check(json.loads((folder/"flags.json").read_text())==
              [step for t in TRIGGERS for step in ([t,0,48],[t+2,48,0])],"Wrong flag CE change")
    rows=[line.split()for line in(folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==shots[-1]-origin and all(len(v)==15 and int(v[0])==i and
          v[14]==str(keys(i+1,a.CORE.button,side=="edit",alternate))for i,v in enumerate(rows,origin)),
          "Changed district input")
    return rows


# Event, X, Y, first active frame, first inactive frame, Japanese and English wait.
VISITS=((0x539,216,192,27463,27585,27480,27538),
        (0x535,280,208,28390,28635,28413,28525),
        (0x537,280,240,28688,28825,28705,28708),
        (0x536,256,168,29321,29515,29346,29336))


def compare(left,right,info,*,alternate=False,wide=True):
    origin=CHECKPOINT if alternate else 0
    check(len(left)==len(right)==SHOTS[-1]-origin and
          all(v[:5]+v[7:12]+v[13:14]==w[:5]+w[7:12]+w[13:14]for v,w in zip(left,right)),
          "Changed district route, activity, flags or RNG")
    if not alternate:
        check(left[:27463]==right[:27463]and left[28134][2:5]==["000","280","80"],
              "Changed street or inn approach")
    check([int(v[0])for v,w in zip(left,right)if v[14]!=w[14]]==
          ([]if alternate else[27521,27522,27523,28504,28505,28506]),"Wrong pause inputs")
    marks=info["marks"]
    visits=VISITS[1:]if alternate else VISITS
    expected=[]
    waits=[]
    for i,(event,x,y,t,end,jp,en)in enumerate(visits):
        if alternate:
            event=0x53f
            jp=(28409,28707,29340)[i]
            en=jp+5
        elif event==0x536 and not wide:
            en=29338
        waits.append([f"{event:03X}",jp,en,end])
        start,limit=info["events"][event]
        sequence=[pc for pc in marks if start<=pc<limit]
        expected.extend(sequence[:1]*2+sequence)
        for rows,trial in ((left,False),(right,True)):
            def at(tick):
                return rows[tick-origin]
            def wait(pc,first,last):
                check(all(int(row[5],16)==pc for row in rows[first-origin:last-origin])and
                      int(at(first-1)[5],16)!=pc and (last==SHOTS[-1]or int(at(last)[5],16)!=pc),"Wrong district pause")
            lo,hi=(start,limit)if trial else tuple(i+0xc00000 for i in DATA[event][:2])
            skip=0 if alternate else 1 if event==0x539 else 5
            active=rows[t-origin:end-origin]
            check(at(t)[1:9]==[f"{event:03X}","001"if event==0x539 else"000",str(x),str(y),
                  f"{lo+skip:06X}",f"{hi&65535:04X}","1","0"]and
                  all(lo<=int(v[5],16)<=hi and int(v[6],16)==hi&65535 and
                      v[1:5]==at(t)[1:5]and v[7:9]==["1","0"]for v in active)and
                  at(t-1)[7]==at(end)[7]=="0","Wrong district conversation")
            if trial and event in info["pauses"]:
                first,last={0x539:(27480,27523),0x535:(28416,28506)}[event]
                wait(info["pauses"][event],first,last)
            wait(hi,en if trial else jp,visits[i+1][3] if i+1<len(visits) else SHOTS[-1])
    check([int(v[5],16)for v in right if int(v[5],16)in marks]==expected,"Wrong district marker order")
    return waits


def ink(root,alternate=False,wide=True):
    from . import grant_check,latin
    shots=ALT_SHOTS if alternate else SHOTS
    if alternate:
        expected={28590:(0x53f,0,32,31),28790:(0x53f,0,48,143),29490:(0x53f,0,56,31)}
    else:
        expected={27515:(0x539,0,56,31),27575:(0x539,1,56,31),28485:(0x535,0,32,31),
                  28590:(0x535,1,32,31),28790:(0x537,0,48,143),29490:(0x536,0,16,15)}
    counts={}
    for t in shots:
        left=root/("alt-base"if alternate else "base")/f"t{t}.png"
        right=root/("alt-edit"if alternate else "edit")/f"t{t}.png"
        if t not in expected:
            check(left.read_bytes()==right.read_bytes(),"Changed neighboring screen")
            continue
        event,page,x,y=expected[t]
        lines=[line for part in pages_for(event,wide)[:page+1]for line in part][-3:]
        wanted={(x+i,y+j+16*k)for k,line in enumerate(lines)for i,j in latin.compose(line,a.batch.FONT)[0]}
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(right))if v}
        check(actual==wanted,"Wrong district lettering")
        counts[str(t)]=len(actual)
    return counts


def verify(root=ROOT/"paired",*,wide=True):
    base=SOURCE.read_bytes()
    image=build(base,wide=wide)
    digest=SHA if wide else TWO_LINES
    info=compile_event(base,wide=wide)
    check(r.sha(image)==digest and image==(root/"test.sfc").read_bytes(),"Wrong district image")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    left,right=read(root,PARENT,"base"),read(root,digest,"edit")
    check((root/"base/field.tsv").read_text().splitlines()[:ENTRY]==
          (SOURCE.parent/"edit/field.tsv").read_text().splitlines(),"Changed street lead-in")
    waits=compare(left,right,info,wide=wide)
    alt_left,alt_right=read(root,PARENT,"base",True),read(root,digest,"edit",True)
    check(alt_left[:8]==left[CHECKPOINT:CHECKPOINT+8]and alt_right[:8]==right[CHECKPOINT:CHECKPOINT+8],
          "Wrong assisted departure")
    alternate=compare(alt_left,alt_right,info,alternate=True,wide=wide)
    return dict(parent=PARENT,sha256=digest,lines=[entry[2]for entry in DATA.values()],markers=len(info["marks"]),
                routing=routing,frames=len(right),waits=waits,advance=[27522,28505],ink=ink(root,wide=wide),
                assisted=dict(frames=len(alt_right),waits=alternate,ink=ink(root,True,wide)))


def gallery(root,result):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · The walk to the inn</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#12222c;color:#faf3e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,5vw,3em) Georgia;margin:.4em 0}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}hr{margin:3rem 0;border:1px solid #406473}</style>
<small>PIDONA · CONTROLLER ROUTE · SNES9X</small>
<h1>The walk to the inn</h1>
<p>Katarina heads west from the palace, then down the stairs and into the square between the inn and pub. Four residents share the latest news and directions. Both recordings use controller inputs from power-on.</p>''']
    def shot(side,t,label):
        src=b64encode((root/side/f"t{t}.png").read_bytes()).decode()
        page.append(f'<figure><figcaption>{label}</figcaption><img alt="{label}" src="data:image/png;base64,{src}"></figure>')
    def pair(t,label,alternate=False):
        prefix="alt-"if alternate else ""
        page.append("<section>")
        shot(prefix+"base",t,"Japanese · "+format(t,","))
        shot(prefix+"edit",t,label)
        page.append("</section>")
    page.append("<section>")
    shot("edit",26930,"At the Royal Palace")
    shot("edit",27850,"The stairs to the square")
    page.append('''</section><h2>The Divine Order · 65756</h2>
<p>Steam adds a pause after “started”. A press at 27,522 brings the end of the sentence into view.</p>''')
    pair(27515,"Before the pause")
    pair(27575,"After the scroll")
    page.append('''<h2>Directions · 65722</h2>
<p>The man beside the barrels points out the port, old town and new town. The Steam pause after “west,” takes an extra press at 28,505.</p>''')
    pair(28485,"The port and old town")
    pair(28590,"The road ahead")
    page.append("<h2>Two more residents · 65740 and 65731</h2>")
    pair(28790,"The Archfiend Palace")
    pair(29490,"Ludwig in the original wide window")
    page.append('''<hr><small>ASSISTED REPLAY · STORY FLAG CE</small><h2>The same news from three people · 65822</h2>
<p>A second pair resumes in the square. We temporarily set the story flag to 3 when Katarina speaks to each resident. All three switch to the port report in event 53F. These checks show what the flag changes. Reaching that quest state through regular play remains open.</p>''')
    pair(28590,"In place of directions",True)
    pair(28790,"In place of the Archfiend Palace",True)
    pair(29490,"In place of Ludwig",True)
    page.append('<p><a href="results.json">Replay measurements</a></p><p>Trial SHA-256</p>')
    return "".join(page)+"<code>"+result["sha256"]+"</code></html>"


def write(root=ROOT/"paired",*,wide=True):
    data=verify(root,wide=wide)
    (root/"index.html").write_text(gallery(root,data))
    (root/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    return data


if __name__=="__main__":
    worker(*sys.argv[1:])
