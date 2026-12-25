"""Controller entry and live substitutions in the combined private Juniper image."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import struct
import sys
import tempfile
from unittest.mock import patch
import zlib

from . import batch, core_boot as core, field_dialogue as field, grant_check, juniper_merge as jm
from . import juniper_tavern, latin, maple_names, name_entry, regression as r
from .remaster import check

ROOT=r.WORK/"juniper-names"
SHA="c13edf69c9ab33b56728cccc5913a4fdd517d232728829020f465acfe1512ad9"
FIVE="47971c45a3b2474de7bee8678fdf06f0ad4c989c49290ec37661095b0e13ff0f"
HEROES={"julian":(0,0,4),"thomas":(1,3,4),"sarah":(4,2,2),"monika":(6,6,3),"ellen":(5,1,3)}


ALIGNED="591ee8526503c696807bc9ba9d018606ba5d05a8ee0dce3d5b339f7e136cdf6b"
FINAL="77e2f16ce54a80de4ac32a2623a88bd267fe3a1d320df4be0b956a145e99b1de"
ELM="584dc141dc25c9f5a224f4ecd35f1d0d026fb9d31f0dc05a4966c699a3a1f8b0"
ELM_LEFT="fa32a6287fa0f6ecc4e5e48b89a7fc4a0a78e49b9dd288d540816dc03dea1a4c"


def mask(cart):
    from . import font,name_window
    check(cart[0x450100:0x4501c0]==name_window.default_masks(" Monika",batch.FONT,3),
          "Changed Guard mask")
    masks=bytearray(font.tiles(glyphs("Monika",3),3,limit=14))
    for i in range(1,len(masks),2):
        masks[i]&=masks[i-1]
    cart[0x450100:0x4501c0]=b"".join(masks[16*i:16*i+16] for col in range(6) for i in (col,col+6))


def default_five(image):
    """Change the inset of just the three precomputed Guard blocks, with no opcode changes."""
    check(r.sha(image)==juniper_tavern.EXPANDED,"Changed spacing comparison base")
    cart=bytearray(image)
    mask(cart)
    total=sum(cart)&65535
    for pc in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pc,total^65535,total)
    check(r.sha(cart)==FIVE,"Unexpected Guard trial")
    return bytes(cart)


def _install(image,*,default,align=False):
    check(len(image)==0x800000,"Expected an expanded cartridge")
    for a,b,digest in (
        (0x420000,0x420d9a,"6461d531b804f0d4e4467f97999a629ab940d8e8abaeab2ceebd46be4a84b137"),
        (0x423000,0x4234d0,"55509e218de3004aff066256f82336f7717cc905943d6c5bdf3a14eb31b28c88"),
        (0x451080,0x4510b8,"d3f7d042801542e7931a1217e2a489a862b7ee53d3747c47c784557123e4db1d"),
        (0x6a200,0x6a35b,"2b4223272559f9d27383c61239aa325f4b175fe9803709211df7b918c4e0aa1d")):
        check(r.sha(image[a:b])==digest,f"Unexpected original data at {a:06x}")
    code=name_entry.assemble("juniper_names",defines=("Align",) if align else ())
    check(len(code)==187+3*int(align) and image[0x455000:0x456000]==image[0x55000:0x56000],"Occupied 45:5000")
    check(image[0x6A26A:0x6A26F]==bytes.fromhex("8593a23e00"),"Unexpected keyboard prologue")
    old=bytes.fromhex("5cc087ef")
    addr=image.index(old,0x451080,0x4510c0)
    check(image.count(old,0x451080,0x4510c0)==1,"Expected one punctuation fallback")
    cart=bytearray(image)
    if default:
        mask(cart)
    cart[0x455000:0x455000+len(code)]=code
    cart[addr:addr+4]=bytes.fromhex("5c005045")
    cart[0x6A26A:0x6A26F]=bytes.fromhex("22805045ea")
    total=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total,"Wrong checksum")
    return bytes(cart)


def install(image,*,align=False):
    """Both 5 px Guard gaps, attached punctuation. Use after camp_elm and before 84C."""
    return _install(image,default=True,align=align)


def corrected(image):
    """Earlier isolated punctuation trial with the six-pixel default."""
    check(r.sha(image) in (SHA,juniper_tavern.EXPANDED),"Unexpected source for name option")
    result=_install(image,default=False)
    check(r.sha(result)==OPTIONS[int(r.sha(image)==juniper_tavern.EXPANDED)],"Unexpected corrected cartridge")
    return result


OPTIONS=("d2354ff1fe7ff11f7480db2b404c445b6cbcbd40f0894a2041a62d28e2e6b031","e099c387e092297090ea192b83eff8c1d743d53d78486775ae231190f7fbaf7d")


def keys(hero,text,*,creation_delete=False):
    roster,_,erase=HEROES[hero]
    commands=maple_names.keys(text,erase)
    schedule={330:core.A,540:core.A}
    if roster>=4:
        schedule[300]=core.DOWN
    for i in range(roster%4):
        schedule[375+30*i]=core.DOWN
    spacing=16 if text=="Luna" and hero in ("monika","sarah") else 30
    for i,button in enumerate(commands):
        schedule[570+spacing*i]=0 if button=="b" else getattr(core,button.upper())
    confirm=570+30*len(maple_names.keys("WWWWWWWW",erase) if spacing==16 else commands)
    confirm+={("monika","Luna"):90,("sarah","Luna"):60,("ellen","WWWWWWWW"):330}.get((hero,text),0)
    if creation_delete:
        # First B materializes the English name. Keep the old confirm
        # tick by shortening intervals between the extra deletions.
        from . import party_names
        english=maple_names.keys(text,len(party_names.NAMES[HEROES[hero][1]]))
        spacing=min(spacing,(confirm-590)//(len(english)-1))
        check(spacing>=8,"Insufficient keyboard input intervals")
        schedule={t:b for t,b in schedule.items() if t<570}
        for i,button in enumerate(english):
            schedule[570+spacing*i]=0 if button=="b" else getattr(core,button.upper())
    return schedule,confirm


def shot_delay(digest,hero,text):
    # Preserve early c13edf69 samples. The Monika, short Sarah and later
    # captures allow scrolling to settle before advancing the dialogue.
    if digest==SHA and hero!="monika" and (hero,text)!=("sarah","Luna"):
        return 6
    return 12


def english_keyboard(digest):
    from . import help_merge,help_modes
    return digest in (help_merge.ELM,help_modes.FINAL[help_merge.ELM])


def supported(digest):
    return digest in (SHA,juniper_tavern.EXPANDED,FIVE,FINAL,ALIGNED,ELM,ELM_LEFT,*OPTIONS) or english_keyboard(digest)


def walk_pauses(digest,hero,text):
    """Controller waits on the forest path after a particular name entry."""
    if english_keyboard(digest):
        return {("julian","JulianA"):(217,520,8),
                ("monika","Luna"):(397,976,48)}.get((hero,text),(0,0,0))
    return (0,520,8) if (hero,text)==("monika","Luna") else (0,0,0)


def worker(hero,text,library,delay=61,paired=False):
    image=Path("test.sfc").read_bytes()
    digest=r.sha(image)
    check(supported(digest),"Wrong Juniper image")
    schedule,at=keys(hero,text,creation_delete=english_keyboard(digest))
    # Event 84B has two more manual pauses in Steam. Leave both
    # preceding and following scenes on the original input schedule.
    from . import dill_storm
    from . import fennel_input
    storm=hero=='monika' and dill_storm.inserted(image)
    bedroom=fennel_input.presses(image,hero,at-600) if storm else {}
    kitchen=None
    if hero in ('sarah','thomas') and image[0x412977:0x41297a]==bytes.fromhex('008453'):
        from . import thyme_kitchen as scene
        offset=420 if hero=='sarah' else 0
        kitchen=scene.tape()
    initial,stop,pause=walk_pauses(digest,hero,text)
    settle=shot_delay(digest,hero,text)==12
    end=31000 if hero=="julian" and digest==SHA else 37000
    shots={at-10:"typed",at+110:"profile",end:"end"}
    ram=None
    walk=None
    original=core.opening_state
    def sample(ptr):
        nonlocal ram
        ram=ptr
        return dict(original(ptr),player=ctypes.string_at(ptr+0xf300,8).hex())
    def read(addr,n=1):
        return int.from_bytes(ctypes.string_at(ram+addr,n),"little")
    seen={}
    previous=None
    def choose(frame,route):
        nonlocal walk,previous
        if ram:
            event=read(0xd51b,2)
            pc=read(0x78,3)
            x,y=read(0xd9aa,2),read(0xd9ac,2)
            scene=read(0xd0a7,2)
            if event==0xb49 and scene==0x250 and walk is None:
                walk=frame-1+delay
                print("walk",walk,flush=True)
            if (event,scene)!=previous:
                print(frame-1,hex(event),hex(scene),x,y,flush=True)
                previous=(event,scene)
            actor=read(0xf000)
            name=ctypes.string_at(ram+0xf300,8).hex()
            expanded=ctypes.string_at(ram+0xd56d,8).hex()
            trace.write(f"{frame-1} {event:03X} {scene:03X} {x} {y} {pc:06X} {read(0x7b,2):04X} "
                        f"{read(0x76)} {actor} {name} {expanded} {read(0x77)}\n")
            if event in jm.SLOTS and 0x420000<=pc<0x425700 and image[pc]==0x2c and pc not in seen:
                seen[pc]=frame-1
                shots[frame+(11 if settle else 5)]=f"{pc:06x}"
            if settle and event>=0x852 and pc in seen and frame-1-seen[pc]<14:
                return None
        if frame<300:
            return core.START if frame>=120 and frame%30<4 else None
        if frame<at:
            return next((key for tick,key in schedule.items() if tick<=frame<tick+4),None)
        if storm and 2609<=frame-1-(at-600)<2673:
            return dill_storm.button(frame-1,at-600)
        if frame-1 in bedroom:
            return bedroom[frame-1]
        if kitchen and 6899<=frame-1+offset<7173:
            value=kitchen[frame-1+offset]
            return None if value==255 else value
        if walk and frame>=walk:
            delta=frame-walk-initial
            if delta<0:
                return None
            if delta>=stop:
                if delta<stop+pause:
                    return None
                delta-=pause
            for length,key in field.PATH:
                if delta<length:
                    return key
                delta-=length
        # Release the A pulse before the punctuation-dependent waits
        # on both sides of the eight-W gameplay comparison.
        if paired and hero=="monika" and text=="WWWWWWWW" and frame in (30032,30033,30662):
            return None
        if frame%30<4:
            return core.START if frame<at+90 else core.A
    compressor=zlib.compressobj(level=1)
    def button(frame,route):
        key=choose(frame,route)
        if ram:
            # Party, wallet, inventory, story flags and RNG cursor, plus
            # the actual controller button selected for the next frame.
            record=ctypes.string_at(ram+0xf000,0x500)+ctypes.string_at(ram+0x914,2)
            memory.write(compressor.compress(record+bytes([255 if key is None else key])))
        return key
    with open("states.z","wb") as memory,open("trace.tsv","w") as trace,patch.dict(core.NATURAL,{"names":shots}), \
         patch.object(core,"natural_shots",return_value=shots),patch.object(core,"opening_state",sample), \
         patch.object(core,"button",button):
        core.run(Path(library),Path.cwd()/"test.sfc",r.fills()["FF"],"names")
        memory.write(compressor.flush())


def capture(root,image,hero,text,delay=61,*,paired=False):
    check(supported(r.sha(image)),"Wrong Juniper image")
    folder=root.resolve()/hero/text
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            result=subprocess.run([sys.executable,"-B","-m","tools.juniper_names",hero,text,
                                   r.CORES/"snes9x_libretro.dylib",str(delay),str(int(paired))],cwd=tmp,
                env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),timeout=170,
                stdout=log,stderr=subprocess.STDOUT)
        check(path.read_bytes()==image,"Altered image")
        for f in Path(tmp).iterdir():
            if f.suffix in (".tsv",".png",".json",".z"):
                f.rename(folder/f.name)
        check(result.returncode==0,f"Replay failed in {folder}")
    (folder/"sha256.txt").write_text(r.sha(image))
    print(hero,text,flush=True)


ROUTES={("monika","Luna"):216,("sarah","Luna"):473,("julian","JulianA"):61,("thomas","Luna"):61,("thomas","WWWWWWWW"):101,
        ("sarah","WWWWWWWW"):101,("ellen","WWWWWWWW"):61,("monika","WWWWWWWW"):101}
OUTCOME={"julian":"854","sarah":"856","ellen":"855","monika":"857","thomas":None}


def lookups(lines,hero,text,option,info):
    """Match script source, raw substitution buffer, cursor depth and return."""
    expected=[]
    player=name_entry.encode(text).hex()
    custom=hero=="monika"
    name=player if custom else "a49787"
    native={"Brother":"552129ed","Godwin":"cfd984b0ae","Title":"21162166","Sinon":"8d9aae",
            "Loanne":"ac82e598","Podorui":"e3d9e5aa83","Count":"23182166","Leonid":"ab8697e5d9"}
    for label,pc in info["calls"].items():
        raw=native.get(label.rstrip("1234"),name)
        result=pc
        if not custom:
            result+=2 if label in ("Warning","Doubt","Sunlight") else int(label=="Request")
        elif option:
            result={"Warning":0x420186,"Doubt":0x4207af,"Request":0x420bde}.get(label,pc)
        expected.append(("852",pc-2,raw,result))
    expected.append(("853",0x423103,name,0x423105))
    expected+={
        "julian":[("854",0x424c53,name,0x424c57)],
        "sarah":[("856",0x424b29,player,0x424b2b)],
        "ellen":[("855",0x4249c9,"8ca8",0x4249cd)],
        "monika":[("857",0x424bb9,"552129ed",0x424bbb)],
        "thomas":[("853",0x423231,player,0x423233),("853",0x4233c0,"e3d9e5aa83",0x4233c2),
                  ("853",0x423465,player,0x423467)]
    }[hero]
    seen=[]
    for i,line in enumerate(lines):
        if not ("852"<=line[1]<="857" and line[5]=="7ED56D"):
            continue
        n=int(line[6],16)-0xd56d
        check(1<=n<=8 and int(line[11])==(1 if line[1]=="852" else 2),"Bad substitution bounds")
        j=i
        while lines[j][5].startswith("7E"):
            check(lines[j][6]==line[6] and lines[j][10][:n*2]==line[10][:n*2],"Changed live name")
            j+=1
        check(int(lines[j-1][5],16)==0x7ed56d+n,"Truncated substitution")
        seen.append((line[1],int(lines[i-1][5],16),line[10][:2*n],int(lines[j][5],16)))
    check(seen==expected,"Wrong names or return cursors "+repr([x for x in seen if x not in expected]))
    flags={int(row[5],16)+1 for row in lines}&info["bits"]
    check(flags==info["bits"]-info["default" if custom else "edited"],"Wrong council branch")
    return len(seen)


def line_mask(path,left,top,width):
    raw=grant_check.foreground(path)
    return {(x,y) for y in range(16) for x in range(width) if raw[256*(top+y)+left+x]}


def glyphs(text,dx=0):
    return {(x+dx,y) for x,y in latin.compose(text,batch.FONT)[0]}


def monika(folder,name,option,*,five=False):
    """Compare the full affected rows including residual pixels, spaces and punctuation."""
    import math
    from . import font
    span=16*math.ceil(batch.width(name)/16)
    mark=glyphs(name+",") if option else glyphs(name)
    oldcomma={(x+span-2,y) for x,y in font.glyph(r.rom_bytes(),0xe8)}
    oldperiod={(x+span+62,y) for x,y in font.glyph(r.rom_bytes(),0xe7)}
    trailing=mark if option else mark|oldcomma
    request=glyphs(name+".",64) if option else glyphs(name,64)|oldperiod
    rows={
        "420063":(15,mark),
        "4201ed":(31,trailing),
        "420549":(47,mark|glyphs("I do not wish",span)),
        "4206af":(47,glyphs(name)|glyphs("further north to",span)),
        "4207e3":(31,trailing),
        "4209e4":(31,glyphs(name)),
        "420bde":(63,glyphs("of guarding")|request),
        "423167":(31,glyphs("Guard")|glyphs(name,35 if option else 32))
    }
    if five:
        check(option,"Five-pixel gaps need the English punctuation path")
        for pc,label,suffix in (("420549",mark,"I do not wish"),("4206af",glyphs(name),"further north to")):
            rows[pc]=(47,label|glyphs(suffix,max(x for x,y in label)+5))
        rows["420bde"]=(63,glyphs("of guarding")|glyphs(name+".",63))
    for pc,(y,want) in rows.items():
        path=folder/(pc+".png")
        observed=line_mask(path,16,y,128 if pc=="423167" else 208)
        check(want==observed,f"Different ink {pc} {len(want^observed)} px")
    return list(rows)


def panels(folder,hero,text,option,*,five=False):
    from . import camp_julian as julian,camp_literal as literal,camp_supplies as supplies
    checked=[]
    def frame(pc):
        checked.append(f"{pc:06x}")
        return folder/(checked[-1]+".png")
    for n,pc in enumerate((0x42309c,0x4230f8)):
        path=frame(pc)
        for j,row in enumerate(supplies.layout()[61177][n]):
            check(line_mask(path,16,31+16*j,128)==glyphs(row),"Incorrect supplies lettering "+str(path))
    if hero=="thomas":
        for pc,y in ((0x423233,79),(0x423474,63)):
            check(line_mask(frame(pc),96,y,128)==glyphs(text+"."),"Incorrect Thomas punctuation")
    elif hero=="julian":
        waits=julian.compile_event(r.rom_bytes())["pauses"]
        for pc,(line,rows) in zip(waits,julian.views("default")):
            julian.check_pixels(frame(pc),rows,{61311:135,61327:47,61343:143}[line])
    else:
        key={"monika":"monika","sarah":"wide" if len(text)==8 else "latin","ellen":"ellen"}[hero]
        waits=literal.compile_events(r.rom_bytes())[OUTCOME[hero]]["waits"]
        for pc,rows in zip(waits,literal.visible_rows(key)):
            top=143 if hero=="monika" else 119 if hero=="sarah" and pc!=waits[-1] else 15
            julian.check_pixels(frame(pc),rows,top)
    if hero=="monika":
        checked.extend(monika(folder,text,option,five=five))
    return checked


def verify_one(root,image,hero,text,*,five=False):
    from PIL import Image
    folder=root/hero/text
    digest=r.sha(image)
    check(supported(digest) and
          (folder/"sha256.txt").read_text()==digest,"Wrong Juniper image")
    data=json.loads((folder/"core.json").read_text())
    lines=[row.split() for row in (folder/"trace.tsv").read_text().splitlines()]
    encoded=name_entry.encode(text.ljust(8)).hex()
    at=keys(hero,text)[1]
    check(data["core"]=="Snes9x" and data["route"]=="names" and
          [int(row[0]) for row in lines]==list(range(at-10,data["frames"])),"Incomplete trace")
    for shot,tick,x in (("typed",at-10,112),("profile",at+110,368)):
        check(data["captures"][str(tick)]==shot and data["state"][str(tick)]["player"]==encoded,
              "Wrong keyboard bytes")
        with Image.open(folder/(shot+".png")) as pic:
            check(pic.size==(512,224),"Wrong high-resolution dimensions")
            maple_names.field(pic.convert("RGB"),x,23,text,text[-1] if len(text)<8 and shot=="typed" else "",scale=1)
    events=[row[1] for row in lines if row[1] in ("B49","84E","852","853","854","855","856","857","B35")]
    check(list(dict.fromkeys(events))==["B49","84E","852","853"]+([OUTCOME[hero]] if OUTCOME[hero] else [])+
          ["B35"],"Missed branch or camp exit")
    check({(int(u[8]),u[9]) for u in lines if u[1] in ("B49","84E","852","853","854","855","856","857","B35")}=={(HEROES[hero][1],encoded)},"Name lost")
    option=digest in (*OPTIONS,FINAL,ALIGNED,ELM,ELM_LEFT) or english_keyboard(digest)
    if five and hero=="monika":
        from .camp_spaces import original_cursors
        lines=original_cursors(lines)
    count=lookups(lines,hero,text,option,jm.camp_council.compile_event(image))
    screens=panels(folder,hero,text,option,five=five)
    first={}
    for row in lines:
        first.setdefault(row[5].lower(),int(row[0]))
    for pc in screens:
        tick=first[pc]+shot_delay(digest,hero,text)
        check(data["captures"].get(str(tick))==pc and image[int(pc,16)]==0x2c,"Wrong capture point "+pc)
    return dict(hero=hero,name=text,sha256=digest,lookups=count,screens=screens)


def spacing(root):
    """Present actual unscaled PNGs as magnified CSS viewports and link the source frames."""
    from PIL import Image,ImageChops
    views=[
        ("A",5,"Monika","five/julian/JulianA",FIVE),
        ("B",6,"Monika","runs/julian/JulianA",juniper_tavern.EXPANDED),
        ("Reference",5,"Luna","trial/monika/Luna",OPTIONS[1]),
        ("Reference",5,"WWWWWWWW","trial/monika/WWWWWWWW",OPTIONS[1])]
    html="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>A or B · Guard Monika</title>
<style>body{font:18px/1.45 system-ui;background:#101820;color:#eef3f3;max-width:900px;margin:1.5em auto;padding:0 1em 6em}
h1,h2{margin:.3em 0}h3{margin:1.3em 0 .3em;font-size:1.2em}strong{color:#ffd682}
p{color:#c4d1dc;margin:.4em 0 1em}a{color:#b8dcef}
.crop{display:block;position:relative;overflow:hidden;aspect-ratio:150/40;width:100%;outline:1px solid #526777}
.crop img{width:170.6666667%;max-width:none;image-rendering:pixelated;position:absolute;left:-8%;top:-67.5%}
hr{border:0;border-top:1px solid #526777;margin:3em 0 1em}</style>
<small>WAR CAMP · STEAM 61185</small>
<h1>Which spacing looks better?</h1>
<p>Compare the gap between the last <b>d</b> in Guard and the first <b>M</b> in Monika.
Both show the same moment. B places Monika one screen pixel farther right.
Select either crop to see the full Snes9x capture.</p>"""
    images=[]
    for i,(label,gap,name,folder,digest) in enumerate(views):
        trial=root/folder
        check((trial/"sha256.txt").read_text()==digest,"Wrong Guard capture")
        path=trial/"423167.png"
        wanted=glyphs("Guard")|glyphs(name,30+gap)
        check(line_mask(path,16,31,128)==wanted and
              line_mask(path,16,47,128)==glyphs("with your life."),"Unexpected Guard frame")
        if i<2:
            images.append(Image.open(path).convert("RGB"))
        if i==2:
            html+="<hr><h2>Edited names for reference</h2><p>Both use the 5-pixel gap from A. These are examples of custom names entered on the game keyboard.</p>"
        title=f"{label} · {gap} pixels · Guard {name}"
        html+=f'<h3><strong>{label} · {gap} pixels</strong> · Guard {name}</h3><a class="crop" href="{folder}/423167.png"><img src="{folder}/423167.png" alt="{title}"></a>'
    diff=ImageChops.difference(*images)
    check(diff.getbbox() is not None,"Identical spacing samples")
    diff.paste((0,0,0),(50,31,90,47))
    check(diff.getbbox() is None,"A and B differ beyond the default name")
    check((root/views[0][3]/"trace.tsv").read_bytes()==(root/views[1][3]/"trace.tsv").read_bytes(),
          "Different default controller traces")
    (root/"spacing.html").write_text(html+"</html>")


def gallery(root):
    """Use the original Snes9x frames. No crops, labels or overlays in the PNGs."""
    cards=[
        ("420063","Greeting","The first comma was missing."),
        ("420549","Godwin","The comma before “I do not wish” was missing."),
        ("4201ed","Warning","The comma was 8 pixels from Luna and 9 from eight Ws."),
        ("4207e3","Objections","The second detached comma now uses the same Bold spacing."),
        ("420bde","Request","The Japanese stop in the next cell becomes an attached period."),
        ("423167","Guard","The gap after “Guard” increases from 2 to 5 pixels."),
        ("4206af","Escort","Unchanged. “Further” still starts at the next 16-pixel boundary."),
        ("4209e4","Sunlight","Unchanged. The edited name keeps its dedicated row.")]
    text="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Juniper · Edited names</title>
<style>body{background:#101820;color:#edf2e9;max-width:1090px;margin:auto;padding:2em 1em 6em;
font:17px/1.5 system-ui,sans-serif}h1,h2{letter-spacing:-.02em;margin-bottom:.25em}
p{max-width:70ch;margin:.25em 0 1em;color:#c2d1d8}h2{color:#e3c587;margin-top:2em}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1em}
figure{margin:0}figcaption{font-size:15px;color:#c2d1d8;margin:.8em 0 .5em}
img{width:100%;max-width:512px;image-rendering:pixelated}a{color:#90d9d4}small{font-variant-numeric:tabular-nums}
@media(max-width:650px){section{grid-template-columns:1fr}}</style>
<small>ROMANCING SaGa 3 · PRIVATE JUNIPER TRIAL</small>
<h1>Edited names in the war camp</h1>
<p>Snes9x cold boots with controller input from the keyboard to the camp.
The two Monika runs use the same button schedule before and after the correction.
Each screenshot links to its full frame. No text has been drawn on the images.</p>
<p>Original c13edf69 · punctuation and spacing option d2354ff1</p>"""
    base=(root/"runs/monika/Luna/sha256.txt").read_text().strip()
    option=(root/"trial/monika/Luna/sha256.txt").read_text().strip()
    text=text.replace("c13edf69",base[:8]).replace("d2354ff1",option[:8])
    def row(pc,items):
        result="<section>"
        for caption,folder in items:
            link=f"{folder}/{pc}.png"
            check((root/link).is_file(),"Missing screenshot "+link)
            result+=f'<figure><figcaption>{caption}</figcaption><a href="{link}"><img src="{link}" alt="{caption}, {pc}" loading="lazy"></a></figure>'
        return result+"</section>"
    for pc,heading,detail in cards:
        text+=f'<h2>{heading}</h2><p>{pc} · {detail}</p>'
        for name in ("Luna","WWWWWWWW"):
            text+=row(pc,[(name+" · before","runs/monika/"+name),(name+" · corrected","trial/monika/"+name)])
    text+='<h2>Other names on the original trial</h2><p>Thomas gets an attached period. Sarah gets an exclamation mark. In Julian’s branch, the live name is Monika. The Steam reply does not repeat the player’s name.</p>'
    for pc in ("423233","423474"):
        text+=row(pc,[(name+" · Thomas","runs/thomas/"+name) for name in ("Luna","WWWWWWWW")])
    text+=row("424b2f",[(name+" · Sarah","runs/sarah/"+name) for name in ("Luna","WWWWWWWW")])
    for heading,pc,case in (("JulianA · Julian","424c7c","julian/JulianA"),
                            ("WWWWWWWW · Ellen","4249cf","ellen/WWWWWWWW"),
                            ("Luna · Monika","424bbb","monika/Luna")):
        text+="<h2>"+heading+"</h2><section>"
        for title,filename in (("Keyboard","typed"),("Camp",pc)):
            link=f"runs/{case}/{filename}.png"
            text+=f'<figure><figcaption>{title}</figcaption><a href="{link}"><img src="{link}" alt="{heading} {title}"></a></figure>'
        text+="</section>"
    (root/"index.html").write_text(text+"</html>")


def verify(root,image):
    """Validate ordinary and corrected names. Keep route evidence tied to its cartridge."""
    output=[verify_one(root/"runs",image,*case) for case in ROUTES]
    option=corrected(image)
    for hero,name in ROUTES:
        if hero!="monika":
            continue
        output.append(verify_one(root/"trial",option,hero,name))
        def events(key):
            return [(x[0],x[1],x[2]) for x in
                    (row.split() for row in (root/key/hero/name/"log").read_text().splitlines())
                    if len(x)==5 and x[1].startswith("0x")]
        check(events("trial")==events("runs") and events("trial"),"Changed event timing")
    return output


def replay(root,image):
    for (hero,name),delay in ROUTES.items():
        capture(root/"runs",image,hero,name,delay)
        if hero=="monika":
            capture(root/"trial",corrected(image),hero,name,delay)


ALIGNED_CASES=(("julian","JulianA"),("monika","Luna"),("monika","WWWWWWWW"))


def replay_aligned(root,image):
    check(r.sha(image)==juniper_tavern.EXPANDED,"Wrong aligned control")
    for side,cart in (("runs",image),("trial",install(image,align=True))):
        for hero,text in ALIGNED_CASES:
            capture(root/side,cart,hero,text,ROUTES[hero,text],paired=True)


def verify_aligned(root,image):
    """The approved five-pixel default and live name on the same frame schedule."""
    check(r.sha(image)==juniper_tavern.EXPANDED,"Wrong aligned control")
    aligned=install(image,align=True)
    check(r.sha(aligned)==ALIGNED,"Wrong aligned trial")
    checked=[]
    for hero,text in ALIGNED_CASES:
        baseline,trial=(root/side/hero/text for side in ("runs","trial"))
        for side,cart in (("runs",image),("trial",aligned)):
            result=verify_one(root/side,cart,hero,text)
            checked.append(result)
            if hero=="julian":
                file=root/side/hero/text/"423167.png"
                check(line_mask(file,16,31,128)==glyphs("Guard")|glyphs("Monika",36 if side=="runs" else 35),
                      "Incorrect default name gap")
        # Ignore script-local cursors. Name lookups and returns are checked above.
        def trace(folder):
            for row in (folder/"trace.tsv").read_text().splitlines():
                fields=row.split()
                yield fields[:5]+fields[7:10]
        check(list(trace(baseline))==list(trace(trial)),"Shifted events or coordinates")
        if hero=="monika":
            original=zlib.decompress((baseline/"states.z").read_bytes())
            frames=37000-keys(hero,text)[1]+10
            check(len(original)==frames*0x503,"Incomplete per-frame WRAM")
            check(original==zlib.decompress((trial/"states.z").read_bytes()),
                  "Different party, inventory, story, RNG or input data")
            result["matched_frames"]=frames
    return checked


if __name__=="__main__":
    worker(*sys.argv[1:4],int(sys.argv[4]),bool(int(sys.argv[5])))
