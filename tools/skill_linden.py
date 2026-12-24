"""F06 Skills costs on Japanese Rev 1 and the English preview."""
import os
from pathlib import Path
import subprocess
import tempfile

from . import regression as r
from .remaster import check

LAST=16650


def replay(root,image):
    root=root.resolve()
    root.mkdir(parents=True)
    digest=r.sha(image)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path=Path(tmp)/"skills.sfc"
        path.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
        (root/"initial.srm").write_bytes(r.fills()["FF"])
        env.update(HOME=tmp,RS_OUT=str(root),RS_POWER=str(r.POWER),RS_OPENING=str(r.TEST/"opening.lua"),
                   RS_BATTLE="1",RS_SYNC_OPENING="0" if digest==r.HASHES["japanese"] else "1",
                   RS_ABILITY="1",RS_LAST=str(LAST))
        with (root/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=320",path,r.TEST/"skill_linden.lua"],
                           cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=350,check=True)
        check(path.read_bytes()==image,"Changed Skills cartridge")
    (root/"sha256.txt").write_text(digest+"\n")


NATURAL=(15,17,110,255,255,255,255,255)
PAGES={
    "natural": NATURAL,
    "forced": (148,149,150,151,152,153,154,155),
    "swapped": (149,148,150,151,152,153,154,155),
    "double": (29,26,15,17,110,19,20,29),
    "single": (19,20,29,26,15,148,149,39),
    "power": (39,73,74,75,76,77,78,79),
    "restored": NATURAL,
}
# Recorded black ink in a single 16 x 32 cell. Index 14 is outside 0..9.
INK={
    None:"076a27c79e5ace2a",0:"ec506f54142b4d12",1:"935658fbaec02f70",
    2:"841b2d33160ddeed",3:"39f5d8f8f461ac48",4:"49a7a3af5103f7e1",
    6:"51e20fc421b71143",14:"9cc851a4f31319ab",
}


def categories(image):
    """Follow the 16 iterations and Y increments of C5:46C5 exactly."""
    reference=r.rom_bytes()
    for start,end in ((0x54444,0x54477),(0x546C5,0x54957),(0x5CBA8,0x5CC4E),(0x5F744,0x5F776),
                      (0x3E3800,0x3E39A5),(0x3E0F0D,0x3E0F0D+166*14)):
        check(image[start:end]==reference[start:end],f"Changed Skills data at {start:06X}")
    entries={}
    pos=0x3E3800
    for group in range(16):
        size=image[pos]
        for offset,skill in enumerate(image[pos+1:pos+1+size]):
            entries.setdefault(skill,(group,pos+offset+3-0x3E3800))
        pos+=size+2
    check(pos==0x3E39A6 and len(entries)==224,"Changed Skills scan bounds")
    check(set(range(15,166))-entries.keys()=={39,71,72,87,108,109,125,*range(143,150)},
          "Changed Skills misses")
    return entries


def glyphs(value):
    if value is None:
        return None,None
    tens,ones=divmod(value,10)
    return tens or None,ones


def packet(row,value):
    """Return the original two-cell BG queue and its final tilemap bytes."""
    import struct
    def pair(index):
        top=0x2002+4*index if index is not None else 0x2000
        return top,top+2 if index is not None else top
    a,b=map(pair,glyphs(value))
    return (struct.pack("<HB4H",0x4CED+row*64,2,*a,*b),
            struct.pack("<4H",a[0],b[0],a[1],b[1]))


def check_screen(path,values):
    from PIL import Image
    with Image.open(path) as shot:
        im=shot.convert("RGB")
    check(im.size==(512,448),"Unexpected Skills resolution")
    for j,value in enumerate(values):
        y=110+32*j
        for x,digit in zip((208,224),glyphs(value)):
            ink=bytes(c==(8,8,8) for c in im.crop((x,y,x+16,y+32)).getdata())
            check(r.sha(ink)[:16]==INK[digit],f"Wrong digit on {path.name}, row {j+1}, column {x}")


def expected(image):
    """Model the exact writer, lookup, formatting and queue order for these lists."""
    entries=categories(image)
    rows=[]
    pages={}
    for index,(key,page) in enumerate(PAGES.items()):
        first=13620+480*index
        rows.append(f"{first-10} page {key}")
        values=[]
        # $0608 still contains the icon X position after C5:445E.
        # Mesen reports the PC immediately following the store.
        scratch,previous,writer=144,0,0xC54460
        for j,k in enumerate(page):
            if k==255:
                values.append(None)
                continue
            tick=first+3+j//3
            def emit(pc,x,y,data=b""):
                row=f"{tick} {pc:06X} {j} {k} {scratch} {previous} {x:04X} {y:04X} {writer:06X}"
                rows.append(row+" "+data.hex().upper() if data else row)
            # Names stage in three-row batches. Y starts with the row count
            # and subsequently holds either the tile index or transfer size.
            pos=0xE2+40*j
            y=8 if not j else (pos-40 if j%3 else 1920)
            emit(0xC54839,j%3*640,y)
            if k in entries:
                x,y=entries[k]
                emit(0xC546F1,x,y)
                x=14*k
                emit(0xC54719,x,y)
                scratch=image[0x3E0F0D+x]&31
                writer=0xC54723
            else:
                x,y=0x10,0x1A6
                emit(0xC546EE,x,y)
            emit(0xC5483C,x,y)
            previous=scratch
            values.append(previous)
            scratch,writer=7+j*2,0xC5486E
            emit(0xC548CE,x,pos)
            # C5:F744 leaves the quotient in the same byte. The final INC
            # runs only when the quotient has its low bit set.
            scratch=previous//10
            writer=0xC5F76A if scratch&1 else 0xC5F75F
            emit(0xC548D1,x,54*(j%3+1),packet(j,previous)[0])
        rows.append(f"{first+116} screen {key} 0")
        pages[key]=values
    return rows,pages


def verify(root,image):
    digest=r.sha(image)
    check((root/"sha256.txt").read_text().strip()==digest,"Unexpected Skills trial")
    check((root/"trace.tsv").read_text().splitlines()[-1]==f"{LAST}\tdone\t0","Incomplete Skills replay")
    initial=(root/"initial.bin").read_bytes()
    check(r.sha(initial)=="4c71e8d3ce710ace0adc7359f4375a4207dd00296a300a9ba5154e1fc9f818ca" and
          initial[55:63]==bytes(NATURAL),"Changed natural Khalid loadout")
    rows,pages=expected(image)
    actual=[line.rstrip() for line in (root/"costs.tsv").read_text().splitlines()]
    check(len(actual)==len(rows)==282,"Missing Skills events")
    for i,(a,b) in enumerate(zip(actual,rows),1):
        check(a==b,f"Wrong Skills event on line {i}, expected {b}, got {a}")
    for key,values in pages.items():
        check((root/(key+".bin")).read_bytes()==initial[:55]+bytes(PAGES[key])+initial[63:],
              f"Changed Khalid record on {key}")
        tiles=b"".join(packet(j,value)[1] for j,value in enumerate(values))
        check((root/(key+".tiles")).read_bytes()==tiles,"Unexpected final cost tiles on "+key)
        check_screen(root/(key+".png"),values)
    return dict(sha256=digest,screens=len(pages),events=len(rows),rows=8*len(pages),
                lookups=sum(" C54839 " in line for line in rows),
                misses=sum(" C546EE " in line for line in rows),formatter_inputs=pages)


def gallery(root,target):
    from base64 import b64encode
    notes={
        "natural":("Ordinary Skills list","Khalid starts with Parry, Artful Slash and Sweep. Costs are 0, 2 and 0."),
        "forced":("The reported mark","The test forces Everfrost Crystal and Folk Song into the equipped list. "
                  "The number renderer receives 144 and 14 from temporary memory. Ignore both costs."),
        "swapped":("Reversed labels","The same mark and 14 stay in place after switching the two names."),
        "double":("Two-digit control","Golden Dragon and Monsoon Slash are listed techniques. They draw 12 and 10."),
        "single":("Two clean 4s","Cross Slash and Riptide replace 12 and 10. Both tens clear. "
                  "The three forced names at the bottom inherit zero from the preceding row. Ignore those costs."),
        "power":("Power Slash","Forcing Power Slash into the first row reproduces the mark."),
        "restored":("Original list restored","The original eight slot bytes produce a clean page again."),
    }
    html=['<!doctype html><meta charset="utf-8"><title>F06 · Skills costs</title>',
          '<style>body{background:#1b1923;color:#faf2e3;max-width:1048px;margin:24px auto;font:18px/1.5 system-ui}'
          'img{display:block;max-width:100%;image-rendering:pixelated}h2{margin-bottom:4px}'
          'p{margin-top:0}a{color:#ffa}section{padding:12px}</style>',
          '<h1>F06 · What the Skills list shows</h1>',
          '<p>The first screen uses regular controller input. Five diagnostic pages change equipped IDs in emulator '
          'memory only. The last screen restores Khalid’s original list. The game draws every digit itself.</p>']
    for key,(title,note) in notes.items():
        encoded=b64encode((root/(key+".png")).read_bytes()).decode()
        html.append(f'<section id="{key}"><h2>{title}</h2><p>{note}</p>'
                    f'<img width="1024" alt="{title}" src="data:image/png;base64,{encoded}"></section>')
    target.write_text("".join(html))
