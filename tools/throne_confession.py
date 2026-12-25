"""Katarina's confession in the two palace branches, event B63."""
from contextlib import closing
from itertools import groupby
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import throne_hair as h
from .remaster import check

r=h.r
a=h.a
f=h.f
t=h.t
ROOT=r.WORK/"throne-confession"
SOURCE=h.ROOT/"final/test.sfc"
PARENT=h.SHA
START=0x555d90
SLOT=f.TABLE+0xb63*5
DATA="1f18a8216d175fa523e8eb830d045aaf1d3482da7d7db5028a4b6264a9c29e78"
LINE=72760
ITEM=bytes.fromhex("a08e87ab83d9")
PAGES=(("Milord... I have a confession.","The Masquerade has been taken","from my possession."),
       ("I know this gross failure is","punishable by death, but I ask",
        "you to grant me the opportunity","to retrieve the sword."))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line=?",(LINE,)).fetchone()
        check(r.sha(json.dumps(row).encode())==DATA,"Changed Steam confession")
        rev=a.sfc.reverse({bytes.fromhex(c):v for c,v in db.execute("SELECT code,glyph FROM glyphs")})
        item=db.execute("SELECT unity_en,raw FROM slots WHERE category='items' AND slot=52").fetchone()
        check(item==("Masquerade",ITEM+b"PP"),"Changed item 34")
    rev.update({"*item $10":bytes.fromhex("3a10"),"害":bytes.fromhex("22a8"),"与":bytes.fromhex("220a")})
    jp=b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(row[1])if not v.startswith(";")]))
    check(list(a.sfc.occurrences(jp,a.sfc.search_space(r.rom_bytes())))==[0x3cd59d],"Wrong B63")
    values={"*item $10":item[0],"*newline":" ","*pause":"|"}
    text="".join(values.get(v,v)for v in json.loads(row[2]))
    check([v.strip()for v in text.split("|")]==[" ".join(page)for page in PAGES]+[""],"Wrong wording")
    return jp


def compile_event(base):
    check(base[0x3cd59d:0x3cd5fd]==source() and base[0x555d83:0x555d88]==bytes.fromhex("4010344f1d")
          and base[SLOT:SLOT+5]==bytes(5),"Changed item assignment or confession")
    bits=f.k.s.f.bitmap(base)
    check(len(bits)==331 and max(bits)<START,"Unexpected earlier markers")
    script=bytearray()
    stops=[]
    def pc():
        return START+len(script)
    def emit(parts):
        for part in parts:
            bits.append(pc())
            script.extend(part)
    for i,page in enumerate(PAGES):
        for j,line in enumerate(page):
            if i or j:
                script.append(0x24)
            length=(a.batch.width(line)+15)//16
            check(length<14,"Row overflow")
            blocks=list(a.cartridge.encode_blocks(line,length,a.batch.FONT,limit=14))
            if i==0 and j==1:
                emit(blocks[:1])
                script.extend(bytes.fromhex("3a10"))
                resume=pc()
                masks=a.name_window.default_masks(line,a.batch.FONT,length)[64:448]
                emit(blocks[7:])
            else:
                emit(blocks)
        stops.append(pc())
        script.append(0x2c)
    check(len(masks)==384 and pc()<0x555f40,"Confession too large")
    return dict(bits=bits,script=bytes(script),limit=pc(),stops=stops,resume=resume,masks=masks)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'Resume={info["resume"]&65535}',"-D",f'Limit={info["limit"]&65535}',
                        "-o","code.o",r.ROOT/"asm/throne_confession.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected B66 and B62")
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<=192 and base[0x557c05:0x557c07]==bytes.fromhex("1860"),"Unexpected B66 fallback")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x555f40,code),(0x557680,info["masks"][:128]),
                     (0x557f00,info["masks"][128:]),(0x557bf0,bytes.fromhex("4c405f"))):
        check(base[pos:pos+len(data)]==base[pos-0x400000:pos-0x400000+len(data)],"Occupied confession space")
        out[pos:pos+len(data)]=data
    out[0x557c05:0x557c07]=bytes.fromhex("80e9")
    a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x55,info["limit"]&65535)
    for pc in info["bits"][331:]:
        idx,bit=divmod(pc-0x550000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x541000+idx]&(1<<bit),"Duplicate marker")
        out[0x541000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="492416d2b979ee737c5b8f0fe9a146be06d33d1f33af6270f48a50a235285d7b"
STAMPS=(76875,77100,77360,77740)
TAPS=(*h.TAPS,77200,77500)


def worker(digest,checkpoint,route):
    taps=TAPS+((77600,)if route.startswith("B60")else ())
    with patch.object(f,"BRANCH_STAMPS",STAMPS),patch.object(f,"BRANCH_TAPS",taps):
        f.branch_worker(digest,checkpoint,route)


def branch(folder,image,checkpoint,route,*,candidate=SHA):
    digest=r.sha(image)
    check(digest in (PARENT,candidate) and route in f.BRANCHES,"Wrong B63 recording")
    h._capture(folder,image,digest,str(checkpoint.resolve()),route,module="tools.throne_confession")


AREAS=((SLOT,SLOT+5),(START,0x555eb8),(0x555f40,0x555fcf),(0x557680,0x557700),
       (0x557f00,0x558000),(0x557bf0,0x557bf3),(0x557c05,0x557c07),(0x541bb2,0x541bd7))
probes=t.probes


def verify_probes(root,base,image):
    info=compile_event(base)
    expected=bytearray(base)
    a.event_direct.SLOT.pack_into(expected,SLOT,START&65535,0x55,info["limit"]&65535)
    check(f.k.s.f.bitmap(image)==info["bits"],"Wrong confession markers")
    with patch.object(t,"compile_event",return_value=dict(limit=0x555b6f,bits=info["bits"])):
        return t.verify_probes(root,expected,image)


def verify_pair(root,base,*,candidate=SHA):
    return h.verify_pair(root,base,candidate=candidate,parent=PARENT)


def panels(new,old,route):
    from . import grant_check,latin
    from PIL import Image
    y=143 if route=="B61" else 95
    def ink(folder,key):
        raw=grant_check.foreground(folder/(key+".png"))
        return {(k%256,k//256)for k,v in enumerate(raw)if v}
    def layer(lines):
        return {(16+x,y+16*j+v)for j,line in enumerate(lines)for x,v in latin.compose(line,a.batch.FONT)[0]}
    counts=[]
    for key,lines in zip(("talk","sister"),PAGES):
        actual=ink(new,key)
        check(actual==layer(lines),"Wrong confession pixels in "+new.name+"/"+key)
        if key=="talk":
            xs={x-16 for x,row in actual if y+16<=row<y+32}
            for pivot in (24,90):
                check(min(x for x in xs if x>=pivot)-max(x for x in xs if x<pivot)-1==5,
                      "Wrong item gap")
        counts.append(len(actual))
    prompt={p for p in ink(old,"farewell")if p[1]<y}
    check(len(prompt)==380 and ink(new,"farewell")==prompt.union(layer(PAGES[1])if route=="B61"else set()),
          "Wrong B6B prompt or retained rows")
    with Image.open(old/"farewell.png")as left,Image.open(new/"farewell.png")as right:
        box=(0,0,256,134 if route=="B61"else 224)
        check(left.crop(box).tobytes()==right.crop(box).tobytes(),"Changed next speaker")
    return counts


def speech(rows,route,info=None):
    first=76924 if route=="B61" else 76926
    next_tick=77507 if route=="B61"else 77606
    level=1+int(route=="B60-nested")
    def at(tick):
        return rows[tick-t.ENTRY]
    check(at(first)[1]=="B63" and at(next_tick)[1]=="B6B" and at(next_tick)[5]=="FCD6E7" and
          at(next_tick+12)[5]=="FCD6F6" and at(STAMPS[-1]-1)[5]=="FCD6F6","Wrong confession transfer")
    start,limit=(START,info["limit"])if info else (0xfcd59d,0xfcd5fd)
    section=rows[first-t.ENTRY:77501-t.ENTRY]
    check(int(section[0][5],16)==start and all(v[1]=="B63" and
          ((int(v[8])==level and start<=int(v[5],16)<limit and int(v[6],16)==limit&65535)or int(v[8])==level+1)
          for v in section),"Wrong B63 cursor")
    live=[int(v[0])for v in section if v[5]=="7ED56D"]
    values=[ITEM] if info else [bytes.fromhex("a18785aa"),ITEM,ITEM]
    check(len(live)==len(values) and sum(int(v[8])==level+1 for v in section)==sum(len(raw)+1 for raw in values),
          "Missing name or item")
    for stamp,raw in zip(live,values):
        for i in range(len(raw)+1):
            v=at(stamp+i)
            check(int(v[8])==level+1 and int(v[5],16)==0x7ed56d+i and int(v[6],16)==0xd56d+len(raw)
                  and v[9].startswith(raw.hex()),"Bad name or item")
    if info:
        bits=info["bits"][331:]
        check([pc for pc,g in groupby(int(v[5],16)for v in section)if pc in bits]==bits,"Skipped letter block")
        check(live==[first+13] and int(at(live[0]+7)[5],16)==info["resume"],"Wrong item return")
    waits=[]
    for pc,tap in zip(info["stops"]if info else (0xfcd5bf,0xfcd5fc),TAPS[-2:]):
        ticks=[int(v[0])for v in section if int(v[5],16)==pc]
        check(ticks and ticks==list(range(ticks[0],tap+1)),"Wrong pause")
        waits.append([ticks[0],tap])
    check(waits==[[first+(32 if info else 42),77200],[77249 if info else 77266,77500]],"Changed availability")
    return dict(waits=waits,live=live,depth=level+1,next=next_tick)


def verify_branches(root,base,*,candidate=SHA):
    result={}
    info=compile_event(base)
    for route in f.BRANCHES:
        old,new=root/(route+"-control"),root/(route+"-trial")
        left=h.read(old,PARENT,route,stamps=STAMPS)
        right=h.read(new,candidate,route,stamps=STAMPS)
        original=speech(left,route)
        trial=speech(right,route,info)
        first=trial["live"][0]-13
        check(left[:first-t.ENTRY]==right[:first-t.ENTRY],"Changed earlier dialogue or flags")
        check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
                  for u,v in zip(left,right)),"Changed party, map, position, activity or RNG")
        check(all(u[:12]==v[:12] for u,v in zip(left,right)if int(u[0])>77500),"Changed caller path")
        check((old/"after.png").read_bytes()==(new/"after.png").read_bytes(),"Changed previous speaker")
        result[route]=dict(control=original,trial=trial,ink=panels(new,old,route),field=len(left))
    return result


def verify(root,base,image):
    check(r.sha(base)==PARENT and r.sha(image)==SHA and image==build(base),"Wrong confession image")
    return dict(parent=PARENT,sha256=SHA,lines=[LINE],routing=verify_probes(root,base,image),
                controller=verify_pair(root,base),branches=verify_branches(root,base))


def record(root,base,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==candidate,"Unexpected confession images")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        old=pool.submit(f.capture,root/"control",base,candidate=PARENT)
        f.capture(root/"trial",image,candidate=candidate)
        old.result()
        jobs=[pool.submit(probes,root,image)]
        jobs.extend(pool.submit(branch,root/(route+"-"+label),data,root/label/"address.bin",route,candidate=candidate)
                    for route in f.BRANCHES for label,data in (("control",base),("trial",image)))
        for job in jobs:
            job.result()


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Katarina’s confession</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B63 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>Katarina’s confession</h1>
<p>In these assisted Snes9x replays Katarina explains the loss of the Masquerade. The game looks up the sword’s name while the first page draws. Both versions use the same two presses to advance her speech.</p>
<nav><a href="#B61">Monika’s view</a><a href="#more">Next scene</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for route,actor in (("B60","Mikhail"),("B61","Monika")):
        page.append(f'<h2 id="{route}">{actor} · {route}</h2>')
        for key,stamp in zip(("talk","sister"),STAMPS[1:3]):
            page.append("<section>")
            frame(route+"-control",key,f"Japanese · frame {stamp:,}")
            frame(route+"-trial",key,"Steam 72760")
            page.append("</section>")
    page.append('''<h2 id="more">Mikhail’s reply</h2>
<p>The next speech is still Japanese. In B60 the confession closes before Mikhail answers. In B61 it stays visible beneath him. The original game makes the same distinction.</p>''')
    for route in ("B60","B61"):
        page.append("<section>")
        frame(route+"-control","farewell","Original · "+route)
        frame(route+"-trial","farewell","Trial · "+route)
        page.append("</section>")
    return "".join(page)+'<code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1],Path(sys.argv[2]),sys.argv[3])
