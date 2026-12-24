"""Use the existing English category atlas for all nine Skills detail headings."""
from concurrent.futures import ThreadPoolExecutor
import struct

from . import name_entry, regression as r, spell_menu, tech_categories as categories
from .remaster import check

LABELS = categories.LABELS[:9]
OFFSETS = (0xFBFC,0xFC02,0xFC08,0xFC0E,0xFC15,0xFC1C,0xFC22,0xFC28,0xFC2E)
REPLACEMENTS = {}


def records():
    _,rows,_=categories.pack()
    src=pos=0
    for _ in LABELS:
        n=rows[pos+2]
        check(1<=n<=4,"Unexpected skill heading width")
        yield src,64*n
        src+=64*n
        pos+=3+2*n


def edits(image):
    atlas=categories.pack()[0]
    check(image[categories.DATA:categories.DATA+len(atlas)]==atlas,"Changed category atlas")
    check(image[0x54629:0x5462E]==bytes.fromhex("e2 20 20 03 de"),"Changed heading draw")
    code=name_entry.assemble("tech_heading")
    check(len(code)<=80,"Heading copy overflow")
    table=b"".join(struct.pack("<HH",*row) for row in records())
    spans=[(0x2B0700,code),(0x2B0750,table)]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied heading storage")
    return [(0x54629,bytes.fromhex("22 00 07 eb ea")),*spans]


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    crc=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,crc^65535,crc)
    return bytes(out)


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(spell_menu.capture,root/name,cart,script="tech_heading.lua",last=15270)
              for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


def trace():
    rows=[]
    for i,ptr in enumerate(OFFSETS):
        f=13680+i*180
        for pc in (0xC54629,0xC5462E):
            rows.append(f"{f+2} {pc:06X} {i} {ptr:04X} 39D0 0100")
        rows.extend((f"{f+56} screen {i} {i} 26 26",f"{f+116} screen back{i} {i} 26 26"))
    return rows


def verify_screen(a,b,label):
    from PIL import ImageChops
    check(a.size==b.size==(512,448),"Wrong Skills resolution")
    diff=ImageChops.difference(a,b)
    if label:
        ink=categories.latin.compose(label,categories.batch.FONT)[0]
        expected={(320+x,46+2*y+j) for x,y in ink for j in (0,1)}
        actual={(x,y) for x in range(320,384) for y in range(46,78)
                if b.getpixel((x,y))==(8,8,8)}
        check(actual==expected,f"Changed heading pixels for {label}")
        diff.paste(0,(320,46,384,78))
    # Khalid animates against a different background on the detail page.
    # Restrict phase differences to crops measured on the unmodified control.
    box=(40,22,88,88)
    if diff.crop(box).getbbox():
        poses=({"79668ac017478dd9","f371d2e14bbc7c89"} if label else
               {"587bea833be7ac9d","2987246f8683f57b","7f7f15286d56478b"})
        check(all(r.sha(im.crop(box).tobytes())[:16] in poses for im in (a,b)),"Unknown Khalid pose")
        diff.paste(0,box)
    check(diff.getbbox() is None,f"Unexpected changes outside {label or 'the category list'}")


def verify(root,base,image):
    from PIL import Image
    check(apply(base)==image,"Expected only heading changes")
    folders=(root/"control",root/"trial")
    for folder,rom in zip(folders,(base,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(rom),"Wrong heading ROM")
        check((folder/"trace.tsv").read_text().splitlines()[-1]=="15270\tdone\t0","Incomplete heading replay")
        check((folder/"heading.tsv").read_text().splitlines()==trace(),"Changed heading draw or cursor")
    atlas=categories.pack()[0]
    for i,(src,n) in enumerate(records()):
        before=(folders[1]/f"{i}-before.bin").read_bytes()
        after=(folders[1]/f"{i}-after.bin").read_bytes()
        check(len(before)==320 and after==atlas[src:src+n].ljust(256,b"\0")+before[256:],
              f"Changed heading transfer for {LABELS[i]}")
        for key,label in ((str(i),LABELS[i]),(f"back{i}",None)):
            a,b=[(folder/f"{key}.bin").read_bytes() for folder in folders]
            check(a==b and len(a)==128 and a[0x37:0x3A]==bytes((15,17,110)),f"Changed Khalid on {key}")
            a,b=[Image.open(folder/f"{key}.png").convert("RGB") for folder in folders]
            verify_screen(a,b,label)
    return dict(headings=len(LABELS),screens=2*len(LABELS),draws=len(OFFSETS))


def gallery(root,target):
    import base64
    html=['<!doctype html><meta charset=utf-8><title>Skills headings</title>',
          '<style>body{background:#201f24;color:#f3ead7;font:16px system-ui;max-width:1050px;margin:auto}'
          'img{width:49%;image-rendering:pixelated}</style><h1>Skills detail headings</h1>',
          '<p>Control on the left, prototype on the right. Khalid has his normal starting techniques.</p>']
    for i,label in enumerate(LABELS):
        html.append(f"<h2>{label}</h2>")
        for name in ("control","trial"):
            data=base64.b64encode((root/name/f"{i}.png").read_bytes()).decode()
            html.append(f'<img alt="{name} {label}" src="data:image/png;base64,{data}">')
    target.write_text("".join(html))
