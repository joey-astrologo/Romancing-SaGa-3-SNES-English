"""Continue Monika's thanks after Mikhail's public address in B59."""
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

from . import throne_return as t
from .remaster import check

lp=t.lp
a=t.a
r=t.r
ROOT=r.WORK/"throne-follow"
SOURCE=t.ROOT/"evidence/test.sfc"
PARENT=t.SHA
DATA="6f3e9de6ec7ee56306d030cdd0a762b41816bd196afe2ea655b2fa37c742d299"
SCENE="906144611508b318810bd00e51492c4e1795c2ebfc5deaa287e7e4a3606e04ec"
START=0x55538d
OLD=0x5553e3
LIMIT=0x5558bc
LINES=(71589,71593,71598,71612,71620)
THANKS=("your prowess with a blade","saw us through. Thank you.")
REPLY=("I'm just a sword for hire.","Save your thanks for","someone else.")
THOMAS=("thank you for helping us.",)
RETAIN=("Your kindness humbles me,","Milady.")


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 71589 AND 71620 ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==DATA,"Changed Steam thanks")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    rev["謝"]=bytes.fromhex("23c7")
    ja=[b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(j) if not v.startswith(";")]))
        for _,j,_ in cells]
    en=["".join(t.NAMES[int(v[-2:],16)][0] if v.startswith("*NPCname") else " " if v=="*newline" else v
                 for v in json.loads(e)).strip() for _,_,e in cells]
    check(en==["Sir Khalid,"," ".join(THANKS)," ".join(REPLY),"Sir Thomas, "+" ".join(THOMAS)," ".join(RETAIN)],
          "Changed wording")
    native=ja[0]+ja[1]+bytes.fromhex("3c0013234f300805")+ja[2]+bytes.fromhex("2b382a2a2b104b0229")+ja[3]+bytes.fromhex("3c0213234f300805")+ja[4]
    rom=r.rom_bytes()
    check(rom[0x3ccb18:0x3ccb7b]==native and list(a.sfc.occurrences(native,a.sfc.search_space(rom)))==[0x3ccb18],
          "Wrong audience exchange")
    return native


def bitmap(image):
    return [0x550000+i*8+j for i,v in enumerate(image[0x541000:0x542000])for j in range(8)if v&(1<<j)]


def compile_event(base):
    check(r.sha(base[t.START:LIMIT])==SCENE and base[START+1:OLD]==source()[:-14],"Wrong prior B59")
    previous=bitmap(base)
    check(len(previous)==77 and previous[-12]==OLD and previous[-1]==0x555416,"Changed Thomas markers")
    script=bytearray()
    table=bytearray(base[0x556200:0x556248])
    masks=bytearray()
    bits=previous[:-12]
    names={}
    def pc():
        return START+len(script)
    def mark(data):
        bits.append(pc())
        script.extend(data)
    def speaker(slot):
        name,raw=t.NAMES[slot]
        raw=bytes.fromhex(raw)
        title=f"Sir {name},"
        mark(next(a.cartridge.encode_blocks(title,4,a.batch.FONT)))
        script.extend([0x4a,slot])
        names[pc()]=slot
        table.extend(struct.pack("<HHH",pc()&65535,0x6800+len(masks),0xd56d+len(raw))+
                     raw[:2]+raw[-2:]+struct.pack("<H",0x1c))
        masks.extend(a.name_window.default_masks(title,a.batch.FONT,5)[64:])
        script.append(0x24)
    def rows(lines,width=9):
        for j,line in enumerate(lines):
            count=(a.batch.width(line)+15)//16
            blocks=list(a.cartridge.encode_blocks(line,count,a.batch.FONT,limit=10))
            check(len(blocks)<=width,"Line overflow")
            for block in blocks:
                mark(block)
            if len(blocks)<width and j+1<len(lines):
                script.append(0x24)
    # Widen only the first upper bubble. Keep the lower reply in the
    # original medium preset and restore the existing Thomas sequence.
    script.extend(bytes.fromhex("4f1d29"))
    speaker(4)
    rows(THANKS,14)
    script.append(0x4d)
    script.extend(base[0x55539d:0x5553a5])
    rows(REPLY)
    script.extend(base[0x5553c3:0x5553cc])
    speaker(3)
    rows(THOMAS)
    script.extend(base[0x5553db:OLD])
    resume=pc()
    script.extend(base[OLD:LIMIT])
    bits.extend(resume+i-OLD for i in previous[-12:])
    check(pc()<0x556000 and len(masks)==512 and len(table)==96,"Overflow")
    return dict(script=bytes(script),table=bytes(table),masks=bytes(masks),names=names,bits=bits,
                limit=pc(),resume=resume)


def prefix():
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        (directory/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-o","code.o",r.ROOT/"asm/throne_follow.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (directory/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected standalone B59")
    info=compile_event(base)
    code=bytearray(t.assemble(info))
    check(code[0x19f:0x1a4]==bytes.fromhex("e03000d01d"),"Changed prefix guard")
    code[0x19f:0x1a4]=bytes.fromhex("5c006a55ea")
    check(base[LIMIT:info["limit"]]==base[LIMIT-0x400000:info["limit"]-0x400000] and
          base[0x556248:0x556260]==base[0x156248:0x156260] and
          base[0x556800:0x556a17]==base[0x156800:0x156a17],"Occupied B59 extension")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x556000,code),(0x556200,info["table"]),(0x556800,info["masks"]),(0x556a00,prefix())):
        out[pos:pos+len(data)]=data
    a.event_direct.SLOT.pack_into(out,t.SLOT,t.START&65535,0x55,info["limit"]&65535)
    for addr in bitmap(base)[-12:]:
        idx,bit=divmod(addr-0x550000,8)
        out[0x541000+idx]&=255^(1<<bit)
    for addr in info["bits"]:
        idx,bit=divmod(addr-0x550000,8)
        check(0x50<=out[addr]<=0x5f,"Invalid marker")
        out[0x541000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="c810f877453b3b3cb7614b28fab3f72cc6c42f7ff8dc1fda4b3d4bc40f03368b"
AREAS=((t.SLOT,t.SLOT+5),(0x541a72,0x541a9b),(START,0x555978),(0x556080,0x5560b0),
       (0x55619f,0x5561a4),(0x556248,0x556260),(0x556800,0x556a17))
STAMPS=(*t.STAMPS,72790,72965)
EDITS=(*t.EDITS,(4,"W"),(4,"WWWWWWWW"),(3,"W"),(3,"WWWWWWWW"))


def actions():
    buttons,shots,start=t.actions()
    shots.update({v:f"speech{i}" for i,v in enumerate(STAMPS)})
    return buttons,shots,start


def worker(digest,checkpoint=None,slot=None,name=None):
    route=actions()
    with patch.object(t,"actions",return_value=route),patch.object(t,"STAMPS",STAMPS):
        t.worker(digest,checkpoint,slot,name)


def capture(folder,image,*,candidate=SHA,checkpoint=None,slot=None,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Unknown audience build")
    if checkpoint:
        check((slot,name) in EDITS and digest==candidate,"Invalid assisted edit")
        a.camp_widths.encoded(name)
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.throne_follow",digest]
            if checkpoint:
                args.extend([str(checkpoint.resolve()),str(slot),name])
            subprocess.run(args,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=360,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed image")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".json",".png",".bin",".z"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(digest)


def record(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong B59 extension")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    capture(root/"control",base)
    capture(root/"trial",image)
    for slot,name in EDITS:
        capture(root/f"edit{slot}-{name}",image,checkpoint=root/"trial/address.bin",slot=slot,name=name)
    t.probes(root,image)


def verify_probes(root,base,image):
    info=compile_event(base)
    with patch.object(t,"compile_event",return_value=info):
        return t.verify_probes(root,base,image)


def panels(folder,slot=None,name=None):
    """Require exact text in both layers, down to the final period and comma."""
    from . import latin,grant_check
    result=[]
    for i,(actor,x0,y0,upper,lower) in enumerate(((4,16,39,THANKS,REPLY),(3,32,55,THOMAS,RETAIN)),7):
        person=name if actor==slot else t.NAMES[actor][0]
        layers=((x0,y0,(f"Sir {person},",*upper)),(x0,159,lower))
        raw=grant_check.foreground(folder/f"speech{i}.png")
        actual={(k%256,k//256) for k,v in enumerate(raw) if v}
        expected={(left+x,top+y+16*j) for left,top,rows in layers for j,line in enumerate(rows)
                  for x,y in latin.compose(line,a.batch.FONT)[0]}
        check(actual==expected,f"{folder.name} frame {i} differs by {len(actual^expected)} pixels")
        title={x-x0 for x,y in actual if y0<=y<y0+16}
        gap=min(v for v in title if v>=16)-max(v for v in title if v<16)-1
        check(gap==5,"Bad title spacing")
        result.append(dict(name=person,ink=len(actual),gap=gap))
    return result


def follow(rows,info,slot=None,name=None):
    """Check both source timers and the preserved 4E skip after Thomas’s reply."""
    spoken=[v for v in rows if 72571<=int(v[0])<=STAMPS[-1]-1]
    live=[i for i,v in enumerate(spoken)if v[5]=="7ED56D"]
    check(len(live)==2,"Wrong number of audience names")
    for i,actor in zip(live,(4,3)):
        raw=a.camp_widths.encoded(name)[:len(name)] if actor==slot else bytes.fromhex(t.NAMES[actor][1])
        targets=spoken[i:i+len(raw)+1]
        check(len(targets)==len(raw)+1 and all(v[8]=="1" and int(v[5],16)==0x7ed56d+j and
              int(v[6],16)==0xd56d+len(raw) and v[9].startswith(raw.hex()) for j,v in enumerate(targets)),
              "Wrong Sir lookup")
    pcs=[int(v[5],16) for v in spoken]
    reply=info["resume"]
    skip=reply+54
    idx=pcs.index(reply)
    check(pcs[idx:idx+16]==info["bits"][-12:]+[skip,skip+3,skip+4,skip+5],
          "Changed Thomas reply or guard")
    check(pcs.count(0x55545e)==116 and pcs.count(0x555462)==34 and pcs[-1]==skip+5,
          "Changed reply timers")
    return dict(live=[int(spoken[i][0])for i in live],thomas=int(spoken[idx][0]))


def normalized(row,info):
    """Normalize only the changed B59 pointers and leave nested calls alone."""
    values=row.copy()
    pc=int(values[5],16)
    if t.START<=pc<LIMIT:
        if pc>=OLD:
            values[5]=f"{pc+info['resume']-OLD:06X}"
        values[6]=f"{info['limit']&65535:04X}"
    return values


def verify_pair(root,base,*,control=PARENT,candidate=SHA):
    from PIL import Image,ImageChops
    info=compile_event(base)
    old=t.compile_event(base)
    left,right=root/"control",root/"trial"
    with patch.object(t,"STAMPS",STAMPS):
        before,before_shots=t.read(left,control)
        after,after_shots=t.read(right,candidate)
    check(before_shots==after_shots,"Changed schedule")
    for f in ("trace.tsv","battle.tsv","entry.bin","boss.tsv","boss.z"):
        check((left/f).read_bytes()==(right/f).read_bytes(),f"Earlier campaign changed at {f}")
    boss=(left/"boss.tsv").read_text().splitlines()
    check([int(v.split()[0]) for v in boss]==list(range(lp.FIGHT,lp.RESULT+1)),"Incomplete battle")
    for label in before_shots.values():
        if label not in ("speech7","speech8","katarina"):
            check((left/(label+".png")).read_bytes()==(right/(label+".png")).read_bytes(),
                  "Unexpected image change at "+label)
    with Image.open(left/"katarina.png") as l,Image.open(right/"katarina.png") as h:
        diff=ImageChops.difference(l.convert("RGB"),h.convert("RGB")).getbbox()
        check(diff==(232,162,240,167),"Changed Katarina picture beyond blinking arrow")
    check(before[:t.ENTRY-51629]==after[:t.ENTRY-51629],"Earlier route changed")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13] for u,v in zip(before,after)),
          "Map, activity, event, party or random cursor changed")
    check(t.speech(before,old)==t.speech(after,old),"Opening speech changed")
    check([pc for pc,_ in groupby(int(v[5],16)for v in after)if pc in info["bits"]]==info["bits"],
          "Wrong B59 marker order")
    for lo,hi,delay in ((t.ENTRY,72662,0),(72888,73804,11),(73815,t.END,0)):
        for stamp in range(lo,hi):
            u=normalized(before[stamp-51629],info)
            v=after[stamp-51629+delay]
            check(u[1:11]==v[1:11],f"Unexpected cursor or name at {stamp}")
    for stamp,event,pc in ((71860,"B45",0xfcc890),(t.ENTRY,"B59",t.START),(73815,"B59",0x5555bf),
                           (74000,"B59",0x5555bf),(74459,"B37",0xfcc72c),(74656,"B5F",0xfcd2eb),
                           (74801,"B6A",0xfcd6dd),(t.END-1,"B6A",0xfcd6e6)):
        v=after[stamp-51629]
        check(v[1]==event and int(v[5],16)==pc,f"Changed audience outcome at {stamp}")
    return dict(boss=len(boss),field=len(after),aligned=t.END-73815,delay=11,blink=list(diff),
                previous=t.panels(right),panels=panels(right),exchange=follow(after,info))


def verify_edits(root,base,*,candidate=SHA):
    results={}
    old=t.compile_event(base)
    info=compile_event(base)
    for slot,name in EDITS:
        folder=root/f"edit{slot}-{name}"
        with patch.object(t,"STAMPS",STAMPS):
            rows,_=t.read(folder,candidate,assisted=True)
        check(all(v[13]==a.camp_widths.encoded(name).hex() and v[1]=="B59" for v in rows),
              "Unexpected assisted name")
        results[folder.name]=dict(address=t.speech(rows,old,slot,name),previous=t.panels(folder,slot,name),
                                  panels=panels(folder,slot,name),exchange=follow(rows,info,slot,name))
    return results


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Unknown throne follow-up")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=verify_probes(root,base,image),
                campaign=verify_pair(root,base),edits=verify_edits(root,base))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Monika thanks Khalid and Thomas</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1.25rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; EVENT B59 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>Monika thanks Khalid and Thomas</h1>
<p>These two Snes9x runs follow Khalid from power-on to the royal audience. Each pair shows the same recorded frame. The game advances both exchanges automatically.</p>
<nav><a href="#names">Edited names</a><a href="#timing">Timing</a><a href="results.json">Measurements</a></nav>''']
    def picture(folder,key,label):
        data=b64encode((root/folder/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for i,title,detail in ((7,"Khalid","The native wide window keeps Khalid’s name and the full thank-you on screen. His answer uses the original lower window."),
                           (8,"Thomas","Thomas’s reply was already translated. The upper window now displays Monika’s full line.")):
        page.append(f"<h2>{title} · frame {STAMPS[i]:,}</h2><p>{detail}</p><section>")
        picture("control",f"speech{i}","Before")
        picture("trial",f"speech{i}","After")
        page.append("</section>")
    page.append('''<h2 id="names">Edited names · assisted</h2>
<p>These checks load a checkpoint at the start of the audience and set the player’s name and slot directly. The title and the live name remain five pixels apart. The nine captured frames per case include Mikhail’s preceding address.</p>''')
    for actor,label,index in ((4,"Khalid",7),(3,"Thomas",8)):
        page.append(f"<h3>{label}</h3><section>")
        for slot,name in EDITS:
            if slot==actor:
                picture(f"edit{slot}-{name}",f"speech{index}",f"{label} → {name}")
        page.append("</section>")
    page.append('''<h2 id="timing">The next button press</h2>
<p>Thomas’s reply begins 11 frames later. Both recordings are waiting by frame 73,815. At frame 73,970 the only difference is the blinking arrow. A press at 74,000 advances both. The pictures of the reward and the next prompt match.</p><section>''')
    for folder in ("control","trial"):
        picture(folder,"katarina","Before · waiting" if folder=="control" else "After · waiting")
    picture("trial","reward","Reward")
    picture("trial","after","Next prompt")
    page.append('</section><p>The remaining Japanese lines in these frames are outside this trial.</p><code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>')
    return "".join(page)


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1],*([Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]] if len(sys.argv)>2 else []))
