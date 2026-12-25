"""From the Pidona docks to the mansion directions and the two palace guards."""
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys
from unittest.mock import patch

from . import pidona_port as port
from .remaster import check

a,g,p,r=port.a,port.g,port.p,port.r
ROOT=r.WORK/"pidona-street"
SOURCE=port.ROOT/"paired/test.sfc"
PARENT=port.SHA
START=0x532500
LINES=(65715,65747)
GUARD=("This is the Royal Palace.",)
MANSION=("The mansion to the right","of the Royal Palace","once belonged","to House Claudius.")
NATIVE={0x534:(0x3b6947,0x3b6950),0x538:(0x3b69aa,0x3b69cb)}


def source():
    org=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN (65715,65747)"
                        " ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check([(n,label)for n,label,_,_ in rows]==[(65715,"piguard"),(65747,"pimest3")],"Changed street labels")
    rev["右"]=bytes.fromhex("2379")
    for (n,_,j,e),(event,(lo,hi))in zip(rows,NATIVE.items()):
        raw=b"\x4d"+b"".join(a.sfc.control(s)or rev[s]for s in a.sfc.symbols(json.loads(j)))
        check(org[lo:hi]==raw and tuple(a.sfc.event_ranges(org))[event][2:]==(lo,hi),f"Wrong original {n}")
        expected=list(GUARD)if n==65715 else [" ".join(MANSION[:3]),"*pause","*newline",MANSION[3],""]
        check(json.loads(e)==expected,f"Wrong Steam {n}")
    return org


def compile_event(base):
    org=source()
    check(base[START:0x532800]==base[0x132500:0x132800]==org[0x132500:0x132800]and
          r.sha(base[START:0x532800])=="ace7f272a1d77684ff275bf9248f5a58c00c4f571360a0322802b477d8768314",
          "Street space occupied")
    operands=rb"[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f][\x00-\xff][\x25-\x27]\x53"
    check(not re.search(operands,base)and not re.search(operands,org),"Street range referenced")
    bits=p.x.markers(base)
    check(len(bits)==2488 and not any(base[0x5404a0:0x540500])and
          a.event_direct.SLOT.unpack_from(base,g.f.TABLE+0x95f*5)==(0x2400,0x53,0x2467),"Wrong adjacent event")
    marks=[]
    events={}
    script=bytearray()
    for event,(lo,hi)in NATIVE.items():
        slot=g.f.TABLE+5*event
        check(base[lo:hi]==org[lo:hi]and base[slot:slot+5]==bytes(5),"Changed Pidona slots")
        begin=START+len(script)
        script.append(0x4d)
        auto=False
        for i,row in enumerate(GUARD if event==0x534 else MANSION):
            if i==3:
                pause=START+len(script)
                script.append(0x2c)
            if i and not auto:
                script.append(0x24)
            count=(a.batch.width(row)+15)//16
            check(count<=9,"Street row too long")
            auto=count==9
            for block in a.cartridge.encode_blocks(row,count,a.batch.FONT,limit=14):
                marks.append(START+len(script))
                script.extend(block)
        events[event]=(begin,START+len(script))
        script.append(0)
    check(len(script)<=0x300,"Street overflow")
    return dict(events=events,marks=marks,bits=sorted(bits+marks),script=bytes(script),pause=pause)


def build(base):
    check(r.sha(base)==PARENT,"Expected Pidona port")
    info=compile_event(base)
    out=bytearray(base)
    out[START:START+len(info["script"])]=info["script"]
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for pc in info["marks"]:
        i,bit=divmod(pc-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


ENTRY=25200
STEPS=((25210,244,"u"),(25525,18,"d"),(25560,108,"l"),(25675,100,"u"),
       (25970,58,"l"),(26030,3,"a"),(26210,3,"a"),(26230,6,"u"),(26236,265,"l"),
       (26501,260,"u"),(26775,3,"a"),(26960,3,"a"),(26980,15,"l"),(27005,8,"u"),
       (27016,3,"a"),(27170,3,"a"))
SHOTS=(21590,23475,25200,25670,26027,26100,26199,26500,26760,26930,27015,27150,27240)


TAPS=tuple(range(26787,26791))
TAP_SHOTS=(26760,26940)


def keys(tick,old,english,tap=None):
    if tap and tick>=26780:
        return a.CORE.A if tick==tap else None
    if tick<=ENTRY:
        return port.ferry.keys(tick,old,"pidona",True)
    if english and 26114<=tick<26117:
        return a.CORE.A
    return next((port.ferry.PAD[key]for start,size,key in STEPS if start<=tick<start+size),None)


def worker(digest,side,checkpoint=None,tap=None):
    tap=int(tap)if tap else None
    photos=TAP_SHOTS if tap else SHOTS
    lib=a.library()
    run=a.CORE.run
    origin=ENTRY if checkpoint else 0
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            if frame==1 and checkpoint:
                raw=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),"Wrong Pidona checkpoint")
            return button(frame+origin,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    with patch.object(p,"keys",lambda tick,old:keys(tick,old,side=="edit",tap)),\
         patch.object(p,"KATARINA",{t-origin:f"t{t}"for t in photos if t>origin}),patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,side,checkpoint=None,tap=None):
    g.h._capture(folder,image,r.sha(image),side,*([str(checkpoint.resolve())]if checkpoint else []),
                 *([str(tap)]if tap else []),module="tools.pidona_street")


SHA="db9740a0fb7e925a2c76fa5dfb919cf00aabb1ed2305b03be758a274a8607969"
AREAS=tuple((g.f.TABLE+5*n,g.f.TABLE+5*n+5)for n in NATIVE)+((START,0x5325af),(0x5404a0,0x5404b6))


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Wrong street trial")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/"base",base,"base"),pool.submit(capture,root/"edit",image,"edit"),
              pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()
    pulses(root,base,image)


def pulses(root,base,image):
    checkpoint=SOURCE.parent/"edit/0/entry.bin"
    check(r.sha(checkpoint.read_bytes())==port.CHECKPOINT,"Wrong Pidona state")
    for tick in TAPS:
        for side,data in (("base",base),("edit",image)):
            capture(root/f"tap{tick}"/side,data,side,checkpoint,tick)


def read(folder,digest,side,tap=None):
    origin=ENTRY if tap else 0
    shots=TAP_SHOTS if tap else SHOTS
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x"and
          core["route"]=="field-katarina"and core["frames"]==shots[-1]-origin and
          core["captures"]=={str(t-origin):f"t{t}"for t in shots},"Wrong street movie")
    rows=[line.split()for line in(folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==shots[-1]-origin and all(len(v)==15 and int(v[0])==i and
          v[14]==str(keys(i+1,a.CORE.button,side=="edit",tap))for i,v in enumerate(rows,origin)),
          "Changed street input")
    return rows


def compare(left,right,info):
    check(len(left)==len(right)==27240 and left[:26031]==right[:26031]and
          all(v[:5]+v[7:12]+v[13:14]==w[:5]+w[7:12]+w[13:14]for v,w in zip(left,right)),
          "Changed street route, activity, flags or RNG")
    check([int(v[0])for v,w in zip(left,right)if v[14]!=w[14]]==[26113,26114,26115],
          "Missing Steam advance")
    times=[]
    for rows,trial in ((left,False),(right,True)):
        def at(t):
            return rows[t]
        def bounds(event):
            return info["events"][event]if trial else tuple(i+0xc00000 for i in NATIVE[event])
        def wait(pc,lo,hi):
            check(all(int(row[5],16)==pc for row in rows[lo:hi+1])and int(rows[lo-1][5],16)!=pc and
                  (hi+1==len(rows)or int(rows[hi+1][5],16)!=pc),"Wrong street pause")
        check(at(25200)[2:5]==["004","600","256"]and at(25741)[2:5]==["001","704","448"],
              "Changed Pidona arrival")
        for event,x,y,t,end in ((0x538,656,448,26031,26215),(0x534,392,152,26776,26965),
                                (0x534,376,152,27017,27175)):
            lo,hi=bounds(event)
            check(at(t)[1:9]==[f"{event:03X}","001",str(x),str(y),f"{lo+1:06X}",f"{hi&65535:04X}","1","0"]
                  and all(lo<int(v[5],16)<=hi and int(v[6],16)==hi&65535 for v in rows[t:end])and
                  at(t-1)[7]=="0"and all(v[7]=="1"for v in rows[t:end])and at(end)[7]=="0",
                  "Wrong street resident or interaction")
        if trial:
            wait(info["pause"],26055,26114)
        ready=26125 if trial else 26060
        wait(bounds(0x538)[1],ready,26775)
        wait(bounds(0x534)[1],26785+2*trial,27016)
        wait(bounds(0x534)[1],27026+2*trial,27239)
        times.append([ready,26785+2*trial,27026+2*trial])
    marks=info["marks"]
    check([int(v[5],16)for v in right if int(v[5],16)in marks]==
          [marks[9]]*2+marks[9:]+([marks[0]]*2+marks[:9])*2,"Wrong street lettering order")
    return times


def ink(root):
    from . import grant_check,latin
    expected={26100:(MANSION[:3],64,87),26199:(MANSION[1:],64,87),
              26930:(GUARD,48,31),27150:(GUARD,48,31)}
    counts={}
    for t in SHOTS:
        left=root/f"base/t{t}.png"
        right=root/f"edit/t{t}.png"
        if t not in expected:
            check(left.read_bytes()==right.read_bytes(),"Changed neighboring screen")
            continue
        lines,x,y=expected[t]
        wanted={(x+i,y+j+16*k)for k,line in enumerate(lines)for i,j in latin.compose(line,a.batch.FONT)[0]}
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(right))if v}
        check(actual==wanted,"Wrong palace lettering")
        counts[str(t)]=len(actual)
    return counts


def verify(root=ROOT/"paired"):
    base=SOURCE.read_bytes()
    image=build(base)
    info=compile_event(base)
    check(r.sha(image)==SHA and image==(root/"test.sfc").read_bytes(),"Wrong street image")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    left=read(root/"base",PARENT,"base")
    right=read(root/"edit",SHA,"edit")
    check((root/"edit/field.tsv").read_text().splitlines()[:ENTRY]==
          (SOURCE.parent/"edit/0/field.tsv").read_text().splitlines()[:ENTRY],"Wrong port lead-in")
    waits=compare(left,right,info)
    taps={}
    for t in TAPS:
        status=[]
        for side,digest,prior,first in (("base",PARENT,left,26788),("edit",SHA,right,26790)):
            folder=root/f"tap{t}"/side
            rows=read(folder,digest,side,t)
            check(rows[:t-1-ENTRY]==prior[ENTRY:t-1]and all(
                v[1:5]==["534","001","392","152"]and int(v[7])==int(t<first or int(v[0])<t+5)
                for v in rows[t-1-ENTRY:]),"Changed single-frame press")
            check((folder/"t26760.png").read_bytes()==(root/side/"t26760.png").read_bytes(),
                  "Changed approach to gate")
            status.append(rows[-1][7]=="0")
        taps[str(t)]=status
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),markers=len(info["marks"]),
                routing=routing,frames=len(right),waits=waits,advance=26114,ink=ink(root),taps=taps)


def gallery(root,result):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · House Claudius and the palace</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#12222c;color:#faf3e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,5vw,3em) Georgia;margin:.4em 0}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}</style>
<small>PIDONA · THE PALACE DISTRICT · SNES9X</small>
<h1>House Claudius and the palace</h1>
<p>After arriving in Pidona, Katarina and Souffle take the stairs north of the pier. A man in the street tells them who once owned the mansion. They then walk west and up the palace steps. These paired captures use controller inputs from power-on.</p>''']
    def shot(side,t,label):
        src=b64encode((root/side/f"t{t}.png").read_bytes()).decode()
        page.append(f'<figure><img alt="{label}" src="data:image/png;base64,{src}"><figcaption>{label}</figcaption></figure>')
    def pair(t,label):
        page.append("<section>")
        shot("base",t,"Japanese · "+format(t,","))
        shot("edit",t,label)
        page.append("</section>")
    page.append("<section>")
    shot("edit",25200,"Pidona docks")
    shot("edit",26027,"The man in the street")
    page.append('''</section><h2>The former owners · 65747</h2>
<p>The Steam sentence takes four rows in the original three-row window. A press at 26,114 scrolls the English text by one row. The Japanese text remains visible until the shared press at 26,210.</p>''')
    pair(26100,"Before the Steam pause")
    pair(26199,"After the scroll")
    page.append('''<h2>The Royal Palace · 65715</h2><p>The guards share a line. Both recordings speak to the right guard first, then move left to speak to his partner.</p>''')
    pair(26930,"Right guard")
    pair(27150,"Left guard")
    page.append('''<p>The English answer needs two more frames to draw. Both versions accept the scheduled inputs and return control on the same frame.</p><a href="results.json">Replay measurements</a><p>Trial SHA-256</p>''')
    return "".join(page)+"<code>"+result["sha256"]+"</code></html>"


def write(root=ROOT/"paired"):
    data=verify(root)
    (root/"index.html").write_text(gallery(root,data))
    (root/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    return data


if __name__=="__main__":
    worker(*sys.argv[1:])
