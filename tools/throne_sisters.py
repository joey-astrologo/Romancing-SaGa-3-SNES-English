"""Monika, Ellen and Sarah in the Loanne audience, B59."""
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

from . import throne_julian as j
from .remaster import check

p=j.p
t=j.t
f=j.f
a=j.a
r=j.r
ROOT=r.WORK/"throne-sisters"
SOURCE=j.ROOT/"BB/test.sfc"
PARENT=j.COMBINED["BB"]
DATA="a63f7ae5d7dacccb6d8984b4c8e2ff8f45e6fb6964e392577e91ecdf76a19b09"
START=0x5555ad
OLD=0x555605
LIMIT=0x5559fa
LINES=(71655,71663,71675,71683)
SLOTS=(1,6,2)
ACTORS=t.tavern_84c.TOKENS
PAGES=(("Miss Ellen,","I cannot thank you enough."),
       ("You kiddin'? I had a blast,","Lady Monika."),
       ("Miss Sarah,","thank you so much."),
       ("Oh... Um... You're welcome.",))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 71655 AND 71683 ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed remaster dialogue")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for slot in SLOTS:
            name,raw=ACTORS[slot]
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=?",(slot,)).fetchone()
                  ==(name,bytes.fromhex(raw).ljust(8,b'P')),"Changed character")
    jp=[b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(jp) if not v.startswith(";")]))
        for _,jp,_ in rows]
    native=jp[0]+bytes.fromhex("3c0613234f300805")+jp[1]+bytes.fromhex("2b3e2a2a2b104b0229")+jp[2]+bytes.fromhex("3c0813234f300805")+jp[3]+bytes.fromhex("2b40")
    words=["".join(ACTORS[int(v[-2:],16)][0] if v.startswith("*NPCname $") else v for v in json.loads(e)).strip()
           for _,_,e in rows]
    check(words==[" ".join(line)for line in PAGES] and [row[0] for row in rows]==list(LINES),"Changed wording")
    check(list(a.sfc.occurrences(native,a.sfc.search_space(r.rom_bytes())))==[0x3ccbce],"Wrong exchange")
    return native


def compile_event(base):
    check(base[START:OLD]==source() and a.event_direct.SLOT.unpack_from(base,t.SLOT)==(0x5200,0x55,0x59fa),
          "Changed audience")
    bits=f.bitmap(base)
    check(len(bits)==167 and max(bits)==0x5555a1,"Wrong earlier markers")
    script=bytearray()
    table=bytearray()
    masks=bytearray()
    meta=bytearray()
    names={}
    def pc():
        return START+len(script)
    def mark(block):
        bits.append(pc())
        script.extend(block)
    def text(line):
        for block in a.cartridge.encode_blocks(line,(a.batch.width(line)+15)//16,a.batch.FONT):
            mark(block)
    def title(slot,line):
        prefix="Lady" if slot==6 else "Miss"
        active=bytes.fromhex(ACTORS[slot][1])
        length=len(active)
        punct=tuple(a.batch.FONT).index(line[-1])
        count=(a.batch.width(line)+15)//16
        blocks=list(a.cartridge.encode_blocks(line,count,a.batch.FONT))
        mark(blocks[0])
        script.extend([0x4a,slot])
        names[pc()]=slot
        table.extend(struct.pack("<HHH",pc()&65535,0x7000+len(masks),0xd56d+length)+
                     active[:2]+active[-2:]+struct.pack("<H",punct))
        masks.extend(a.name_window.default_masks(line,a.batch.FONT,count)[64:64*(length+1)])
        script.extend([0x4a,slot])
        table.extend(struct.pack("<6H",pc()&65535,0,0,0,0,punct))
        for block in blocks[1+length:]:
            mark(block)
        offset=a.batch.width(prefix+" ")-17
        for flag in (0,0x8000):
            meta.extend(struct.pack("<6H",pc()&65535,offset|flag,0x7000+len(masks),0,0,0))
        masks.extend(a.name_window.default_masks(prefix,a.batch.FONT,2)[-64:])
    title(1,PAGES[0][0])
    script.append(0x24)
    text(PAGES[0][1])
    script.extend(base[0x5555bc:0x5555c4])
    text(PAGES[1][0])
    title(6,PAGES[1][1])
    # The shorter Latin reply would move Sarah's subsequent window by
    # one cell. Match the original tick with Thomas's existing skip idiom.
    script.extend(bytes.fromhex("4e0150")*5)
    script.extend(base[0x5555da:0x5555dc])
    mid=pc()
    script.extend(base[0x5555dc:0x5555e3])
    title(2,PAGES[2][0])
    script.append(0x24)
    text(PAGES[2][1])
    script.extend(base[0x5555f2:0x5555fb])
    text(PAGES[3][0])
    script.extend(base[0x555603:0x555605])
    resume=pc()
    script.extend(base[OLD:LIMIT])
    check(pc()<0x556000 and len(masks)==704 and len(meta)==len(table)==72,"Overflow")
    return dict(script=bytes(script),bits=bits,names=names,mid=mid,resume=resume,limit=pc(),
                masks=bytes(masks),table=bytes(table),meta=bytes(meta))


def assembly():
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-o","code.o",r.ROOT/"asm/throne_sisters.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def build(base):
    check(r.sha(base) in j.COMBINED.values(),"Expected guarded Julian image")
    info=compile_event(base)
    code=assembly()
    check(len(code)<256 and r.sha(base[0x556000:0x5561c8])==
          "a58875a1b738ecfe2240f999c71fdc92af67ef1d98bba5ebc2a95fcaecdce609","Changed reader")
    for lo,hi in ((LIMIT,info["limit"]),(0x55626c,0x5562b4),(0x556d00,0x5572c0)):
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000],"Occupied script or masks")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x55626c,info["table"]),(0x556d00,code),(0x556f00,info["meta"]),
                     (0x557000,info["masks"]),(0x556034,bytes.fromhex("5c006d55ea")),
                     (0x55611a,bytes.fromhex("5c206d55")),(0x55619f,bytes.fromhex("5c606d55"))):
        out[pos:pos+len(data)]=data
    a.event_direct.SLOT.pack_into(out,t.SLOT,t.START&65535,0x55,info["limit"]&65535)
    struct.pack_into("<H",out,0x55608c,info["limit"]&65535)
    struct.pack_into("<H",out,0x5560a3,180)
    for pc in info["bits"][167:]:
        byte,bit=divmod(pc-0x550000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x541000+byte]&(1<<bit),"Bad Latin marker")
        out[0x541000+byte]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


HASHES={"AA":"cd6ab13ba37a0bef2e96a6a319bd44f1c70f365f773da3661620a2bbeeb5ce4e",
        "AB":"800d2191c14c6889b65caed03ec904524724e70f7c7e4cddcb3ad2b7dc7568a2",
        "BA":"062ae9338f87a526f883cb24e8df8aa8b391c5a6ed130b5ca8841d06b0510acf",
        "BB":"fd7cdcfd5870c33faebd2a1b4e204089785592e81e1292c0c8a2cd289d0a580c"}
SHA=HASHES["BB"]
AREAS=((t.SLOT,t.SLOT+5),(0x541ab5,0x541ad3),(START,0x555a90),(0x556034,0x556039),
       (0x55608c,0x55608e),(0x5560a3,0x5560a5),(0x55611a,0x55611e),(0x55619f,0x5561a3),
       (0x55626c,0x5562b4),(0x556d00,0x556dac),(0x556f00,0x556f48),(0x557000,0x5572c0))
STAMPS=(*j.stamps("B","B"),73562,73764)
EDITS=tuple((slot,name)for slot in SLOTS for name in ("I","W","Jo","WW","Luna","WWWWWWWW"))


def actions():
    keys,shots,start=j.actions("B","B")
    shots.update({v:f"speech{i}" for i,v in enumerate(STAMPS)})
    return keys,shots,start


def worker(digest,*args):
    route=actions()
    with patch.object(t,"actions",return_value=route),patch.object(t,"STAMPS",STAMPS):
        t.worker(digest,*args)


def capture(folder,image,*,candidate=SHA,checkpoint=None,slot=None,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Unknown sisters image")
    if checkpoint:
        check((slot,name) in EDITS and digest==candidate,"Wrong keyboard case")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.throne_sisters",digest]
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
    check(r.sha(base)==PARENT and image==build(base) and r.sha(image)==SHA,"Wrong trial")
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
        for slot,name in EDITS:
            capture(root/f"before{slot}-{name}",base,candidate=PARENT,
                    checkpoint=root/"control/address.bin",slot=slot,name=name)


def read(folder,digest,*,assisted=False):
    with patch.object(t,"STAMPS",STAMPS):
        return t.read(folder,digest,assisted=assisted)


def verify_probes(root,base,image):
    with patch.object(t,"compile_event",return_value=compile_event(base)):
        return t.verify_probes(root,base,image)


def panels(folder,slot=None,name=None):
    """Model each window separately. The upper box tracks the actor as she moves."""
    from . import latin,grant_check
    result=[]
    for index in (11,12):
        raw=grant_check.foreground(folder/f"speech{index}.png")
        ink={(k%256,k//256) for k,v in enumerate(raw) if v}
        upper,lower=(PAGES[:2] if index==11 else PAGES[2:])
        x0=min(x for x,y in ink if 55<=y<71)-1
        if slot is None:
            check(x0==72,"Default speaker moved")
        check(x0 in (64,72,80),"Unexpected upper position")
        x1,y1=(64,159) if index==11 else (80,175)
        expected=set()
        for left,top,texts in ((x0,55,upper),(x1,y1,lower)):
            for row,text in enumerate(texts):
                line=text if slot is None else text.replace(ACTORS[slot][0],name)
                expected.update((left+x,top+row*16+y)for x,y in latin.compose(line,a.batch.FONT)[0])
        check(ink==expected,f"{folder.name} panel {index} differs by {len(ink^expected)} pixels")
        gaps=[]
        for left,top,delta in (((x0,55,28),(64,175,29)) if index==11 else ((x0,55,28),)):
            xs={x-left for x,y in ink if top<=y<top+16}
            gap=min(x for x in xs if x>=delta)-max(x for x in xs if x<delta)-1
            check(gap==5,"Changed name gap")
            gaps.append(gap)
        result.append(dict(ink=len(ink),gaps=gaps,upper=x0))
    return result


def exchange(rows,info=None,slot=None,name=None):
    section=[v for v in rows if 73460<=int(v[0])<=73842]
    taps=[k for k,v in enumerate(section) if v[5]=="7ED56D"]
    actors=[s for s in SLOTS for _ in range(1+int(info is not None and s==slot and len(name)<=2))]
    check(len(taps)==len(actors),"Changed live calls")
    for k,s in zip(taps,actors):
        raw=a.camp_widths.encoded(name)[:len(name)] if slot==s else bytes.fromhex(ACTORS[s][1])
        data=section[k:k+len(raw)+1]
        check(len(data)==len(raw)+1 and all(row[9].startswith(raw.hex()) and row[8]=="1" and
              int(row[6],16)==0xd56d+len(raw) and int(row[5],16)==0x7ed56d+i for i,row in enumerate(data)),
              "Changed name expansion")
    pcs=[int(v[5],16)for v in section]
    first,second=(info["mid"],info["resume"]) if info else (0x5555dc,OLD)
    if info:
        # Each 4E 01 skips its following 50, just as in the Thomas reply.
        idx=pcs.index(first)
        check(pcs[idx-7:idx]==[*range(first-17,first-2,3),first-2,first-1],"Bad timing skip")
    holds=[]
    for i,pc in enumerate((first,second)):
        start=pcs.index(pc)
        count=pcs.count(pc)
        check(pcs[start:start+count]==[pc]*count and
              count==min((128,132)[i],len(pcs)-start),"Wrong timed hold")
        check(int(section[start][0])<=STAMPS[11+i]<int(section[start][0])+count+1,
              "Reply missed capture")
        holds.append([int(section[start][0]),count])
    return dict(names=[int(section[k][0])for k in taps],holds=holds)


def verify_edits(root,base,*,candidate=SHA):
    results={}
    info=compile_event(base)
    for slot,name in EDITS:
        folder=root/f"edit{slot}-{name}"
        rows,_=read(folder,candidate,assisted=True)
        check(all(v[13]==a.camp_widths.encoded(name).hex() and v[1]=="B59" for v in rows),
              "Unexpected assisted state")
        t.panels(folder,slot,name)
        f.panels(folder,slot,name)
        j.panels(folder)
        before=root/f"before{slot}-{name}"
        original,_=read(before,PARENT,assisted=True)
        check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
                  for u,v in zip(original,rows)),"Changed assisted party or map")
        borders(before,folder)
        results[folder.name]=dict(panels=panels(folder,slot,name),control=exchange(original,None,slot,name),
                                  **exchange(rows,info,slot,name))
    return results


def borders(left,right):
    from PIL import Image
    for page in (11,12):
        key=f"speech{page}.png"
        with Image.open(left/key) as before,Image.open(right/key) as after:
            for y,stop in ((51,55),(103,108),(156,159),(207,211)):
                band=(0,y,256,stop)
                check(before.crop(band).tobytes()==after.crop(band).tobytes(),f"Changed window on page {page}")


def verify_pair(root,base,*,candidate=SHA):
    info=compile_event(base)
    left,right=root/"control",root/"trial"
    before,old=read(left,PARENT)
    after,new=read(right,candidate)
    check(old==new,"Capture times differ")
    for filename in ("trace.tsv","battle.tsv","entry.bin","boss.tsv","boss.z"):
        check((left/filename).read_bytes()==(right/filename).read_bytes(),"Changed earlier recording "+filename)
    boss=(left/"boss.tsv").read_text().splitlines()
    check([int(v.split()[0])for v in boss]==list(range(t.lp.FIGHT,t.lp.RESULT+1)),"Incomplete throne fight")
    for label in old.values():
        if label not in ("speech11","speech12"):
            check((left/(label+".png")).read_bytes()==(right/(label+".png")).read_bytes(),
                  "Changed surrounding picture "+label)
    borders(left,right)
    check(before[:t.ENTRY-51629]==after[:t.ENTRY-51629],"Changed approach")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
              for u,v in zip(before,after)),"Changed event, activity, map, party or random cursor")
    check([pc for pc,_ in groupby(int(v[5],16)for v in after)if pc in info["bits"]]==info["bits"],
          "Unexpected marker order")
    control=exchange(before)
    trial=exchange(after,info)
    check(control["holds"]==trial["holds"]==[[73508,128],[73707,132]],"Changed speaker timers")
    check(control["names"]==[73466,73486,73678] and trial["names"]==[73467,73496,73679],
          "Changed live name clocks")
    for start,end in ((t.ENTRY,73465),(73707,t.END)):
        for tick in range(start,end):
            u=before[tick-51629].copy()
            pc=int(u[5],16)
            if t.START<=pc<LIMIT:
                if pc>=OLD:
                    u[5]=f"{pc+info['resume']-OLD:06X}"
                u[6]=f"{info['limit']&65535:04X}"
            check(u[:12]==after[tick-51629][:12],f"Unexpected control change at {tick}")
    check([int(v[0])for v in after if v[5]=="5556D7"]==list(range(73977,74001)),"Changed later pause")
    for tick,event in ((71860,"B45"),(t.ENTRY,"B59"),(74459,"B37"),(74656,"B5F"),(74801,"B6A")):
        check(after[tick-51629][1]==event,"Changed outcome")
    return dict(boss=len(boss),field=len(after),control=control,trial=trial,panels=panels(right),
                prior=j.panels(right),aligned=t.END-73707,pause=[73977,74000])


def verify(root,base,image):
    check(r.sha(base)==PARENT and build(base)==image and r.sha(image)==SHA,"Unexpected audience image")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=verify_probes(root,base,image),
                controller=verify_pair(root,base),edits=verify_edits(root,base))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Ellen and Sarah</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B59 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>Ellen and Sarah</h1>
<p>Monika turns to the sisters after Julian’s reply. Both captures follow Khalid’s route from power-on. The positions of the windows and the two timed holds match in each pair.</p>
<nav><a href="#names">Edited names</a><a href="#after">Next scene</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for i,actor,first,second in ((11,"Ellen",71655,71663),(12,"Sarah",71675,71683)):
        page.append(f"<h2>{actor} · frame {STAMPS[i]:,}</h2><section>")
        frame("control",f"speech{i}","Japanese")
        frame("trial",f"speech{i}",f"Steam {first} and {second}")
        page.append("</section>")
    page.append('''<h2 id="names">Edited names · assisted</h2>
<p>These tests change the player slot and keyboard name at the audience checkpoint. Each pair uses the same edit. The title and the name remain five pixels apart. The punctuation stays with the name.</p>''')
    for slot in SLOTS:
        page.append("<h3>"+ACTORS[slot][0]+"</h3><section>")
        for who,name in EDITS:
            if who==slot:
                frame(f"edit{slot}-{name}","speech12" if slot==2 else "speech11",ACTORS[slot][0]+" → "+name)
        page.append("</section>")
    page.append('''<h2>Following a moving speaker</h2>
<p>Changing Ellen’s name to eight W’s makes Sarah’s upper window open eight pixels farther left than in the default playthrough. This follows the original behavior. Both recordings below have the same window borders.</p><section>''')
    frame("before1-WWWWWWWW","speech12","Japanese · Ellen edited")
    frame("edit1-WWWWWWWW","speech12","English · Ellen edited")
    page.append('''</section><h2 id="after">After the sisters</h2>
<p>Katarina’s exchange is still in Japanese. Both recordings wait for the same button press at frame 74,000 and show the same reward.</p><section>''')
    frame("trial","katarina","Katarina · next pause")
    frame("trial","reward","Reward")
    return "".join(page)+'</section><code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1],*([Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]]if len(sys.argv)>2 else []))
