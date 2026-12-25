"""Mikhail's answer to Katarina in event B6B."""
from contextlib import closing
from itertools import groupby
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import throne_confession as c
from .remaster import check

a=c.a
r=c.r
f=c.f
h=c.h
t=c.t
ROOT=r.WORK/"throne-exile"
SOURCE=c.ROOT/"evidence/test.sfc"
PARENT=c.SHA
LINE=72888
DATA="d578b587d2401f73f87eac665a26fc787d01d25f2d1e1507630a109c730862a4"
SLOT=f.TABLE+5*0xb6b
START=0x537680
CITY=bytes.fromhex("ac82e598")
PAGES=(("And you cut your hair","to prove your resolve."),
       ("I respect your decision to","right your wrongs. Then you","are to go find the Masquerade,"),
       ("but know that you are henceforth","exiled from Loanne until you do."))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line=?",(LINE,)).fetchone()
        check(r.sha(json.dumps(row).encode())==DATA,"Changed Steam exile")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for cat,slot,word,raw in (("items",52,"Masquerade",c.ITEM+b"PP"),("places",8,"Loanne",CITY+b"P"*6)):
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category=? AND slot=?",(cat,slot)).fetchone()
                  ==(word,raw),"Changed item or place name")
    rev.update({"*item $10":b"\x3a\x10","*place $08":b"\x3b\x08","清":b"\x23\xf2","算":b"\x23\x90"})
    jp=b"".join(a.sfc.control(tok) or rev[tok]for tok in a.sfc.symbols([v for v in json.loads(row[1])if not v.startswith(";")]))
    jp+=bytes.fromhex("2a2a4101480017204d")
    check(list(a.sfc.occurrences(jp,a.sfc.search_space(r.rom_bytes())))==[0x3cd6e7],"Wrong B6B event")
    values={"*item $10":"Masquerade","*place $08":"Loanne","*newline":" ","*pause":"|"}
    text="".join(values.get(v,v) for v in json.loads(row[2]))
    check([v.strip() for v in text.split("|")]==[" ".join(page)for page in PAGES]+[""],"Wrong terms of exile")
    return jp


def markers(image):
    return [0x530000+i*8+n for i,v in enumerate(image[0x540000:0x541000])for n in range(8)if v&(1<<n)]


def compile_event(base):
    original=source()
    check(base[0x3cd6e7:0x3cd741]==original and base[SLOT:SLOT+5]==bytes(5)
          and base[0x555d83:0x555d88]==bytes.fromhex("4010344f1d"),"Wrong exile call")
    bits=markers(base)
    check(len(bits)==1662 and max(bits)<START,"Changed prior markers")
    script=bytearray()
    masks=bytearray()
    stops=[]
    returns=[]
    def pc():
        return START+len(script)
    def emit(parts):
        for block in parts:
            bits.append(pc())
            script.extend(block)
    for i,page in enumerate(PAGES):
        for j,line in enumerate(page):
            if i or j:
                script.append(0x24)
            length=(a.batch.width(line)+15)//16
            check(length<14,"Exile row too long")
            blocks=list(a.cartridge.encode_blocks(line,length,a.batch.FONT,limit=14))
            if i and j==len(page)-1:
                word,token,count=("Masquerade",b"\x3a\x10",6)if i==1 else("Loanne",b"\x3b\x08",4)
                n=(a.batch.width(line.partition(word)[0])-1)//16
                emit(blocks[:n])
                script.extend(token)
                returns.append(pc())
                masks.extend(a.name_window.default_masks(line,a.batch.FONT,max(length,n+count))[64*n:64*(n+count)])
                emit(blocks[n+count:])
            else:
                emit(blocks)
        stops.append(pc())
        script.append(0x2c)
    script.extend(original[-9:])
    check(pc()<0x537a00 and len(masks)==640,"Exile bounds")
    return dict(script=bytes(script),masks=bytes(masks),bits=bits,stops=stops,returns=returns,limit=pc())


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        args=[x for key,value in zip(("ItemReturn","CityReturn","Limit"),(*info["returns"],info["limit"]))
              for x in ("-D",f"{key}={value&65535}")]
        subprocess.run(["wla-65816",*args,"-o","code.o",r.ROOT/"asm/throne_exile.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected B63 parent")
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<512 and base[0x537680:0x538000]==base[0x137680:0x138000] and
          base[0x536074:0x536077]==base[0x136074:0x136077],"Occupied exile area")
    check(base[0x536009:0x53600e]==bytes.fromhex("c95108d060") and
          base[0x55771b:0x55771f]==bytes.fromhex("5c905bfa"),"Unexpected WRAM fallback")
    out=bytearray(base)
    for pc,data in ((START,info["script"]),(0x537a00,code),(0x537c00,info["masks"]),
                    (0x53600d,b"\x66"),(0x536074,bytes.fromhex("4c007a")),(0x55771b,bytes.fromhex("5c107a53"))):
        out[pc:pc+len(data)]=data
    a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x53,info["limit"]&65535)
    for pc in info["bits"][1662:]:
        idx,bit=divmod(pc-0x530000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x540000+idx]&(1<<bit),"Duplicate bank 53 marker")
        out[0x540000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="dd2ff2161bd2ceb07aed1326966c865234e3b857593a3ff580bc17afe0d1603a"
STAMPS=(77360,77740,77960,78160,78500)
TAPS=(*c.TAPS,77800,78000,78200)


def worker(digest,checkpoint,route):
    taps=TAPS+((77600,)if route.startswith("B60")else ())
    with patch.object(f,"BRANCH_STAMPS",STAMPS),patch.object(f,"BRANCH_TAPS",taps):
        f.branch_worker(digest,checkpoint,route)


def branch(folder,image,checkpoint,route,*,candidate=SHA):
    digest=r.sha(image)
    check(digest in (PARENT,candidate) and route in f.BRANCHES,"Wrong exile recording")
    h._capture(folder,image,digest,str(checkpoint.resolve()),route,module="tools.throne_exile")


AREAS=((SLOT,SLOT+5),(START,0x5377af),(0x537a00,0x537abe),(0x537c00,0x537e80),
       (0x53600d,0x53600e),(0x536074,0x536077),(0x55771b,0x55771f),(0x540ed0,0x540ef5))
probes=t.probes


def verify_probes(root,base,image):
    info=compile_event(base)
    for key in ("selector","markers53"):
        check((root/key/"sha256.txt").read_text().strip()==r.sha(image),"Wrong routing probe")
    rows=[]
    for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes()):
        start,bank,end=a.event_direct.SLOT.unpack_from(base,f.TABLE+n*5)
        if n==0xb6b:
            start,bank,end=START&65535,0x53,info["limit"]&65535
        if not bank:
            start,bank,end=lo&65535,0xc0+(lo>>16),hi&65535
        rows.append(f"{n:03X}\t{bank:02X}\t{start:04X}\t{end:04X}\t1")
    check(len(rows)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==rows,"Changed directory")
    earlier=f.k.s.f.bitmap(base)
    check(markers(image)==info["bits"] and f.k.s.f.bitmap(image)==earlier,"Wrong marker data")
    def sample(bank,points):
        active=set(points)
        return bytes(49 if bank+i-1 in active else 48 for i in range(65536))
    data=sample(0x530000,info["bits"])+b"0"*32769+sample(0x550000,earlier)+b"0"*65538
    check((root/"markers53/routes.bin").read_bytes()==data,"Wrong marker dispatch")
    return dict(slots=len(rows),bank53=len(info["bits"]),bank55=len(earlier),samples=len(data))


def verify_pair(root,base,*,candidate=SHA):
    return h.verify_pair(root,base,candidate=candidate,parent=PARENT)


def panels(folder,route):
    from . import grant_check,latin
    monika=route=="B61"
    def draw(lines,top):
        return {(16+u,top+16*j+v)for j,line in enumerate(lines)for u,v in latin.compose(line,a.batch.FONT)[0]}
    position=39 if monika else 15
    prior=draw(c.PAGES[1],143) if monika else set()
    counts=[]
    for i,key in enumerate(("talk","sister","farewell")):
        actual={(j%256,j//256)for j,v in enumerate(grant_check.foreground(folder/(key+".png"))) if v}
        current=draw(sum(PAGES[:i+1],())[-4:],position)
        check(actual==current|prior,"Wrong English text in "+folder.name+"/"+key)
        if i:
            top=position+48
            xs={x-16 for x,y in actual if top<=y<top+16}
            for pivot in ((97,)if i==1 else (62,103)):
                check(min(x for x in xs if x>=pivot)-max(x for x in xs if x<pivot)-1==5,"Bad item or city gap")
        counts.append(len(actual))
    return counts


def speech(rows,route,info=None):
    monika=route=="B61"
    first=77507 if monika else 77606
    depart=78210 if monika else 78208
    next_tick=78214 if monika else 78212
    level=1+int(route=="B60-nested")
    start,end=(START,info["limit"])if info else (0xfcd6e7,0xfcd741)
    section=rows[first-t.ENTRY:depart-t.ENTRY]
    def at(tick):
        return rows[tick-t.ENTRY]
    check(int(section[0][5],16)==start and all(v[1]=="B6B" and
          ((int(v[8])==level and start<=int(v[5],16)<=end and int(v[6],16)==end&65535)or int(v[8])==level+1)
          for v in section),"Wrong B6B caller or cursor")
    check(at(next_tick)[1]=="B67" and at(next_tick)[5]=="FCD665" and rows[-1][5]=="FCD671",
          "Missing Monika reply")
    if info:
        marks=info["bits"][1662:]
        check([pc for pc,g in groupby(int(v[5],16)for v in section)if pc in marks]==marks,"Wrong block order")
    live=[int(v[0])for v in section if v[5]=="7ED56D"]
    check(live==([77832,78023] if info else [78010,78028])and
          sum(int(v[8])==level+1 for v in section)==12,"Wrong live references")
    for i,(stamp,raw) in enumerate(zip(live,(c.ITEM,CITY))):
        for j in range(len(raw)+1):
            row=at(stamp+j)
            check(int(row[5],16)==0x7ed56d+j and int(row[6],16)==0xd56d+len(raw) and
                  int(row[8])==level+1 and row[9].startswith(raw.hex()),"Bad live reference")
        if info:
            check(int(at(stamp+len(raw)+1)[5],16)==info["returns"][i],"Wrong live return")
    pauses=[]
    for stop,tap in zip(info["stops"]if info else (0xfcd6f6,0xfcd716,0xfcd737),TAPS[-3:]):
        hits=[int(v[0])for v in section if int(v[5],16)==stop]
        check(hits and hits==list(range(hits[0],tap+1)),"Wrong input timing")
        pauses.append([hits[0],tap])
    starts=[first+17,77839,78032]if info else[first+12,77824,78043]
    check([p[0]for p in pauses]==starts,"Changed availability")
    return dict(depth=level+1,live=live,waits=pauses,first=first,depart=depart,next=next_tick)


def verify_branches(root,base,*,candidate=SHA):
    info=compile_event(base)
    result={}
    for route in f.BRANCHES:
        old,new=root/(route+"-control"),root/(route+"-trial")
        left=h.read(old,PARENT,route,stamps=STAMPS)
        right=h.read(new,candidate,route,stamps=STAMPS)
        original=speech(left,route)
        translated=speech(right,route,info)
        ix=original["first"]-t.ENTRY
        check(left[:ix]==right[:ix],"Changed approach")
        check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
                  for u,v in zip(left,right)),"Changed actor, position, party or RNG")
        check(all(u[:12]==v[:12] for u,v in zip(left,right)if int(u[0])>=translated["depart"]),"Changed caller")
        for key in ("after","next"):
            check((new/(key+".png")).read_bytes()==(old/(key+".png")).read_bytes(),"Changed other speaker")
        result[route]=dict(control=original,trial=translated,field=len(right),ink=panels(new,route))
    return result


def verify(root,base,image):
    check(r.sha(base)==PARENT and r.sha(image)==SHA and build(base)==image,"Wrong exile images")
    return dict(parent=PARENT,sha256=SHA,lines=[LINE],controller=verify_pair(root,base),
                branches=verify_branches(root,base),routing=verify_probes(root,base,image))


def record(root,base,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==candidate,"Unexpected exile images")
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
<title>Loanne · The terms of exile</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B6B &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>The terms of exile</h1>
<p>Mikhail answers Katarina. The original game looks up both the sword and Loanne while drawing this speech. Steam moves the sword to the second pause. Each pair shows the same Snes9x frame in an assisted replay.</p>
<nav><a href="#B61">Monika’s view</a><a href="#more">Next scene</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for route,actor in (("B60","Mikhail"),("B61","Monika")):
        page.append(f'<h2 id="{route}">{actor} · {route}</h2>')
        for key,stamp,title in zip(("talk","sister","farewell"),STAMPS[1:4],("Resolve","The Masquerade","Loanne")):
            page.append("<section>")
            frame(route+"-control",key,f"Japanese · frame {stamp:,}")
            frame(route+"-trial",key,"Steam 72888 · "+title)
            page.append("</section>")
    page.append('''<h2 id="more">Monika’s objection</h2>
<p>Both branches reach B67 at the same time as their controls. Her next line is still in Japanese in this trial.</p><section>''')
    for route in ("B60","B61"):
        frame(route+"-trial","next","B67 via "+route)
    return "".join(page)+'</section><code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1],Path(sys.argv[2]),sys.argv[3])
