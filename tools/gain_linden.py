"""Translate solo skill level increases with the dialogue font."""
from concurrent.futures import ThreadPoolExecutor
import struct

from . import aspen_cases, batch, latin, name_entry, post_combat, regression as r
from . import reward_birch, reward_willow
from .remaster import check

LABELS = ("Sword/Greatsword","Axe/Club","Spear/Shortsword","Bow","Martial Skill",
          "Soryu Arts","Shucho Arts","Byakko Arts","Genbu Arts","Solar Arts","Lunar Arts")
GEOMETRY = {11:(0x16,0xC0,136),10:(0x15,0xC0,120),8:(0x15,0xE0,104),7:(0x14,0xF0,96)}
CELLS = (11,11,11,7,8,11,11,11,11,11,10)
REPLACEMENTS = {}
CASES = (*map(str,range(11)),"mp")
POINTERS = (0x14,0x1A,0x21,0x28,0x2A,0x2E,0x35,0x3C,0x43,0x4A,0x51)
SOURCES = (
    (0x2CDF7,0x2CE54,"0a440b68d026e37fd17028eda84effd3bc8145bdf79d0661ff6a8d2dc827929f"),
    (0x2DD54,0x2DDB1,"f4da127154b86022e769feb52e8f1e1d694245dfe6b648918b8f5564791c60b1"),
    (0x3D9A14,0x3D9A63,"1adde642847a3fefa51043e324c3268576a9ffbc0c9048f7849d87f6711c8331"),
)


def edits(image):
    for start,limit,expected in SOURCES:
        check(r.sha(image[start:limit])==expected,"Changed native skill message")
    check(image[0x3D9808:0x3D981E]==struct.pack("<11H",*POINTERS),"Changed skill pointers")
    for start,data in ((0x3A5A80,batch.WIDTHS),(0x2DD000,batch.MASKS)):
        check(image[start:start+len(data)]==data,"Changed Bold alphabet")
    code = name_entry.assemble("gain_linden")
    texts = [bytearray(),bytearray()]
    table = bytearray()
    for i,label in enumerate(LABELS):
        col,offset,span = GEOMETRY[CELLS[i]]
        line = label+" Up!"
        check(batch.width(line)<=span-8 and all(1<=y<=14 for _,y in latin.compose(line,batch.FONT)[0]),
              "Clipped skill gain")
        n = int(i>=6)
        table.extend((col,CELLS[i],offset//2+(span-batch.width(line))//2,128*n+len(texts[n])))
        texts[n].extend(batch.CODES[c] for c in line)
        texts[n].append(255)
    check(len(texts[0])<=111 and len(texts[1])<=109,"Skill text overflow")
    check(len(code)-0x171<=119 and len(code[0x71:0x171].rstrip(b"\0"))<=122,"Gain code overflow")
    spans = [(0xff0d,code[0x171:].ljust(119,b"\0")+table),
             (0x2fff86,code[0x71:0x71+122]),(0x3ffa8f,code[:0x71]),
             (0x3ded91,bytes(texts[0])),(0x3a5f93,bytes(texts[1]))]
    for p,row in spans:
        check(image[p:p+len(row)]==b"\xff"*len(row),"Occupied gain span")
    spans.append((0x2ce3b,bytes.fromhex("22 0d ff c0")))
    return sorted(spans)


def apply(image):
    out = bytearray(image)
    for p,row in edits(image):
        out[p:p+len(row)] = row
    k = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,k^65535,k)
    return bytes(out)


def replay(root,parent,trial_image,checkpoint=None):
    root = root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    if checkpoint is None:
        post_combat.replay(root,parent,"6E6","menus",wrapper=aspen_cases.FIXTURE)
        checkpoint = root/"menus6E6/start.mss"
    with ThreadPoolExecutor(2) as pool:
        jobs = []
        for case in CASES:
            for side,image in (("control",parent[1]),("trial",trial_image)):
                jobs.append(pool.submit(aspen_cases.run,root/side/case,image,"gain_linden.lua",
                                        RS_CASE=case,RS_STATE=str(checkpoint.resolve())))
        for job in jobs:
            job.result()
    return verify(root,parent[1],trial_image)


def layout(case):
    check(case in CASES,"Unknown skill gain")
    if case=="mp":
        return reward_birch.GAIN,0xE0,120,11193
    i = int(case)
    _,offset,span = GEOMETRY[CELLS[i]]
    return LABELS[i]+" Up!",offset,span,{3:11191,4:11192}.get(i,11193)


def verify_event(d,case):
    mp = case=="mp"
    i = 5 if mp else int(case)
    setup = bytearray((d/"original.bin").read_bytes())
    check(len(setup)==128 and setup[0]==7 and setup[0x34:0x36]==b"\x00\x80",
          "Wrong solo character")
    setup[0x25+i] = 1
    setup[0x34:0x36] = (0x8000>>i).to_bytes(2,"little")
    setup[0x1B] = 250
    if not mp:
        setup[0x1D] = 250
    check(setup==(d/"setup.bin").read_bytes(),"Changed usage setup")
    rates = (d/"rates.bin").read_bytes()
    check(len(rates)==17 and rates[:11]==bytes(100 if j==i else 0 for j in range(11))
          and rates[13:15]==bytes((0,40 if mp else 0)),"Different growth candidates")
    end = (d/"end.bin").read_bytes()
    check(len(end)==0x46A and end[0x25+i]==(1 if mp else 2) and end[0x1D]==(1 if mp else 250)
          and end[0x1B]==250,"Wrong committed gain")
    rows = [row.split() for row in (d/"trace.tsv").read_text().splitlines()]
    calls = [(11000,0),(11146,0xC2DBE6)]
    if mp:
        calls.extend([(11185,0xC2CDCC),(11185,0xC2CDDE),(11186,0xC2CDE2)])
        ptr,selector,col,width = 0x5A,1,0x16,9
    else:
        calls.extend([(11146,0xC2DD92),(11179,0xC2CDF7),(11184 if i in (3,4) else 11185,0xC2CE26),
                      ({3:11184,4:11184,10:11185}.get(i,11186),0xC2CE3B),
                      ({3:11184,4:11185}.get(i,11186),0xC2CE3F)])
        ptr,selector,col,width = POINTERS[i],i,GEOMETRY[CELLS[i]][0],CELLS[i]
    item = calls[-1][0]+13
    calls.extend([(item,0xC2CEE6),(item+1,0xC2CEEA),(11250,1)])
    check([(int(row[0]),int(row[1],16)) for row in rows]==calls,"Wrong skill award timing")
    check(rows[-6][2]==f"FD9A{ptr:02X}","Wrong growth source")
    for row in rows[-5:-3]:
        check(row[2:8]==["FD9A5E",f"0D{col:02X}",f"{width:04X}",f"{selector:02X}",
                         "2280",f"{0x8000>>i:04X}"],"Wrong skill window")


def verify_pixels(control,trial,case):
    from PIL import Image, ImageChops
    text,offset,span,tick = layout(case)
    ink,width = latin.compose(text,batch.FONT)
    left = (span-width)//2
    strips = reward_willow.text_strips(text,span,left,speech=True)
    data = bytearray((trial/"before.bin").read_bytes())
    old = (control/"after.bin").read_bytes()
    video = bytearray((control/"video.bin").read_bytes())
    check(len(old)==len(data)==4096 and len(video)==65536,"Wrong skill buffer sizes")
    for j,strip in enumerate(strips):
        addr = offset+512*j
        source,dest = 0x400+addr,0x5A00+addr
        data[source:source+len(strip)] = strip
        check(video[dest:dest+len(strip)]==old[source:source+len(strip)],"Missing native transfer")
        video[dest:dest+len(strip)] = strip
    check(data==(trial/"after.bin").read_bytes(),"Wrong skill staging "+case)
    check(video==(trial/"video.bin").read_bytes(),"Wrong skill VRAM "+case)
    with Image.open(control/"gain.png") as a,Image.open(trial/"gain.png") as b:
        before,after = a.convert("RGB"),b.convert("RGB")
    check(before.size==after.size==(256,224),"Wrong gain capture size")
    x0 = offset//2
    for y in range(16):
        for x in range(span):
            expected = (24,)*3 if (x-left,y) in ink else (123,107,90)
            check(after.getpixel((x+x0,y+103))==expected,"Wrong skill pixels "+case)
    diff = ImageChops.difference(before,after)
    if case!="mp":
        check(diff.getbbox() is not None,"Untranslated skill")
        diff.paste(0,(x0,103,x0+span,119))
    check(diff.getbbox() is None,"Changed scene outside skill gain")
    return dict(label=text,frame=tick,ink=len(ink),width=width,available=span)


def verify(root,base,trial_image):
    results = {}
    for case in CASES:
        a,b = (root/side/case for side in ("control","trial"))
        for d,image in ((a,base),(b,trial_image)):
            check((d/"image.sha256").read_text().strip()==r.sha(image),"Wrong gain cartridge")
        for file in ("original.bin","setup.bin","trace.tsv","rates.bin","before.bin","end.bin","oam.bin"):
            check((a/file).read_bytes()==(b/file).read_bytes(),"Changed "+case+" gain "+file)
        check((b/"oam.bin").stat().st_size==544,"Incomplete gain sprites")
        verify_event(b,case)
        results[case] = verify_pixels(a,b,case)
    return results
