"""Trial of compact HP and LP in the left party list on Pine."""
from concurrent.futures import ThreadPoolExecutor
from . import pine
from .remaster import check

r=pine.r
ROOT=r.WORK/"inventory-party/roster"
ROM=pine.ROOT/"test.sfc"
GLYPHS=0x2db8e0
SOURCE="9c75ddaa282228890fec826852d4f8d247edbbf307b81b3c6facc00273446d9f"
SHA="68f72370b62e278db24a72f8398a0d9857951b74b6708f328628cba7c27e09b9"
CASES=("normal","wide","legacy","restore")
FRAMES=(8100,8250,9600,10110)


def tiles(cart,value):
    check(0<=value<=999,"Three digits at most")
    result=bytearray(64)
    for j,digit in enumerate(str(value)):
        start=GLYPHS+32*int(digit)
        for y in range(8):
            for i in range(16):
                if cart[start+y*2+(i//8)*16] & (128>>(i%8)):
                    x=i-4+j*10
                    check(0<=x<32,"Unexpected numeral width")
                    result[(x//8)*16+2*y]|=128>>(x%8)
    return bytes(result)


def build(image):
    check(r.sha(image)==pine.SHA and r.sha(image[GLYPHS:GLYPHS+320])==SOURCE,"Expected Pine party font")
    check(image[0x5da2b:0x5da30]==bytes.fromhex("8a18698000"),"Unexpected name upload")
    for pc in (0x5d038,0x5d06b):
        check(image[pc:pc+13]==bytes.fromhex("bd16f0 850e bd18f0 8512 207ad0"),"Unexpected HP map")
    for lo,hi in ((0x5e7000,0x5ea000),(0x5f0000,0x5ffa00)):
        check(image[lo:hi]==image[lo-0x400000:hi-0x400000],"Occupied digit table")
    check(image[0x57f91:0x57f95]==bytes.fromhex("a908850c"),"Wrong save preview")
    code=pine.join.digits.name_entry.assemble("party_digits")
    check(len(code)<4096,"Code overlaps short numerals")
    out=bytearray(image)
    out[0x5e7000:0x5e7000+len(code)]=code
    data=b"".join(tiles(image,i) for i in range(1000))
    out[0x5f0000:0x5ffa00]=data
    out[0x5e8000:0x5ea000]=data[:8192]
    out[0x57f91:0x57f95]=bytes.fromhex("2200755e")
    out[0x5da2b:0x5da30]=bytes.fromhex("2200705eea")
    for pc,handler in ((0x5d038,0x5e7100),(0x5d06b,0x5e7300)):
        out[pc:pc+13]=b"\x22"+handler.to_bytes(3,"little")+b"\xea"*9
    return pine.join.banner.checksum(out)


def capture(root,control,image):
    root.mkdir(parents=True)
    (root/"refresh").mkdir()
    (root/"refresh/test.sfc").write_bytes(image)
    for key in CASES:
        (root/key).mkdir()
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(pine.join.skills.creation_cedar.capture,root/key/side,cart,0,
                          driver="party_digits.lua") for key in CASES for side,cart in
              (("control",control),("refresh",image))]
        for job in jobs:
            job.result()


def transfers(root,cart):
    from collections import defaultdict
    expected=[1,1,2,2,3,4,4,5,5,6,6,7,8,8,9,9,10,10,10]
    frames=[9501+i*5 for i in range(16)]+[9581,9582,9583]
    lines=[]
    for side in ("control","refresh"):
        uploads=defaultdict(bytearray)
        blank=0
        for row in (root/"restore"/side/"writes.tsv").read_text().splitlines():
            frame,line,clock,forced,value=map(int,row.split())
            if forced:
                blank+=1
                continue
            check(225<=line<=261,"Graphics write during active display")
            uploads[frame].append(value)
            lines.append(line)
        check(blank==45332,"Unexpected forced blank transfers")
        check(uploads==({t:tiles(cart,n) for t,n in zip(frames,expected)} if side=="refresh" else {}),
              "Unexpected LP animation")
    return dict(bytes=len(lines),first=min(lines),last=max(lines),values=expected)


def foreground(im,x,y,w,color):
    return {(i,j) for j in range(14) for i in range(w) if im.getpixel((x+i,y+j))==color}


def screen(root,key,frame,cart):
    import struct
    from PIL import Image,ImageChops
    old,new=[root/key/s for s in ("control","refresh")]
    a,b=[Image.open(d/f"{frame}.png").convert("RGB") for d in (old,new)]
    check(a.size==b.size==(512,448),"Party screenshot size")
    diff=ImageChops.difference(a,b)
    v,w=[(d/f"{frame}.vram").read_bytes() for d in (old,new)]
    party=(old/f"{frame}.party").read_bytes()
    check(len(v)==len(w)==65536 and party==(new/f"{frame}.party").read_bytes()==
          (old/f"{frame}.bin").read_bytes(),"Party snapshots")
    count=6 if key in ("wide","legacy") else 1
    check(party[0x319]==count and party[0x32e:0x330]==bytes([0xe8 if key=="restore" else 0xe0,
          1 if frame==10110 else 2]),"Roster or quantity changed")
    if key=="restore":
        check(party[24]==(1 if frame<9600 else 10),"Twig of Life")
    if count==6:
        check(party[0x300:0x308]==bytes([0xfc if key=="wide" else 0x80])*8,"Name test")
    for i in range(count):
        y=80+i*64
        portrait=(64,y-48,96,y+16)
        if diff.crop(portrait).getbbox():
            # Mesen may sample a different walking phase. Require the
            # exact full crop at this position in a control menu frame.
            remaining={im.crop(portrait).tobytes() for im in (a,b)}
            for folder in (old,ROOT/key/"control",ROOT/("wide" if count==6 else "normal")/"control"):
                for step in range(8100,10201,30):
                    with Image.open(folder/f"{step}.png") as control:
                        remaining.discard(control.convert("RGB").crop(portrait).tobytes())
                    if not remaining:
                        break
                if not remaining:
                    break
            check(not remaining,"Unknown animation")
            diff.paste(0,portrait)
        pos=0xb14e+i*256
        first=0xfe+32*i
        if key=="legacy" and i==0:
            check(v[pos:pos+16]==w[pos:pos+16] and v[first*16:first*16+128]==w[first*16:first*16+128],
                  "Legacy name overwritten")
            continue
        hp,lp=struct.unpack_from("<HB",party,i*128+22)
        lp&=127
        pal=struct.unpack_from("<H",v,pos+10)[0]&0xfc00
        check(struct.unpack_from("<8H",w,pos)==(0x21a6,0x2000+first,0x2002+first,0x2000,
              pal+0x1a8,pal+first+4,pal+first+6,0x2000),"Number placement or color")
        for offset in (-128,-64):
            start=pos+offset
            check(w[start:start+16]==v[start:start+12]+b"\0 "*2,"Name clipping")
        check(w[first*16:first*16+128]==tiles(cart,hp)+tiles(cart,lp),"Stale number tiles")
        # Relocate visible ink from right-aligned stock cells independently of tiles().
        black=(8,8,8)
        color={0x2000:black,0x2400:(0,0,255),0x2800:(255,0,0)}[pal]
        check(foreground(a,192,y,16,color)==foreground(b,176,y,16,color),"LP label")
        for value,right,left,ink in ((hp,176,128,black),(lp,240,192,color)):
            width=len(str(value))
            original=foreground(a,right-16*width,y,16*width,ink)
            expected={(x-4-6*(x//16),j) for x,j in original}
            check(expected and expected==foreground(b,left,y,48,ink),"Changed digit shape or pitch")
        diff.paste(0,(128,y,240,y+14))
    check(diff.getbbox() is None,"Unexpected changes outside party figures")


def verify(root,cart,image,*,base=pine.SHA,candidate=SHA):
    check(r.sha(cart)==base and r.sha(image)==candidate and
          (root/"refresh/test.sfc").read_bytes()==image,"Wrong party cartridge")
    for key in CASES:
        old,new=[root/key/s for s in ("control","refresh")]
        for d,digest in ((old,base),(new,candidate)):
            check((d/"image.sha256").read_text().strip()==digest,"Wrong party recording")
        trace=(old/"trace.tsv").read_text()
        check(trace==(new/"trace.tsv").read_text() and trace.endswith("10440\tdone\t10440\n"),"Clock or input")
        for tag in ("state","party"):
            check([int(row.split()[0]) for row in trace.splitlines() if f"\t{tag}\t" in row]
                  ==list(range(7800,10441)),"Missing frame")
        for frame in range(8100,10441,30):
            buf=(old/f"{frame}.bin").read_bytes()
            check(len(buf)==1280 and buf==(new/f"{frame}.bin").read_bytes(),"Changed party or inventory")
        for frame in FRAMES:
            screen(root,key,frame,cart)
    return dict(sha256=candidate,parent=base,frames=2641*len(CASES),snapshots=79*len(CASES),
                screen_pairs=len(FRAMES)*len(CASES),transfers=transfers(root,cart))


def gallery(root,report):
    import json
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    pages=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Party · HP and LP</title><style>
body{max-width:1110px;margin:auto;padding:3vw;background:#111e24;color:#e9f2ef;font:17px/1.55 system-ui}
h1,h2,summary{color:#ffe3a3}h1{font:clamp(38px,6vw,72px)/1.1 Georgia;margin:.3em 0}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));gap:1em}
img{width:100%;image-rendering:pixelated;display:block}a{color:#91dfcb}p{max-width:78ch}
details{padding:.8em 0;border-bottom:1px solid #4b686e}summary{cursor:pointer}figure{margin:0}figcaption{padding:.4em 0}
</style><small>PRIVATE SFC TEST &nbsp; / &nbsp; MESEN</small><h1>Party HP and LP</h1>
<p>Look at the left column. Each digit advances ten high-resolution pixels. The control uses sixteen. Names and portraits keep their space. Open any image for the original capture.</p>
<p>Four assisted routes, 10,564 paired frames, 316 matching party and inventory snapshots. The right-hand target panel is still in Japanese in this trial.</p>
<a href="results.json">Verification data</a>''']
    for key,title,note in (
        ("wide","Six rows and a wide name","The fixture copies Katarina’s body six times to test the maximum list. It supplies different names and values. Blue and red are the game’s own LP warnings."),
        ("restore","Twig of Life · 1 LP to 10 LP","Katarina starts at 1 LP in red. The color returns to normal during healing. All 19 updates reached video memory during vertical blanking."),
        ("normal","Skill Salts","Katarina’s LP remains at 10. The target redraw and return to the field menu should keep both numbers compact."),
        ("legacy","Imported name stress test","The first row contains eight deliberately injected Japanese characters. It retains the original name tiles and number spacing. This is a compatibility test outside the English keyboard.")):
        pages.append(f"<h2>{title}</h2><p>{note}</p>")
        for f,label in zip(FRAMES,("Main menu","Inventory","After healing on the target screen","Back in the main menu")):
            expanded=f==8100 or (f==9600 and key=="restore")
            pages.append(f'<details{" open" if expanded else ""}><summary>{label} · frame {f}</summary><section>')
            for side,caption in (("control","Before · original spacing"),("refresh","After · compact digits")):
                path=f"{key}/{side}/{f}.png"
                pages.append(f'<figure><figcaption>{caption}</figcaption><a href="{path}"><img loading="lazy" src="{path}" alt="{title} · {label} · {caption}"></a></figure>')
            pages.append("</section></details>")
    (root/"index.html").write_text("".join(pages)+"</html>")


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    control=ROM.read_bytes()
    image=build(control)
    if args.capture:
        capture(root,control,image)
    report=verify(root,control,image)
    gallery(root,report)
    print(report)
