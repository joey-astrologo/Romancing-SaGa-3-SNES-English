"""Martial arts and ward names and help for the Ridge Skills menu."""
from contextlib import closing
import sqlite3
import struct

from . import batch, latin, regression as r, sfc, spell_list, spell_menu, tech_list, tech_next, vale_skills
from .remaster import check

HELP = {
    151:"Poke a foe in the eyes|to blind them.",
    152:"Gather energy|to restore your HP.",
    153:"Dodge an attack|and counter.",
    154:"Sweep a foe's legs|to trip and stun them.",
    155:"Spin a foe around|and hurl them away.",
    156:"Kick at lightning speed.",
    157:"Hit a vital spot.|Strong vs. blunt-resistant foes.",
    158:"Lift a foe and slam|them down headfirst.",
    159:"Slam a foe down|to stun them.",
    160:"Strike with life energy.|Strong vs. undead.",
    161:"Trap a foe in a mirror|and shatter it. May kill.",
    162:"Toss a foe in the air|and kick them as they fall.",
    163:"Draw all foes in|and strike them at once.",
    164:"Gather energy|for a powerful body slam.",
    165:"Rush in and unleash|a flurry of punches.",
}

REPLACEMENTS = {0x2B0774:"c1a1f1e677db80e5c5ae4bcd7cb2a0ef8ae6590a3e39b25aa170a9ed2f391b23"}
TABLE = 0x3DD930


def entries(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("""SELECT skill,name,archive_ja,archive_en,help_slot,help_offset FROM skill_review
                           WHERE skill BETWEEN 148 AND 165 OR skill IN (167,168)
                           OR skill BETWEEN 220 AND 248 ORDER BY skill""").fetchall()
    # The scanner starts help at record 49 and stops after record 78.
    check(len(rows)==49 and [row[0] for row in rows if row[4] is not None]==list(range(151,166))
          and sum(len(line.split("|")) for line in HELP.values())==29,"Changed skill table dimensions")
    for k,ja,source,en,slot,off in rows:
        if k==148:
            check(ja=="永久氷晶！！" and source=="永久氷晶" and en=="Everfrost Crystal","Changed ice crystal")
        elif k==159:
            check(ja=="逆ー本" and source=="逆一本" and en=="Reverse Slam","Changed Reverse Slam")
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


def hooks(image):
    from . import name_entry
    check(r.sha(image[0x3D2D88:0x3D2E5A])=="18e54b61881e05ecb55c42c7c92e16a20c57a6523f182a734165444de0c8e810"
          and r.sha(image[0x3D3058:0x3D317A])=="83f7bffc5d79a66226f9f7cfb6494c88fff7491aef7f5dd8b341f65b0c62e6a5"
          and r.sha(image[0x3D6B01:0x3D6C99])=="92fd0e2e9f6b83261c4b8aafbca7597c04cd14de7190bb45835a276b5114c259",
          "Changed technique data")
    base=bytearray(image[0x2B0774:0x2B07CF])
    check(r.sha(base)==REPLACEMENTS[0x2B0774],"Changed Ridge lookup")
    base[:3]=bytes.fromhex("4c 98 ff")
    code=name_entry.assemble("tech_final")
    check(len(code)<=104 and image[0x2BFF98:0x2BFF98+len(code)]==b"\xff"*len(code),"Occupied skill storage")
    return [(0x2B0774,bytes(base)),(0x2BFF98,code)]


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(spell_menu.capture,root/name,cart,script="tech_final.lua",last=16950)
              for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


PAGES = (tuple(range(148,156)),(156,157,159,158,160,161,162,163),
         (164,165,167,168,220,221,222,223),tuple(range(224,232)),
         tuple(range(232,240)),tuple(range(240,248)),(248,15,16,17,30,56,110,111))
OLDER = (15,17,30,56,110)
CONTROLS = (*OLDER,16,111)


def fields(image):
    existing=tech_next.fields(image)
    result={k:existing[k] for k in CONTROLS if k!=56}
    result[56]=tech_list.fields(image)[56]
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
        if k not in CONTROLS:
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
    check(vale_skills.apply(base)==image,"Expected the pair to differ by the technique list alone")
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
    return dict(pages=len(PAGES),techniques=len(data),new=49,help_lines=29,
                draws=len(calls),screens=len(shots),wraps=len(PAGES))


def gallery(root,target):
    from base64 import b64encode
    from html import escape
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        names=dict(db.execute("SELECT skill,archive_en FROM skill_review WHERE skill BETWEEN 15 AND 248"))
    html=['<!doctype html><meta charset=utf-8><title>Skills · martial arts and wards</title>',
          '<style>body{background:#211f27;color:#f3ead7;font:16px system-ui;max-width:1080px;margin:auto}'
          'img{width:49%;image-rendering:pixelated}a{color:#afddff} h2{padding-top:1em}'
          'p{line-height:1.5} nav{padding:0.5em 1em;background:#2f303d} h2:target{color:#afddff}</style>',
          '<h1>Martial arts and wards</h1><p>Control on the left and English names and help on the right. '
          'Each page gives Khalid eight techniques during the test. The playable game keeps his usual skills.</p>',
          '<p>The SFC supplies help for 15 martial arts. Ward slots have no help. Seven older skills appear '
          'to check that the existing English text still draws correctly. On both screens the forced '
          'Everfrost Crystal row has an extra mark beside 4 WP.</p><nav id="index">']
    for i,page in enumerate(PAGES,1):
        links=' · '.join(f'<a href="#s{k}">{escape(names[k])}</a>' for k in page)
        html.append(f'<p>Page {i} · {links}</p>')
    html.append('</nav>')
    for page in PAGES:
        for k in page:
            title=escape(names[k])
            group='Control' if k in CONTROLS else 'Ward' if k>=220 else 'Martial' if 150<=k<=165 else 'Special'
            html.append(f'<h2 id="s{k}">{title} · {group} · SFC {k}</h2>')
            if k not in CONTROLS:
                helptext=escape(HELP.get(k,'No SFC help text')).replace('|','<br>')
                html.append(f'<p>{helptext}</p>')
            for side in ("control","trial"):
                data=b64encode((root/side/f"{k}.png").read_bytes()).decode()
                html.append(f'<img alt="{title} {side}" loading="lazy" src="data:image/png;base64,{data}">')
            html.append('<p><a href="#index">Back to index</a></p>')
    target.write_text("".join(html))
