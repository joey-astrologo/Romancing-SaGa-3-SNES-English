"""Khalid's thought after the Caldawing fight, in forest events 851 and 850."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import army_next as army, yew_rumors as rumors
from .remaster import check

r=army.r
core=army.CORE
ROOT=r.WORK/"yew-caldawing"
SOURCE=rumors.ROOT/"paired/test.sfc"
PARENT="fa70cb2167cc15701b410a862de73318e36ae91c9d28d38fee4334fbdce96012"
DATA="30c15d40ef9dd0d16d032ecdde2ae83f43562d1fb2018ef44c5eb2df0fdd7801"
PAGES=(("Never thought I'd see a","Caldawing in a place","like this..."),
       ("Those rumors about the","Abyss Gates opening"),
       ("after the Rise of","Morastrum."),
       ("There might be some","truth in them after all."))
SHA="bf706fc0023956bad5b7a1252ab0c8a9aee43cf86bcf8b2b0350bf930d77e3bd"
PULSES=(22850,22876,22896,22925)
SLOW=(23010,23190,23370,23550)
HEROES=("julian","ellen","sarah","monika")
START=0x535800
SHARED=0x535471
SLOT=rumors.a.directory_trial.TABLE+0x851*5
MONSTER=bytes.fromhex("cbaad58483aecd")


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line IN (60829,60840) ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed Steam dialogue")
        rev=army.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        enemy=db.execute("SELECT * FROM slots WHERE category='enemies' AND slot=223").fetchone()
        check(enemy[3:7]==(MONSTER+b'P',"ガルダウイング","ガルダウイング","Caldawing"),"Wrong monster")
    rom=r.rom_bytes()
    ja,en=map(json.loads,rows[1][1:])
    middle,end=map(json.loads,rows[0][1:])
    def encode(tokens):
        return b"".join(army.sfc.control(t) or rev[t] for t in army.sfc.symbols(tokens))
    check(rom[enemy[2]:enemy[2]+8]==enemy[3] and ja[:3]==[";*monsterName 223",";*monsterName $10",enemy[4]]
          and rom[0x3c2509:0x3c250f]==bytes.fromhex("4010df4f1210") and encode([ja[2]])==MONSTER
          and encode(ja[3:])==rom[0x3c250f:0x3c2517]+rom[0x3c24e8:0x3c24ea]
          and rom[0x3c2517:0x3c2519]==b"\x08\x50"
          and encode(middle)==rom[0x3c24ea:0x3c2509]+rom[0x3c2519:0x3c251e],"Wrong Japanese branch")
    text="".join("|" if t=="*pause" else "" if t in ("*newline",";*monsterName $10") else t for t in en+end)
    check([t.strip() for t in text.split("|")]==[" ".join(page) for page in PAGES],"Wrong wording")
    return rom


def compile_events():
    rom=source()
    script=bytearray(rom[0x3c2509:0x3c250c])
    shared=bytearray()
    waits=[SHARED]
    blocks=[]
    def line(text):
        width=army.batch.width(text)
        check(width<=144,"Thought too wide")
        return list(army.cartridge.encode_blocks(text,(width+15)//16,army.batch.FONT,limit=9))
    def emit(parts,*,common=False):
        target=shared if common else script
        for part in parts:
            blocks.append((SHARED if common else START)+len(target))
            target.extend(part)
    emit(line(PAGES[0][0]))
    script.append(0x24)
    script.extend(rom[0x3c250c:0x3c250f])
    resume=START+len(script)
    masks=army.name_window.default_masks(PAGES[0][1],army.batch.FONT,7)
    script.append(0x24)
    emit(line(PAGES[0][2]))
    script.extend(b"\x08\x50")
    # The last 35 bytes of 850 are exclusive to Khalid. Keep the first
    # wait there, then return to the 851 caller to finish the same row.
    shared.extend(b"\x2c\x24")
    first=line(PAGES[1][0])
    emit(first[:-1],common=True)
    check(len(shared)==35,"Changed shared limit")
    emit(first[-1:])
    script.append(0x24)
    emit(line(PAGES[1][1]))
    for page in PAGES[2:]:
        waits.append(START+len(script))
        script.extend(b"\x2c\x24")
        emit(line(page[0]))
        script.append(0x24)
        emit(line(page[1]))
    # Preserve the army phase after scrolling the four-page response.
    script.extend(b"\x46\x46")
    waits.append(0xfc2462)
    limit=START+len(script)
    return dict(script=bytes(script),shared=bytes(shared),masks=masks,waits=waits,limit=limit,resume=resume,bits=blocks)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)
        (target/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'Limit={info["limit"]&65535}',"-D",f'Resume={info["resume"]&65535}',
                        "-o","code.o",r.ROOT/"asm/yew_caldawing.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (target/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected Yew Rumors")
    info=compile_events()
    code=assemble(info)
    check(len(code)<512 and info["limit"]<0x536000 and base[START:0x536800]==base[0x135800:0x136800]
          and not any(base[0x540b00:0x540d00]) and not any(base[SLOT:SLOT+5]),"Occupied forest area")
    check(base[0x3a5b04:0x3a5b08]==bytes([255])*4 and base[0x3a5b41:0x3a5b43]==b"\xd0\x4d" and
          base[SHARED:SHARED+35]==b"\x46\x46"+base[0x3c24e8:0x3c2509],"Changed reader or branch")
    out=bytearray(base)
    for p,data in ((START,info["script"]+b"\x24"),(SHARED,info["shared"]),(0x536000,code),
                   (0x3a5b42,b"\xc1"),(0x3a5b04,bytes.fromhex("5c006053")),(0x536200,info["masks"])):
        out[p:p+len(data)]=data
    rumors.a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x53,info["limit"]&65535)
    for pc in info["bits"]:
        byte,bit=divmod(pc-0x530000,8)
        check(not out[0x540000+byte]&(1<<bit) and 0x50<=out[pc]<=0x5f,"Occupied block")
        out[0x540000+byte]|=1<<bit
    return rumors.a.inventory_heading.checksum(out)


def worker(digest,mode):
    if mode=="thomas":
        camp=rumors.yew.ash.camp_spaces.camp
        with patch.dict(camp.WALKS,{("thomas","Luna"):(168,520,88)}):
            rumors.worker("thomas","Luna",digest)
        return
    check(mode in ("pulse","slow"),"Unknown schedule")
    run=core.run
    info=compile_events()
    waits=info["waits"] if digest!=PARENT else (0x535475,0xfc2462)
    def instrument(*args,**kwargs):
        button=core.button
        observe=core.opening_state
        shots=core.natural_shots("khalid","snes9x")
        ptr=None
        seen=set()
        if mode=="slow":
            shots.clear()
            shots.update({2500:"early",23900:"after"})
        def memory(p):
            nonlocal ptr
            ptr=p
            return observe(p)
        def press(t,hero):
            k=button(t,hero)
            if 22800<=t<23600 and ptr:
                import ctypes
                pc=int.from_bytes(ctypes.string_at(ptr+0x78,3),"little")
                if pc in waits and pc not in seen:
                    seen.add(pc)
                    shots[t+2]=f"page{waits.index(pc)+1}"
                schedule=SLOW if mode=="slow" else PULSES
                if 22840<=t<schedule[-1]+5:
                    taps=schedule if digest!=PARENT else (schedule[0],schedule[-1])
                    return core.A if any(tick<=t<tick+2 for tick in taps) else None
            return k
        with patch.object(core,"opening_state",memory),patch.object(core,"button",press):
            run(*args,**kwargs)
    with patch.object(core,"run",instrument):
        army.worker(digest,False)


def capture(folder,image,mode="pulse",*,candidate=SHA):
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Unknown campaign image")
    folder=folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.yew_caldawing",digest,mode],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=260,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".json",".png",".z"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(digest)




def panels(folder):
    from . import camp_original_spacing as spacing, grant_check, latin
    counts=[]
    for i,page in enumerate(PAGES):
        lines=page if i==0 else (PAGES[i-1][-1],*page)
        mask=grant_check.foreground(folder/f"page{i+1}.png")
        actual={(k%256,k//256) for k,pixel in enumerate(mask) if pixel}
        expected={(96+x,47+y+16*j) for j,text in enumerate(lines)
                  for x,y in latin.compose(text,army.batch.FONT)[0]}
        check(actual==expected,f"Incorrect thought pixels on page {i+1}")
        if not i:
            row={(x-96,y-63) for x,y in actual if 63<=y<79}
            check(spacing.gap(row,army.batch.width("Caldawing")+4)==5,"Changed monster spacing")
        counts.append(len(actual))
    return counts


def check_scene(root,before,after,old,new,schedule):
    from itertools import groupby
    info=compile_events()
    start=22820-2500
    end=schedule[-1]+1-2500
    check(len(before)==len(after) and before[:start]==after[:start] and before[end:]==after[end:] and
          all(a[0]==b[0] and a[2:5]==b[2:5] and a[7]==b[7] and a[10:]==b[10:]
              for a,b in zip(before[start:end],after[start:end])),
          "Changed map, position, party, RNG, activity or surrounding events")
    def speech(rows,shots,original):
        where=rows[start:end]
        check([e for e,_ in groupby(v[1] for v in where)]==["851","850"],"Changed branch")
        entries=[int(v[5],16) for v in where]
        begin=entries.index(0x7ed56d)
        check(entries.count(0x7ed56d)==1 and entries[begin-1]==(0xfc250c if original else info["resume"]-3)
              and entries[begin:begin+8]==list(range(0x7ed56d,0x7ed575))
              and entries[begin+8]==(0xfc250f if original else info["resume"]) and
              all(v[1]=="851" and v[6]=="D574" and v[8]=="2" and v[9].startswith(MONSTER.hex())
                  for v in where[begin:begin+8]),"Wrong live monster or return")
        if not original:
            check([pc for pc,_ in groupby(entries) if pc in info["bits"]]==info["bits"],"Wrong glyph order")
        waits=(0x535475,0xfc2462) if original else info["waits"]
        stops=[]
        for i,pc in enumerate(waits,1):
            ticks=[int(v[0]) for v in where if int(v[5],16)==pc]
            check(len(ticks)>=4 and ticks==list(range(ticks[0],ticks[-1]+1)) and
                  shots[str(ticks[0]+3)]==f"page{i}","Missing pause or capture")
            stops.append([ticks[0],ticks[-1]])
        check([b for a,b in stops]==([schedule[0],schedule[-1]] if original else list(schedule)),
              "Missed thought input")
        return dict(name=int(where[begin][0]),waits=stops)
    return dict(before=speech(before,old,True),after=speech(after,new,False),pixels=panels(root/"trial"))


def verify_pair(root,*,candidate=SHA):
    before,oldram,old=army.read(root/"control",PARENT)
    after,newram,new=army.read(root/"trial",candidate)
    result=check_scene(root,before,after,old,new,PULSES)
    check(oldram==newram and len(oldram)==19700,"Army WRAM changed")
    check(len(old)==18 and len(new)==20,"Missing campaign captures")
    for frame,label in old.items():
        if not label.startswith("page"):
            check(new[frame]==label and (root/"control"/(label+".png")).read_bytes()==
                  (root/"trial"/(label+".png")).read_bytes(),"Changed surrounding screen "+label)
    check(after[23147-2500][1]=="852" and after[49959-2500][1]=="B40"
          and after[50997-2500][1:3]==["B49","04B"] and after[50997-2500][7]=="0",
          "Missed camp or Loanne")
    return dict(result,rows=len(after),army=len(newram),idle=50997)


def slow_pair(root,*,candidate=SHA):
    def read(folder,digest):
        check((folder/"sha256.txt").read_text()==digest,"Wrong slow campaign")
        info=json.loads((folder/"core.json").read_text())
        rows=[s.split()for s in (folder/"trace.tsv").read_text().splitlines()]
        check(info["core"]=="Snes9x" and info["route"]=="khalid" and info["frames"]==23900
              and [int(v[0]) for v in rows]==list(range(2500,23900)) and rows[-1][1]=="852",
              "Incomplete slow replay")
        return rows,info["captures"]
    before,old=read(root/"control",PARENT)
    after,new=read(root/"trial",candidate)
    check((root/"trial/after.png").read_bytes()==(root/"control/after.png").read_bytes(),
          "Changed camp entry")
    return check_scene(root,before,after,old,new,SLOW)


def same_route(left,right,*,candidate=SHA):
    check((left/"sha256.txt").read_text()==PARENT and (right/"sha256.txt").read_text()==candidate,
          "Wrong forest pair")
    def files(folder):
        return {p.name for p in folder.iterdir() if p.suffix in (".json",".png",".tsv",".z")}
    evidence=files(left)
    check({"dialogue.tsv","core.json","states.z","end.png" if (left/"trace.tsv").exists() else "camp.png"}<=evidence
          and files(right)==evidence and all((left/name).read_bytes()==(right/name).read_bytes() for name in evidence),
          "Unexpected forest difference at "+right.name)
    events=[line.split()[1] for line in (right/"dialogue.tsv").read_text().splitlines()]
    check("84F" in events and "850" in events and "852" in events and "851" not in events and
          events[-1]=="B3E","Route missed shared forest text or camp exit")
    return sum(name.endswith(".png") for name in evidence)


def probes(root,image):
    from . import aspen_expansion
    rumors.a.directory_trial.sweep(root,image,[],direct=True)
    aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def verify_probes(root,base,image):
    for sub in ("selector","markers53"):
        check((root/sub/"sha256.txt").read_text().strip()==SHA,"Wrong probe image")
    expected=[]
    for n,_,a,b in army.sfc.event_ranges(r.rom_bytes()):
        first,bank,last=rumors.a.event_direct.SLOT.unpack_from(image,rumors.a.directory_trial.TABLE+n*5)
        if not bank:
            first,bank,last=a&65535,0xc0+(a>>16),b&65535
        expected.append(f"{n:03X}\t{bank:02X}\t{first:04X}\t{last:04X}\t1")
    check(len(expected)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==expected,
          "Unexpected event lookup")
    old={0x530000+8*i+j for i,x in enumerate(base[0x540000:0x541000]) for j in range(8) if x&(1<<j)}
    markers=old|set(compile_events()["bits"])
    samples=bytes(49 if 0x530000+i-1 in markers else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(old)==1375 and len(markers)==1427 and (root/"markers53/routes.bin").read_bytes()==samples,
          "Wrong glyph dispatch")
    return dict(slots=len(expected),bits=len(markers),samples=len(samples))


def replay(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong forest cartridge")
    for label,cart in (("control",base),("trial",image)):
        capture(root/label,cart)
        capture(root/"slow"/label,cart,"slow")
        capture(root/"thomas"/label,cart,"thomas")
    for hero in HEROES:
        rumors.capture(root/hero,image,hero)
    probes(root,image)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong forest cartridge")
    routes={hero:same_route(SOURCE.parent/hero/"after",root/hero) for hero in HEROES}
    routes["thomas"]=same_route(root/"thomas/control",root/"thomas/trial")
    thomas=(root/"thomas/trial/dialogue.tsv").read_text().splitlines()
    keyed={int(v[0]):v[1:3] for v in map(str.split,thomas)}
    check(keyed[25782]==["84F","535000"] and keyed[25951]==["850","FC2463"] and
          keyed[26172]==["852","420000"] and keyed[29437][0]=="B3E","Unexpected Thomas route")
    return dict(parent=PARENT,sha256=SHA,campaign=verify_pair(root),slow=slow_pair(root/"slow"),
                routes=routes,probes=verify_probes(root,base,image))


def gallery(root,report):
    from html import escape
    from base64 import b64encode
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Khalid and the Caldawing</title>
<style>
body{background:#111d22;color:#e7f5ee;font:17px/1.52 system-ui;margin:auto;padding:2rem 4%;max-width:1100px}
h1,h2,summary,a{color:#f4d68c}h1{font:clamp(2rem,5vw,3.5rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem}p{max-width:80ch}figure{margin:0}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:1.25rem}
img{display:block;width:100%;image-rendering:pixelated}figcaption{margin-top:.45rem}small{color:#97e1c2}
summary{cursor:pointer}details{margin:1rem 0}details section{margin-top:1rem}
</style><small>PRIVATE TRIAL &nbsp; / &nbsp; EVENTS 851 AND 850</small>
<h1>Khalid and the Caldawing</h1>
<p>After the fight, Khalid thinks about what the monster's appearance could mean. Both versions look up monster 223 in the game. The English name is followed by five pixels of space.</p>
<p><a href="#english">Steam dialogue</a> &nbsp; <a href="#comparison">Japanese comparison</a> &nbsp; <a href="#campaign">Army checks</a> &nbsp; <a href="results.json">Results</a></p>
<h2 id="english">Steam dialogue</h2><p>The window scrolls. Each new page keeps the bottom line of the last one. The captions give only the new words. These captures use the slower reading schedule.</p><section>''']
    def panel(folder,name,caption):
        payload=b64encode((root/folder/(name+".png")).read_bytes()).decode()
        html.append(f'<figure><img alt="{escape(caption)}" src="data:image/png;base64,{payload}">'
                    f'<figcaption>{escape(caption)}</figcaption></figure>')
    for i,page in enumerate(PAGES,1):
        panel("slow/trial",f"page{i}"," ".join(page))
    html.append('</section><h2 id="comparison">Original and translated thought</h2><section>')
    for i in (1,2):
        panel("slow/control",f"page{i}","Japanese · "+str(i))
        panel("slow/trial","page1" if i==1 else "page4","English · "+("first" if i==1 else "final")+" stop")
    html.append('''</section><h2 id="campaign">Through both army battles</h2>
<p>A separate fast controller run advances the two extra English pages and dismisses the thought at the same time in both versions. All 19,700 battle memory samples agree. Both runs return to Loanne. The slower comparison above stops at camp.</p>''')
    for key,title in (("goblins","Goblin battle"),("attack","Battle against Godwin"),("end","Loanne")):
        html.append(f'<details open><summary>{title}</summary><section>')
        panel("control",key,"Yew Rumors")
        panel("trial",key,"Caldawing trial")
        html.append('</section></details>')
    html.append(f'<p>Cartridge SHA-256 <code>{report["sha256"]}</code></p></html>')
    return "".join(html)


def write(root,base,image):
    report=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,report))
    return report


if __name__=="__main__":
    worker(*sys.argv[1:])
