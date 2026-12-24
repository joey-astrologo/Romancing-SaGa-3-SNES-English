"""Katarina greets Mikhail and Khalid in Loanne, inside event 860."""
from contextlib import closing
from itertools import groupby
import ctypes
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import army_next as army, batch, camp_widths, cartridge, directory_trial, event_direct, name_window, name_entry, sfc, yew
from .remaster import check

r=army.r
CORE=army.CORE
ROOT=r.WORK/"yew-loanne"
SOURCE=yew.ROOT/"trial/test.sfc"
PARENT=yew.SHA
START=0x534000
SLOT=directory_trial.TABLE+0x860*event_direct.SLOT.size
DATA="65f2cc6c6fe6cb4d201499bc0006913b2ffa7a0cbbeedc1afc219a188b4959ae"
ACTORS={7:("Katarina","8791a996"),4:("Khalid","9ba9e5d9"),0xfd:("Baron","21162166"),0x30:("Godwin","cfd984b0ae")}
SPANS={62130:0x3333,62138:0x3344,62144:0x3357,62150:0x336f,62154:0x337e,
       62160:0x3392,62168:0x33a5,62175:0x33c1,62187:0x33e0,62191:0x33ec}
ROWS={62130:("Milord!",),62138:("Katarina! Are you","all right!?"),62144:("Yes, Sire... Who's...?",),
      62150:("Ah, him?",),62154:("He's the one and only","Tornado."),62160:("I'm Khalid.","Pleased to meet you."),
      62168:("It's an honor. Glad","to have you on our side."),62175:("Baron Godwin is","most likely in the","throne room!"),
      62187:("       Let's finish this!",),62191:()}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 62130 AND 62191 ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed Steam source")
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for slot,(name,hexdata) in ACTORS.items():
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=?",(slot,)).fetchone()
                  ==(name,bytes.fromhex(hexdata).ljust(8,b"P")),"Wrong live name")
    result={}
    rom=r.rom_bytes()
    for line,ja,en in rows:
        raw=b"".join(sfc.control(x) or rev[x] for x in sfc.symbols(json.loads(ja)))
        start=0x3c0000+SPANS[line]
        check(rom[start:start+len(raw)]==raw,"Wrong Japanese text "+str(line))
        tokens=json.loads(en)
        expected=""
        for token in tokens:
            if token in ("*newline","*pause"):
                expected+=" "
            elif token.startswith("*NPCname $"):
                expected+=ACTORS[int(token[-2:],16)][0]
            else:
                check(not token.startswith("*"),"Unexpected Steam command")
                expected+=token
        check(expected.strip()==" ".join(ROWS[line]).strip() and
              all(batch.width(row)<=128 for row in ROWS[line]),"Changed text or overflow "+str(line))
        result[line]=(start,start+len(raw))
    return result


def compile_event():
    rom=r.rom_bytes()
    data,masks,table=bytearray(),bytearray(),bytearray()
    markers=set()
    names={}
    waits=[]
    moved={}
    pos=0x3c3302
    def pc():
        return START+len(data)
    def copy(end):
        nonlocal pos
        check(pos<=end,"Overlapping edits")
        while pos<end:
            moved[pos+0xc00000]=pc()
            data.append(rom[pos])
            pos+=1
    def emit(blocks):
        for block in blocks:
            markers.add(pc())
            data.extend(block)
    def live(slot,mask):
        raw=bytes.fromhex(ACTORS[slot][1])
        check(len(mask)==64*(2 if slot==0xfd else len(raw)),"Wrong mask count")
        data.extend((0x4a,slot))
        names[slot]=pc()
        table.extend(struct.pack("<HHH",pc()&65535,0x4900+len(masks),0xd56d+len(raw))+raw[:2]+raw[-2:])
        masks.extend(mask)
    for line,(lo,hi) in source().items():
        copy(lo)
        if line in (62154,62191):
            waits.append(pc())
            data.append(0x2c)
        for i,row in enumerate(ROWS[line]):
            if i or line in (62130,62154,62187):
                data.append(0x24)
            count=(batch.width(row)+15)//16
            blocks=list(cartridge.encode_blocks(row,count,batch.FONT,limit=8))
            if i==0 and line==62138:
                live(7,name_window.default_masks(row,batch.FONT,count)[:256])
                emit(blocks[4:])
            elif i==0 and line==62160:
                emit(blocks[:1])
                live(4,name_window.default_masks(row,batch.FONT,5)[64:])
            elif i==0 and line==62175:
                combined=name_window.default_masks(row,batch.FONT,7)
                live(0xfd,combined[:128])
                live(0x30,combined[128:])
            else:
                emit(blocks)
        if line in (62138,62144,62154,62160,62168,62175):
            waits.append(pc())
            data.append(0x2c)
        if line==62168:
            data.append(0x24)
        # Keep the entrance timer and the B38 party call on their native
        # frames. 46 advances without drawing, polling or changing flags.
        if line in (62130,62187):
            data.extend(b"\x46"*(6 if line==62130 else 1))
        pos=hi
    copy(0x3c3413)
    check(len(data)<0x600 and len(table)==40 and len(masks)==960,"Wrong script allocation")
    return dict(script=bytes(data),names=names,table=bytes(table),masks=bytes(masks),bits=markers,
                waits=waits,limit=pc(),moved=moved)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        (directory/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'Limit={info["limit"]&65535}',"-D",f'Khalid={info["names"][4]&65535}',
                        "-o","code.o",r.ROOT/"asm/yew_loanne.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (directory/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected Yew")
    info=compile_event()
    code=assemble(info)
    check(len(code)<512 and base[START:0x535000]==base[0x134000:0x135000]
          and not any(base[0x540800:0x540a00]) and not any(base[SLOT:SLOT+5]),"Occupied Loanne space")
    out=bytearray(base)
    for pc,old,new in ((0x533978,"5c2a2154","5c004653"),(0x542320,"d015","d04e"),
                       (0x542467,"d017","d087"),(0x542370,"00000000","5c004753"),
                       (0x5423f0,"00000000","5c404753")):
        data=bytes.fromhex(new)
        check(base[pc:pc+len(data)]==bytes.fromhex(old),f"Wrong reader at {pc:06x}")
        out[pc:pc+len(data)]=data
    prefix=name_window.default_masks("I'm",batch.FONT,2)[64:]
    for pc,data in ((START,info["script"]),(0x534600,code),(0x534800,info["table"]),
                    (0x534840,prefix),(0x534900,info["masks"])):
        out[pc:pc+len(data)]=data
    event_direct.SLOT.pack_into(out,SLOT,START&65535,0x53,info["limit"]&65535)
    for pc in info["bits"]:
        byte,bit=divmod(pc-0x530000,8)
        check(0x800<=byte<0x900 and 0x50<=out[pc]<=0x5f,"Wrong block marker")
        out[0x540000+byte]|=1<<bit
    return army.prev.inventory_heading.checksum(out)


SHA="e4289b42266c4802fc926fc92e828a3695980a75bc772687cc22e15616636877"
FIRST=army.LAST
ORIGINAL=(0xfc334e,0xfc3363,0xfc337e,0xfc3389,0xfc339c,0xfc33b7,0xfc33d7,0xfc33ec)


def actions():
    route=[]
    shots={FIRST-1:"loanne"}
    def hold(length,key=None,shot=None):
        route.extend([key]*length)
        if shot:
            shots[FIRST+len(route)-4]=shot
    def battle(n,label):
        for i in range(n):
            hold(5,CORE.A)
            hold(55,shot=label if i==3 else None)
    hold(560,CORE.UP)
    hold(230,shot="street")
    battle(33,"street-win")
    hold(260,CORE.UP)
    hold(100,shot="gate")
    hold(320,CORE.UP)
    hold(180,shot="guard")
    battle(58,"guard-fight")
    hold(210,CORE.UP)
    hold(220,shot="hall")
    battle(64,"hall-fight")
    hold(225,CORE.UP)
    start=FIRST+len(route)
    hold(720)
    for i in range(8):
        hold(5,CORE.A)
        hold(210)
    hold(360,shot="idle")
    return route,shots,start


def library():
    lib=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
    lib.retro_serialize_size.restype=ctypes.c_size_t
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    for fn in (lib.retro_serialize,lib.retro_unserialize):
        fn.argtypes=(ctypes.c_void_p,ctypes.c_size_t)
        fn.restype=ctypes.c_bool
    return lib


def worker(digest,checkpoint=None,text=None,*,forest_taps=()):
    lib=library()
    route,shots,start=actions()
    if forest_taps:
        from .holly import approach
        route,shots,start=approach()
    run=CORE.run
    info=compile_event()
    pages=ORIGINAL if digest==PARENT else info["waits"]
    timed=0xfc3339 if digest==PARENT else info["moved"][0xfc3339]
    shift=start-226 if checkpoint else 0
    stamps={k-shift:v for k,v in shots.items() if k>shift}
    if not shift:
        stamps[2500]="opening"
    else:
        stamps[1]="boot"
    seen=set()
    def instrument(*args,**kwargs):
        button=CORE.button
        def control(frame,hero):
            t=frame+shift
            if forest_taps and 22840<=t<forest_taps[-1]+5:
                button(t,hero)  # Record the observed state even when replacing the scheduled press.
                return CORE.A if any(tick<=t<tick+2 for tick in forest_taps) else None
            if t<FIRST:
                return button(t,hero)
            ram=lib.retro_get_memory_data(2)
            def read(p,n=2):
                return int.from_bytes(ctypes.string_at(ram+p,n),"little")
            if t==start-225:
                if checkpoint:
                    data=checkpoint.read_bytes()
                    state=ctypes.create_string_buffer(data,len(data))
                    check(lib.retro_unserialize(state,len(state)),"Could not restore")
                    if text:
                        before=ctypes.string_at(ram,0x20000)
                        player=name_entry.encode(text.ljust(8))
                        ctypes.memmove(ram+0xf300,player,8)
                        check(ctypes.string_at(ram,0x20000)==before[:0xf300]+player+before[0xf308:],"Bad edit")
                else:
                    state=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(state,len(state)),"Could not save")
                    Path("entry.bin").write_bytes(state.raw)
            pc=read(0x78,3)
            if pc in (*pages,timed) and pc not in seen:
                seen.add(pc)
                stamps[frame+11]="milord" if pc==timed else f"page{pages.index(pc)+1}"
            active=read(0x76,1)
            trace.write(f"{t-1} {read(0xd51b):03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} "
                        f"{pc:06X} {read(0x7b):04X} {active} {read(0x77,1)} "
                        f"{ctypes.string_at(ram+0xd56d,8).hex()} {read(0x914)} {r.sha(ctypes.string_at(ram+0xf000,0x500))} "
                        f"{r.sha(ctypes.string_at(ram,0x20000))} {ctypes.string_at(ram+0xf300,8).hex()}\n")
            return route[t-FIRST]
        with open("field.tsv","w") as trace,patch.object(CORE,"button",control), \
             patch.object(CORE,"natural_shots",return_value=stamps):
            run(*args,**kwargs)
    with patch.object(CORE,"run",instrument):
        army.worker(digest,False)


def capture(folder,image,checkpoint=None,text=None,*,candidate=SHA,caldawing=False):
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Unknown Yew image")
    if text:
        check(checkpoint is not None and digest==candidate,"Invalid assisted edit")
        camp_widths.encoded(text)
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.yew_loanne",digest]
            if caldawing:
                args.append("--caldawing")
            if checkpoint:
                args.extend([str(checkpoint.resolve()),text or ""])
            subprocess.run(args,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=260,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed ROM")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".json",".png",".bin"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(digest)


EDITS=(*camp_widths.CASES,"W")
RETURN=(54139,57164,58543,59934,61433)


def panels(folder,name=None):
    """Check complete foreground planes, including retained rows in the other window."""
    from . import grant_check,latin
    script=dict(ROWS)
    if name:
        script[62160]=(f"I'm {name}.",ROWS[62160][1])
    upper=((96,15,62150),(96,31,62154))
    layers=(
        ((16,37,62130),),
        ((96,15,62138),),
        ((96,15,62138),(16,119,62144)),
        ((96,15,62150),(16,119,62144)),
        (*upper,(16,119,62144)),
        (*upper,(96,127,62160)),
        (*upper,(16,119,62168)),
        (*upper,(16,119,62175)),
        ((80,31,62187),(16,119,62175)))
    counts=[]
    for index,groups in enumerate(layers):
        label=f"page{index}" if index else "milord"
        raw=grant_check.foreground(folder/(label+".png"))
        actual={(i%256,i//256) for i,v in enumerate(raw) if v}
        wanted={(x+u,y+j*16+v) for x,y,n in groups for j,text in enumerate(script[n])
                for u,v in latin.compose(text,batch.FONT)[0]}
        check(actual==wanted,f"{folder.name} {label} has {len(actual^wanted)} wrong pixels")
        if index in (1,5,7):
            x,y,_=groups[-1]
            left={1:"Katarina!",5:"I'm",7:"Baron"}[index]
            gap=camp_widths.spacing.gap({(u-x,v-y) for u,v in actual if y<=v<y+16},batch.width(left)+4)
            check(gap==5,"Incorrect live name gap")
        counts.append(len(actual))
    return counts


def read(folder,digest,*,assisted=False,earlier=0):
    check((folder/"sha256.txt").read_text()==digest,"Wrong palace cartridge")
    lines=[v.split() for v in (folder/"field.tsv").read_text().splitlines()]
    data=json.loads((folder/"core.json").read_text())
    first=63009-earlier if assisted else 51629
    check(data["core"]=="Snes9x" and data["route"]=="khalid" and
          data["frames"]==(3022 if assisted else 66031-earlier) and
          [int(v[0]) for v in lines]==list(range(first,66031-earlier)) and all(len(v)==14 for v in lines),
          "Incomplete campaign")
    return lines,data["captures"]


def live(rows,info,name):
    entries=[i for i,v in enumerate(rows) if v[5]=="7ED56D"]
    check(len(entries)==4,"Wrong live name count")
    for idx,(slot,end) in zip(entries,info["names"].items()):
        raw=bytes.fromhex(ACTORS[slot][1]) if slot!=4 or not name else name_entry.encode(name)
        step=2 if slot==0xfd else 1
        addresses=[*range(0x7ed56d,0x7ed56d+len(raw)+1,step)]
        sequence=rows[idx:idx+len(addresses)]
        check(int(rows[idx-1][5],16)==end-2 and int(rows[idx+len(addresses)][5],16)==end and
              [int(v[5],16) for v in sequence]==addresses and
              all(v[1]=="B4A" and v[8]=="1" and v[9].startswith(raw.hex()) for v in sequence),
              "Changed name or return at "+str(slot))
    return [int(rows[i][0]) for i in entries]


def stops(rows,shots,waits,shift=0,*,earlier=0):
    times=[]
    for i,pc in enumerate(waits,1):
        frames=[int(v[0]) for v in rows if int(v[5],16)==pc]
        check(len(frames)>=14 and frames==list(range(frames[0],frames[-1]+1))
              and shots[str(frames[0]+12-shift)]==f"page{i}","Missing speech or wrong screenshot")
        times.append((frames[0],frames[-1]))
    check([b for a,b in times]==list(range(63955-earlier,65461-earlier,215)) and
          shots[str(63419-shift-earlier)]=="milord","Changed advance or timed cue")
    return times


def verify_pair(root,*,candidate=SHA):
    info=compile_event()
    control=root/"control"
    trial=root/"trial"
    before,old=read(control,PARENT)
    after,new=read(trial,candidate)
    check((control/"trace.tsv").read_bytes()==(trial/"trace.tsv").read_bytes() and
          (control/"battle.tsv").read_bytes()==(trial/"battle.tsv").read_bytes() and
          (control/"entry.bin").read_bytes()==(trial/"entry.bin").read_bytes(),"Changed earlier progress")
    for label in ("opening",*actions()[1].values()):
        check((control/(label+".png")).read_bytes()==(trial/(label+".png")).read_bytes(),
              "Changed screen "+label)
    check(before[:11510]==after[:11510] and all(a[:5]==b[:5] and a[7]==b[7] and a[10:12]==b[10:12]
           and a[13]==b[13] for a,b in zip(before,after)),"Changed position, party, activity, RNG or name")
    check(tuple(int(v[0]) for v in after if v[1]=="B45")==RETURN,"Changed battle returns")
    for tick,event,scene,pc in ((63139,"860","050","534002"),(63157,"860","04C","534002"),
                                (63312,"B4A","04C","FCC905"),(63407,"B4A","04C","534044"),
                                (65263,"B38","04C","FCC746"),(65474,"B49","04C","FCC8CC"),
                                (65484,"B49","04C","53420F")):
        v=after[tick-51629]
        check(v[1:3]==[event,scene] and v[5]==pc,f"Changed branch at {tick}")
    check(after[65483-51629][7]=="1" and all(v[7]=="0" and v[3:5]==["248","424"] for v in after[65484-51629:]),
          "Failed to regain control")
    for rows,timer in ((before,"FC3339"),(after,"534044")):
        check(next((int(v[0]) for v in rows if v[5]==timer),None)==63407,"Changed greeting timer")
    visits=[p for p,g in groupby(int(v[5],16)for v in after) if p in info["bits"]]
    check(visits==sorted(info["bits"]),"Changed block dispatch")
    return dict(frames=len(after),identical_wram=11510,returns=RETURN,entry=63139,idle=65484,
                control=stops(before,old,ORIGINAL),trial=stops(after,new,info["waits"]),
                live=live(after,info,None),pixels=panels(trial))


def assisted(root,*,candidate=SHA,earlier=0):
    info=compile_event()
    baseline,_=read(root/"trial",candidate,earlier=earlier)
    results={}
    for text in EDITS:
        folder=root/"assisted"/text
        rows,shots=read(folder,candidate,assisted=True,earlier=earlier)
        check(all(v[13]==camp_widths.encoded(text).hex() and v[:5]==other[:5] and v[7]==other[7]
                  and v[10]==other[10] for v,other in zip(rows,baseline[-len(rows):])),
              "Changed route after edit "+text)
        stops(rows,shots,info["waits"],63009-earlier,earlier=earlier)
        live(rows,info,text)
        results[text]=dict(width=batch.width(text)-1,foreground=panels(folder,text)[5])
    check({item["width"]%16 for item in results.values()}==set(range(16)),"Missing width residue")
    return results


def probes(root,image):
    from . import aspen_expansion
    directory_trial.sweep(root,image,[],direct=True)
    aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong palace trial")
    for sub in ("selector","markers53"):
        check((root/sub/"sha256.txt").read_text().strip()==SHA,"Wrong probe image")
    expected=[]
    for n,_,a,b in sfc.event_ranges(r.rom_bytes()):
        first,bank,last=event_direct.SLOT.unpack_from(image,directory_trial.TABLE+n*event_direct.SLOT.size)
        if not bank:
            first,bank,last=a&65535,0xc0+(a>>16),b&65535
        expected.append(f"{n:03X}\t{bank:02X}\t{first:04X}\t{last:04X}\t1")
    check(len(expected)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==expected,
          "Unexpected event lookup")
    previous={0x530000+8*i+j for i,x in enumerate(base[0x540000:0x541000]) for j in range(8) if x&(1<<j)}
    markers=previous|compile_event()["bits"]
    samples=bytes(49 if 0x530000+i-1 in markers else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(previous)==1286 and len(markers)==1358 and (root/"markers53/routes.bin").read_bytes()==samples,
          "Wrong glyph routing")
    return dict(parent=PARENT,sha256=SHA,markers=len(markers),slots=len(expected),samples=len(samples),
                field=verify_pair(root),assisted=assisted(root))


def replay(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong palace overlay")
    capture(root/"control",base)
    capture(root/"trial",image)
    for text in EDITS:
        capture(root/"assisted"/text,image,root/"trial/entry.bin",text)
    probes(root,image)


def gallery(root):
    from base64 import b64encode
    output=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>At Loanne Palace · Katarina and Khalid</title><style>
body{max-width:1080px;margin:auto;padding:1rem 3% 3rem;background:#101923;color:#fff8ed;font:17px/1.5 system-ui}
h1,h2,a,summary,b{color:#ffda88}p{max-width:80ch}h2{margin:2rem 0 .5rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:1rem}
figure{margin:0}img{width:100%;display:block;image-rendering:pixelated}figcaption{color:#c5ddec}
details{border-top:1px solid #455466;padding:.6rem 0}summary{cursor:pointer}nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><h1>Katarina meets Khalid</h1>
<p>In Loanne, Khalid heads north from the inn and fights his way into the palace. These two recordings start at power-on. The timed greeting and eight dialogue stops appear in the same order, with the same button presses and return to play.</p>
<nav><a href="#gate">Approach</a><a href="#dialogue">Palace dialogue</a><a href="#names">Edited names</a></nav>
<h2 id="gate">From the inn to the palace</h2><p>The campaign path matches through all five battle returns. Japanese text still appears in battle.</p><section>''']
    def panel(folder,shot,label):
        img=b64encode((root/folder/(shot+".png")).read_bytes()).decode()
        output.append(f'<figure><figcaption>{label}</figcaption><img loading=lazy src="data:image/png;base64,{img}" alt="{label}"></figure>')
    for key,label in (("loanne","Back in control in Loanne"),("street","Street encounter"),
                      ("gate","Palace entrance"),("guard-fight","Fight in the hall")):
        panel("trial",key,label)
    output.append('</section><h2 id="dialogue">Original map · event 860</h2><p>Steam uses “Milord!” for the greeting. The four later name lookups are live. The last line retains its Japanese centering.</p>')
    for i,label in enumerate(("62130 · Timed greeting","62138 · Katarina","62144 · The stranger",
                              "62150 and 62154 · Ah, him?","62154 · Tornado","62160 · Khalid",
                              "62168 · Welcome","62175 · Baron Godwin","62187 and 62191 · Departure")):
        output.append(f'<h2>{label}</h2><section>')
        for side,title in (("control","Japanese"),("trial","Steam English")):
            key="milord" if not i else f"page{i}"
            frame=next(t for t,tag in json.loads((root/side/"core.json").read_text())["captures"].items() if tag==key)
            panel(side,key,f"{title} · frame {int(frame):,}")
        output.append("</section>")
    output.append('''<h2 id="names">Edited names · assisted tests</h2>
<p>All 17 runs start from one checkpoint before the palace conversation. Only Khalid’s eight name bytes changed. They cover every possible position of the last letter in a 16-pixel cell. Each name starts five blank pixels after “I'm” and ends with an attached period.</p>''')
    for name in EDITS:
        flag=" open" if name in ("I","WWWWWWWW") else ""
        output.append(f'<details{flag}><summary>{name} · {batch.width(name)-1} px</summary><section>')
        panel("trial","page5","Khalid · controller run")
        panel("assisted/"+name,"page5",name+" · substituted name")
        output.append('</section></details>')
    return "".join(output)+'<p><a href="results.json">Replay and timing checks</a></p></html>'


def write(root,base,image):
    results=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root))
    return results


if __name__=="__main__":
    taps=()
    if "--caldawing" in sys.argv:
        from .yew_caldawing import PULSES
        from .larch import FULL
        taps=(PULSES[0],PULSES[-1]) if sys.argv[1]==FULL else PULSES
        sys.argv.remove("--caldawing")
    worker(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else None,sys.argv[3] if len(sys.argv)>3 else None,
           forest_taps=taps)
