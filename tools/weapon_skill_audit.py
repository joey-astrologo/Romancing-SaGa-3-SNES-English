"""Test all usable weapon skill labels in the separate Inventory trial."""
from contextlib import closing
import sqlite3
import struct
from . import item_help_trial as helptext, regression as r, creation_cedar, shop_prompts
from .remaster import check

CART=r.WORK/"elm-banner/join/Inventory/test.sfc"
ROOT=r.WORK/"weapon-skill-audit"
PARENT="799401337d2bdb73ab25411c0abfd3bd0d388a3be027a534c24ec31b21e2dc91"


def weapons(image):
    stock=r.rom_bytes()
    for lo,hi in ((0x54957,0x5497d),(0x56b50,0x56c6a),(0x56c73,0x56cc9),(0x3e0020,0x3e0140)):
        check(stock[lo:hi]==image[lo:hi],"Changed weapon selection logic")
    result={}
    for i in range(8,80):
        skills=tuple(k for k in image[0x3e0002+4*i:0x3e0004+4*i] if k!=255)
        if skills:
            result[i]=skills
    check(len(result)==40 and sum(map(len,result.values()))==51
          and len({k for ids in result.values() for k in ids})==38,"Weapon count changed")
    return result


def flags(known):
    table=bytearray(19)
    for k in known:
        table[k//8]|=0x80>>(k%8)
    return bytes(table)


def pages(image):
    groups=weapons(image)
    all_known={k for ids in groups.values() for k in ids}
    paired=[i for i,ids in groups.items() if len(ids)==2][:8]
    for kind,n in (("gear",4),("bag",8)):
        for j in range(0,40,n):
            items=list(groups)[j:j+n]
            if kind=="gear" and (j//n)%2:
                items.reverse()  # cursor stays at slot 4 when re-entering gear
            yield kind,j//n,items,flags(all_known)
        if kind=="bag":
            for page,selected in enumerate((set(),{groups[i][1] for i in paired}),5):
                yield kind,page,paired,flags(selected)


def capture(root,side,image):
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    spec="".join(f"{kind} {j} {','.join(map(str,items))} {bits.hex()}\n"
                 for kind,j,items,bits in pages(image))
    plan=root/"pages.txt"
    check(not plan.exists() or plan.read_text()==spec,"Changed replay setup")
    plan.write_text(spec)
    creation_cedar.capture(root/side,image,2,driver="weapon_skill_audit.lua")

CODE=0x5b0000
HOOK=0x5a00cc


def records(image):
    """Pin SFC identity, archive row and original nine full pointer matches."""
    known={k for ids in helptext.WEAPONS.values() for k in ids}
    result={}
    groups=weapons(image)
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for k in sorted({k for ids in groups.values() for k in ids}):
            pointer=0x27c0+k*10
            raw,ja,source,en=db.execute("""SELECT s.raw,s.decoded,s.archive_ja,s.archive_en FROM slots s
                JOIN strings t ON t.id=s.slot+1 AND s.archive_en=t.en AND s.archive_ja=t.ja
                WHERE s.category='skills' AND t.category='skills' AND s.slot=?""",(k,)).fetchone()
            if k==89:
                # See the original glyph comparison in docs/tech-more.md.
                check((ja,source,en)==("<23F8>合抜き","居合い抜き","Quick Draw"),"Changed Quick Draw")
            else:
                check(ja==source,"Changed skill identity")
            check(en and image[0x3d0000+pointer:0x3d000a+pointer]==raw,"Changed skill bytes")
            index=0x5a3dc0+(pointer&255)
            found=struct.unpack_from("<H",image,index)[0]
            addr=struct.unpack_from("<H",image,index+0x100)[0]
            check(found==(pointer if k in known else 0) and (addr>0)==(k in known),"Unexpected old label")
            pixels=helptext.bold(en,int(k==30))
            check(min(x for x,y in pixels)>=0 and max(x for x,y in pixels)<160,"Label overflow")
            if found:
                check(image[0x5a0000+addr:0x5a0280+addr:2]==shop_prompts.cell_data(en,10,int(k==30)),
                      "Changed retained label")
            result[k]=dict(en=en,slot=k+1,ptr=pointer,existing=bool(found))
    return result


def edits(image):
    check(r.sha(image)==PARENT,"Expected private Inventory cartridge")
    check(image[0x56c6a:0x56c73]==bytes.fromhex("2290005ab003202dde") and
          image[HOOK:HOOK+7]==bytes.fromhex("fae220a9fd186b"),"Changed native fallback")
    check(image[CODE:CODE+0x5000]==image[0x1b0000:0x1b5000],"Used expansion mirror")
    code=helptext.name_entry.assemble("weapon_skill_audit")
    check(len(code)<=0x100,"Weapon extension overflow")
    data=bytearray(code.ljust(0x300,b"\0"))
    for row in records(image).values():
        if row["existing"]:
            continue
        ptr=row["ptr"]
        idx=ptr&255
        check(idx%2==0 and data[0x100+idx:0x102+idx]==bytes(2),"Ambiguous skill lookup")
        struct.pack_into("<H",data,0x100+idx,ptr)
        struct.pack_into("<H",data,0x200+idx,len(data))
        blob=bytearray(640)
        blob[::2]=shop_prompts.cell_data(row["en"],10,0)
        data.extend(blob)
    check(len(data)==0x300+29*640<=0x5000,"Unexpected number of additions")
    return [(HOOK,bytes.fromhex("5c00005b")),(CODE,bytes(data))]


def apply(image):
    out=bytearray(image)
    for p,data in edits(image):
        out[p:p+len(data)]=data
    total=sum(out)&65535
    for p in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",out,p,total^65535,total)
    check(r.sha(out)==TRIAL and sum(out)&65535==total,"Unexpected weapon skill trial")
    return bytes(out)


TRIAL="61525b1d5ea1cce7c3ae2bb04c3a57553cfc76d62f200531243e77ca9c9d5154"


def replay(root,image):
    patch=apply(image)
    capture(root,"control",image)
    capture(root,"trial",patch)


def schedule(image):
    yield "original","gear",52,None,8160
    for mode,page,items,bits in pages(image):
        start=8280+390*page if mode=="gear" else 12450+630*page
        order=items[::-1] if mode=="gear" and page%2 else items
        for j,k in enumerate(order):
            yield f"{mode}{page:02d}-{j+1}",mode,k,bits,start+90+60*j


def traces(path,digest):
    check((path/"image.sha256").read_text().strip()==digest and
          (path/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong cartridge or SRAM")
    log=r.read_trace(path)
    check(log[0]==(0,"sram","8192") and log[-1]==(16890,"done","16890"),"Truncated replay")
    screens={}
    events=[]
    for t,kind,val in log[1:-1]:
        if kind=="screen":
            screens[val]=(t,events)
            events=[]
        elif kind!="setup":
            events.append((t,kind,val))
    check(not events,"Unexpected trailing panel")
    return log,screens


def requested(group,table):
    return [k for k in group if table[k>>3]&(128>>(k&7))]


def verify(root,image):
    from PIL import ImageChops
    check(r.sha(image)==PARENT and r.sha(apply(image))==TRIAL,"Unexpected weapon trial")
    parents,children=root/"control",root/"trial"
    first,base=traces(parents,PARENT)
    second,trial=traces(children,TRIAL)
    check(second==[row for row in first if row[1]!="native"],"Changed panel timing, dispatch or state")
    expected=[(8280+390*i-30 if kind=="gear" else 12450+630*i-30,
               f"{kind} {','.join(map(str,ids))} {bits.hex()}") for kind,i,ids,bits in pages(image)]
    check([(t,x) for t,e,x in second if e=="setup"]==expected,"Unexpected seed schedule")
    shots=list(schedule(image))
    check(list(base)==list(trial)==[s[0] for s in shots],"Changed selection order")
    stock=r.rom_bytes()
    names=helptext.inventory_english.reviewed_names(stock)
    skills=records(image)
    groups=weapons(image)
    cases={}
    poses=0
    for key,mode,item,bits,frame in shots:
        t,observed=base[key]
        check(frame==t,"Changed capture time on "+key)
        original,edited=[(d/(key+".state")).read_bytes() for d in (parents,children)]
        check(original==edited and len(edited)==0x54f,"State changed on "+key)
        check(edited[0]==7 and
              ((item in edited[0x47:0x4b]) if mode=="gear" else (item in edited[0x32a:0x33a:2])),
              "Missing weapon on "+key)
        mastery=edited[0x50a:0x51d]
        check(bits is None or mastery==bits,"Wrong mastery table")
        pc="C56AA6" if mode=="gear" else "C56A9B"
        expected=[("item",f"{pc} {item}")]
        candidates=groups[item]
        selected=requested(candidates,mastery)
        offset=0
        check(edited[-1]==8+16*len(selected),"Changed HDMA height")
        for k in candidates:
            value=mastery[k//8]
            flag=value&(128>>(k%8))
            expected.extend([("test",f"{k} {value} {k}"),("flag",f"{k} {value} {flag}")])
            if flag:
                arg=f'{skills[k]["ptr"]:04X} 10 {offset}'
                expected.append(("label",arg))
                if not skills[k]["existing"]:
                    expected.append(("native",arg))
                offset+=640
        expected.append(("height",str(4-len(selected))))
        check([(e,x) for _,e,x in observed]==expected and observed[-1][0]<t,"Wrong weapon calls on "+key)
        before,after=[helptext.status_panel.screenshot(d,key) for d in (parents,children)]
        diff=ImageChops.difference(before,after)
        for i,k in enumerate(selected):
            row=skills[k]
            target=helptext.bold(row["en"],int(k==30))
            p=row["ptr"]+0x3d0000
            earlier=target if row["existing"] else helptext.original(stock,p,p+10)
            y=366+i*32
            check(helptext.pixels(before,320,y,160)==earlier,"Wrong earlier ink on "+key)
            check(helptext.pixels(after,320,y,160)==target,"Wrong English ink on "+key)
            if not row["existing"]:
                diff.paste(0,(320,y,480,y+32))
        box=(64,32,96,96) if mode=="bag" else (42,22,86,86)
        if diff.crop(box).getbbox():
            allowed=helptext.item_stats_check.PORTRAITS if mode=="bag" else {
                "1c4421b0c29856c2","1afaa27687a5e427","f0048350b2650100","46082ec982e9266a"}
            check(all(r.sha(p.crop(box).tobytes())[:16] in allowed for p in (before,after)),
                  "Unknown walking pose")
            diff.paste(0,box)
            poses+=1
        check(diff.getbbox() is None,f"Unrelated pixels on {key} at {diff.getbbox()}")
        cases[key]=dict(item=item,name=names[item],mode=mode,selected=selected,frame=t)
    for mode in ("gear","bag"):
        primary=[v for k,v in cases.items() if k.startswith(mode)][:40]
        check({v["item"]:tuple(v["selected"]) for v in primary}==groups,"Incomplete full mastery")
    check(len(cases)==97 and sum(len(v["selected"]) for v in cases.values())==111,"Wrong screen count")
    return dict(parent=PARENT,trial=TRIAL,cases=cases,skills=skills,poses=poses,
                events=len(second),native=len(first)-len(second))


def gallery(root,report):
    from html import escape
    import json
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Weapon skills after mastery</title>
<style>body{font:16px/1.45 system-ui;background:#161727;color:#eeecf8;max-width:1060px;margin:auto;
padding:20px}a{color:#9bd9eb}header{max-width:74ch}h1,h2,h3{color:#ffe5af}h2{margin-top:50px}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:5px 9px;border-bottom:1px solid #393b50}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;margin-top:6px}
div{display:grid;grid-template-columns:1fr 1fr;gap:16px}article{padding-top:14px}
small{color:#bcbcd1}nav{display:flex;gap:16px;flex-wrap:wrap}
@media(max-width:690px){div{display:block}figure{margin-bottom:12px}body{padding:8px;font-size:14px}}</style>
<header id="top"><small>ROMANCING SaGa 3 · MESEN · PRIVATE COMPARISON</small>
<h1>Weapon skills after mastery</h1>
<p>Forty weapon records can display 38 distinct skills. The earlier Inventory trial covered nine.
The new trial adds 29 with the exact Steam spelling. Choose a weapon below to compare both cartridges.</p>
<p>The first screen uses Katarina’s ordinary equipment. The other pairs use matching test equipment or
inventory stacks and mastery flags. The game performs each selection and draws the lettering.</p>
<nav><a href="#original">Opening</a><a href="#gear00-1">Equipment</a><a href="#bag00-1">Inventory</a>
<a href="#bag05-1">No mastery</a><a href="#bag06-1">Second skill alone</a>
<a href="report.json">Measurements</a></nav></header>
<h2>All 40 weapon records</h2><p>Each skill shows its decimal SFC ID. A plus indicates a newly translated name.</p>
<table><thead><tr><th>Item</th><th>Skill names</th><th>Open paired screens</th></tr></thead><tbody>''']
    full={}
    for key,case in list(report["cases"].items())[1:81]:
        full.setdefault(case["item"],{})[case["mode"]]=key
    for item,links in full.items():
        case=report["cases"][links["gear"]]
        skills=[]
        for k in case["selected"]:
            skill=report["skills"][k]
            marker="" if skill["existing"] else " +"
            skills.append(f'{k} {escape(skill["en"])}{marker}')
        html.append(f'<tr><td>{item} · {escape(case["name"])}</td><td>{" · ".join(skills)}</td>'
                    f'<td><a href="#{links["gear"]}">Equipment</a> / '
                    f'<a href="#{links["bag"]}">Inventory</a></td></tr>')
    html.append('</tbody></table>')
    sections={"original":"Original equipment","gear00-1":"Equipment with mastery",
              "bag00-1":"Inventory with mastery","bag05-1":"No skill flags",
              "bag06-1":"Second skill alone"}
    for key,case in report["cases"].items():
        html.append(f'<article id="{key}">')
        if key in sections:
            html.append(f'<h2>{sections[key]}</h2>')
        names=" · ".join(f'{escape(report["skills"][k]["en"])} (Steam {k+1})'
                         for k in case["selected"]) or "No visible skill"
        html.append(f'<h3>{case["item"]} · {escape(case["name"])} · {names}</h3><div>')
        for side,caption in (("control","Earlier Inventory trial"),("trial","Extended skill trial")):
            src=f"{side}/{key}.png"
            html.append(f'<figure><figcaption>{caption}</figcaption><a href="{src}">'
                        f'<img loading="lazy" alt="{caption} {key}" src="{src}"></a></figure>')
        html.append(f'</div><small>Frame {case["frame"]} · <a href="#top">Index</a></small></article>')
    (root/"index.html").write_text("\n".join(html)+"\n</html>\n")
    (root/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")


if __name__=="__main__":
    folder=ROOT/"paired"
    gallery(folder,verify(folder,CART.read_bytes()))
