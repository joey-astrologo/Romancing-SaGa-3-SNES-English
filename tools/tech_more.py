"""Club and shortsword skills and Power Slash on Harbor."""
from contextlib import closing
import sqlite3
import struct

from . import batch, latin, regression as r, sfc, spell_list, spell_menu, tech_list
from .remaster import check

HELP = {
    73:"Strike a foe's head to induce sleep.",
    74:"Take a huge backswing|for a crushing blow.",
    75:"Parry a charging foe|and counter.",
    76:"Strike a foe twice,|up, down.",
    77:"Hit a foe's arm|to weaken them.",
    78:"Shake the ground to hit|and stun all foes.",
    79:"Strike the air to send a shockwave.",
    80:"Hit hard.|Strong vs. ghosts.",
    81:"Strike a vital spot|to slow a foe.",
    82:"Trigger a quake|that hits all foes.",
    83:"Break through armor|to lower defense.",
    93:"Fake a thrust|to stun a foe.",
    94:"Strike with tremendous speed.",
    95:"Hypnotize and paralyze a foe.",
    96:"Hypnotize and confuse a foe.",
    97:"Strike with a shockwave.|Strong vs. frogs.",
    98:"Thrust with speed|to strike first.",
    99:"Dodge a blow|and counter with a thrust.",
    100:"Drill into a foe.|Strong against women.",
    101:"Pierce vital points.|Strong vs. undead.",
    102:"Thrust at all foes|to stop magic.",
    103:"Pierce a heart.|May kill instantly.",
}

REPLACEMENTS = {0x2BF452:"a0734ebf7aa0561f33d5c76edbd48df0003268d2f1cc33acfc6bc2bc1492a34a"}
TABLE = 0x2BFD40
AREAS = ((0x39ECC0,832),(0x01D108,760),(0x13FD19,743),(0x3AB731,703),
         (0x18F17A,646),(0x29FD84,636),(0x3DFDB5,587),(0x2A7DB7,585),
         (0x18EBBC,580),(0x3DBDD0,560),(0x0666C0,559),(0x27FDE0,544),
         (0x01FE00,512),(0x2ABE17,489),(0x188A29,471),(0x03FE34,460),
         (0x3D9637,457),(0x26B240,448),(0x26B540,448),(0x17FE56,426))


def entries(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("""SELECT skill,name,archive_ja,archive_en,help_slot,help_offset FROM skill_review
                           WHERE skill=39 OR skill BETWEEN 73 AND 107 ORDER BY skill""").fetchall()
    for k,ja,source,en,slot,off in rows:
        if k==39:
            check(ja=="きょうりょくけんげき" and source=="（強力剣撃）" and en=="(Power Slash)","Changed kana")
        elif k==87:
            check(image[0x3D2B26:0x3D2B30]==image[0x3D2BDA:0x3D2BE4] and ja==rows[-3][1],"Changed duplicate")
            en=rows[-3][3]
        elif k==89:
            check(ja=="<23F8>合抜き" and source=="居合い抜き" and en=="Quick Draw","Changed Quick Draw")
        else:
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
    check(len(records)==600 and sum(ptr<0x6000 for ptr,*_ in items)==36,"Skill table dimensions")
    return [(TABLE,bytes(records)),*((pos,bytes(v)) for pos,v in areas.items() if v)]



def edits(image):
    from . import name_entry
    check(r.sha(image[0x3D2946:0x3D2950])=="0d6f60b466c9b5c7e506402d548d72683861cd557ae94e6f218b498c3d970a96"
          and r.sha(image[0x3D2A9A:0x3D2BF8])=="b087220dc623babb4fcb22b711c5c61654f61619b38454f490b5423fcdf179b0"
          and r.sha(image[0x3D660D:0x3D6843])=="eedf2c70aa1ff056b6d01fb0858f3bdf514c043becaf58e92296f66c357b8009",
          "Changed technique data")
    base=bytearray(image[0x2BF452:0x2BF48D])
    check(r.sha(base)==REPLACEMENTS[0x2BF452],"Changed Harbor reader")
    base[:3]=bytes.fromhex("4c 8d f4")
    code=name_entry.assemble("tech_more")
    check(len(code)<=115,"Skill lookup too large")
    spans=[(0x2BF48D,code),*pack(image)]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied skill storage {pos:x}")
    return sorted([*spans,(0x2BF452,bytes(base))])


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
        jobs=[pool.submit(spell_menu.capture,root/name,cart,script="tech_more.lua",last=15990)
              for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


PAGES = ((39,73,74,75,76,77,78,79),(80,81,82,83,84,85,86,87),(88,89,93,94,92,95,90,91),
         (96,97,98,99,100,101,102,103),(104,105,106,107,15,16,17,110))
OLDER = (15,17,110)


def fields(image):
    existing=tech_list.fields(image)
    result={k:existing[k] for k in (15,16,17,110)}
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
    if page[0]==104:
        # Slot three can retain the previous icon and cost on the control.
        # Require the Medicate redraw from a separate control page with
        # Parry and Artful Slash first, including its cursor overlap.
        icon={105:("1a363ccc260ca58b","c4520281f2e1e465"),
              106:("1f81a52c592536a3","fc2a2de022595124")}.get(
                  selected,("218588f2cb2ea9b7","8d6818138b1cd862"))
        for box,(stale,clean) in (((0,176,48,206),icon),
                                  ((208,174,240,206),("e7f6418241916af3","6e758ee000d2c25d"))):
            check(r.sha(a.crop(box).tobytes())[:16] in (stale,clean)
                  and r.sha(b.crop(box).tobytes())[:16]==clean,"Wrong Medicate icon or cost")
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
    return dict(pages=len(PAGES),techniques=len(data),new=36,help_lines=39,
                draws=len(calls),screens=len(shots),wraps=len(PAGES))


def gallery(root,target):
    from base64 import b64encode
    from html import escape
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        names=dict(db.execute("SELECT skill,archive_en FROM skill_review WHERE skill BETWEEN 15 AND 110"))
    names[87]=names[105]
    html=['<!doctype html><meta charset=utf-8><title>Skills · clubs and shortswords</title>',
          '<style>body{background:#211f27;color:#f3ead7;font:16px system-ui;max-width:1080px;margin:auto}'
          'img{width:49%;image-rendering:pixelated}a{color:#afddff} h2{padding-top:1em}</style>',
          '<h1>Club and shortsword skills plus Power Slash</h1><p>In this test Khalid gets eight techniques '
          'at a time. The playable patch leaves the equipped list unchanged.</p>',
          '<p>Control at left, English trial at right. Some weapon-specific skills have no SFC help. '
          'Sweep from the spear list is included as a control.</p>',
          '<p>The extra mark before 4 WP on Power Slash '
          'appears on both versions of the assisted page. On the last page the original can '
          'retain a 5 WP cost from the preceding page. A separate redraw confirmed the icon '
          'and 2 WP for Medicate in the English trial.</p>']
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
