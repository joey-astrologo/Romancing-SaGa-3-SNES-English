"""Mikhail thanks the five heroes after the victory in Loanne."""
from contextlib import closing
import ctypes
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

from . import laurel_palace as lp, tavern_84c
from .remaster import check

a=lp.a
r=lp.r
ROOT=r.WORK/"throne-return"
SOURCE=lp.ROOT/"evidence/test.sfc"
PARENT=lp.SHA
SHA="06fd38e0502eebc37897e9b2ab00a67f9db82c8ad0052c68058f2e5733f11b64"
EDITS=((2,"W"),(2,"Luna"),(2,"WWWWWWWW"),(2,"I"),(2,"Jo"),(4,"Luna"),(3,"Tim"),(0,"Jo"),(1,"I"))
START=0x555200
ORIGINAL=0x436000
SLOT=a.directory_trial.TABLE+0xb59*5
DATA="e42f538bf4294f63bc191037d7d2ce73245867f7b65c028b3dbedf71af098d93"
SCENE="f5e1536f82084e6ffe110dda994c58b53795e1f337601eb1b39495a2843ac826"
OPEN=("We owe our triumph today to the","heroic efforts of many. Yet there",
      "are some whose valiant efforts","truly tipped the scales:")
CLOSE=("Not one of you is my retainer,","yet you heeded my call for aid.")
SLOTS=(4,3,0,1,2)
LINES=(71547,71558,71562,71566,71570,71575)
NAMES={k:tavern_84c.TOKENS[k] for k in SLOTS}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 71547 AND 71575 ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==DATA,"Changed Steam thanks")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for slot,(name,hexdata) in NAMES.items():
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=?",(slot,)).fetchone()
                  ==(name,bytes.fromhex(hexdata).ljust(8,b'P')),"Wrong character")
    # The original 難局 supplies the missing code for 局.
    rev["局"]=bytes.fromhex("23cb")
    ja=[b"".join(a.sfc.control(t) or rev[t] for t in a.sfc.symbols([v for v in json.loads(j) if not v.startswith(";")]))
        for _,j,_ in cells]
    original=b"\x2b\x10".join(ja)
    rom=r.rom_bytes()
    check(rom[0x3ccaa6:0x3ccb09]==original and
          list(a.sfc.occurrences(original,a.sfc.search_space(rom)))==[0x3ccaa6],"Wrong B59 call")
    text=[]
    for _,_,en in cells:
        for token in json.loads(en):
            if token=="*pause":
                text.append("|")
            elif token=="*newline":
                text.append(" ")
            elif token.startswith("*NPCname $"):
                text.append(NAMES[int(token[-2:],16)][0])
            else:
                text.append(token)
    expected=[" ".join(OPEN),"Khalid, Thomas, Julian, Ellen, and Sarah. "+" ".join(CLOSE),""]
    check([t.strip() for t in "".join(text).split("|")]==expected,"Changed English")
    return original


def compile_event(base):
    old=base[ORIGINAL:0x4365cb]
    check(r.sha(old)==SCENE and old[0x2b:0x8e]==source(),"Wrong parent speech")
    script=bytearray(old[:0x2b])
    masks,table=bytearray(),bytearray()
    bits=[]
    names={}
    waits=[]
    def pc():
        return START+len(script)
    def emit(text,offset=0,end=None):
        blocks=list(a.cartridge.encode_blocks(text,(a.batch.width(text)+15)//16,a.batch.FONT,limit=13))
        for block in blocks[offset:end]:
            bits.append(pc())
            script.extend(block)
    def pause():
        waits.append(pc())
        script.append(0x2c)
    for i,row in enumerate(OPEN):
        if i:
            script.append(0x24)
        emit(row)
    pause()
    for slot in SLOTS:
        name,raw=NAMES[slot]
        raw=bytes.fromhex(raw)
        script.append(0x24)
        if slot==2:
            emit("and",0,1)
        script.extend([0x4a,slot])
        names[pc()]=slot
        word=name+("." if slot==2 else ",")
        count=len(raw)
        table.extend(struct.pack("<HHH",pc()&65535,0x6300+len(masks),0xd56d+count)+raw[:2]+raw[-2:]
                     +struct.pack("<H",0x10 if slot==2 else 0x1c))
        if slot==2:
            word="and Sarah."
            masks.extend(a.name_window.default_masks(word,a.batch.FONT,4)[64:192])
            # One letter can fill the first cell with the tail of "and".
            # Visit a second cell only for that case. Stock skips this call.
            script.extend([0x4a,slot])
            table.extend(struct.pack("<HHH",pc()&65535,0,0)+bytes(4)+b"\x10\x00")
            emit(word,3)
        else:
            masks.extend(a.name_window.default_masks(word,a.batch.FONT,count))
        script.extend(b"\x2b\x10")
    for row in CLOSE:
        script.append(0x24)
        emit(row)
    pause()
    resume=pc()
    script.extend(old[0x8e:])
    # The pre-existing Thomas reply already uses twelve translated blocks.
    previous=[i for i in range(len(old)) if base[0x2df800+i//8]&(1<<(i%8))]
    check(len(previous)==12 and min(previous)==0xf2 and max(previous)==0x125,"Changed earlier markers")
    bits.extend(resume+i-0x8e for i in previous)
    check(pc()<0x556000 and len(masks)==1088 and len(table)==72,"Wrong thanks allocation")
    masks.extend(a.name_window.default_masks("and",a.batch.FONT,2)[-64:])
    return dict(script=bytes(script),masks=bytes(masks),table=bytes(table),bits=bits,names=names,waits=waits,
                limit=pc(),resume=resume)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        (directory/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'Limit={info["limit"]&65535}',"-D",f'Bytes={len(info["table"])}',
                        "-o","code.o",r.ROOT/"asm/throne_return.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (directory/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected Laurel throne room")
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<512 and base[START:0x558000]==base[0x155200:0x158000] and not any(base[0x541a40:0x542000])
          and a.event_direct.SLOT.unpack_from(base,SLOT)==(0x6000,0x43,0x65cb),"Occupied bank 55")
    check(base[0x54212c:0x542130]==bytes.fromhex("5c905bfa") and
          base[0x542337:0x54233b]==bytes.fromhex("5cc087ef") and
          base[0x54243c:0x542440]==bytes.fromhex("eaeaea6b"),"Wrong reader fallback")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x556000,code),(0x556200,info["table"]),(0x556300,info["masks"]),
                     (0x54243c,bytes.fromhex("5c806155")),(0x54212c,bytes.fromhex("5c006055")),(0x542337,bytes.fromhex("5c006155"))):
        out[pos:pos+len(data)]=data
    a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x55,info["limit"]&65535)
    for addr in info["bits"]:
        byte,bit=divmod(addr-0x550000,8)
        check(not out[0x541000+byte]&(1<<bit) and 0x50<=out[addr]<=0x5f,"Bad marker bit")
        out[0x541000+byte]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


ENTRY=71902
TAPS=(72230,72570,74000,74200)
STAMPS=(72212,72265,72305,72350,72395,72439,72550)
END=75080
palace=lp.actions


def actions():
    keys,shots,start=palace(True)
    keys=keys[:ENTRY+1-a.FIRST]
    shots={k:v for k,v in shots.items() if k<ENTRY}
    for t in TAPS:
        keys.extend([None]*(t-a.FIRST-len(keys))+[a.CORE.A]*5)
    keys.extend([None]*(END+1-a.FIRST-len(keys)))
    shots.update({t:f"speech{i}" for i,t in enumerate(STAMPS)})
    shots.update({72965:"reply",73970:"katarina",74170:"reward",END:"after"})
    return keys,shots,start


def worker(digest,checkpoint=None,slot=None,name=None):
    """Save a pre-address clone, then test name edits in separate restores."""
    lib=a.library()
    run=a.CORE.run
    def sample(*args,**kwargs):
        button=a.CORE.button
        def press(t,hero):
            if checkpoint and t==2:
                ram=lib.retro_get_memory_data(2)
                before=ctypes.string_at(ram,0x20000)
                check(before[0xf000]==4,"Wrong hero")
                ctypes.memmove(ram+0xf000,bytes([slot]),1)
                check(ctypes.string_at(ram,0x20000)==before[:0xf000]+bytes([slot])+before[0xf001:],
                      "Unrelated player change")
            if not checkpoint and t==ENTRY+1:
                buffer=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(buffer,len(buffer)),"Could not save B59")
                Path("address.bin").write_bytes(buffer.raw)
            return button(t,hero)
        with patch.object(a.CORE,"button",press):
            run(*args,**kwargs)
    with patch.object(a.CORE,"run",sample):
        if checkpoint:
            keys,shots,_=actions()
            plan=keys,{t:shots[t] for t in STAMPS},ENTRY+226
            with patch.object(lp.laurel.holly,"approach",return_value=plan):
                a.worker(digest,checkpoint,name,forest_taps=lp.laurel.holly.enemy.PULSES)
        else:
            with patch.object(lp,"actions",lambda _:actions()):
                lp.worker(digest)


def capture(folder,image,*,candidate=None,checkpoint=None,slot=None,name=None,module="tools.throne_return"):
    digest=r.sha(image)
    check(digest in (PARENT,candidate or SHA),"Unknown throne image")
    if checkpoint:
        check(slot in SLOTS and name and digest!=PARENT,"Invalid assisted edit")
        a.camp_widths.encoded(name)
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m",module,digest]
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


def probes(root,image):
    from . import aspen_expansion
    root.mkdir(parents=True,exist_ok=True)
    a.directory_trial.sweep(root,image,[],direct=True)
    aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def verify_probes(root,base,image):
    info=compile_event(base)
    for folder in ("selector","markers53"):
        check((root/folder/"sha256.txt").read_text().strip()==r.sha(image),"Mismatched routing probe")
    expected=[]
    for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes()):
        first,bank,last=a.event_direct.SLOT.unpack_from(base,a.directory_trial.TABLE+n*5)
        if n==0xb59:
            first,bank,last=START&65535,0x55,info["limit"]&65535
        if not bank:
            first,bank,last=lo&65535,0xc0+(lo>>16),hi&65535
        expected.append(f"{n:03X}\t{bank:02X}\t{first:04X}\t{last:04X}\t1")
    check(len(expected)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==expected,
          "Changed selector")
    old={0x530000+8*i+j for i,x in enumerate(base[0x540000:0x541000]) for j in range(8) if x&(1<<j)}
    def samples(bank,marks):
        return bytes(49 if bank+i-1 in marks else 48 for i in range(65536))
    data=samples(0x530000,old)+b"0"*32769+samples(0x550000,set(info["bits"]))+b"0"*65538
    check(len(old)==1662 and (root/"markers53/routes.bin").read_bytes()==data,"Wrong marker dispatch")
    return dict(slots=len(expected),prior=len(old),current=len(info["bits"]),samples=len(data))


def panels(folder,slot=None,name=None):
    """Compare every white pixel, including the prior lines as they scroll."""
    from . import latin,grant_check
    names=[name if k==slot else NAMES[k][0] for k in SLOTS]
    lines=(*OPEN,*(v+"," for v in names[:4]),"and "+names[4]+".",*CLOSE)
    results=[]
    for i in range(7):
        visible=lines[:4+i+(i==6)][-4:]
        raw=grant_check.foreground(folder/f"speech{i}.png")
        actual={(j%256,j//256) for j,b in enumerate(raw) if b}
        expected={(16+x,63+y+16*j)for j,text in enumerate(visible) for x,y in latin.compose(text,a.batch.FONT)[0]}
        check(actual==expected,f"{folder.name} page {i} has {len(actual^expected)} wrong pixels")
        if i in (5,6):
            top=111 if i==5 else 79
            xs={x for x,y in actual if top<=y<top+16}
            check(min(xs)==17 and min(x for x in xs if x>=38)-max(x for x in xs if x<38)-1==5,
                  "Wrong and-name alignment")
        results.append(len(actual))
    return results


AREAS=((SLOT,SLOT+5),(0x541a45,0x541a83),(0x54212c,0x542130),(0x542337,0x54233b),
       (0x54243c,0x542440),(START,0x5558bc),(0x556000,0x5561c8),(0x556200,0x556248),
       (0x556300,0x556780))


def read(folder,digest,*,assisted=False):
    check((folder/"sha256.txt").read_text().strip()==digest,"Wrong recording")
    info=json.loads((folder/"core.json").read_text())
    rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
    lo,hi,shift=(ENTRY,STAMPS[-1],ENTRY) if assisted else (51629,END,0)
    check(info["core"]=="Snes9x" and info["route"]=="khalid" and info["frames"]==hi-shift and
          [int(v[0])for v in rows]==list(range(lo,hi)) and all(len(v)==14 for v in rows),
          "Incomplete B59 recording")
    shots=info["captures"]
    check(all(shots[str(stamp-shift)]==f"speech{i}" for i,stamp in enumerate(STAMPS)),"Wrong B59 capture times")
    return rows,shots


def speech(rows,info=None,slot=None,name=None):
    """Check both pauses, five timed highlights and every byte of each native lookup."""
    pointers=info["waits"] if info else (0x436051,0x43608d)
    end=min(TAPS[1],int(rows[-1][0]))
    window=[v for v in rows if ENTRY<=int(v[0])<=end]
    waits=[]
    for pc,tap in zip(pointers,TAPS):
        ticks=[int(v[0])for v in window if int(v[5],16)==pc]
        check(ticks and ticks==list(range(ticks[0],min(tap,end)+1)),"Unexpected B59 pause")
        waits.append([ticks[0],ticks[-1]])
    live=[]
    for i,v in enumerate(window):
        if v[5]!="7ED56D":
            continue
        index=min(len(live),4)
        actor=SLOTS[index]
        raw=(a.camp_widths.encoded(name)[:len(name)] if actor==slot else bytes.fromhex(NAMES[actor][1]))
        seq=window[i:i+len(raw)+1]
        check(len(seq)==len(raw)+1 and all(row[8]=="1" and int(row[5],16)==0x7ed56d+j and
              int(row[6],16)==0xd56d+len(raw) and row[9].startswith(raw.hex()) for j,row in enumerate(seq)),
              "Bad name lookup")
        live.append(int(v[0]))
    check(len(live)==5+int(slot==2 and len(name)==1),"Changed number of name lookups")
    holds=[(int(pc,16),len(list(group))) for pc,group in groupby((v for v in window if
           waits[0][1]<int(v[0])<waits[1][0]),key=lambda v:v[5])]
    timed=[pc for pc,n in holds if n==36]
    expected=[pc+(7 if actor==2 else 2) for pc,actor in info["names"].items()] if info else list(range(0x43605b,0x436070,5))
    check(timed==expected,"Changed name timers")
    return dict(waits=waits,live=live)


def verify_pair(root,info,*,control=PARENT,candidate=SHA):
    left,right=root/"control",root/"trial"
    before,old=read(left,control)
    after,new=read(right,candidate)
    check(old==new,"Changed capture times")
    for f in ("trace.tsv","battle.tsv","entry.bin","boss.tsv","boss.z"):
        check((left/f).read_bytes()==(right/f).read_bytes(),f"Changed earlier recording {f}")
    boss=list((left/"boss.tsv").read_text().splitlines())
    check([int(v.split()[0]) for v in boss]==list(range(lp.FIGHT,lp.RESULT+1)),"Incomplete boss trace")
    for label in old.values():
        if not label.startswith("speech"):
            check((left/(label+".png")).read_bytes()==(right/(label+".png")).read_bytes(),
                  f"Unexpected screen change at {label}")
    check(before[:ENTRY-51629]==after[:ENTRY-51629],"Changed approach")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
              for u,v in zip(before,after)),"Changed map, position, party or RNG")
    ticks=[(71860,"B45",0xfcc890),(ENTRY,"B59",START),(72571,"B59",info["resume"]),
           (74459,"B37",0xfcc72c),(74656,"B5F",0xfcd2eb),(74801,"B6A",0xfcd6dd),(END-1,"B6A",0xfcd6e6)]
    for at,event,pc in ticks:
        v=after[at-51629]
        check(v[1]==event and int(v[5],16)==pc,f"Unexpected event at {at}")
    for u,v in zip(before[72571-51629:],after[72571-51629:]):
        pc=int(u[5],16)
        if ORIGINAL+0x8e<=pc<0x4365cb:
            pc=info["resume"]+pc-ORIGINAL-0x8e
            u[5:7]=[f"{pc:06X}",f"{info['limit']&65535:04X}"]
        check(u[:12]==v[:12],f"Changed post-speech control flow at {u[0]}")
    check([pc for pc,_ in groupby(int(row[5],16) for row in after) if pc in info["bits"]]==info["bits"],
          "Changed glyph order")
    control_run=speech(before)
    trial_run=speech(after,info)
    check(control_run==dict(live=[72236,72280,72324,72368,72411],waits=[[72092,72230],[72478,72570]]) and
          trial_run==dict(live=[72235,72279,72323,72367,72411],waits=[[72104,72230],[72477,72570]]),
          "Changed B59 timing")
    return dict(field=len(after),approach=ENTRY-51629,boss=len(boss),control=control_run,trial=trial_run,
                matched_tail=END-72571,panels=panels(right))


def verify_edits(root,info,*,candidate=SHA):
    results={}
    for slot,name in EDITS:
        label=f"edit{slot}-{name}"
        folder=root/label
        rows,_=read(folder,candidate,assisted=True)
        check(all(v[13]==a.camp_widths.encoded(name).hex() and v[1]=="B59" for v in rows),
              "Changed assisted player")
        run=speech(rows,info,slot,name)
        results[label]=dict(**run,panels=panels(folder,slot,name))
    return results


def verify(root,base,image):
    check(build(base)==image and r.sha(image)==SHA,"Wrong B59 build")
    info=compile_event(base)
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=verify_probes(root,base,image),
                campaign=verify_pair(root,info),edits=verify_edits(root,info))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    body=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · The royal audience</title>
<style>
body{margin:auto;padding:2rem 4%;max-width:1120px;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h1,h2,small,a{color:#ffcf94}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:20px}
img{width:100%;image-rendering:pixelated}figure{margin:0 0 1rem}h2{margin-top:2.4rem;border-top:1px solid #577;padding-top:1.3rem}
figcaption{margin-top:.25rem}p{max-width:80ch}nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; EVENT B59 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>The royal audience</h1>
<p>Mikhail thanks five heroes after the throne fight. Two controller runs from power-on reached the same audience as Khalid. Both recordings use the same button presses, including the two pauses.</p>
<nav><a href="#roll">Mikhail’s speech</a><a href="#after">What follows</a><a href="#edits">Edited names</a><a href="results.json">Checks</a></nav>
<h2 id="roll">Mikhail’s speech</h2>
<p>The game calls each hero in turn. The last line starts flush left, with five pixels of space between “and” and the name. Both columns show the same frames.</p>''']
    def render(folder,key,caption):
        data=b64encode((root/folder/(key+".png")).read_bytes()).decode()
        label=escape(caption)
        body.append(f'<figure><img src="data:image/png;base64,{data}" alt="{label}"><figcaption>{label}</figcaption></figure>')
    for i,(at,label) in enumerate(zip(STAMPS,("Opening","Khalid","Thomas","Julian","Ellen","Sarah","Closing"))):
        body.append(f"<h3>{label} · frame {at:,}</h3><section>")
        render("control",f"speech{i}","Japanese")
        render("trial",f"speech{i}","English · Steam line "+str(LINES[max(0,i-1)]))
        body.append("</section>")
    body.append('''<h2 id="after">What follows</h2>
<p>The same buttons return both recordings to the original sequence at frame 72,571. These later pictures match exactly. Thomas’s reply was already in English. Other dialogue here still needs translating.</p><section>''')
    for key,label in (("reply","Thomas replies"),("katarina","Katarina"),("reward","Reward"),("after","Next prompt")):
        render("trial",key,label)
    body.append('''</section><h2 id="edits">Edited names · assisted checks</h2>
<p>These tests reload a checkpoint at the start of the audience and supply a name and player slot directly. They check the letters, punctuation and scrolling independently of the controller runs. The other heroes’ routes were not played here.</p><section>''')
    for slot,name in EDITS:
        render(f"edit{slot}-{name}",f"speech{SLOTS.index(slot)+1}",f"{NAMES[slot][0]} → {name}")
    body.append('</section><p>Cartridge SHA-256 <code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></p></html>')
    return "".join(body)


def write(root,base,image):
    results=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,results))
    return results


def record(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Unexpected throne build")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    capture(root/"control",base)
    capture(root/"trial",image)
    for slot,name in EDITS:
        capture(root/f"edit{slot}-{name}",image,checkpoint=root/"trial/address.bin",slot=slot,name=name)
    probes(root,image)
    return write(root,base,image)


if __name__=="__main__":
    worker(sys.argv[1],*([Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]] if len(sys.argv)>2 else []))
