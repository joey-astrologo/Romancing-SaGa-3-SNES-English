"""Retain the forest gender selection and live Caldawing route in 84F–851."""
from contextlib import closing
import json
import sqlite3

from . import army_orders as a, yew
from .remaster import check

r=a.r
ROOT=r.WORK/"yew-rumors"
ROM=yew.ROOT/"trial/test.sfc"
HEROES=("julian","ellen","sarah","monika","khalid")
SHA="fa70cb2167cc15701b410a862de73318e36ae91c9d28d38fee4334fbdce96012"
SOURCE="3e5e3634ee41af43894a79da8548e983bc4141d954be751b2e5ff088c63ab09e"
PAGES=(("I can't believe such a","strong monster would","show up around here..."),
       ("It's unbelievable that",),
       ("such a powerful","monster would show","up around here..."),
       ("Maybe the rumors","about the Abyss Gates"),
       ("opening after the Rise","of Morastrum are true..."))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line=60795").fetchone()
        reverse=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check(r.sha(json.dumps(row).encode())==SOURCE,"Changed opengs0 record")
    ja,en=map(json.loads,row[1:])
    rom=r.rom_bytes()
    check(rom[0x3c24b3:0x3c24b8]==bytes.fromhex("33a9330851") and
          rom[0x3c24cb:0x3c24d0]==bytes.fromhex("33a9474e04") and
          rom[0x3c24d7:0x3c24de]==bytes.fromhex("085033a9474e05"),"Changed actor selection")
    for label,start,stop,ending,pages in (("male",0x24d0,0x24d2,0x24de,(0,3,4)),
                                           ("female",0x24d4,0x24d7,0x24e3,(1,2,3,4))):
        def words(cells):
            return cells[cells.index("*"+label)+1:cells.index("*end"+label)]
        payload=b"".join(a.sfc.control(k)or reverse[k]for k in a.sfc.symbols(words(ja)))
        expected=rom[0x3c24b8:0x3c24cb]+rom[0x3c0000+start:0x3c0000+stop]+rom[0x3c24e8:0x3c2509]
        check(payload==expected+rom[0x3c0000+ending:0x3c0000+ending+3]+b"\xe9\xe9",
              "Japanese gender branch changed")
        original="".join(" " if t=="*newline"else "|" if t=="*pause"else t for t in words(en))
        check([" ".join(s.split())for s in original.split("|")]==[" ".join(PAGES[i])for i in pages],
              "English wording or pause changed")
    return rom


def compile_events(image):
    check(r.sha(image)==yew.SHA,"Expected Yew")
    rom=source()
    check(rom[0x3c24b3:0x3c251e]==image[0x3c24b3:0x3c251e] and
          image[0x535000:0x535800]==image[0x135000:0x135800] and
          not any(image[0x540a00:0x540b00]),"Occupied forest area")
    cart=bytearray(image)
    marks=set()
    slots={}
    def line(text):
        width=a.batch.width(text)
        return list(a.cartridge.encode_blocks(text,(width+15)//16,a.batch.FONT,limit=8))
    def page(lines):
        data=[]
        for i,text in enumerate(lines):
            if i:
                data.append(b"\x24")
            data.extend(line(text))
        return data
    def size(parts):
        return sum(map(len,parts))
    def choose(male,female):
        return [bytes.fromhex('33a9474e')+bytes([size(male)+2]),*male,bytes((0x4e,size(female))),*female]
    pause=b"\x2c\x24"
    last=line(PAGES[4][1])
    first=choose(page(PAGES[0]),page(PAGES[1])+[pause]+page(PAGES[2]))
    # Both versions use the same closing words. Retain the original gender test.
    event=[rom[0x3c24b3:0x3c24b8],*first,b"\x08\x50",*choose(last,last)]
    # The Caldawing caller still supplies its own first line and ending.
    # Keep the original middle clause on that branch.
    # Keep the second army battle on the same controller and CPU phase.
    # These two native empty commands affect only the Caldawing route.
    original=b"\x46\x46"+rom[0x3c24e8:0x3c2509]
    common=[pause,*page(PAGES[3]),pause,*line(PAGES[4][0]),b"\x24"]
    shared=[bytes.fromhex("33a9334e")+bytes([size(common)+2]),*common,bytes([0x4e,len(original)]),original]
    for n,addr,parts in ((0x84f,0x535000,event),(0x850,0x535400,shared)):
        cursor=addr
        for block in parts:
            if 0x50<=block[0]<=0x5f:
                marks.add(cursor)
                byte,bit=divmod(cursor-0x530000,8)
                cart[0x540000+byte]|=1<<bit
            cart[cursor:cursor+len(block)]=block
            cursor+=len(block)
        cart[cursor]=0x24  # Delimit the final run without executing another newline.
        pos=a.directory_trial.TABLE+n*5
        check(cursor<addr+1024 and not any(cart[pos:pos+5]),"Forest override occupied")
        slots[n]=(addr,cursor)
        a.event_direct.SLOT.pack_into(cart,pos,addr&65535,0x53,cursor&65535)
    return a.inventory_heading.checksum(cart),slots,marks


def build(image):
    return compile_events(image)[0]


def worker(hero,text,sha):
    import ctypes
    from pathlib import Path
    from unittest.mock import patch
    camp=yew.ash.camp_spaces.camp
    core=camp.names.core
    run=core.run
    library=r.CORES/"snes9x_libretro.dylib"
    image=Path("test.sfc").read_bytes()
    def instrument(*args,**kwargs):
        read=core.opening_state
        button=core.button
        frames=core.NATURAL["names" if hero not in ("julian","khalid") else hero]
        seen={}
        log=[]
        ptr=None
        def memory(address):
            nonlocal ptr
            ptr=address
            return read(ptr)
        def press(t,route):
            key=button(t,route)
            if ptr:
                def read(x,n):
                    return int.from_bytes(ctypes.string_at(ptr+x,n),"little")
                log.append(f"{t-1} {read(0xd51b,2):03X} {read(0x78,3):06X} {read(0x7b,2):04X} {read(0x77,1)} {read(0x914,2)} {r.sha(ctypes.string_at(ptr+0xf000,1280))}")
                addr=int.from_bytes(ctypes.string_at(ptr+0x78,3),"little")
                if (addr in (0xfc2462,0xfc24ea) or 0x535000<=addr<0x535800 and image[addr]==0x2c):
                    if addr not in seen:
                        seen[addr]=t
                        frames[t+11]=f"page{len(seen)}"
                    if hero!="khalid" and t-seen[addr]<15:
                        return None
            return key
        with patch.object(core,"opening_state",memory),patch.object(core,"button",press), \
             patch.object(core,"natural_shots",return_value=frames):
            run(*args,**kwargs)
        Path("dialogue.tsv").write_text("\n".join(log)+"\n")
    with patch.object(core,"run",instrument):
        if hero in ("julian","khalid"):
            yew.items.intro.camp_worker(hero)
        else:
            camp.worker(hero,text,library,sha)


def capture(folder,image,hero="ellen",text="Luna"):
    import tempfile,os,sys,subprocess
    from pathlib import Path
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder)as temp:
        path=Path(temp)
        (path/"test.sfc").write_bytes(image)
        with (folder/"log").open("w")as log:
            subprocess.run([sys.executable,"-B","-m","tools.yew_rumors",hero,text,r.sha(image)],cwd=temp,
                           timeout=190,check=True,stdout=log,stderr=subprocess.STDOUT,
                           env=dict(os.environ,HOME=temp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),RS3_CORES=str(r.CORES)))
        for src in path.iterdir():
            if src.suffix in (".png",".tsv",".z",".json"):
                src.rename(folder/src.name)
    (folder/"sha256.txt").write_text(r.sha(image))


FIRST={"julian":3300,"khalid":3300,"ellen":1490,"sarah":1130,"monika":1190}
ADVANCE={"julian":(25171,25261),"ellen":(26281,26401),"sarah":(25231,25351),
         "monika":(28171,28291),"khalid":(22921,22921)}


def read(path,hero,digest,english):
    import zlib
    from itertools import groupby
    check((path/"sha256.txt").read_text()==digest,"Wrong forest image")
    info=json.loads((path/"core.json").read_text())
    keyboard=hero not in ("julian","khalid")
    end,stride=(37000,1283) if keyboard else (28600,2710)
    rows=[v.split()for v in (path/"dialogue.tsv").read_text().splitlines()]
    data=zlib.decompress((path/"states.z").read_bytes())
    check(info["core"]=="Snes9x" and info["route"]==("names" if keyboard else hero)
          and info["frames"]==end and [int(v[0])for v in rows]==list(range(FIRST[hero],end))
          and len(data)==stride*len(rows),"Incomplete forest recording")
    check(all(len(v)==7 and v[-1]==r.sha(data[i:i+1280])for i,v in zip(range(0,len(data),stride),rows)),
          "Changed forest state")
    start=next(i for i,x in enumerate(rows) if x[1]=="84F")
    stop=next(i for i,x in enumerate(rows) if x[2]=="FC2463")
    check(int(rows[stop][0])==ADVANCE[hero][english] and
          rows[-1][1]==("85A" if hero=="khalid" else "B3E"),"Changed forest advance or exit")
    pcs=["FC24EA","FC2462"]
    if english:
        pcs=(["535475"] if hero=="khalid" else (["5350A0"] if keyboard else [])+["535405","535447"])+pcs[-1:]
    shots=info["captures"]
    waits=[(pc,[int(v[0]) for v in g])for pc,g in groupby(rows[start:stop],lambda v:v[2]) if pc in pcs]
    check([pc for pc,_ in waits]==pcs and
          all(len(t)>=17 and shots.get(str(t[0]+12))==f"page{i}" for i,(_,t) in enumerate(waits,1)) and
          len(list(path.glob("page*.png")))==len(pcs),"Changed waits or captures")
    def changes(items):
        return [x for x,g in groupby(items)]
    history=changes(data[i:i+0x30a]+data[i+0x30e:i+1280] for i in range(0,len(data),stride))
    return (data[:start*stride],history,changes(v[1] for v in rows),changes(v[5] for v in rows))


def screens(left,right,hero):
    from PIL import Image,ImageChops
    def files(folder):
        return {p.name for p in folder.glob("*.png") if not p.name.startswith("page")}
    check(files(left)==files(right) and len(files(left))>=6,"Changed surrounding captures")
    delta={}
    for name in files(left)|({"page1.png","page2.png"} if hero=="khalid" else set()):
        a,b=left/name,right/name
        if a.read_bytes()!=b.read_bytes():
            delta[name]=ImageChops.difference(Image.open(a).convert("RGB"),Image.open(b).convert("RGB")).getbbox()
    check(delta=={"ellen":{"end.png":(234,40,256,49)},"monika":{"end.png":(207,18,231,42)},
                  "khalid":{"page1.png":(228,0,256,175)}}.get(hero,{}),"Unexpected surrounding pixels")
    visible=[]
    if hero!="khalid":
        masks=yew.ash.camp_spaces.names
        pages=PAGES[:1]+PAGES[3:] if hero=="julian" else PAGES[1:]
        lines=[]
        for i,page in enumerate(pages,1):
            lines.extend(page)
            for j in range(3):
                text=(lines[-3:]+[""]*3)[j]
                expected=masks.glyphs(text) if text else set()
                check(masks.line_mask(right/f"page{i}.png",96,47+16*j,144)==expected,
                      f"Changed foreground {hero} page {i} line {j+1}")
            visible.append(lines[-3:])
    return visible,delta


def pair(root,hero,candidate=SHA):
    left,right=root/hero/"before",root/hero/"after"
    old=read(left,hero,yew.SHA,False)
    new=read(right,hero,candidate,True)
    check(old==new,"Changed entry, party, events or random cursor in "+hero)
    pages,delta=screens(left,right,hero)
    return dict(advance=ADVANCE[hero],pages=pages,surroundings=delta,states=len(old[1]),
                events=old[2],cursor_changes=len(old[3])-1)


def campaign(folder,candidate=SHA):
    control=yew.ROOT/"trial/trial"
    army=yew.ash.army_next
    before,battles,shots=army.read(control,yew.SHA)
    after,ram,other=army.read(folder,candidate)
    changed=[(v,w)for v,w in zip(before,after)if v!=w]
    check(len(changed)==52 and all(22819<=int(v[0])<=22888 and v[:5]==w[:5] and v[7:]==w[7:]
          and 0xfc24b3<=int(v[5],16)<=0xfc2509 and w[5].startswith("535") for v,w in changed),
          "Changed army route outside relocated forest script")
    check(battles==ram and shots==other and len(shots)==16 and
          all((control/(n+".png")).read_bytes()==(folder/(n+".png")).read_bytes()for n in shots.values()),
          "Changed battle memory or campaign screens")
    return dict(relocated=len(changed),battle_frames=18347,panels=len(shots))


def verify(root):
    trial=build(ROM.read_bytes())
    check(r.sha(trial)==SHA and (root/"test.sfc").read_bytes()==trial,"Unexpected forest cartridge")
    return dict(sha256=SHA,army=campaign(root/"army"),heroes={h:pair(root,h)for h in HEROES})


def gallery(root,info):
    from html import escape
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>The forest · Rumors about the Abyss Gates</title>
<style>
body{margin:3em auto;padding:0 4%;max-width:1180px;background:#101e22;color:#e2efec;font:17px/1.55 system-ui}
small,a{color:#92dfcc}h1{font:clamp(2rem,5vw,4rem) Georgia;margin:.35em 0}
nav{display:flex;gap:1.3em;flex-wrap:wrap}p{max-width:76ch}section{margin:3em 0;border-top:1px solid #577771}
h2{font:2rem Georgia;color:#ffd189}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:16px}
figure{margin:0}figcaption{padding:9px 0 16px}img{width:100%;image-rendering:pixelated;display:block}
</style><small>PRIVATE TRIAL &nbsp; / &nbsp; OPENING SCENES &nbsp; / &nbsp; 84F + 850</small>
<h1>Rumors about the Abyss Gates</h1>
<p>Steam gives Julian three pauses and the women four. Each image shows the whole window after it settles.
Earlier lines stay visible while the text scrolls. Tap an image for the original capture.</p><nav>''']
    html.extend(f'<a href="#{h}">{h.title()}</a>'for h in HEROES)
    html.append('<a href="results.json">Checks</a></nav>')
    for h,v in info["heroes"].items():
        a,b=v["advance"]
        name=h.title()+(" · named Luna" if h not in ("julian","khalid") else "")
        note=("Khalid calls a separate monster name. This version keeps his original Japanese exchange." if h=="khalid"
              else f'The extra reading stops added {b-a} frames in this replay. The last input advanced on frame {b:,}.')
        html.append(f'<section id="{h}"><h2>{name}</h2><p>{note} The same {v["states"]} distinct steps in party data occurred in order, excluding the play clock.</p>')
        for side,label,total in (("before","Yew · before",2),("after","Trial · "+("control" if h=="khalid" else "Steam text"),len(v["pages"])or 2)):
            html.append(f'<h3>{label}</h3><div>')
            for i in range(1,total+1):
                src=f'{h}/{side}/page{i}.png'
                caption=f'Pause {i} of {total}'
                if side=="after" and v["pages"]:
                    caption+=' · '+escape(" ".join(v["pages"][i-1]))
                html.append(f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{name} {label} {i}"></a><figcaption>{caption}</figcaption></figure>')
            html.append('</div>')
        html.append('</section>')
    html.append('''<p>Snes9x 1.63 · 15 translated windows checked against the Bold font, including blank rows.
The final roaming scenes for Ellen and Monika and the far right of Khalid’s first image show background motion.
Both army battles matched through 18,347 memory samples.</p></html>''')
    (root/"results.json").write_text(json.dumps(info,indent=2)+"\n")
    (root/"index.html").write_text("\n".join(html))


def replay(root):
    from concurrent.futures import ThreadPoolExecutor
    base=ROM.read_bytes()
    trial=build(base)
    check(r.sha(trial)==SHA,"Unexpected forest image")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(trial)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(yew.ash.army_next.capture,root/"army",trial,candidate=SHA)]
        jobs.extend(pool.submit(capture,root/h/k,cart,h)for h in HEROES for k,cart in (("before",base),("after",trial)))
        for job in jobs:
            job.result()


if __name__=="__main__":
    import sys
    if sys.argv[1] in HEROES:
        worker(*sys.argv[1:])
    else:
        from pathlib import Path
        check(len(sys.argv)==3 and sys.argv[1] in ("--capture","--recheck"),"Expected --capture or --recheck and a folder")
        root=Path(sys.argv[2])
        if sys.argv[1]=="--capture":
            replay(root)
        gallery(root,verify(root))
