"""Spear and bow skill names and help for the Summit menu."""
from contextlib import closing
import sqlite3
import struct

from . import batch, latin, regression as r, sfc, spell_list, spell_menu, tech_list
from .remaster import check

HELP = {
    111:"Hit with the butt of your spear.",
    112:"Thrust twice in a flash.",
    113:"Take careful aim|for a critical hit.",
    114:"Spin your spear to|counter a blow.",
    115:"Graze a foe's head|to confuse them.",
    116:"Charge headlong|for more power.",
    117:"Launch a snake|to poison a foe.",
    118:"Twist your spear|for extra power.",
    119:"Turn energy into|dragons and fire.",
    120:"Pierce a vital spot|to weaken a foe.",
    121:"Spin your spear|to hit all foes.",
    122:"Smash, stab and gouge|in three blows.",
    123:"Hurl your spear|to paralyze a foe.",
    130:"Pin a shadow|to paralyze a foe.",
    131:"Fire a volley at random.",
    132:"Graze a foe's head|to confuse them.",
    133:"Fire a homing shot.|Good vs. beasts.",
    134:"Loose a swift arrow|to hit first.",
    135:"Graze their eyes|to blind all foes.",
    136:"Fire a homing shot.|Strong vs. frogs.",
    137:"Fire a shockwave.|Strong vs. fliers.",
    138:"Fire a wild shot|to enrage a foe.",
    139:"Fire a charged arrow|to paralyze a foe.",
    140:"Land several shots|for heavy damage.",
    141:"Hit a shadow.|May kill instantly.",
    142:"Aim by instinct|to hit all foes.",
}
REPLACEMENTS = {0x2BF48D:"80c0b5108d6543015bde4cfdcd0d7873978f065b2edc38af70d72cc09a79e44c"}
TABLE = 0x226ECC
# FC:F279 is read during the 4C0 replay, despite the FF run.
# Use an equal-size slice of EF:DCB5 so the other placements remain stable.
AREAS = ((0x25FCDD,803),(0x26B240,448),(0x26B540,448),(0x17FE56,426),
         (0x26FB59,423),(0x28C86B,405),(0x2FDCB5,391),(0x2A2F7B,389),
         (0x2EFE80,384),(0x3D988E,370),(0x2A6C8F,369),(0x39D69D,355),
         (0x26AEA0,352),(0x2A71AA,342),(0x06A3B3,320),(0x17FCC0,320),
         (0x19B1C2,318),(0x18D84D,307),(0x2AFEEA,278),(0x18BEF0,272),
         (0x26FDF0,272),(0x3E3C65,268),(0x26FF0E,242),(0x3E92B3,238),
         (0x18CC1B,229),(0x24FF32,206),(0x3D7C32,206),
         (0x2A1A38,200),(0x3E9194,199),(0x28FF3D,195),(0x3700C0,192),
         (0x39E040,192),(0x38FF44,188))


def entries(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("""SELECT skill,name,archive_ja,archive_en,help_slot,help_offset FROM skill_review
                           WHERE skill BETWEEN 111 AND 146 AND skill!=129 ORDER BY skill""").fetchall()
    for k,ja,source,en,slot,off in rows:
        check(ja==source and en,"Changed name match")
        check(image[0x3E94C3+k]==(slot if slot is not None else 255),"Changed skill lookup")
        yield k,0x27C0+10*k,10,en
        if slot is None:
            continue
        start,end=struct.unpack_from("<HH",image,0x3D6000+slot*2)
        check(start+0x3D6200==off,"Changed skill help offset")
        parts=image[off:0x3D6200+end].split(b"\x50")
        lines=HELP[k].split("|")
        check(len(parts)==len(lines),"Missing skill help")
        for part,line in zip(parts,lines):
            yield k,off&65535,len(list(sfc.tokenize(part))),line
            off+=len(part)+1


def pack(image):
    # Store only the occupied 8-pixel strips, using the same format as Relay.
    items=[]
    for k,ptr,count,text in entries(image):
        points,width=latin.compose(text,batch.FONT)
        check(width<=count*16,f"Skill overflow {text}")
        strips=1+max(x-1 for x,y in points)//8
        height=max(y for x,y in points)
        check(11<=height<=14 and all(y for x,y in points),"Unexpected glyph height")
        mask=bytearray(strips*height)
        for x,y in points:
            mask[((x-1)//8)*height+y-1]|=128>>((x-1)%8)
        items.append((ptr,count,strips,height,bytes(mask)))
    areas={p:bytearray() for p,_ in AREAS}
    pointers={}
    # Reuse identical strips across help lines. With bank fragments this
    # small, place each remaining mask in the tightest available space.
    shared={}
    for ptr,count,strips,height,mask in sorted(items,key=lambda a:-len(a[4])):
        key=(strips,height,mask)
        if key in shared:
            pointers[ptr]=shared[key]
            continue
        choices=[(size-len(areas[start]),start) for start,size in AREAS
                 if size-len(areas[start])>=len(mask)]
        check(choices,"Skill data overflow")
        _,start=min(choices)
        pointers[ptr]=shared[key]=start+len(areas[start])+0xC00000
        areas[start].extend(mask)
    records=bytearray()
    for ptr,count,strips,height,_ in sorted(items):
        records.extend(struct.pack("<HB",ptr,count)+pointers[ptr].to_bytes(3,"little")+bytes((strips,height)))
    check(len(records)==672 and sum(ptr<0x6000 for ptr,*_ in items)==35,"Skill table dimensions")
    return [(TABLE,bytes(records)),*((pos,bytes(v)) for pos,v in areas.items() if v)]


def edits(image):
    from . import name_entry
    check(r.sha(image[0x3D2C16:0x3D2D7E])=="19dc4f270774f489df5fe3eee87bcae75909f7f45bcde34ff12ec1c872c2cdfe"
          and r.sha(image[0x3D685D:0x3D6B01])=="fec8918e6b8af506a59e590b6b645b5c3b62e1e557c8106e8ab103200911b35d",
          "Changed technique data")
    check(r.sha(image[0x2BF33D:0x2BF452])=="c09e19e90cb6c23b963db4fb0cf5d782dbd675c2ebf9aef87ffedcc086a629b7",
          "Changed mask renderer")
    base=bytearray(image[0x2BF48D:0x2BF4CD])
    check(r.sha(base)==REPLACEMENTS[0x2BF48D],"Changed Summit reader")
    base[:3]=bytes.fromhex("4c 74 07")
    code=name_entry.assemble("tech_next")
    check(len(code)<=140,"Skill lookup too large")
    spans=[(0x2B0774,code),*pack(image)]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied skill storage {pos:x}")
    return sorted([*spans,(0x2BF48D,bytes(base))])


def apply(image):
    out=bytearray(image)
    for p,data in edits(image):
        out[p:p+len(data)]=data
    crc=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,crc^65535,crc)
    return bytes(out)


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(spell_menu.capture,root/name,cart,script="tech_next.lua",last=15990)
              for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


PAGES = ((110,111,112,113,114,115,116,117),
         (118,119,120,121,122,123,124,125),
         (126,130,131,132,134,127,133,128),
         (135,138,140,139,141,136,137,142),
         (143,146,15,16,17,30,144,145))
OLDER = (15,17,30,110)


def fields(image):
    existing=tech_list.fields(image)
    result={k:existing[k] for k in (15,16,17,30,110)}
    for k,ptr,count,text in entries(image):
        result.setdefault(k,[]).append((ptr,count,text))
    return result


def expected(data):
    rows=[]
    calls=[]
    shots=[]

    def draw(k,index,offset):
        ptr,count,text=data[k][index]
        pc=0xC5D7A3 if index==0 else 0xC5DDA0
        calls.append((offset,count,text,int(k in OLDER)))
        rows.extend([f"{pc:06X} FD{ptr:04X} {count:02d} {offset:04X}",f"{pc+3:06X} {len(calls)}"])

    for group,page in enumerate(PAGES,1):
        rows.append(f"page {page[0]}")
        for j,k in enumerate(page):
            draw(k,0,(j%3)*640)
        for j,k in enumerate(page+page[:1]):
            rows.append(f"help {k:02X}")
            offset=0
            for line in range(1,len(data[k])):
                draw(k,line,offset)
                offset+=data[k][line][1]*64
            key=str(k) if j<8 else f"wrap{group}"
            rows.append(f"screen {key} {j%8} 26 26")
            shots.append((key,page,k))
    return rows,calls,shots


def verify_screen(a,b,data,key,page,selected):
    from PIL import ImageChops
    check(a.size==b.size==(512,448),"Wrong Skills resolution")
    diff=ImageChops.difference(a,b)

    def field(k,entry,x,y,colors):
        _,count,text=entry
        wanted={(x+h-(k not in OLDER),y+v*2+j) for h,v in latin.compose(text,batch.FONT)[0] for j in (0,1)}
        found={(h,v) for h in range(x,x+16*count) for v in range(y,y+32) if b.getpixel((h,v)) in colors}
        check(wanted==found,f"Changed {text} pixels in {key}")
        if k not in (*OLDER,16):
            diff.paste(0,(x,y,x+16*count,y+32))

    for i,k in enumerate(page):
        y=110+32*i
        original=a.crop((48,y,208,y+32))
        colors={c for _,c in original.getcolors(5120) if c in ((255,0,0),(8,8,8))}
        check(len(colors)==1,f"Unexpected name color for {k}")
        field(k,data[k][0],48,y,colors)
    for i,entry in enumerate(data[selected][1:]):
        field(selected,entry,272,350+32*i,{(8,8,8),(8,8,132)})
    # Khalid's walk cycle can advance by one pose during a list redraw.
    box=(40,22,88,88)
    if diff.crop(box).getbbox():
        poses={"587bea833be7ac9d","2987246f8683f57b","7f7f15286d56478b"}
        check(all(r.sha(im.crop(box).tobytes())[:16] in poses for im in (a,b)),f"Unknown pose on {key}")
        diff.paste(0,box)
    check(diff.getbbox() is None,f"Unexpected change outside skill text on {key}")


def verify(root,base,image):
    from PIL import Image
    check(apply(base)==image,"Expected the pair to differ by the technique list alone")
    data=fields(base)
    rows,calls,shots=expected(data)
    control,trial=root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Different technique ROM")
        check((folder/"trace.tsv").read_text().splitlines()[-1]=="15990\tdone\t0","Incomplete replay")
        actual=(folder/"skills.tsv").read_text().splitlines()
        check([row.split(" ",1)[1] for row in actual]==rows,"Changed skill lookup or cursor")
    check((control/"skills.tsv").read_bytes()==(trial/"skills.tsv").read_bytes(),"Changed skill timing")
    spell_list.verify_buffers(trial,calls)
    for key,page,k in shots:
        a,b=[(folder/f"{key}.bin").read_bytes() for folder in (control,trial)]
        check(a==b and len(a)==128 and a[0x37:0x3F]==bytes(page),f"Changed Khalid record on {key}")
        a,b=[Image.open(folder/f"{key}.png").convert("RGB") for folder in (control,trial)]
        verify_screen(a,b,data,key,page,k)
    return dict(pages=len(PAGES),techniques=len(data),new=35,help_lines=49,
                draws=len(calls),screens=len(shots),wraps=len(PAGES))


def gallery(root,target):
    from base64 import b64encode
    from html import escape
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        names=dict(db.execute("SELECT skill,archive_en FROM skill_review WHERE skill BETWEEN 15 AND 146"))
    html=['<!doctype html><meta charset=utf-8><title>Skills · spears and bows</title>',
          '<style>body{background:#211f27;color:#f3ead7;font:16px system-ui;max-width:1080px;margin:auto}'
          'img{width:49%;image-rendering:pixelated}a{color:#afddff} h2{padding-top:1em}</style>',
          '<h1>Spear and bow skills</h1><p>Control on the left and English names and help on the right. '
          'Each page gives Khalid eight techniques during the test. The playable game keeps his usual skills.</p>',
          '<p>Nine of the new names have no SFC description. Sweep and four sword skills also appear '
          'to check that the existing English text still draws correctly.</p>']
    for page in PAGES:
        html.append('<p>'+' · '.join(f'<a href="#s{k}">{escape(names[k])}</a>' for k in page)+'</p>')
    for page in PAGES:
        for k in page:
            title=escape(names[k])
            html.append(f'<h2 id="s{k}">{title} · SFC {k}</h2>')
            for side in ("control","trial"):
                data=b64encode((root/side/f"{k}.png").read_bytes()).decode()
                html.append(f'<img alt="{title} {side}" loading="lazy" src="data:image/png;base64,{data}">')
    target.write_text("".join(html))
