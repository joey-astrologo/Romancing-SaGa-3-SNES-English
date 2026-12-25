"""Katarina, Godwin, the reward and the time cut at the end of B59."""
from contextlib import closing
from itertools import groupby
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import throne_sisters as s
from .remaster import check

j=s.j
t=s.t
a=s.a
r=s.r
ROOT=r.WORK/"throne-katarina"
SOURCE=s.ROOT/"evidence/test.sfc"
PARENT=s.SHA
DATA="266a3b2aedbaf392b1d9dbe4b180b702f02bb18a84d42d42ececa1a8ffbfecc6"
START=0x5556a2
OLD=0x555750
LIMIT=0x555a90
LINES=(71694,71701,71707,71718,71726,71729,71733,71760)
ACTORS={7:("Katarina","8791a996"),48:("Godwin","cfd984b0ae"),4:("Khalid","9ba9e5d9")}
PAGES=(("As always, thank you,","Katarina."),
       ("It was your courage, Milady...",),
       ("that ensured our success","against Godwin."),
       ("And for your services,","allow me to reward you."),
       ("S'about time.",),(),("Sir Khalid!",),("Several days later...",))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 71694 AND 71760 ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed Steam audience")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for slot,(name,raw) in ACTORS.items():
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=?",(slot,)).fetchone()
                  ==(name,bytes.fromhex(raw).ljust(8,b'P')),"Changed name")
    rev.update({c:bytes.fromhex(code)for c,code in (("望","2269"),("賞","2374"),("与","220a"),("然","2298"))})
    jp=[b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(jp) if not v.startswith(";")]))
        for _,jp,_ in rows]
    words=["".join(ACTORS[int(v[-2:],16)][0] if v.startswith("*NPCname $") else v for v in json.loads(e)
                   if v!="*pause") for _,_,e in rows]
    check(words==[" ".join(page)for page in PAGES]and [n for n,_,_ in rows]==list(LINES),"Wrong wording")
    native=jp[0]+bytes.fromhex("3c0a0f234f300901")+jp[1][:-1]+bytes.fromhex("3336cc4d2c24")+jp[2]
    native+=bytes.fromhex("2a2a4b0129")+jp[3][:-1]+bytes.fromhex("3c0013234f300805")+jp[4]
    native+=bytes.fromhex("480003024b001720")+jp[5]+bytes.fromhex("3c0a04a34f300700")+jp[6]
    native+=bytes.fromhex("2b304f0a8020004f0d2b20110636800735af814f0e344f4434480003009ef34f4500010b37174d3c050823")+jp[7]
    check(list(a.sfc.occurrences(native,a.sfc.search_space(r.rom_bytes())))==[0x3ccc2d],"Wrong FC:CC2D scene")
    return native


def compile_event(base):
    check(base[START:OLD-4]==source() and a.event_direct.SLOT.unpack_from(base,t.SLOT)==(0x5200,0x55,0x5a90),
          "Unexpected B59")
    bits=s.f.bitmap(base)
    check(len(bits)==206 and max(bits)<START,"Earlier marker changed")
    script=bytearray()
    table=bytearray()
    masks=bytearray()
    meta=bytearray()
    names={}
    points={}
    def pc():
        return START+len(script)
    def mark(block):
        bits.append(pc())
        script.extend(block)
    def text(line,*,wide=False):
        count=(a.batch.width(line)+15)//16
        check(count<(14 if wide else 9),"Unexpected row wrap")
        for block in a.cartridge.encode_blocks(line,count,a.batch.FONT,limit=14):
            mark(block)
    def actor(slot,line):
        name,hexdata=ACTORS[slot]
        prefix,_,punct=line.partition(name)
        raw=bytes.fromhex(hexdata)
        count=len(raw)
        full,delta=divmod(a.batch.width(prefix)-1 if prefix else 0,16)
        blocks=list(a.cartridge.encode_blocks(line,(a.batch.width(line)+15)//16,a.batch.FONT,limit=14))
        for block in blocks[:full]:
            mark(block)
        script.extend([0x4a,slot])
        names[pc()]=slot
        table.extend(struct.pack("<HHH",pc()&65535,0x7300+len(masks),0xd56d+count)+
                     raw[:2]+raw[-2:]+struct.pack("<H",tuple(a.batch.FONT).index(punct)))
        masks.extend(a.name_window.default_masks(line,a.batch.FONT,full+count)[64*full:])
        # The earlier short-name handler skips a two-byte continuation for
        # stock names. The native medium preset pair is idempotent here.
        script.extend(bytes.fromhex("4d4d"))
        meta.extend(struct.pack("<6H",pc()&65535,delta,0x7640,0,0,0))
    text(PAGES[0][0])
    script.append(0x24)
    actor(7,PAGES[0][1])
    script.extend(bytes.fromhex("3c0011224f300901"))
    text(PAGES[1][0],wide=True)
    points["branch"]=pc()
    script.extend(base[0x5556bd:0x5556c3])
    text(PAGES[2][0],wide=True)
    script.append(0x24)
    actor(48,PAGES[2][1])
    points["first"]=pc()
    script.extend(base[0x5556d7:0x5556dd])
    text(PAGES[3][0])
    script.append(0x24)
    text(PAGES[3][1])
    script.extend(base[0x5556ee:0x5556f6])
    text(PAGES[4][0])
    points["move"]=pc()
    script.extend(base[0x555700:0x555708])
    points["second"]=pc()
    script.extend(base[0x555708:0x555711])
    actor(4,PAGES[6][0])
    script.extend(bytes.fromhex("4e0150")*4)
    points["scold"]=pc()
    script.extend(base[0x555718:0x555743])
    points["later"]=pc()
    # Five spaces leave one extra pixel at the left. Place the first
    # empty cell at x=-1 to center the white ink exactly at x=76..179.
    from . import latin
    glyphs=[]
    x=-1
    for c in "     "+PAGES[7][0]:
        width=latin.letter(c,a.batch.FONT)[1]
        glyphs.append((x,x+width,128+tuple(a.batch.FONT).index(c)))
        x+=width
    for column in range(0,x,16):
        visible=[(lo,code)for lo,hi,code in glyphs if lo<column+16 and hi>=column]
        mark(bytes([0x50+column-visible[0][0],*(code for _,code in visible)]))
    # Eight blocks instead of six. Preserve the end of the scene by
    # shortening the hold by one two-frame unit.
    script.extend(bytes.fromhex("4f0c2b3f"))
    resume=pc()
    script.extend(base[OLD:LIMIT])
    masks.extend(bytes(64))
    check(len(table)==len(meta)==36 and len(masks)==896 and pc()<0x556000,"B59 overflow")
    return dict(script=bytes(script),table=bytes(table),meta=bytes(meta),masks=bytes(masks),
                bits=bits,points=points,names=names,resume=resume,limit=pc())


def build(base):
    check(r.sha(base) in s.HASHES.values(),"Expected signed sisters scene")
    info=compile_event(base)
    for lo,hi in ((LIMIT,info["limit"]),(0x5562b4,0x5562d8),(0x556f48,0x556f6c),(0x557300,0x557680)):
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000],"Occupied B59 extension")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x5562b4,info["table"]),(0x556f48,info["meta"]),(0x557300,info["masks"])):
        out[pos:pos+len(data)]=data
    a.event_direct.SLOT.pack_into(out,t.SLOT,t.START&65535,0x55,info["limit"]&65535)
    struct.pack_into("<H",out,0x55608c,info["limit"]&65535)
    struct.pack_into("<H",out,0x5560a3,216)
    for pc in info["bits"][206:]:
        idx,bit=divmod(pc-0x550000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x541000+idx]&(1<<bit),"Invalid Latin marker")
        out[0x541000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


HASHES={"AA":"8c4f632523c75490d6a9fd386b4f807bebe16159931d95e182d37b7d23abc7ff",
        "AB":"d02df3f088e400f16913117010d6965ff33b1fe1c12ae4ca3a78297aecb10e03",
        "BA":"e790b5cb758583240c44b62fc95acd3e8c2c53b01c157db050cd87eebdb63328",
        "BB":"5be3e0e50b1b844f07fc06f3b20fc9eac487ef427f07acc4b0e8113ea1fd41ce"}
SHA=HASHES["BB"]
AREAS=((t.SLOT,t.SLOT+5),(0x541ad4,0x541b05),(START,0x555b6f),(0x55608c,0x55608e),
       (0x5560a3,0x5560a5),(0x5562b4,0x5562d8),(0x556f48,0x556f6c),(0x557300,0x557680))
STAMPS=(*s.STAMPS,73997,74170,74286,74580)
EDITS=tuple((slot,name)for slot in (7,4) for name in ("I","W","Jo","WW","Luna","WWWWWWWW"))
END=76480
TAPS=(75100,75300,75500,75700)


def actions():
    keys,shots,start=s.actions()
    keys.extend([None]*(END+1-a.FIRST-len(keys)))
    for tap in TAPS:
        keys[tap-a.FIRST:tap-a.FIRST+5]=[a.CORE.A]*5
    del shots[73970]
    shots.update({at:f"speech{i}"for i,at in enumerate(STAMPS)})
    shots.update({75260:"talk",75684:"farewell",76180:"gateview",END:"streetview"})
    return keys,shots,start


def worker(digest,*args):
    route=actions()
    with patch.object(t,"actions",return_value=route),patch.object(t,"STAMPS",STAMPS):
        t.worker(digest,*args)


def capture(folder,image,*,candidate=SHA,checkpoint=None,slot=None,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Unknown Katarina image")
    if checkpoint:
        check((slot,name) in EDITS and digest==candidate,"Wrong keyboard case")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.throne_katarina",digest]
            if checkpoint:
                args.extend([str(checkpoint.resolve()),str(slot),name])
            subprocess.run(args,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=400,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed emulator input")
        for path in Path(tmp).iterdir():
            if path.suffix in (".tsv",".json",".png",".bin",".z"):
                path.rename(folder/path.name)
    (folder/"sha256.txt").write_text(digest)


def record(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and image==build(base) and r.sha(image)==SHA,"Wrong Katarina image")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2) as pool:
        control=pool.submit(capture,root/"control",base)
        capture(root/"trial",image)
        control.result()
        probes=pool.submit(t.probes,root,image)
        for slot,name in EDITS:
            capture(root/f"edit{slot}-{name}",image,checkpoint=root/"trial/address.bin",slot=slot,name=name)
        probes.result()


def read(folder,digest,*,assisted=False):
    with patch.object(t,"STAMPS",STAMPS),patch.object(t,"END",END):
        return t.read(folder,digest,assisted=assisted)


def verify_probes(root,base,image):
    info=compile_event(base)
    with patch.object(t,"compile_event",return_value=info):
        return t.verify_probes(root,base,image)


def panels(folder,slot=None,name=None):
    from . import grant_check,latin
    layers=[((56,39,PAGES[0]),(16,143,PAGES[1]+PAGES[2])),
            ((64,63,PAGES[3]),(16,159,PAGES[4])),
            ((96,39,PAGES[6]),(16,159,PAGES[4])),
            ((75,71,PAGES[7]),)]
    counts=[]
    for index,layout in enumerate(layers,13):
        raw=grant_check.foreground(folder/f"speech{index}.png")
        actual={(k%256,k//256) for k,v in enumerate(raw)if v}
        expected=set()
        for x0,y0,lines in layout:
            for i,line in enumerate(lines):
                if slot:
                    line=line.replace(ACTORS[slot][0],name)
                expected.update((x0+x,y0+y+16*i)for x,y in latin.compose(line,a.batch.FONT)[0])
        check(actual==expected,f"Changed page {index} in {folder.name} by {len(expected^actual)} pixels")
        if index in (13,15):
            left,top,boundary=(16,175,42)if index==13 else (96,39,19)
            xs={x-left for x,y in actual if top<=y<top+16}
            check(min(x for x in xs if x>=boundary)-max(x for x in xs if x<boundary)-1==5,"Bad title gap")
        if index==16:
            check((min(x for x,y in actual),max(x for x,y in actual))==(76,179),"Off-center time card")
        counts.append(len(actual))
    return counts


def speech(rows,info=None,slot=None,name=None):
    current=[v for v in rows if 73925<=int(v[0])<=74655]
    pcs=[int(v[5],16) for v in current]
    def hold(pc):
        hits=[int(v[0]) for v in current if int(v[5],16)==pc]
        check(hits and hits==list(range(hits[0],hits[-1]+1)),f"Missing stop at {pc:06x}")
        return [hits[0],hits[-1]]
    points=info["points"] if info else dict(branch=0x5556bd,first=0x5556d7,second=0x555708,
                                            scold=0x555718,move=0x555700)
    hits=[i for i,pc in enumerate(pcs)if pc==0x7ed56d]
    actors=(7,48,4) if info else (7,6,48,4)
    check(len(hits)==len(actors),"Wrong speaker count")
    for k,who in zip(hits,actors):
        raw=a.camp_widths.encoded(name)[:len(name)] if who==slot else bytes.fromhex(
            s.ACTORS[6][1] if who==6 else ACTORS[who][1])
        seq=current[k:k+len(raw)+1]
        check(len(seq)==len(raw)+1 and all(u[8]=="1" and u[9].startswith(raw.hex()) and
              int(u[5],16)==0x7ed56d+i and int(u[6],16)==0xd56d+len(raw) for i,u in enumerate(seq)),
              "Changed live name")
    gate=points["branch"]
    check(pcs[pcs.index(gate)+1]==gate+5 and gate+4 not in pcs,"Changed flag 36")
    check(points["move"] in pcs,"Missed actor movement")
    pauses=[hold(points["first"]),hold(points["second"])]
    check([pause[-1] for pause in pauses]==[74000,74200] and
          pauses[0][0]<=73997 and pauses[1][0]<=74170,"Changed input response")
    scold=hold(points["scold"]+2)
    check(scold[1]-scold[0]==97,"Bad scolding hold")
    return dict(pauses=pauses,scold=scold,live=[int(current[k][0])for k in hits])


def verify_edits(root,base,*,candidate=SHA):
    info=compile_event(base)
    results={}
    for slot,name in EDITS:
        d=root/f"edit{slot}-{name}"
        rows,_=read(d,candidate,assisted=True)
        bounds(rows,info["limit"])
        check(all(u[13]==a.camp_widths.encoded(name).hex()for u in rows),"Wrong character name")
        t.panels(d,slot,name)
        s.f.panels(d,slot,name)
        j.panels(d)
        if slot==4:
            s.panels(d,slot,name)
        else:
            s.panels(d)
        results[d.name]=dict(ink=panels(d,slot,name),timing=speech(rows,info,slot,name))
    return results


def bounds(rows,limit):
    """Validate each cursor including every WRAM lookup and nested B37 transfer."""
    for row in rows:
        if not t.ENTRY<=int(row[0]) or row[1] not in ("B59","B37"):
            continue
        pc=int(row[5],16)
        end=int(row[6],16)
        if row[8]=="0":
            ok=t.START<=pc<limit and end==(limit&65535)
        elif row[8]=="1" and row[1]=="B37":
            ok=0xfcc72c<=pc<=0xfcc746 and end==0xc746
        else:
            ok=row[8]=="1" and 0x7ed56d<=pc<=0x7e0000+end and 0xd56e<=end<=0xd575
        check(ok,f"Invalid audience cursor at {row[0]} PC {row[5]}")


def verify_pair(root,base,*,candidate=SHA):
    info=compile_event(base)
    left,right=root/"control",root/"trial"
    before,old=read(left,PARENT)
    after,new=read(right,candidate)
    check(old==new,"Different capture clocks")
    for key in ("entry.bin","trace.tsv","battle.tsv","boss.tsv","boss.z"):
        check((left/key).read_bytes()==(right/key).read_bytes(),"Changed approach or boss "+key)
    boss=(left/"boss.tsv").read_text().splitlines()
    check([int(v.split()[0]) for v in boss]==list(range(t.lp.FIGHT,t.lp.RESULT+1)),"Incomplete boss")
    for label in old.values():
        if label not in ("speech13","speech14","speech15","speech16"):
            check((left/(label+".png")).read_bytes()==(right/(label+".png")).read_bytes(),
                  "Changed surrounding screen "+label)
    check(before[:t.ENTRY-51629]==after[:t.ENTRY-51629],"Earlier state changed")
    check(all(u[:5]==v[:5]and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
              for u,v in zip(before,after)),"Changed event, map, position, activity, RNG or party")
    bounds(before,LIMIT)
    bounds(after,info["limit"])
    check([pc for pc,_ in groupby(int(row[5],16)for row in after) if pc in info["bits"]]==info["bits"],
          "Changed marker order")
    def compare(lo,hi,shift):
        for tick in range(lo,hi):
            row=before[tick-51629].copy()
            pc=int(row[5],16)
            if t.START<=pc<LIMIT:
                row[5:7]=[f"{pc+shift:06X}",f"{info['limit']&65535:04X}"]
            check(row[:12]==after[tick-51629][:12],f"Changed flow at {tick}")
    compare(t.ENTRY,73928,0)
    compare(74220,74478,info["points"]["scold"]-0x555718)
    compare(74506,END,info["resume"]-OLD)
    original=speech(before)
    trial=speech(after,info)
    check(original["pauses"]==[[73977,74000],[74036,74200]] and trial["pauses"]==[[73978,74000],[74038,74200]]
          and trial["scold"]==original["scold"]==[74220,74317],"Unexpected audience timing")
    for rows,pc,first in ((before,OLD,74504),(after,info["resume"],74506)):
        check([int(v[0]) for v in rows if int(v[5],16)==pc]==list(range(first,74634)),"Title hold changed")
    events=((71860,"B45","04F","FCC890"),(t.ENTRY,"B59","04F","555200"),
            (74459,"B37","252","FCC72C"),(74656,"B5F","252","FCD2EB"),(74801,"B6A","04F","FCD6DD"),
            (75106,"B69","04F","FCD683"),(75788,"B69","04B","FCD324"))
    for stamp,event,place,pc in events:
        row=after[stamp-51629]
        check(row[1:3]==[event,place] and row[5]==pc,f"Changed transition at {stamp}")
    check(after[-1][1:8]==["B69","04B","248","152","FCD324","D324","0"],"Did not finish outside")
    return dict(field=len(after),boss=len(boss),ink=panels(right),control=original,trial=trial,
                aligned=END-74506,route=[list(v) for v in events])


def verify(root,base,image):
    check(r.sha(base)==PARENT and r.sha(image)==SHA and build(base)==image,"Changed Katarina image")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=verify_probes(root,base,image),
                controller=verify_pair(root,base),edits=verify_edits(root,base))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · The end of the audience</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B59 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>The end of the audience</h1>
<p>Two controller runs follow Khalid from power-on. Both use the same taps to advance the dialogue at frames 74,000 and 74,200. Each pair below shows the same frame in Snes9x.</p>
<nav><a href="#after">Next scene</a><a href="#names">Edited names</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for i,(heading,lines) in enumerate((("Katarina’s reply","71694–71707"),
            ("The reward","71718–71729"),("Sir Khalid!","71733"),("Several days later","71760")),13):
        page.append(f"<h2>{heading} · frame {STAMPS[i]:,}</h2><section>")
        frame("control",f"speech{i}","Japanese")
        frame("trial",f"speech{i}","Steam "+lines)
        page.append("</section>")
    page.append('''<h2 id="after">Back in the throne room</h2>
<p>The next conversation is still in Japanese. The two runs match pixel for pixel at these checkpoints. Four more taps carry the scene through Khalid’s farewell and out of the palace.</p><section>''')
    for key,caption in (("after","Question · B6A"),("talk","Khalid’s reply · B69"),
                        ("farewell","Farewell · B69"),("gateview","Outside the palace"),("streetview","Loanne")):
        frame("trial",key,caption)
    page.append('''</section><h2 id="names">Edited names · assisted</h2>
<p>These replays restore the audience checkpoint and substitute an English keyboard name for the selected character. The test compares every foreground pixel, including the gap after “Sir” and punctuation after the name.</p>''')
    for who,label in ((7,"speech13"),(4,"speech15")):
        page.append("<h3>"+ACTORS[who][0]+"</h3><section>")
        for slot,name in EDITS:
            if who==slot:
                frame(f"edit{slot}-{name}",label,ACTORS[slot][0]+" → "+name)
        page.append("</section>")
    return "".join(page)+'<code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1],*([Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]]if len(sys.argv)>2 else []))
