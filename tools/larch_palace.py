"""Khalid and Mikhail confront the occupant of Loanne's throne in 861."""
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

from . import larch
from .remaster import check

r=larch.r
a=larch.palace
ROOT=r.WORK/"larch-palace"
SOURCE=larch.ROOT/"full/test.sfc"
PARENT=larch.FULL
DATA="644c2c9f15b8adfe36e29a6226983a7a750d63ec59df6b3e009f112ec7d1263f"
SLOT=a.directory_trial.TABLE+0x861*5
START=0x536800
NAMES={"*place $08":("places",8,"Loanne","ac82e598",b"\x3b\x08"),
       "*NPCname $30":("characters",0x30,"Godwin","cfd984b0ae",b"\x4a\x30")}
PAGES={
    62231:(("Why, if it isn't the","marquis of Loanne!"),
           ("I'm sure you were","expecting to see Godwin,"),
           ("but that blithering","idiot is long gone."),
           ("Useless human...",)),
    62248:(("I understand now. Godwin was","dancing to your tune. What do you","want? Who sent you?"),
           ("Wait. Before you answer,","get off my throne."),
           ("You've sullied the sacred Palace","of Loanne enough already!")),
    62273:(("Ah, yes. This fancy chair was made","for Ferdinand, the legendary general",
            "of the Matriarch, correct?"),
           ("The chair surprisingly contours to","my fiendish bottom. If you want it,",
            "come and take it, puny humans."))
}
SPANS={62231:(0x3c3446,0x3c3475),62248:(0x3c347d,0x3c34e4),62273:(0x3c34ec,0x3c3559)}
ORIGINAL=(0xfc344f,0xfc3466,0xfc3474,0xfc34ac,0xfc34c7,0xfc34e3,0xfc351f,0xfc3558)
LIVE={(1,1):("*place $08",3),(2,1):("*NPCname $30",4),
      (5,0):("*NPCname $30",5),(7,1):("*place $08",0)}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 62230 AND 62273 ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed palace source")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for category,slot,en,raw,_ in NAMES.values():
            match=db.execute("SELECT unity_en,raw FROM slots WHERE category=? AND slot=?",(category,slot)).fetchone()
            check(match is not None and match[0]==en and match[1].rstrip(b'P')==bytes.fromhex(raw),"Wrong name")
    rom=r.rom_bytes()
    # 黒幕 and 目的 in the original dialogue identify two unmapped kanji.
    rev.update({"幕":bytes.fromhex("23f1"),"的":bytes.fromhex("2239"),"*place $08":b"\x3b\x08"})
    for line,jp,en in rows:
        ja=[v for v in json.loads(jp) if not v.startswith(";")]
        if line==62248:
            # The Japanese SFC line wraps after 男爵を without a newline byte.
            check(ja[1:4]==["*NPCname $FD","を","*newline"],"Expected Japanese title")
            del ja[3]
        raw=b"".join(a.sfc.control(v) or rev[v] for v in a.sfc.symbols(ja))
        lo,hi=SPANS[line]
        check(rom[lo:hi]==raw and list(a.sfc.occurrences(raw,a.sfc.search_space(rom)))==[lo],
              "Unmatched Japanese passage "+str(line))
        words="".join(NAMES[v][2] if v in NAMES else "|" if v=="*pause" else "" if v=="*newline" else v
                      for v in json.loads(en))
        check([s.strip() for s in words.split("|")]==[" ".join(page) for page in PAGES[line]]+[""],
              "Changed Steam dialogue "+str(line))
    return rom


def compile_event():
    rom=source()
    masks,table,data=bytearray(),bytearray(),bytearray()
    moved={}
    names={}
    waits=[]
    bits=[]
    pos=0x3c3413
    def pc():
        return START+len(data)
    def copy(stop):
        nonlocal pos
        while pos<stop:
            moved[pos+0xc00000]=pc()
            data.append(rom[pos])
            pos+=1
    def emit(blocks):
        for block in blocks:
            bits.append(pc())
            data.extend(block)
    for line,(lo,hi) in SPANS.items():
        copy(lo)
        for i,rows in enumerate(PAGES[line]):
            for j,row in enumerate(rows):
                # The nine blocks ending Godwin, already advance the row.
                if (i or j) and not (line==62231 and i==2 and not j):
                    data.append(0x24)
                n=(a.batch.width(row)+15)//16
                blocks=list(a.cartridge.encode_blocks(row,n,a.batch.FONT,limit=9 if line==62231 else 13))
                live=LIVE.get((len(waits)+1,j))
                if not live:
                    emit(blocks)
                    continue
                token,k=live
                _,_,word,hexdata,command=NAMES[token]
                raw=bytes.fromhex(hexdata)
                end=k+len(raw)
                left=a.batch.width(row.split(word)[0])-1
                check(k*16<=left and left+a.batch.width(word)<=end*16 and end<=n,"Name clips "+row)
                emit(blocks[:k])
                data.extend(command)
                names[pc()]=hexdata
                table.extend(struct.pack("<HHH",pc()&65535,0x7200+len(masks),0xd56d+len(raw))+raw[:4]+raw[-2:])
                masks.extend(a.name_window.default_masks(row,a.batch.FONT,n)[64*k:64*end])
                emit(blocks[end:])
            waits.append(pc())
            data.append(0x2c)
        pos=hi
    copy(0x3c3588)
    check(len(data)<0x800 and len(masks)==1152 and len(table)==48,"Occupied throne area")
    return dict(script=bytes(data),masks=bytes(masks),table=bytes(table),bits=bits,names=names,
                waits=waits,moved=moved,limit=pc())


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        (directory/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'Limit={info["limit"]&65535}',"-o","code.o",
                        r.ROOT/"asm/larch_palace.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (directory/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected Larch FULL")
    info=compile_event()
    code=assemble(info)
    check(base[START:0x538000]==base[0x136800:0x138000] and not any(base[0x540d00:0x541000])
          and not any(base[SLOT:SLOT+5]) and len(code)<=256
          and base[0x534627:0x53462b]==bytes.fromhex("5c2a2154"),"Occupied throne allocation")
    out=bytearray(base)
    for p,data in ((0x534627,bytes.fromhex("5c007053")),(START,info["script"]),(0x537000,code),
                   (0x537100,info["table"]),(0x537200,info["masks"])):
        out[p:p+len(data)]=data
    a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x53,info["limit"]&65535)
    for pc in info["bits"]:
        byte,bit=divmod(pc-0x530000,8)
        check(not out[0x540000+byte]&(1<<bit) and 0x50<=out[pc]<=0x5f,"Occupied marker")
        out[0x540000+byte]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


TAPS=(66585,66670,66755,66925,67095,67265,67435,67605,67775)
actions860=a.actions


def actions(translated=True):
    moves,shots,start=actions860()
    shots={k:v for k,v in shots.items() if k<66000}
    def until(t,key=None):
        moves.extend([key]*(t-a.FIRST-len(moves)))
    until(66380,a.CORE.UP)
    shots[66379]="entry"
    for i,tick in enumerate(TAPS,1):
        if i==2 and not translated:
            continue
        until(tick)
        shots[tick-12]=f"throne{i}"
        until(tick+5,a.CORE.A)
    until(68030)
    # First round. Khalid scrolls down twice, Mikhail once, Katarina up.
    # Continue confirming the remembered commands on the next turns.
    key={1:a.CORE.DOWN,2:a.CORE.DOWN,6:a.CORE.DOWN,10:a.CORE.UP}
    for i in range(175):
        until(68035+i*40,key.get(i,a.CORE.A))
        until(68070+i*40)
    for i,label in ((2,"khalid"),(6,"mikhail"),(10,"katarina"),(40,"strike"),
                    (92,"counter"),(169,"after")):
        shots[68030+40*i+39]=label
    return moves,shots,start


SHA="138bc0f8054f9529287c80d426e51c55a0efde62b814a9e57fd29a097a9bd1b7"
FIGHT=67845
RESULT=74012
END=74829


def worker(digest):
    """Cold boot with extra independent video and combat memory checks."""
    import ctypes
    lib=a.library()
    run=a.CORE.run
    refresh=None
    now=0
    def record(*args,**kwargs):
        button=a.CORE.button
        def press(t,hero):
            nonlocal now
            now=t
            return button(t,hero)
        class Tap:
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                nonlocal refresh
                @type(callback)
                def collect(ptr,w,h,pitch):
                    callback(ptr,w,h,pitch)
                    if ptr and FIGHT<=now<=RESULT:
                        raw=ctypes.string_at(ptr,pitch*h)
                        pixels=b"".join(raw[y*pitch:y*pitch+2*w] for y in range(h))
                        memory=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                        combat=memory[0x2000:0xb000]+memory[0xf000:0xf500]
                        ledger.write(f"{now} {w} {h} {r.sha(pixels)} {r.sha(combat)} "
                                     f"{r.sha(memory[0x10000:])}\n")
                refresh=collect
                lib.retro_set_video_refresh(refresh)
        with open("boss.tsv","w") as ledger,patch.object(a.CORE,"button",press), \
             patch.object(ctypes,"CDLL",return_value=Tap()):
            run(*args,**kwargs)
    with patch.object(a,"actions",lambda:actions(digest!=PARENT)),patch.object(a.CORE,"run",record):
        a.worker(digest)


def capture(folder,image,*,candidate=SHA):
    folder=folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Wrong Larch image")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.larch_palace",digest]
            subprocess.run(args,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".json",".png",".bin"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(digest)


def panels(folder):
    from . import grant_check,latin,camp_original_spacing as spacing
    upper=[]
    lower=[]
    counts=[]
    for line,pages in PAGES.items():
        if line==62273:
            upper=[]
        for rows in pages:
            index=len(counts)+1
            if line==62248:
                lower=(lower+list(rows))[-4:]
            else:
                # The nine-block row on the second page wraps immediately.
                if index==2:
                    upper=[]
                upper=(upper+list(rows))[-(3 if line==62231 else 4):]
            layers=[(16,151,lower),(16,15,upper) if line==62273 else (48,31,upper)]
            mask=grant_check.foreground(folder/f"throne{index}.png")
            actual={(j%256,j//256) for j,v in enumerate(mask) if v}
            expected={(x0+x,y0+y+16*j) for x0,y0,lines in layers for j,text in enumerate(lines)
                      for x,y in latin.compose(text,a.batch.FONT)[0]}
            check(actual==expected,f"Throne page {index} has {len(actual^expected)} wrong pixels")
            for page,x,y,prefix in ((1,48,47,"marquis of"),(2,48,47,"expecting to see"),
                                    (5,16,151,"I understand now."),(5,16,151,"I understand now. Godwin"),
                                    (7,16,199,"of"),(7,16,199,"of Loanne")):
                if index==page:
                    pts={(u-x,v-y)for u,v in actual if y<=v<y+16}
                    check(spacing.gap(pts,a.batch.width(prefix)+4)==5,"Wrong live name gap")
            counts.append(len(actual))
    return counts


def read(folder,digest):
    check((folder/"sha256.txt").read_text()==digest,"Wrong throne replay")
    info=json.loads((folder/"core.json").read_text())
    rows=[s.split() for s in (folder/"field.tsv").read_text().splitlines()]
    check(info["core"]=="Snes9x" and info["frames"]==END and info["route"]=="khalid" and
          [int(v[0]) for v in rows]==list(range(51629,END)) and all(len(v)==14 for v in rows),
          "Incomplete palace route")
    boss=[s.split() for s in (folder/"boss.tsv").read_text().splitlines()]
    check([int(v[0]) for v in boss]==list(range(FIGHT,RESULT+1)) and
          all(v[1:3]==["256","224"] and len(v)==6 and all(len(bytes.fromhex(d))==32 for d in v[3:])
              for v in boss),"Incomplete throne battle")
    return rows,boss,info["captures"]


def stops(rows,shots,info=None):
    ticks=[]
    positions=info["waits"] if info else ORIGINAL
    expected=list(enumerate(TAPS,1))
    if not info:
        expected.pop(1)
    for (index,advance),pc in zip(expected,positions):
        times=[int(v[0]) for v in rows if int(v[5],16)==pc]
        check(len(times)>12 and times==list(range(times[0],advance+1)) and
              shots[str(advance-12)]==f"throne{index}","Changed input or snapshot")
        ticks.append([times[0],times[-1]])
    entries=[i for i,v in enumerate(rows) if v[5]=="7ED56D" and int(v[0])<FIGHT]
    check(len(entries)==4,"Unexpected live name count")
    names=info["names"] if info else {0xfc344c:"ac82e598",0xfc3459:"cfd984b0ae",
                                     0xfc348c:"21162166",0xfc34cb:"ac82e598"}
    for i,(end,raw) in zip(entries,names.items()):
        n=len(bytes.fromhex(raw))
        step=2 if raw=="21162166" else 1
        cursors=list(range(0x7ed56d,0x7ed56d+n+1,step))
        if end==0x536899:  # native row wrap after Godwin,
            cursors.extend([cursors[-1]]*2)
        frames=rows[i:i+len(cursors)]
        check(int(rows[i-1][5],16)==end-2 and int(rows[i+len(frames)][5],16)==end and
              all(v[1]=="B4A" and v[8]=="1" and v[9].startswith(raw) and
                  int(v[5],16)==cursors[j] and int(v[6],16)==0xd56d+n for j,v in enumerate(frames)),
              "Changed name expansion or return")
    return dict(waits=ticks,live=[int(rows[i][0]) for i in entries])


def verify_pair(root,*,candidate=SHA):
    info=compile_event()
    before,old,oldshots=read(root/"control",PARENT)
    after,new,newshots=read(root/"trial",candidate)
    for file in ("trace.tsv","battle.tsv","entry.bin"):
        check((root/"control"/file).read_bytes()==(root/"trial"/file).read_bytes(),"Earlier route changed")
    for frame,label in oldshots.items():
        if not label.startswith("throne"):
            check(newshots[frame]==label and (root/"trial"/(label+".png")).read_bytes()==
                  (root/"control"/(label+".png")).read_bytes(),"Changed scene "+label)
    first=66328-51629
    check(before[:first]==after[:first] and all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12]
          and u[13]==v[13] for u,v in zip(before,after)),"Changed route, movement, party, RNG or name")
    check([int(v[0]) for v in after if v[1]=="B45"]==[*a.RETURN,RESULT],"Changed battle return")
    for frame,event,scene,pc in ((66101,"B49","04F",0x53420f),(66328,"861","04F",START+1),
                                (66333,"B4A","04F",0xfcc905),(67845,"B4A","04F",info["moved"][0xfc3581]),
                                (RESULT,"B45","04F",0xfcc890),(74031,"B42","04F",0xfcc81a),
                                (74054,"B59","04F",0x436000),(END-1,"B59","04F",0x4360d8)):
        v=after[frame-51629]
        check(v[1:3]==[event,scene] and int(v[5],16)==pc,f"Changed palace outcome at {frame}")
    pcs=[pc for pc,_ in groupby(int(v[5],16)for v in after[first:])if pc in info["bits"]]
    check(pcs==info["bits"],"Wrong block order")
    check(all(u[:4]==v[:4] and u[5]==v[5] for u,v in zip(old,new)),"Changed battle video or bank 7F")
    diffs=[(u[0],u[4],v[4]) for u,v in zip(old,new) if u[4]!=v[4]]
    check(r.sha(json.dumps(diffs).encode())=="5030b91dc78b029ed51ab023d588c2d2b81a7a2888ce2a9ffad4d17a64979f00",
          "Unexpected 7E samples during battle")
    return dict(field=len(after),identical_wram=first,control=stops(before[first:],oldshots),
                trial=stops(after[first:],newshots,info),pixels=panels(root/"trial"),
                boss=len(new),differing_7e=[int(x[0]) for x in diffs])


def replay(root,base,trial):
    from . import aspen_expansion
    check(trial==build(base) and r.sha(trial)==SHA,"Wrong throne trial")
    for label,image in (("control",base),("trial",trial)):
        capture(root/label,image)
    a.directory_trial.sweep(root,trial,[],direct=True)
    aspen_expansion.marker_probe(root/"markers53",trial,arrival=True)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong throne trial")
    for sub in ("selector","markers53"):
        check((root/sub/"sha256.txt").read_text().strip()==SHA,"Wrong probe image")
    expected=[]
    for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes()):
        first,bank,last=a.event_direct.SLOT.unpack_from(image,a.directory_trial.TABLE+n*5)
        if not bank:
            first,bank,last=lo&65535,0xc0+(lo>>16),hi&65535
        expected.append(f"{n:03X}\t{bank:02X}\t{first:04X}\t{last:04X}\t1")
    check(len(expected)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==expected,
          "Unexpected event lookup")
    previous={0x530000+8*i+j for i,x in enumerate(base[0x540000:0x541000]) for j in range(8) if x&(1<<j)}
    markers=previous|set(compile_event()["bits"])
    samples=bytes(49 if 0x530000+i-1 in markers else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(previous)==1447 and len(markers)==1610 and (root/"markers53/routes.bin").read_bytes()==samples,
          "Wrong glyph routing")
    return dict(parent=PARENT,sha256=SHA,slots=len(expected),markers=len(markers),samples=len(samples),
                campaign=verify_pair(root))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    body=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · The throne room</title>
<style>
body{background:#191721;color:#f5f2f0;font:17px/1.55 system-ui;margin:auto;padding:2rem 4%;max-width:1100px}
h1,h2,a,small,summary{color:#f2ca84}h1{font:clamp(2rem,6vw,4rem) Georgia;margin:.5rem 0}
p{max-width:80ch}figure{margin:0}nav{display:flex;gap:1em;flex-wrap:wrap}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:1.3rem}
img{display:block;width:100%;image-rendering:pixelated}figcaption{padding:.5rem 0 1rem}
h2{margin-top:2em;border-top:1px solid #6d5667;padding-top:1em}
</style><small>PRIVATE TRIAL &nbsp; / &nbsp; EVENT 861</small>
<h1>Loanne · The throne room</h1>
<p>Khalid, Mikhail and Katarina enter the throne room. The two runs start at power-on and finish after the fight. Every English line below comes from the Steam script.</p>
<nav><a href="#speech">Dialogue</a><a href="#fight">Battle</a><a href="results.json">Replay checks</a></nav>
<h2 id="speech">The confrontation</h2>
<p>Read from the active speech bubble. Earlier text sometimes remains in the other window. Captions give the new words at each stop.</p>''']
    def panel(label,name,caption):
        payload=b64encode((root/label/(name+".png")).read_bytes()).decode()
        body.append(f'<figure><img alt="{escape(caption)}" src="data:image/png;base64,{payload}">'
                    f'<figcaption>{escape(caption)}</figcaption></figure>')
    index=0
    for number,pages in PAGES.items():
        body.append(f"<h3>Steam line {number}</h3>")
        for rows in pages:
            index+=1
            body.append("<section>")
            if index==2:
                panel("control","throne3","Japanese combines both halves of this sentence.")
                panel("trial","throne2","Extra stop · "+" ".join(rows))
                body.append("</section>")
                continue
            panel("control",f"throne{index}","Japanese · "+str(TAPS[index-1]-12))
            panel("trial",f"throne{index}"," ".join(rows))
            body.append("</section>")
    body.append('''<h2 id="fight">From the challenge to victory</h2>
<p>Both runs enter combat on frame 67,845 and return through the victory branch on 74,012. All 6,168 video frames agree. Remaining Japanese technique names and the following event are outside this dialogue trial.</p><section>''')
    for tag,title in (("entry","Approach"),("khalid","Khalid"),("mikhail","Mikhail"),
                      ("katarina","Katarina"),("counter","Enemy attack"),("after","After the battle")):
        panel("trial",tag,title)
    body.append(f'</section><small>Cartridge SHA-256 &nbsp; {report["sha256"]}</small></html>')
    return "".join(body)


def write(root,base,image):
    report=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,report))
    return report


if __name__=="__main__":
    worker(sys.argv[1])
