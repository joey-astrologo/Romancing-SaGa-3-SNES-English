"""Julian's two timed replies during Loanne's victory audience (B59)."""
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

from . import throne_pace as p
from .remaster import check

f=p.f
t=p.t
a=p.a
r=p.r
lp=t.lp
ROOT=r.WORK/"throne-julian"
SOURCE=p.EVIDENCE/"test.sfc"
PARENT=f.SHA
PARENTS={"A":PARENT,"B":p.SHA}
OFFSETS={"A":0,"B":96}
EDITS=((0,"I"),(0,"W"),(0,"Jo"),(0,"Luna"),(0,"WWWWWWWW"))
DATA="2a33666dc8ca81ee0e1c33acc9320b559903de485bccdbbc2f9247145f0d1c1a"
START=0x5554e1
OLD=0x555524
LIMIT=0x555978
PAGES=(("Sir Julian,","thank you for","your strength."),
       ("Seemed like the thing","to do, and my pops","always said..."),
       ("Well, you get the idea.",))
LINES=(71632,71640,71644)


def stamps(mode,julian="A"):
    delta=OFFSETS[mode]
    return (*t.STAMPS,72790,73025,73175+delta,73248+delta+(44 if julian=="B" else 0))


def actions(mode,julian="A"):
    keys,shots,start=t.actions()
    del shots[72965]
    shots.update({k:f"speech{i}"for i,k in enumerate(stamps(mode,julian))})
    return keys,shots,start


def worker(mode,julian,digest,*args):
    route=actions(mode,julian)
    with patch.object(t,"actions",return_value=route),patch.object(t,"STAMPS",stamps(mode,julian)):
        t.worker(digest,*args)


def capture(folder,image,mode,*,julian="A",candidate=None,checkpoint=None,slot=None,name=None):
    digest=r.sha(image)
    if digest!=PARENTS[mode]:
        check(digest==(candidate or HASHES[mode]),"Unexpected Julian cartridge")
    if checkpoint:
        check((slot,name) in EDITS and digest!=PARENTS[mode],"Bad assisted case")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.throne_julian",mode,julian,digest]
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


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 71632 AND 71644 ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check(r.sha(json.dumps(cells).encode())==DATA and t.NAMES[0]==("Julian","a6a982ae"),"Wrong Julian record")
    jp=[b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(j) if not v.startswith(";")]))
        for _,j,_ in cells]
    native=jp[0]+bytes.fromhex("3c0413234f300805")+jp[1]+bytes.fromhex("2b20")+jp[2]+bytes.fromhex("2b18")
    words=["".join("Julian" if v=="*NPCname $00" else " " if v=="*newline" else v
                   for v in json.loads(e)).strip() for _,_,e in cells]
    check([n for n,_,_ in cells]==list(LINES) and words==[" ".join(page)for page in PAGES],
          "Incorrect Julian wording")
    rom=r.rom_bytes()
    check(list(a.sfc.occurrences(native,a.sfc.search_space(rom)))==[0x3ccb84],"Wrong original exchange")
    return native


def compile_event(base):
    native=source()
    check(base[START:OLD]==native and a.event_direct.SLOT.unpack_from(base,t.SLOT)==(0x5200,0x55,0x5978),
          "Unexpected B59 input")
    script=bytearray()
    bits=f.bitmap(base)
    check(len(bits)==128 and max(bits)==0x5554d2,"Changed earlier markers")
    def pc():
        return START+len(script)
    def add(block):
        bits.append(pc())
        script.extend(block)
    def lines(group):
        for i,text in enumerate(group):
            count=(a.batch.width(text)+15)//16
            check(count<9,"Unexpected wrap in Julian bubble")
            if i:
                script.append(0x24)
            for block in a.cartridge.encode_blocks(text,count,a.batch.FONT,limit=9):
                add(block)
    title=PAGES[0][0]
    add(next(a.cartridge.encode_blocks(title,4,a.batch.FONT)))
    script.extend(native[:2])
    name=pc()
    data=bytes.fromhex(t.NAMES[0][1])
    entry=struct.pack("<HHH",name&65535,0x6a40,0xd571)+data+struct.pack("<H",0x1c)
    masks=a.name_window.default_masks(title,a.batch.FONT,5)[64:]
    script.append(0x24)
    lines(PAGES[0][1:])
    script.extend(native[15:23])
    lines(PAGES[1])
    script.extend(bytes.fromhex("2b20"))
    mid=pc()
    script.append(0x24)
    lines(PAGES[2])
    script.extend(bytes.fromhex("2b18"))
    resume=pc()
    script.extend(base[OLD:LIMIT])
    check(len(entry)==12 and len(masks)==256 and pc()<0x556000,"Bad allocation")
    return dict(script=bytes(script),entry=entry,masks=bytes(masks),bits=bits,limit=pc(),resume=resume,mid=mid,name=name)


def build(base):
    check(r.sha(base) in PARENTS.values(),"Expected B59 with known pace")
    info=compile_event(base)
    code=base[0x556080:0x5560b0]
    check(code[12:14]==bytes.fromhex("7859") and code[35:37]==bytes.fromhex("6000") and
          base[0x556a00:0x556a17]==f.prefix(),"Changed audience name reader")
    for lo,hi in ((LIMIT,info["limit"]),(0x556260,0x55626c),(0x556a40,0x556b40)):
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000],"Occupied private allocation")
    out=bytearray(base)
    for start,data in ((START,info["script"]),(0x556260,info["entry"]),(0x556a40,info["masks"])):
        out[start:start+len(data)]=data
    a.event_direct.SLOT.pack_into(out,t.SLOT,t.START&65535,0x55,info["limit"]&65535)
    struct.pack_into("<H",out,0x55608c,info["limit"]&65535)
    struct.pack_into("<H",out,0x5560a3,108)
    for pc in info["bits"][128:]:
        byte,bit=divmod(pc-0x550000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x541000+byte]&(1<<bit),"Bad B59 marker")
        out[0x541000+byte]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="4d316f069552c8c87fc7fa49ec105a26aa6f7f06ef621a7211d7a2315b75c9ce"
HASHES={"A":SHA,"B":"8a2175773d5edf06b38d0f1141b7afd0adb1e3a3cc704c97e31bb57496a57e72"}
AREAS=((t.SLOT,t.SLOT+5),(0x541a9c,0x541ab5),(START,0x5559fa),(0x55608c,0x55608e),
       (0x5560a3,0x5560a5),(0x556260,0x55626c),(0x556a40,0x556b40))


def record(root,mode,base,*,controls=True):
    check(r.sha(base)==PARENTS[mode],"Wrong control image")
    trial=build(base)
    check(r.sha(trial)==HASHES[mode],"Unexpected Julian SHA")
    root.mkdir(parents=True,exist_ok=True)
    (root/"test.sfc").write_bytes(trial)
    if controls:
        capture(root/"control",base,mode)
    capture(root/"trial",trial,mode)
    for slot,name in EDITS:
        capture(root/f"edit-{name}",trial,mode,checkpoint=root/"trial/address.bin",slot=slot,name=name)
    t.probes(root,trial)


def verify_probes(root,base,trial):
    info=compile_event(base)
    with patch.object(t,"compile_event",return_value=info):
        return t.verify_probes(root,base,trial)


def panels(folder,name="Julian"):
    """Check both windows, the retained rows and the title's word gap."""
    from . import grant_check,latin
    counts=[]
    for index in (9,10):
        upper=(f"Sir {name},",*PAGES[0][1:])
        lower=PAGES[1] if index==9 else (*PAGES[1][1:],*PAGES[2])
        raw=grant_check.foreground(folder/f"speech{index}.png")
        actual={(k%256,k//256) for k,b in enumerate(raw) if b}
        expected={(48+x,top+16*i+y)for top,lines in ((55,upper),(159,lower))
                  for i,line in enumerate(lines) for x,y in latin.compose(line,a.batch.FONT)[0]}
        check(expected==actual,f"Wrong Julian frame {index} in {folder.name}, {len(actual^expected)} pixels")
        title={x-48 for x,y in actual if 55<=y<71}
        gap=min(x for x in title if x>=16)-max(x for x in title if x<16)-1
        check(gap==5,"Wrong Sir gap")
        counts.append(len(actual))
    return dict(name=name,ink=counts,gap=gap)


def timing(rows,mode,info=None,name=None,julian="A"):
    """Require the same two timed beats and the prior Thomas continuation."""
    delta=OFFSETS[mode]
    hold=[116,132] if mode=="A" else [180,164]
    def times(pc):
        hits=[int(v[0])for v in rows if int(v[5],16)==pc]
        check(hits and hits==list(range(hits[0],hits[-1]+1)),f"Missing timer at {pc:06X}")
        return [hits[0],len(hits)]
    check([times(pc)[1]for pc in p.WAITS]==hold,"Changed earlier waits")
    pcs=[int(row[5],16)for row in rows]
    k=pcs.index(0x5554d5)
    check(pcs[k:k+4]==[0x5554d5,0x5554d8,0x5554d9,0x5554da],"Lost Thomas skip")
    k=pcs.index(info["name"]-2 if info else START)
    raw=a.camp_widths.encoded(name)[:len(name)] if name else bytes.fromhex(t.NAMES[0][1])
    live=rows[k+1:k+len(raw)+2]
    check(len(live)==len(raw)+1 and all(row[8]=="1" and int(row[5],16)==0x7ed56d+i
          and int(row[6],16)==0xd56d+len(raw) and row[9].startswith(raw.hex())
          for i,row in enumerate(live)),"Changed Julian lookup")
    first=times(info["mid"] if info else 0x555518)
    second=times(info["resume"] if info else OLD)
    durations=(112,76) if julian=="B" else (68,52)
    check(first[1]==durations[0] and second[1]==(durations[1] if not name else stamps(mode,julian)[-1]-second[0]),
          "Changed Julian duration")
    check(first[0]<=73175+delta<first[0]+durations[0] and second[0]<=stamps(mode,julian)[-1]<second[0]+durations[1],
          "Julian screenshot outside timed text")
    return dict(lookup=int(live[0][0]),first=first,second=second)


def read(folder,mode,digest,assisted=False,julian="A"):
    with patch.object(t,"STAMPS",stamps(mode,julian)):
        return t.read(folder,digest,assisted=assisted)


def verify_edits(root,mode,base,*,candidate=None,julian="A"):
    results={}
    info=compile_event(base)
    for slot,name in EDITS:
        d=root/("edit-"+name)
        rows,_=read(d,mode,candidate or HASHES[mode],True,julian)
        check(all(v[13]==a.camp_widths.encoded(name).hex() and v[1]=="B59"for v in rows),
              "Edited Julian left the scene")
        t.panels(d,slot,name)
        f.panels(d,slot,name)
        results[name]=dict(**panels(d,name),**timing(rows,mode,info,name,julian))
    return results


def verify_pair(root,mode,base,*,control=None,candidate=None):
    from PIL import Image,ImageChops
    info=compile_event(base)
    delta=OFFSETS[mode]
    left,right=root/"control",root/"trial"
    before,old=read(left,mode,control or PARENTS[mode])
    after,new=read(right,mode,candidate or HASHES[mode])
    check(old==new,"Changed capture schedule")
    for name in ("trace.tsv","battle.tsv","entry.bin","boss.tsv","boss.z"):
        check((left/name).read_bytes()==(right/name).read_bytes(),f"Changed campaign at {name}")
    boss=(left/"boss.tsv").read_text().splitlines()
    check([int(v.split()[0])for v in boss]==list(range(lp.FIGHT,lp.RESULT+1)),"Incomplete boss battle")
    blink=None
    for label in old.values():
        if label in ("speech9","speech10"):
            continue
        l,h=left/(label+".png"),right/(label+".png")
        if l.read_bytes()!=h.read_bytes():
            check(label=="katarina","Changed surrounding picture at "+label)
            with Image.open(l) as first,Image.open(h) as last:
                blink=ImageChops.difference(first.convert("RGB"),last.convert("RGB")).getbbox()
                check(blink==(232,162,240,167),"Changed more than blinking arrow")
    check(before[:t.ENTRY-51629]==after[:t.ENTRY-51629],"Changed before the ceremony")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
              for u,v in zip(before,after)),"Changed event, map, position, activity, party or RNG")
    check([pc for pc,_ in groupby(int(v[5],16) for v in after) if pc in info["bits"]]==info["bits"],
          "Changed B59 marker order")
    first=timing(before,mode)
    last=timing(after,mode,info)
    check(first==dict(lookup=73088+delta,first=[73136+delta,68],second=[73214+delta,52]) and
          last==dict(lookup=73089+delta,first=[73134+delta,68],second=[73212+delta,52]),
          "Unexpected Julian clock")
    def compare(start,end,lag):
        for stamp in range(start,end):
            row=before[stamp-51629].copy()
            pc=int(row[5],16)
            if t.START<=pc<LIMIT:
                if pc>=OLD:
                    row[5]=f"{pc+info['resume']-OLD:06X}"
                row[6]=f"{info['limit']&65535:04X}"
            check(row[1:11]==after[stamp-51629+lag][1:11],f"Unexpected script change at {stamp}")
    compare(t.ENTRY,73087+delta,0)
    compare(73214+delta,73815+delta,-2)
    compare(73815+delta,t.END,0)
    pause=[int(v[0])for v in after if v[5]=="555641"]
    check(pause==list(range(73813+delta,74001)),"Changed next pause")
    for stamp,event,pc in ((71860,"B45",0xfcc890),(t.ENTRY,"B59",t.START),(74459,"B37",0xfcc72c),
                           (74656,"B5F",0xfcd2eb),(74801,"B6A",0xfcd6dd),(t.END-1,"B6A",0xfcd6e6)):
        v=after[stamp-51629]
        check(v[1]==event and int(v[5],16)==pc,f"Unexpected outcome at {stamp}")
    return dict(before=first,after=last,panels=panels(right),boss=len(boss),field=len(after),
                pause=[pause[0],pause[-1]],blink=list(blink) if blink else None)


def verify_mode(root,mode,base):
    trial=(root/"test.sfc").read_bytes()
    check(r.sha(base)==PARENTS[mode] and r.sha(trial)==HASHES[mode] and trial==build(base),
          "Wrong Julian evidence")
    return dict(parent=PARENTS[mode],sha256=HASHES[mode],routing=verify_probes(root,base,trial),
                controller=verify_pair(root,mode,base),edits=verify_edits(root,mode,base))


def verify(root,base):
    return {mode:verify_mode(root/mode,mode,image)for mode,image in (("A",base),("B",p.build(base)))}


def moderate(image):
    """Lengthen only the two automatic waits in Julian's lower window."""
    check(r.sha(image) in HASHES.values(),"Expected a standalone Julian scene")
    out=bytearray(image)
    for pc,before,after in ((0x55557d,32,54),(0x5555a6,24,36)):
        check(out[pc-2:pc]==bytes((0x2b,before)),"Wrong Julian hold")
        out[pc-1]=after
    return a.army.prev.inventory_heading.checksum(out)


def combined(parent,*,earlier,julian):
    """Overlay the chosen two timing options after Sycamore's keyboard changes."""
    from . import sycamore
    check(r.sha(parent)==sycamore.PUNCT and earlier in PARENTS and julian in PARENTS,"Wrong Sycamore or pace")
    base=SOURCE.read_bytes() if SOURCE.exists() else f.build(f.SOURCE.read_bytes())
    check(r.sha(base)==PARENT,"Wrong standalone control")
    image=build(p.build(base) if earlier=="B" else base)
    if julian=="B":
        image=moderate(image)
    out=bytearray(parent)
    # Use the same name masks with a different table pointer. Leave the
    # guarded clear routine at 55:6A40 intact in the combined build.
    for start,end in (*AREAS[:-1],(0x55545d,0x55545e),(0x5554d9,0x5554da)):
        check(parent[start:end]==base[start:end],"Unexpected Julian overlay data")
        out[start:end]=image[start:end]
    check(out[0x556262:0x556264]==bytes.fromhex("406a") and
          out[0x556c00:0x556d00]==base[0x156c00:0x156d00],"Occupied combined Julian mask address")
    struct.pack_into("<H",out,0x556262,0x6c00)
    out[0x556c00:0x556d00]=image[0x556a40:0x556b40]
    return a.army.prev.inventory_heading.checksum(out)


COMBINED={
    "AA":"ed2e859032414521e7cc870453d7a8a7d365f081fec2dfb0c211a1f6b66b454e",
    "AB":"b0b02348fa15a164095f3d4f73fdb04d2bc1454dbeacbafc3b679fc3c3e787a0",
    "BA":"f42f91d42dae7a36067d86800d42407ac3c5906c315b74085b23a07e2eca163c",
    "BB":"5cc92e4d02c1cca8406da120ea81bfe2ad9a26a50119a8ca9ac3a214c4fcc694",
}


def verify_combined(root,parent,*,reference=None,candidate=COMBINED["BB"]):
    """Compare the two longer timers on guarded Sycamore with the BA control."""
    digest=candidate
    image=(root/"test.sfc").read_bytes()
    check(r.sha(image)==digest,"Wrong combined recording")
    if digest==COMBINED["BB"]:
        check(image==combined(parent,earlier="B",julian="B"),"Wrong combined image")
    left=reference or ROOT/"evidence/B/trial"
    right=root/"trial"
    before,_=read(left,"B",HASHES["B"])
    after,_=read(right,"B",digest,julian="B")
    info=compile_event(parent)
    check(timing(after,"B",info,julian="B")==dict(lookup=73185,first=[73230,112],second=[73352,76]),
          "Bad combined holds")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]for u,v in zip(before,after)),
          "Combined field mismatch")
    for start,end,lag in ((t.ENTRY,73298,0),(73298,73360,44),(73360,73909,68),(73977,t.END,0)):
        for stamp in range(start,end):
            check(before[stamp-51629][1:11]==after[stamp-51629+lag][1:11],f"Changed playback at {stamp}")
    check([int(v[0])for v in after if v[5]=="555641"]==list(range(73977,74001)),
          "Unexpected combined pause")
    for name in ("boss.tsv","boss.z","speech0.png","speech5.png","speech7.png","speech8.png",
                 "speech9.png","reward.png","after.png"):
        check((left/name).read_bytes()==(right/name).read_bytes(),"Changed combined file "+name)
    check([pc for pc,_ in groupby(int(v[5],16)for v in after)if pc in info["bits"]]==info["bits"],
          "Unexpected combined marker order")
    return dict(sha256=digest,panels=panels(right),prior=t.panels(right),thanks=f.panels(right),
                edits=verify_edits(root,"B",parent,candidate=digest,julian="B"),
                routing=verify_probes(root,parent,image),field=len(after),pause=[73977,74000])


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Julian’s answer</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}table{border-collapse:collapse}th,td{padding:.5rem;border-bottom:1px solid #577;text-align:left}
</style><small>LOANNE PALACE &nbsp; / &nbsp; EVENT B59 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>Julian’s answer</h1>
<p>Monika thanks Julian at the royal audience. He begins to quote his father and then trails off. Both windows keep their original size and the last line scrolls into the lower one.</p>
<nav><a href="../tempo/index.html">Compare reply speeds</a><a href="#names">Edited names</a><a href="results.json">Measurements</a></nav>''']
    def panel(folder,index,label):
        data=b64encode((root/folder/f"speech{index}.png").read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for i,description in ((9,"The first reply"),(10,"After the scroll")):
        page.append(f"<h2>{description} · frame {stamps('A')[i]:,}</h2><section>")
        panel("A/control",i,"Japanese")
        panel("A/trial",i,"English · "+("Steam 71632 and 71640" if i==9 else "Steam 71644"))
        page.append("</section>")
    page.append('''<h2>Controller checks</h2>
<p>Each row compares two Snes9x runs from power-on. The choices here affect the earlier Khalid and Thomas replies. Julian’s own two timers are unchanged in these four recordings. The same button press at 74,000 advances all four.</p>
<table><tr><th>Earlier pace</th><th>Next pause · Japanese</th><th>Next pause · English</th></tr>''')
    for mode,label in (("A","Original"),("B","Longer")):
        stamp=report[mode]["controller"]["pause"][0]
        page.append(f"<tr><td>{label}</td><td>{stamp+2:,}</td><td>{stamp:,}</td></tr>")
    page.append('''</table><h2 id="names">Edited Julian names · assisted</h2>
<p>Each test restores an audience checkpoint, changes the player slot to Julian and supplies a keyboard name. The title and name remain five pixels apart. Both timer settings for the preceding exchanges passed.</p><section>''')
    for _,name in EDITS:
        panel("B/edit-"+name,9,"Julian → "+name)
    panel("B/edit-WWWWWWWW",10,"Eight W’s · after scrolling")
    return "".join(page)+"</section></html>"


def write(root,base):
    report=verify(root,base)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(*sys.argv[1:4],*([Path(sys.argv[4]),int(sys.argv[5]),sys.argv[6]]if len(sys.argv)>4 else []))
