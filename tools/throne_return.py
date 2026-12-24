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


def capture(folder,image,*,candidate=None,checkpoint=None,slot=None,name=None):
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
            args=[sys.executable,"-B","-m","tools.throne_return",digest]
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


if __name__=="__main__":
    worker(sys.argv[1],*([Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]] if len(sys.argv)>2 else []))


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
