"""Bold names and adapted help for sword, greatsword and axe Skills on Relay."""
from contextlib import closing
import sqlite3
import struct

from . import batch, latin, regression as r, sfc, spell_list, spell_menu, technique_help
from .remaster import check

HELP = {
    16: "Strike a foe and|stun them.",
    18: "Strike with a wild swing.",
    19: "Cut in a cross.|Strong vs. undead.",
    20: "Slash a foe for|heavy damage.",
    21: "Stab from behind.|May kill.",
    22: "Slash down and sweep|for two hits.",
    23: "Slash a foe rapidly.",
    24: "Strike several foes at once.",
    25: "Slice through space|to hit all foes.",
    26: "Strike first with three cuts.",
    27: "Hit one foe repeatedly.",
    28: "Strike through foes|in a row.",
    29: "A mighty blow.",
    40: "Paralyze with|a blunt blow.",
    41: "Strike with great force.",
    42: "Parry an attack|and counter.",
    43: "Swing overhead|for power.",
    44: "Charge and slash through a foe.",
    45: "A shockwave hits|a row of foes.",
    46: "Dodge with minimal|motion.",
    47: "Smash with a wide swing.",
    48: "Take a foe's weapon and counter.",
    49: "Strike twice with|a down and up cut.",
    50: "Close in and deliver|three elegant blows.",
    51: "Slash upward|for heavy damage.",
    57: "Strike a foe's head|to weaken them.",
    58: "Chop a foe. Strong|vs. plants.",
    59: "Boost strength and stamina.",
    60: "Ram a foe with your axe|to stun them.",
    61: "Charge and spin|for power.",
    62: "Spin with your axe|to hit all foes.",
    63: "Hurl an axe at every foe.",
    64: "Tear space open|to banish all foes.",
    65: "Cleave a foe. Strong|vs. plants.",
    66: "Leap up and hurl|a spinning axe.",
    67: "Spin and strike repeatedly.",
}


def entries(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("""SELECT skill,name,archive_ja,archive_en,help_slot,help_offset FROM skill_review
                           WHERE skill BETWEEN 15 AND 70 ORDER BY skill""").fetchall()
    for k,ja,source,en,slot,off in rows:
        # Four existing skills keep their handlers. ID 39 has no exact
        # remaster name match and its remaster description is blank.
        if k in (15,17,30,39,56):
            continue
        check(ja==source and en and image[0x3E94C3+k]==(slot if slot is not None else 255),"Changed skill lookup")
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


REPLACEMENTS = {0x2BF300:"8ecb026fa54ba951e4aefafb7ef8f763ad0008a3aba5168212c9fd42ea13cc97"}
TABLE = 0x2BF9D0
AREAS = ((0x19E394,3180),(0x19FAA2,1374),(0x2A4AD5,1323),(0x3E8C3A,1317),
         (0x26CB5F,1185),(0x26936F,1169),(0x3DAB74,1164),(0x3CE93D,1091),
         (0x10FBEA,1046),(0x3EFC60,928),(0x2BE4A4,883))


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
    for ptr,count,strips,height,mask in sorted(items,key=lambda a:-len(a[4])):
        for start,size in AREAS:
            pos=start+len(areas[start])
            if pos+len(mask)<=start+size:
                pointers[ptr]=pos+0xC00000
                areas[start].extend(mask)
                break
        else:
            raise ValueError("Skill data overflow")
    records=bytearray()
    for ptr,count,strips,height,_ in sorted(items):
        records.extend(struct.pack("<HB",ptr,count)+pointers[ptr].to_bytes(3,"little")+bytes((strips,height)))
    check(len(records)==880 and sum(ptr<0x6000 for ptr,*_ in items)==51,"Skill table dimensions")
    return [(TABLE,bytes(records)),*((pos,bytes(v)) for pos,v in areas.items() if v)]


def edits(image):
    from . import name_entry
    check(r.sha(image[0x3D2856:0x3D2A86])=="3470e79b122da69d26c30ee0473e479125fb152ebde46dcecfea286a359e4e9f"
          and r.sha(image[0x3D62B6:0x3D660D])=="24868866be12334d29e20ced246a57a27a8bed2bfb034548911bd2552a815d41",
          "Changed technique data")
    base=bytearray(image[0x2BF300:0x2BF452])
    check(r.sha(base)==REPLACEMENTS[0x2BF300],"Changed Relay reader")
    # Replace only the first pointer comparison inside the guarded span.
    # The new dispatcher repeats that comparison on the original path.
    base[14:17]=bytes.fromhex("4C 52 F4")
    code=name_entry.assemble("tech_list")
    check(len(code)<=174,"Skill lookup too large")
    spans=[(0x2BF452,code),*pack(image)]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied skill storage {pos:x}")
    return sorted([*spans,(0x2BF300,bytes(base))])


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
        jobs=[pool.submit(spell_menu.capture,root/name,cart,script="tech_list.lua",last=16950)
              for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


PAGES = tuple(tuple(range(k,k+8)) for k in (15,23,31,40,48,56))+(tuple(range(64,71))+(110,),)
OLDER = (15,17,30,56,110)


def fields(image):
    from . import tomahawk
    labels,helptext=technique_help.LABELS,technique_help.HELP
    result={15:[labels[0],helptext[0]],17:[labels[1],*helptext[1:3]],
            30:[labels[2]],110:[labels[3],*helptext[3:]],
            56:[(0x29F0,10,tomahawk.LABEL),(0x64E8,11,tomahawk.HELP[0]),(0x64F5,7,tomahawk.HELP[1])]}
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
        if k not in OLDER:
            diff.paste(0,(x,y,x+16*count,y+32))

    for i,k in enumerate(page):
        y=110+32*i
        original=a.crop((48,y,208,y+32))
        colors={c for _,c in original.getcolors(5120) if c in ((255,0,0),(8,8,8))}
        check(len(colors)==1,f"Unexpected name color for {k}")
        field(k,data[k][0],48,y,colors)
    for i,entry in enumerate(data[selected][1:]):
        field(selected,entry,272,350+32*i,{(8,8,8),(8,8,132)})
    if page[0]==31:
        # In the assisted all-weapon page, the control can retain part of
        # the previous row. Pin the trial to the independent redraw of
        # Siren Scream with Parry and Artful Slash in slots four and five.
        icon={35:("523d32ac6ae3834e","2c4a64546a8b630a"),
              36:("9aa8e915bd200ac6","f931ec9357e4f16b")}.get(
                  selected,("37eafdc4ee15c989","51d8185289e31c0d"))
        for box,(stale,clean) in (((0,272,48,302),icon),
                                  ((208,270,240,302),("5c5248013bf7df21","d637f5d352be29ae"))):
            check(r.sha(a.crop(box).tobytes())[:16] in (stale,clean)
                  and r.sha(b.crop(box).tobytes())[:16]==clean,"Wrong Siren Scream icon or cost")
            diff.paste(0,box)
    # Khalid's walk cycle can advance by one pose during a list redraw.
    box=(40,22,88,88)
    if diff.crop(box).getbbox():
        poses={"587bea833be7ac9d","2987246f8683f57b","7f7f15286d56478b"}
        check(all(r.sha(im.crop(box).tobytes())[:16] in poses for im in (a,b)),f"Unknown pose on {key}")
        diff.paste(0,box)
    check(diff.getbbox() is None,f"Unexpected change outside skill text on {key}")


def verify(root,base,image):
    check(apply(base)==image,"Expected the pair to differ by the technique list alone")
    return verify_pages(root,base,image)


def verify_pages(root,base,image):
    from PIL import Image
    data=fields(base)
    rows,calls,shots=expected(data)
    control,trial=root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Different technique ROM")
        check((folder/"trace.tsv").read_text().splitlines()[-1]=="16950\tdone\t0","Incomplete replay")
        actual=(folder/"skills.tsv").read_text().splitlines()
        check([row.split(" ",1)[1] for row in actual]==rows,"Changed skill lookup or cursor")
    check((control/"skills.tsv").read_bytes()==(trial/"skills.tsv").read_bytes(),"Changed skill timing")
    spell_list.verify_buffers(trial,calls)
    for key,page,k in shots:
        a,b=[(folder/f"{key}.bin").read_bytes() for folder in (control,trial)]
        check(a==b and len(a)==128 and a[0x37:0x3F]==bytes(page),f"Changed Khalid record on {key}")
        a,b=[Image.open(folder/f"{key}.png").convert("RGB") for folder in (control,trial)]
        verify_screen(a,b,data,key,page,k)
    return dict(pages=len(PAGES),techniques=len(data),new=51,help_lines=59,
                draws=len(calls),screens=len(shots),wraps=len(PAGES))


def gallery(root,target):
    from base64 import b64encode
    from html import escape
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        names=dict(db.execute("SELECT skill,archive_en FROM skill_review WHERE skill BETWEEN 15 AND 110"))
    html=['<!doctype html><meta charset=utf-8><title>Skills · three weapon groups</title>',
          '<style>body{background:#211f27;color:#f3ead7;font:16px system-ui;max-width:1080px;margin:auto}'
          'img{width:49%;image-rendering:pixelated}a{color:#afddff} h2{padding-top:1em}</style>',
          '<h1>Sword, greatsword and axe skills</h1><p>In this test Khalid gets eight techniques '
          'at a time. The playable patch leaves the equipped list unchanged.</p>',
          '<p>Control at left, English trial at right. Some weapon-specific skills have no SFC help. '
          'Sweep from the spear list is included as a control.</p>',
          '<p>On the third page the control retains the previous 9 WP cost in slot six. '
          'Siren Scream shows 4 WP in the trial and in an independent control redraw.</p>']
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
