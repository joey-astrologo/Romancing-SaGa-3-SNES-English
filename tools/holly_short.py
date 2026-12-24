"""Thomas's three-cell spells, independently guarded on Larch Strips."""
from . import larch_strips as parent
from .remaster import check

yew=parent.yew
a=parent.a
r=parent.r
ROOT=r.WORK/"holly-short"
CART=parent.PAIR/"trial/test.sfc"
CODE=0x5bd400
ROWS={0xab:("Snooze",3,3),0xca:("Corona",3,9)}


def speech(name):
    ink=a.letters(name)
    start=200-max(x for x,y in ink)
    pixels=bytearray(b"\0\xff"*112)
    for x,y in ink:
        x+=start-152
        check(0<=x<56 and 0<=y<16,"Clipped spell")
        j=y//8*112+x//8*16+y%8*2
        mask=128>>(x%8)
        pixels[j]|=mask
        pixels[j+1]^=mask
    return bytes(pixels)


def edits(image):
    check(r.sha(image)==parent.SHA and parent.apply(parent.CART.read_bytes())==image,
          "Expected Larch Strips")
    check(image[CODE:0x5bf000]==image[0x1bd400:0x1bf000],"Occupied mirror")
    check(image[0x3fe619:0x3fe621]==bytes.fromhex("a580c904901ef013") and
          image[0x3fe63d:0x3fe646]==bytes.fromhex("c2206828a51e29ef6b") and
          image[0x5ba373:0x5ba376]==bytes.fromhex("4cd450"),"Changed short command branch")
    # Birch's Mirage Blade copies exactly $50 bytes from FF:E5A0.
    # Its last byte is EF. Preserve twelve more FF bytes before the trampoline.
    check(image[0x3fe5f0:0x3fe600]==bytes([255])*16 and
          r.rom_bytes()[0x3fe5a0:0x3fe600]==bytes([255])*96,"Occupied trampoline")
    names=yew.inventory.names(yew.CART.read_bytes())
    code=a.art.name_entry.assemble("holly_short")
    check(256<len(code)<512,"Short reader overflow")
    data=bytearray(code.ljust(512,b"\0"))
    for slot,(name,cells,_) in ROWS.items():
        check(names[slot]["name"]==name and names[slot]["glyphs"]==cells,"Wrong Steam spell")
        data.extend(a.label(name,cells))
        data.extend(speech(name))
    check(CODE+len(data)==0x5bd940,"Misaligned short strips")
    return [(0x3fe5fc,bytes.fromhex("5c00d45b")),(0x3fe61e,b"\xdd"),
            (0x5ba374,b"\x00\xd5"),(CODE,bytes(data))]


def apply(image):
    return yew.yew.join(image,image,edits(image))
SHA="eab6bf7324e27dd59e6f947537ae4653d2710919fb6a78d1129c11c882520135"


def stage(left,right,pc,at,payload):
    original=bytearray((left/(pc+".bin")).read_bytes())
    if payload:
        row=len(payload)//2
        for j in (0,1):
            pos=at+512*j
            original[pos:pos+row]=payload[row*j:row*(j+1)]
    check(len(original)==12288 and original==(right/(pc+".bin")).read_bytes(),"Changed tile staging at "+pc)


def draws(left,right,k,scene,cast):
    name,cells,cost=ROWS[k]
    before,after=[a.art.picture(d/"command.png") for d in (left,right)]
    if yew.MP[scene]>=cost:
        a.command(before,after,name,cells)
    else:
        ink=a.letters(name)
        edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        for tone,want in ((156,ink),(8,edge)):
            got={(x-32,y-31) for x in range(30,72) for y in range(31,47)
                 if after.getpixel((x,y))==(tone,)*3}
            check(want==got,"Changed disabled command")
        for tone in (222,24):
            parts=[{(x,y) for x in range(8,248) for y in range(2,52) if not (30<=x<72 and 31<=y<47)
                    and pic.getpixel((x,y))==(tone,)*3} for pic in (before,after)]
            check(parts[0]==parts[1] and any(x>=184 for x,y in parts[0]),"Changed number or border")
    stage(left,right,"C2380F",0,None)
    stage(left,right,"C23817",0xa30,a.label(name,3))
    if not cast:
        return
    stage(left,right,"C2CC1A",0,None)
    stage(left,right,"C2CC1E",0x2930,speech(name))
    source,trial=[a.art.picture(d/"speech.png")for d in (left,right)]
    ink=a.letters(name)
    leftmost=200-max(x for x,y in ink)
    expected=source.copy()
    for y in range(151,167):
        for x in range(152,204):
            expected.putpixel((x,y),(24,)*3 if (x-leftmost,y-151)in ink else (123,107,90))
    check(a.art.ImageChops.difference(expected,trial).getbbox() is None,"Changed announcement")
    marks=[]
    for d in (left,right):
        src,dst=[(d/("C2CC"+pc+".bin")).read_bytes()for pc in ("1E","37")]
        marks.append([(i,x^y)for i,(x,y)in enumerate(zip(src,dst))if x!=y])
    check(len(marks[0])==18 and marks[0]==marks[1],"Changed native mark")


def video(left,right,cast):
    # The short commands have the same BG3 schedule as a five-cell window.
    return parent.visible(left,right,5,cast)


def state(left,right,key,scene,cast,cost):
    source=(left/"spell.tsv").read_text()
    actual=(right/"spell.tsv").read_text().replace(" 5BD980 "," C2CC1E ")
    check(source==actual,"Changed command, timing, cost or outcome")
    rows={r[1]:r for r in (line.split()for line in source.splitlines())}
    check(rows["list"]==["10516","list","14E2","BF",f"{key:02X}"] and ("C2CC37" in rows)==cast,
          "Wrong assisted selection or activation")
    frames=(left/"frames.bin").read_bytes()
    total=int(rows["end"][0])-10400
    check(len(frames)==total*yew.STRIDE and frames==(right/"frames.bin").read_bytes(),
          "Changed actors or RNG")
    start=yew.MP[scene]
    remain=start-cost if cast else start
    samples=frames[0x49c::yew.STRIDE]
    check(samples[0]==start and samples[-1]==int(rows["end"][2],16)==remain
          and set(samples)=={start,remain} and samples==bytes(sorted(samples,reverse=True)),
          "Changed MP trajectory")
    reg=parent.registers(left,right)
    check(reg["stage"][0]==reg["stage"][1],"Changed command frame")
    blank=parent.brightness(left,right)
    return dict(slot=f"{key:02X}",scene=scene,frames=total,mp=[start,remain],registers=reg,
                blank=blank,speech=int(rows["C2CC1E"][0])+18 if cast else None)


def compare(root,k,scene,*,trial=None):
    name,_,cost=ROWS[k]
    left,right=[d/scene/f"{k:02x}"for d in (root/"control",trial or root/"trial")]
    cast=scene=="assisted" or scene=="list" and cost<=6
    info=state(left,right,k,scene,cast,cost)
    gate=["FFE61B 0404 0003 1579 1B15 8A03","FFE63D 0404 0003 1579 1B15 8A03"]
    if cast:
        gate.append(f"5B5900 1316 0005 1579 1B15 {0x27c0+10*k:04X}")
    for d in (left,right):
        check((d/"gate.tsv").read_text().splitlines()==gate,"Changed entry or return state")
    draws(left,right,k,scene,cast)
    info.update(display=video(left,right,cast),name=name)
    return info
