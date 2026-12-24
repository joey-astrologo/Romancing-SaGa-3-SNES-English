"""Temporary English name keyboard with the original eight-byte save field."""
import base64
import json
import os
from pathlib import Path
import string
import struct
import subprocess
import tempfile

from PIL import Image

from . import batch, cartridge, latin, regression as r
from .remaster import check

UPPER = string.ascii_uppercase
LOWER = string.ascii_lowercase
CODES = dict(zip(UPPER+LOWER+" :",[*range(0xE6,0x100),*range(0x51,0x6B),0x50,0x6B]))
GRID = 0x585C9
DATA = 0x3DFAED
BUS = 0xC00000


def encode(text):
    return bytes(CODES[c] for c in text)


def assemble(name,*,defines=()):
    source = r.ROOT/"asm"/(name+".asm")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\nname.o\n")
        options = [part for key in defines for part in ("-D",key+"=1")]
        subprocess.run(["wla-65816",*options,"-o","name.o",source],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=tmp,check=True)
        return (path/"name.bin").read_bytes()


def table(scale=1):
    atlas = bytearray(2048)
    indices = bytearray(512)
    for i,(char,code) in enumerate(CODES.items()):
        pos = (i//8)*256+(i%8)*16
        struct.pack_into("<H",indices,2*code,0x9100+pos+(scale-1)*0x900)
        points,advance = latin.letter(char,batch.FONT)
        for x,y in points:
            for col in range(scale):
                at = (16-scale*(advance-1))//2+x*scale+col
                atlas[pos+(y//8)*128+(at//8)*8+y%8] |= 0x80>>(at%8)
    return bytes(indices),bytes(atlas)


def edits(rom,*,proportional=True):
    check(r.sha(rom)==r.HASHES["japanese"],"Expected Rev 1")
    code = assemble("name_entry")
    check(len(code)<=0x1A0,"Name keyboard overflow")
    dialog = assemble("name_entry_dialogue")
    draw = bytearray(rom[0x3F2006:0x3F2045])
    check(draw[3]==draw[8]==0xEC and draw[-2:]==bytes.fromhex("D0 C1"),"Changed stock glyph loop")
    draw[3] = draw[8] = 0xC6
    dialog += bytes(draw)+bytes.fromhex("5C 45 20 FF")
    _,atlas = table()
    indices,wide = table(2)
    spans = [(0x52860,code),(0x52A00,encode("CAPSabc START:  OK")),
             (0x52A20,encode("B: DEL ")),(0x52B00,indices),(0x69100,atlas),(0x69900,dialog),(0x69A00,wide)]
    if proportional:
        indices=bytearray([255]*256)
        for char in UPPER+LOWER:
            indices[CODES[char]]=batch.CODES[char]
        spans.extend(((0x52D00,bytes(indices)),(0x6A200,assemble("name_entry_vwf"))))
    for pos,data in spans:
        check(rom[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied name storage {pos:06X}")
    for page,letters in enumerate((UPPER,LOWER)):
        nav=GRID+99*page
        grid = bytearray([255]*99)
        data = bytearray([0x50]*81)
        for i,letter in enumerate(letters):
            pos = i//5*11+i%5*2 if i<25 else 5*11+4
            idx = rom[nav+pos]
            check(idx<81 and data[idx]==0x50,"Invalid cursor layout")
            grid[pos]=idx
            data[idx]=CODES[letter]
        spans.append((nav,bytes(grid)))
        spans.append((DATA+81*page,bytes(data)))
    for pos,jump in ((0x58B0E,0x2860),(0x58BFC,0x2870),(0x58E84,0x28C0),
                     (0x58EA0,0x2900),(0x599DA,0x2900),(0x59A2C,0x2900),(0x59B4C,0x2900),
                     (0x595D4,0x2880),(0x5DA27,0x2880),(0x5DABA,0x2880)):
        check(rom[pos]==0x20,"Expected keyboard call")
        spans.append((pos,struct.pack("<BH",0x20,jump)))
    for pos in (0x58C0E,0x58F63,0x58FCC,0x58FF3):
        spans.append((pos,bytes.fromhex("A0 E6 01")))
    spans.append((0x3F2001,bytes.fromhex("5C 00 A2 C6 EA" if proportional else "5C 00 99 C6 EA")))
    return sorted(spans)


def apply(rom,base,*,proportional=True):
    if proportional:
        check(base[0x3F1FD3:0x3F1FD6]==bytes.fromhex("20 F7 1F") and base[0x3F282C]==0x60,
              "Changed stock glyph call or return")
        check(base[0x3CE59A:0x3CE59F]==bytes.fromhex("4A 02 50 9C 24") and batch.CODES[","]==0x1C,
              "Changed invitation punctuation")
        for pos,payload in ((cartridge.FINAL_WIDTHS,batch.WIDTHS),(cartridge.TRIAL_MASKS,batch.MASKS)):
            check(base[pos:pos+len(payload)]==payload,"Keyboard requires the dialogue Bold tables")
    image=bytearray(base)
    end=0
    for pos,data in edits(rom,proportional=proportional):
        check(end<=pos and base[pos:pos+len(data)]==rom[pos:pos+len(data)],"Overlapping menu edits")
        end=pos+len(data)
        image[pos:end]=data
    checksum=sum(image)&65535
    image[0xFFDC:0xFFE0]=struct.pack("<HH",checksum^65535,checksum)
    return bytes(image)


def capture(root,rom,mode="full",seed=None):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power-on state")
    (root/"initial.srm").write_bytes(r.fills()["FF"] if seed is None else seed)
    driver="name_entry_reload.lua" if mode=="reload" else "name_entry.lua"
    with tempfile.TemporaryDirectory(dir=root) as private:
        path=Path(private)/"name.sfc"
        path.write_bytes(rom)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/driver),
                   RS_NAME_CASE=mode,RS_NAME_DISPATCH="early" if rom[0x3A5B16]==0x5C else "late")
        with (root/"run.log").open("w") as log:
            result=subprocess.run([r.MESEN,"--testrunner","--timeout=90",path,r.TEST/"opening.lua"],
                                  cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=100)
        check(result.returncode==0 and path.read_bytes()==rom,"Keyboard replay failed")


def save_trial(root,image,*,english=False):
    import sys
    core = r.CORES/"snes9x_libretro.dylib"
    data = r.fills()["FF"]
    for route in ("save","load"):
        destination = root/route
        destination.mkdir()
        (destination/"initial.srm").write_bytes(data)
        with tempfile.TemporaryDirectory(dir=destination) as private:
            path=Path(private)
            (path/"test.sfc").write_bytes(image)
            (path/"initial.srm").write_bytes(data)
            subprocess.run([sys.executable,r.ROOT/"tools/name_entry_save.py",core,route,*(["--english"] if english else [])],
                           cwd=path,env=dict(os.environ,HOME=private),check=True,timeout=180)
            for file in path.iterdir():
                if file.suffix in (".json",".png") or file.name=="final.srm":
                    file.replace(destination/file.name)
        data=(destination/"final.srm").read_bytes()


def check_letters(path,text,left,top,*,grid=False,dialogue=False):
    with Image.open(path) as frame:
        image=frame.convert("RGB")
    scale = 1 if dialogue else 2
    check(image.size==(256*scale,224*scale),"Changed keyboard resolution")
    color = (255,255,255) if dialogue else (8,8,8)
    width = 14 if dialogue else 16
    for i,char in enumerate(text):
        x0 = left+(32*(i%5 if i<25 else 2) if grid else width*i)
        y0 = top+(32*(i//5) if grid else 0)
        actual = {(x,y) for x in range(width) for y in range(16*scale)
                  if image.getpixel((x0+x,y0+y))==color}
        points,advance = latin.letter(char,batch.FONT)
        want = {((16-scale*(advance-1))//2+x*scale+dx,y*scale+dy) for x,y in points
                for dx in range(scale) for dy in range(scale)}
        check(actual==want,f"Changed {char} in {path.name} at {x0},{y0}")


def verify_save(root):
    data = (root/"save"/"final.srm").read_bytes()
    check(len(data)==8192 and data!=r.fills()["FF"] and data==(root/"load"/"initial.srm").read_bytes()
          and data==(root/"load"/"final.srm").read_bytes(),"Changed slot-one SRAM")
    for route,frames in (("save",[9415,9850]),("load",[680,1450,1670,1755])):
        report = json.loads((root/route/"core.json").read_text())
        check(report["route"]==route and report["core"]=="Snes9x","Unexpected name-save worker")
        for f in frames:
            state=report["state"][str(f)]
            check(state["name"]==encode("ABC     ").hex() and state["hero"]==7 and state["hp"]==145
                  and state["story"]==2 and state["actor"]==12,f"Name save mismatch at {f}")
        if route=="save":
            check(report["sram"]=={"9740":r.sha(r.fills()["FF"]),"9850":r.sha(data)},"Wrong write timing")
        else:
            check(report["state"]["1755"]["pc"]=="FA58D0","Missing restored room prompt")


NAMES = {"full":"Abcdefgh","caps":"IIIIIIII","wide":"WWWWWWWW","narrow":"Iiiiiiii","seam":"AAAAAAAA","edge":"Zz"}


def replay(root, *, images=None):
    from concurrent.futures import ThreadPoolExecutor
    from . import shop_prompts
    if images is None:
        rom,base,*_=shop_prompts.build(weapons=True)
        old=apply(rom,base,proportional=False)
        new=apply(rom,base)
    else:
        base,old,new=images

    def worker(key):
        folder=root/key
        folder.mkdir()
        mode=key.removeprefix("before-")
        image=base if mode=="control" else old if key.startswith("before-") else new
        capture(folder,image,"default" if mode=="control" else mode)
        print(key,flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(worker,[prefix+mode for mode in NAMES for prefix in ("","before-")]+["default","control"]))
    save_trial(root,new)
    (root/"reload").mkdir()
    capture(root/"reload",new,"reload",(root/"save"/"final.srm").read_bytes())


def masks(text):
    """Expected 2bpp transfers, including outline-only trailing blocks."""
    from . import font
    points,width=latin.compose(text,batch.FONT)
    count=(width+15)//16
    data=font.tiles(points,count,transparent=True)
    return b"".join(data[i*16:i*16+16] for col in range(count*2) for i in (col,col+count*2))


def check_row(path,text,x0,y0):
    with Image.open(path) as shot:
        im=shot.convert("RGB")
    points,width=latin.compose(text,batch.FONT)
    check(im.size==(256,224) and width<=144,"Invalid dialogue dimensions")
    actual={(x,y) for x in range(144) for y in range(16)
            if im.getpixel((x0+x,y0+y))==(255,255,255)}
    check(actual==points,f"Changed row {text!r} in {path}")


def verify_reload(root):
    folder=root/"reload"
    check((folder/"initial.srm").read_bytes()==(root/"save"/"final.srm").read_bytes(),"Wrong imported slot")
    rows=r.read_trace(folder)
    name=encode("ABC     ").hex().upper()
    check(rows[0]==(0,"sram","8192") and rows[-1]==(1800,"done","1800"),"Incomplete slot import")
    check([(f,v) for f,k,v in rows if k=="name"]==[(f,name) for f in (680,1450,1670,1755,1800)],
          "Changed name after slot import")
    check([(f,v) for f,k,v in rows if k in ("fixture","return","step")]==
          [(1639,"FA585B 07 "+name),(1640,"7ED56D"),(1641,"7ED56E"),(1642,"7ED56F"),
           (1644,"FB1A45"),(1649,"FA5881")],"Wrong post-load name command or return")
    check(b"".join(bytes.fromhex(v) for f,k,v in rows if k=="block" and f>1639)==masks("ABC"),
          "Changed restored glyphs")
    check_row(folder/"1670.png","ABC",16,79)


SHOTS = {"edge":2090,"narrow":2360}


def verify(root):
    cases=[prefix+mode for mode in NAMES for prefix in ("","before-")]+["default","control"]
    traces={case:r.read_trace(root/case) for case in cases}
    for case,rows in traces.items():
        end=6500 if case.endswith("full") else 2640
        check(rows[0]==(0,"sram","8192") and rows[-1]==(end,"done",str(end)),"Incomplete keyboard route")
        scenes=["800","846","848"]+(["849","84A","84B"] if end==6500 else [])
        check([v for _,k,v in rows if k=="scene"]==scenes,"Wrong opening route")
    check(traces["default"]==traces["control"],"Default name route changed")
    for tick in (800,1680,1800):
        with Image.open(root/"default"/f"{tick}.png") as a, Image.open(root/"control"/f"{tick}.png") as b:
            # Exclude the animated portrait from the profile comparison.
            area=(350,44,504,80) if tick==800 else (16,135,160,167) if tick==1680 else (16,39,160,71)
            check(a.crop(area).tobytes()==b.crop(area).tobytes(),f"Default Sarah changed at {tick}")
    for case,text in NAMES.items():
        folder=root/case
        rows=traces[case]
        prior=traces["before-"+case]
        def timeline(trace):
            return [(f,k,v) for f,k,v in trace if k in ("glyph","scene","state")]
        check(timeline(rows)==timeline(prior),f"Changed scene or name timing for {text}")
        profile=1100 if case=="edge" else 1340
        states={f:bytes.fromhex(v.split()[-1]) for f,k,v in rows if k=="state"}
        check(states[560]==bytes.fromhex("8ca8505050505050") and states[650]==bytes([80])*8,"B did not erase Sarah")
        check(states[profile]==encode(text.ljust(8)),"Wrong committed player name")
        if case=="full":
            check(states[1220]==states[1250]==states[profile],"Ninth key altered the name")
        expected = [f"{0xD56E+i:04X} {code-80:04X} {encode(text).hex().upper().ljust(16,'0')}"
                    for i,code in enumerate(encode(text))]
        check([v for _,k,v in rows if k=="glyph"]==expected*(2 if case=="full" else 1),
              "Changed WRAM name expansion")
        check([v for _,k,v in rows if k=="resume"]==(["E336","E59E"] if case=="full" else ["E336"]),
              "Wrong script cursor after name")
        check_letters(folder/f"{profile}.png",text,368,46)
        snap=f"{SHOTS.get(case,2330)}.png"
        check_letters(root/("before-"+case)/snap,text,17,136,dialogue=True)
        check_row(folder/snap,text,16,135)
        check_row(folder/snap,"cute as a puppy!",16,151)
        blocks=[(f,bytes.fromhex(v.split()[2])) for f,k,v in rows if k=="block"]
        check(b"".join(data for f,data in blocks if f<2640)==masks(text),f"Changed transfers for {text}")
        if case=="full":
            check(b"".join(data for f,data in blocks if f>=6034)==masks(text+","),"Wrong invitation masks")
            check_row(folder/"6070.png",text+",",96,151)
            check_row(folder/"6070.png","won't you come with me?",96,167)
    check_letters(root/"full"/"560.png",UPPER,288,78,grid=True)
    check_letters(root/"full"/"740.png",LOWER,288,78,grid=True)
    check_letters(root/"full"/"1220.png","Abcdefgh",112,46)
    verify_save(root)
    verify_reload(root)


def gallery(root):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>English name entry</title>
<style>body{background:#10191e;color:#eef4ee;font:17px/1.45 system-ui;max-width:1024px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}h2{font-size:1.2em}img{width:100%;image-rendering:pixelated;display:block}
small,figcaption{color:#b9d6ca}figure{margin:0}div{display:grid;gap:12px;grid-template-columns:1fr 1fr}
figcaption{padding-bottom:.4em}summary{cursor:pointer;padding:.65em 0}
@media(max-width:540px){div{grid-template-columns:1fr}}</style>
<body><small>ROMANCING SaGa 3 · KEYBOARD TRIAL</small><h1>Player names in Bold</h1>
<p>The previous renderer gave each letter 14 pixels. The new one uses the dialogue font’s own widths.
The captions count the visible outline. Each pair shows the same moment in Mesen.</p>"""]

    def pair(title,left,right):
        html.append(f"<h2>{title}</h2><div>")
        for file,label in (left,right):
            data=base64.b64encode((root/(file+".png")).read_bytes()).decode()
            html.append(f'<figure><figcaption>{label}</figcaption><img alt="{title} · {label}" '
                        f'src="data:image/png;base64,{data}"></figure>')
        html.append("</div>")

    def compare(case,frame,text):
        file=f"{case}/{frame}"
        width=latin.compose(text,batch.FONT)[1]
        pair(text,("before-"+file,"Previous · fixed spacing"),(file,f"Bold · {width} pixels"))

    compare("full",2330,"Abcdefgh")
    compare("full",6070,"Abcdefgh,")
    for case in ("caps","wide","narrow","seam","edge"):
        compare(case,SHOTS.get(case,2330),NAMES[case])
    pair("Default Sarah",("control/1680","Menus preview"),("default/1680","Keyboard trial"))
    pair("Saving and loading",("save/menu","Snes9x · party menu before saving"),
         ("reload/1670","Mesen · imported slot and assisted name command"))
    html.append("""<p>After loading the real slot we redirected the bedroom prompt to the existing
Katarina name command. The saved bytes and font data were untouched.</p>
<h2>English keyboard</h2><p>Move down into the letters. Use B to delete and A to enter a letter.
Return to the tabs to switch case. Start finishes the name. The first letter is capitalized.</p>""")
    pair("Two tabs",("full/560","Uppercase"),("full/740","Lowercase"))
    pair("Eight letters",("full/1220","Last space filled"),("full/1340","Character profile"))
    html.append("""<p><strong>Keep saves separate.</strong> Earlier previews and other name renderers
can interpret the new letters as Japanese characters. Battle and alternate menus still need checks.</p></body></html>""")
    (r.WORK/"name-entry.html").write_text("\n".join(html),encoding="utf-8")


def main():
    root=Path(tempfile.mkdtemp(dir=r.WORK,prefix="name-entry-vwf-"))
    print(root,flush=True)
    replay(root)
    verify(root)
    gallery(root)
    print("Verified English keyboard, proportional dialogue, slot-one save and assisted post-load lookup")


if __name__=="__main__":
    main()
