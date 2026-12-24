"""Spells for the six schools. Keep Atlas's Squall dispatch intact."""
import struct
import sqlite3
from contextlib import closing
from . import regression as r, latin, batch, sfc, name_entry, shop_prompts, spell_menu
from .remaster import check

HELP = """Hit one foe with a wind dart.
Put all foes to sleep.
Leaves block enemy attacks.
Thorns strike all foes|and stun them.
Drain a foe's HP.
Strike every foe|with a tornado.
Gain the power of a dragon|to boost all stats.
Slash a foe with air.
Raise an ally's speed.
Block fire and burn|foes that come near.
Hide an ally from foes.
Wake and hurt everyone.|Interrupt spells.
Shield the party from heat|and cold with fire.
Revive an ally once when HP runs out.
Hurl stones at foes.
Boost strength and stamina.
Split the ground to hit|and stun a row.
Raise defense but|turn to stone.
Restore an ally's HP.|At high levels, cure mental ailments.
Turn one foe into gold.
Strike a foe with gravity|and lower its speed.

Restore an ally's HP.|Later, cure sleep and paralysis.
Cure all ailments but|petrify.
Block attacks with water.
Mist lowers the|accuracy of all foes.
Shock all foes and|stop spells.
Give the party a|brief speed boost.
Sunlight hits all foes.|Strong vs. undead.
Heat hits all foes and|lowers their speed.
Hit one foe with light|and stun it.
Banish all foes to another dimension.
Solar wind hits all foes|and confuses them.
Heal HP and ailments|except petrification.
Create a mirage to|deflect attacks.
Hit a foe with darkness|to stop magic.
Raise speed|and magic defense.
Ice hits all foes|and may stun.
Heal an ally's HP.|Later, cure blindness.
Halve one foe's HP.
Raise charm to attract|the other sex.
Summon a shadow|to fight with you.""".splitlines()


def entries(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("""SELECT skill,name,archive_ja,archive_en,help_slot,help_offset FROM skill_review
                           WHERE skill BETWEEN 170 AND 211 ORDER BY skill""").fetchall()
    check(len(rows)==len(HELP)==42,"Missing spell data")
    for k,ja,source,en,slot,off in rows:
        if k==191:  # Atlas already handles Squall.
            continue
        check(ja==source and image[0x3E94C3+k]==slot==k-55,"Changed spell lookup")
        yield k,0x27C0+10*k,10,en
        start,end=struct.unpack_from("<HH",image,0x3D6000+slot*2)
        check(start+0x3D6200==off,"Changed help offset")
        parts=image[off:0x3D6200+end].split(b"\x50")
        lines=HELP[k-170].split("|")
        check(len(parts)==len(lines),"Missing spell help")
        for part,line in zip(parts,lines):
            yield k,off&65535,len(list(sfc.tokenize(part))),line
            off+=len(part)+1


AREAS = ((0x3DD930,0x3DE000),(0x3DF060,0x3DF800),(0x3D59E0,0x3D6000),
         (0x26DB50,0x26E400),(0x3999F0,0x39A000),(0x26E890,0x26EE00),
         (0x1890C0,0x189800),(0x2A04C0,0x2A1000),(0x2BF870,0x2C0000),
         (0x17FCC0,0x17FE00),(0x17FE60,0x180000))


def chunks(image):
    # Each 8-pixel vertical strip starts on line 1. The last used scanline
    # is shared across a field. The reader zeroes missing rows and strips.
    items=[]
    for k,ptr,count,text in entries(image):
        points,width=latin.compose(text,batch.FONT)
        check(width<=count*16,f"Spell overflow {text}")
        strips=1+max(x-1 for x,y in points)//8
        height=max(y for x,y in points)
        check(11<=height<=14 and all(y for x,y in points),"Unexpected glyph height")
        mask=bytearray(strips*height)
        for x,y in points:
            mask[((x-1)//8)*height+y-1]|=128>>((x-1)%8)
        items.append((ptr,count,strips,height,bytes(mask)))
    # Fit large labels first. A strip run must stay within a single bank.
    areas={p:bytearray() for p,_ in AREAS}
    pointers={}
    for ptr,count,strips,height,mask in sorted(items,key=lambda a:-len(a[4])):
        for start,end in AREAS:
            pos=start+len(areas[start])
            if pos+len(mask)<=end:
                pointers[ptr]=pos+0xC00000
                areas[start].extend(mask)
                break
        else:raise ValueError("Spell data overflow")
    # Keep the 41 name records before the 68 help records.
    records=bytearray()
    for ptr,count,strips,height,_ in sorted(items):
        records.extend(struct.pack("<HB",ptr,count)+pointers[ptr].to_bytes(3,"little")+bytes((strips,height)))
    code=name_entry.assemble("spell_list")
    check(len(code)<=512 and len(records)==872,"Spell code overflow")
    return [(0x2BF300,code),(0x2BF500,bytes(records)),
            *((pos,bytes(v)) for pos,v in areas.items() if v)]


def edits(image):
    check(r.sha(image[0x3d2e64:0x3d3008])=="a29c71587b0f752e50acf988316040a5e9d3fcc5fe7991d29c0cde80dd28c1b0"
          and r.sha(image[0x3d6c99:0x3d70a8])=="9562d1fd88d4228d5b9fa50d06daaa501b10d3c63f986c65d4753d2c0905088d",
          "Changed spell data")
    spans=chunks(image)
    hooks=((0x5d7a3,0x2945,0x2fdf),(0x5dda0,0x2993,0x2fee))
    for _,to,old in hooks:
        # JSL, BCC to the previous name/help handler on a miss, else RTS.
        spans.append((0x50000+to,bytes.fromhex("22 00 f3 eb 90 01 60 4c")+struct.pack("<H",old)))
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied storage {pos:x}")
    for pc,to,old in hooks:
        check(image[pc:pc+3]==struct.pack("<BH",32,old),"Changed spell hook")
        spans.append((pc,struct.pack("<BH",32,to)))
    return sorted(spans)


def apply(image):
    out=bytearray(image)
    for p,data in edits(image):out[p:p+len(data)]=data
    crc=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,crc^65535,crc)
    return bytes(out)


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(spell_menu.capture,root/name,cart,script="spell_list.lua",last=15840)
              for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


def fields(image):
    result={191:(spell_menu.NAME,spell_menu.HELP)}
    for skill,ptr,count,text in entries(image):
        result.setdefault(skill,[]).append((ptr,count,text))
    return result


def expected(data):
    """The six input pages visit every slot, then wrap back to slot 0."""
    rows=[]
    calls=[]
    shots=[]
    def draw(k,index,offset):
        ptr,count,text=data[k][index]
        pc=0xC5D7A3 if index==0 else 0xC5DDA0
        calls.append((offset,count,text,1 if k==191 else 0))
        rows.extend([f"{pc:06X} FD{ptr:04X} {count:02d} {offset:04X}",f"{pc+3:06X} {len(calls)}"])
    for school in range(6):
        first=170+school*7
        rows.append(f"school {first}")
        for j in range(7):
            draw(first+j,0,(j%3)*640)
        for j in range(8):
            k=first+j%7
            rows.append(f"help {k:02X}")
            offset=0
            for index in range(1,len(data[k])):
                draw(k,index,offset)
                offset+=data[k][index][1]*64
            shot=str(k) if j<7 else f"wrap{school}"
            rows.append(f"screen {shot} {j%7} 6 6")
            shots.append((shot,first,k))
    return rows,calls,shots


def verify_buffers(folder,calls):
    for i,(offset,count,text,align) in enumerate(calls,1):
        before,after=[(folder/f"{i}-{key}.bin").read_bytes() for key in ("before","after")]
        check(len(before)==len(after)==1920,"Wrong spell buffer size")
        target=bytearray(before)
        target[offset:offset+count*64:2]=shop_prompts.cell_data(text,count,align)
        check(target==after,f"Wrong buffer for {text} at draw {i}")


def verify_screen(a,b,data,shot,first,k):
    from PIL import ImageChops
    check(a.size==b.size==(512,448),"Wrong spell page resolution")
    diff=ImageChops.difference(a,b)
    def field(skill,entry,x,y,colors):
        _,count,text=entry
        wanted={(x+h-(skill!=191),y+v*2+j) for h,v in latin.compose(text,batch.FONT)[0] for j in (0,1)}
        found={(x1,y1) for x1 in range(x,x+16*count) for y1 in range(y,y+32)
               if b.getpixel((x1,y1)) in colors}
        check(wanted==found,f"Incorrect ink for {text} in {shot}")
        diff.paste(0,(x,y,x+16*count,y+32))
    for j in range(7):
        field(first+j,data[first+j][0],48,94+j*32,{(8,8,8)})
    for j,entry in enumerate(data[k][1:]):
        field(k,entry,272,350+32*j,{(8,8,8),(8,8,132)})
    portrait=(36,22,92,88)
    if diff.crop(portrait).getbbox():
        poses={"376590fe972acbe7","87790472417c7a0f","818e388265da828d"}
        check(all(r.sha(im.crop(portrait).tobytes())[:16] in poses for im in (a,b)),
              f"Unrecognized Thomas animation on {shot}")
        diff.paste(0,portrait)
    check(diff.getbbox() is None,f"Unrelated pixels changed on {shot}")


def verify(root,base,image):
    check(apply(base)==image,"Expected the pair to differ by spell list edits alone")
    return verify_pages(root,base,image)


def verify_pages(root,base,image):
    from PIL import Image
    data=fields(base)
    expected_rows,calls,shots=expected(data)
    control,trial=root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Different spell ROM")
        check((folder/"trace.tsv").read_text().splitlines()[-1]=="15840\tdone\t0","Incomplete replay")
        rows=(folder/"spells.tsv").read_text().splitlines()
        check([row.split(" ",1)[1] for row in rows]==expected_rows,"Changed school, spell or help selection")
    check((control/"spells.tsv").read_bytes()==(trial/"spells.tsv").read_bytes(),"Changed spell timing")
    verify_buffers(trial,calls)
    for shot,first,k in shots:
        a,b=[(folder/f"{shot}.bin").read_bytes() for folder in (control,trial)]
        check(a==b and len(a)==128 and a[0x3f:0x47]==bytes(range(first,first+7))+b"\xff"
              and a[0x2a:0x30]==bytes(6),f"Changed Thomas record on {shot}")
        a,b=[Image.open(folder/f"{shot}.png").convert("RGB") for folder in (control,trial)]
        verify_screen(a,b,data,shot,first,k)
    return dict(schools=6,spells=len(data),new=41,help_lines=len(list(entries(base)))-41,
                draws=len(calls),screens=len(shots),wraps=6)


def gallery(root,target):
    from base64 import b64encode
    from html import escape
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        names=dict(db.execute("SELECT skill,archive_en FROM skill_review WHERE skill BETWEEN 170 AND 211"))
    html=['<!doctype html><meta charset=utf-8><title>Spells · six schools</title>',
          '<style>body{background:#211f27;color:#f3ead7;font:16px system-ui;max-width:1080px;margin:auto}'
          'img{width:49%;image-rendering:pixelated}a{color:#afddff} h2{padding-top:1em}</style>',
          '<h1>Six schools of magic</h1><p>These are assisted menu checks. Thomas gets seven spells '
          'at a time for the replay. The playable patch does not grant any spells.</p>',
          '<p>Control at left, English trial at right. Squall was already translated in Atlas.</p>']
    for first in range(170,212,7):
        html.append('<p>'+' · '.join(f'<a href="#s{k}">{escape(names[k])}</a>' for k in range(first,first+7))+'</p>')
    for skill in range(170,212):
        title=escape(names[skill])
        html.append(f'<h2 id="s{skill}">{title} · SFC {skill}</h2>')
        for side in ("control","trial"):
            data=b64encode((root/side/f"{skill}.png").read_bytes()).decode()
            html.append(f'<img alt="{title} {side}" loading="lazy" src="data:image/png;base64,{data}">')
    target.write_text("".join(html))
