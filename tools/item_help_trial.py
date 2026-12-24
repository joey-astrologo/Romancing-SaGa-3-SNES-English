"""Exact Steam inventory item help in the original number of rows, private trial."""
from contextlib import closing
from html import escape
import json
import sqlite3
import struct

from PIL import ImageChops

from . import batch,creation_cedar,inventory_check,inventory_english,item_stats_check,latin,name_entry
from . import regression as r,sfc,shop_prompts,status_panel
from .remaster import check

ROOT=r.WORK/"item-help"
JUNIPER="3614487cf55ff44a6c673fb4ab2b2f9fc9303bd0ca86d6efef356d6c853ef4bc"
PARENT="05774d11bb358ae16cfaf9e4e4ba8cb6a37f5ffd506234bcc150b148dc418208"
HOLD={8,9,164,182}
BREAKS={157:("Recovers party's","SP and MP."),163:("Creates a barrier","allowing safe rest."),
        183:("Can be used to","withdraw saved money.")}
HOOKS=((0x5dd91,"a54a850c","2200005a"),(0x5dda3,"c220a54a","2220005a"))
BASE=0x5a0000


def slot_for(image,k):
    check(0<=k<=254,"Not an item")
    if 8<=k<224:
        return None
    slot=image[0x3e95c3+k if k<8 else 0x3e9778+k-224]
    return slot if slot!=255 else None


def split(slot,text):
    if slot in HOLD:
        return ()
    parts=BREAKS.get(slot,tuple(text.split("\n")))
    check(" ".join(parts)==text.replace("\n"," "),"Changed Steam wording")
    return parts


def records(image):
    stock=r.rom_bytes()
    for p,n in ((0x3e95c3,8),(0x3e9778,32),(0x3d6000,372),(0x3d6200,0x1084)):
        check(image[p:p+n]==stock[p:p+n],"Changed original item help")
    names=inventory_english.reviewed_names(stock)
    result={}
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for k in range(255):
            slot=slot_for(image,k)
            if slot is None:
                continue
            name,unity,ja,en=db.execute("""SELECT s.archive_en,s.unity_en,h.ja,h.en
                FROM slots s JOIN strings h ON h.category='item_help' AND h.id=s.slot+1
                WHERE s.category='items' AND s.slot=?""",(k,)).fetchone()
            check(name==names[k]==unity and en and ja,"Unconfirmed item association")
            start,end=struct.unpack_from("<HH",image,0x3d6000+2*slot)
            p=0x3d6200+start
            raw=image[p:0x3d6200+end]
            address,expected,decoded=db.execute("""SELECT offset,raw,decoded FROM descriptions
                WHERE section='help' AND slot=?""",(slot,)).fetchone()
            check(address==p and raw==expected,"Stale native record")
            parts=split(slot,en)
            native=[]
            for run in raw.split(b"P"):
                native.append((p&65535,len(tuple(sfc.tokenize(run)))))
                p+=len(run)+1
            check(not parts or len(parts)==len(native),"Changed native row count")
            result[k]=dict(name=name,item_help=k+1,slot=slot,native=native,japanese=decoded,ja=ja,en=en,lines=parts)
    check(len(result)==30 and len({v["slot"] for v in result.values()})==18,"Unexpected item help count")
    return result


def pack(data):
    code=name_entry.assemble("item_help_trial")
    check(len(code)<0x100,"Item code exceeded reserved range")
    out=bytearray(0x500)
    out[:len(code)]=code
    entries={}
    for row in data.values():
        for (ptr,_),line in zip(row["native"],row["lines"]):
            if ptr in entries:
                check(entries[ptr]==line,"Conflicting shared row")
                continue
            idx=ptr-0x7000 if ptr>=0x7000 else ptr-0x6236+0x280
            check(0<=idx<0x300 and out[0x100+idx]==0,"Invalid item row index")
            key=4*(len(entries)+1)
            entries[ptr]=line
            out[0x100+idx]=key
            width=max(x for x,y in latin.compose(line,batch.FONT)[0])
            count=(width+15)//16
            check(1<=count<=13,"Row exceeds measured area")
            struct.pack_into("<HH",out,0x400+key,count,len(out))
            raw=shop_prompts.cell_data(line,count,0)
            data2=bytearray(2*len(raw))
            data2[::2]=raw
            out.extend(data2)
    check(len(entries)==20 and len(out)==10688,"Changed English masks")
    return out


def build(image):
    check(r.sha(image)==PARENT,"Expected the private menu trial")
    cart=bytearray(image)
    data=pack(records(image))
    check(image[BASE:BASE+0x3000]==image[BASE-0x400000:BASE-0x400000+0x3000],"Item mirror occupied")
    cart[BASE:BASE+len(data)]=data
    for pos,before,after in HOOKS:
        check(image[pos:pos+4]==bytes.fromhex(before),"Changed item hook")
        cart[pos:pos+4]=bytes.fromhex(after)
    total=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total and r.sha(cart)==PROSE,"Unexpected prose cartridge")
    return bytes(cart)


PROSE="2937f84c14f112f757220ddb17cda5a5c3993829ff5db7b07333896e8b85ff47"
DIRECT="28bace807077adca679904cd7f1cb6913f5c741b69f10316969ef290bba7d7c4"
WEAPONS={11:(30,),12:(30,),13:(14,),15:(14,),18:(14,),22:(30,),29:(55,),36:(13,),
         37:(13,),45:(92,),46:(85,92),52:(104,),76:(38,),77:(52,)}
SPOT={"equipped":52,"greatsword":20,"balm":0,"stone":5,
      **{f"case{i:03d}":(i if i<8 else (i+216)%255) for i in range(40)},
      **{f"case{i:03d}":k for i,k in enumerate((*WEAPONS,8,20),40)}}
ALL={"equipped":52,"replacement":13,"inventory":13,**{f"stack{i:03d}":i%255 for i in range(256)}}


def sources(image):
    """Only pair weapon skills where the selected ID occurs in the native weapon record."""
    weapons={}
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for item,ids in WEAPONS.items():
            p=0x3e0002+4*item
            weapons[item]=[]
            for skill in ids:
                text,raw=db.execute("""SELECT s.archive_en,s.raw FROM slots s JOIN strings h
                    ON h.category='skills' AND h.id=s.slot+1 WHERE s.category='skills' AND s.slot=?
                    AND s.decoded=s.archive_ja AND s.archive_en=h.en""",(skill,)).fetchone()
                ptr=0x3d27c0+10*skill
                check(text and raw==image[ptr:ptr+10] and skill in image[p:p+2],"Changed weapon skill")
                weapons[item].append(dict(skill=skill,steam=skill+1,text=text))
        other=db.execute("""SELECT s.slot,s.archive_en,h.id,h.en FROM slots s JOIN strings h
            ON s.slot=h.id-1 AND h.category='item_help' WHERE s.category='items'
            AND s.slot BETWEEN 8 AND 223 AND s.status='consistent' AND s.archive_en=s.unity_en
            AND h.en!='<BLANK>' ORDER BY s.slot""").fetchall()
        check(len(other)==150,"Unexpected secondary equipment sources")
    return weapons,[dict(item=k,name=name,item_help=i,en=text) for k,name,i,text in other]


def pixels(pic,left,top,width):
    # The blue channel alternates under the translucent panel.
    return {(x,y) for y in range(32) for x in range(width)
            if pic.getpixel((left+x,top+y))[:2]==(8,8)}


def bold(text,inset=0):
    return {(x-1+inset,y*2+j) for x,y in latin.compose(text,batch.FONT)[0] for j in (0,1)}


def original(rom,p,end):
    codes=[int.from_bytes(t,"big") for t in sfc.tokenize(rom[p:end].split(b"P")[0])]
    return inventory_check.ink(rom,codes)


def inspect(folder,image,*,full,english=False,skill=False,additional=None):
    digest=r.sha(image)
    check((folder/"image.sha256").read_text().strip()==digest and
          (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong item test image or SRAM")
    frames=ALL if full else SPOT
    rows=r.read_trace(folder)
    if full:
        item_stats_check.verify_trace(rows)
    else:
        check(rows[0]==(0,"sram","8192") and rows[-1]==(13390,"done","13390"),"Incomplete short route")
        check([(t,v) for t,k,v in rows if k=="stack"]==[
            (8700+690*(i//8),f"{item:02X} {i%8+1}") for i,item in enumerate(list(SPOT.values())[4:])],
            "Wrong assisted inventory")
    check([v for t,k,v in rows if k=="screen"]==list(frames),"Wrong item screenshots")
    rom=r.rom_bytes()
    data=records(image)
    weapons,_=sources(image)
    # Both native and direct trials reach the ten-cell setup before dispatch.
    call="C56C6A"
    seen={}
    current=None
    for t,event,value in rows:
        if event=="item":
            pc,src,n,offset,a,*rest=value.split()
            if pc in ("C56A9B","C56AA6"):
                current=dict(item=int(a,16)&255,mode=pc,start=t,draws=[],skills=[])
            elif pc=="C5DDA0":
                current["draws"].append((int(src,16),int(n,16),int(offset,16)))
            elif pc==call:
                current["skills"].append((int(src[-4:],16),int(n,16),int(offset,16)))
            elif pc in ("C56997","C569E5") and current:
                current["end"]=t
        if event!="screen":
            continue
        key=value
        item=frames[key]
        check(current and current["item"]==item and current["end"]<t,"Wrong item on "+key)
        mode="C56AA6" if key in ("equipped","greatsword","balm","stone","replacement") else "C56A9B"
        check(current["mode"]==mode,"Wrong item mode")
        observed=current
        seen[key]=dict(frame=t,item=item,start=current["start"],end=current["end"])
        current=None
        description=data.get(item)
        expected=[]
        pic=status_panel.screenshot(folder,key)
        if description:
            lines=description["lines"] if english else ()
            offset=0
            end=0x3d6200+struct.unpack_from("<H",rom,0x3d6002+description["slot"]*2)[0]
            fields=[(0xfd0000+p,n) for p,n in description["native"]]
            if additional and description["slot"] in additional:
                start,lines=additional[description["slot"]]
                fields=[(start+2*i,1) for i in range(len(lines))]
            for j,(ptr,count) in enumerate(fields):
                expected.append((ptr,count,offset))
                target=bold(lines[j]) if lines else original(rom,ptr-0xc00000,end)
                check(pixels(pic,272,334+32*j,208)==target,"Incorrect description on "+key)
                offset+=64*(1+max(x for x,y in target)//16 if lines else count)
        check(observed["draws"]==expected,"Wrong help readers on "+key)
        expected=[]
        for i,info in enumerate(weapons.get(item,[])):
            index=info["skill"]
            ptr=0x27c0+index*10
            expected.append((ptr,10,i*640))
            target=bold(info["text"],int(index==30)) if skill else original(rom,0x3d0000+ptr,0x3d000a+ptr)
            check(pixels(pic,320,366+32*i,160)==target,"Incorrect weapon technique on "+key)
        check(observed["skills"]==expected,"Wrong skill readers on "+key)
        check(len((folder/(key+".state")).read_bytes())==0x50f,"Incomplete menu state")
    return seen


def pairs(control,trial,old,new,items,*,skill,expanded=False):
    def events(folder):
        # The direct variant bypasses the original JSR after C5:6C6A.
        return [(tick,kind,value.split()[0]) for tick,kind,value in r.read_trace(folder)
                if not value.startswith("C56C70 ") and not (expanded and value.startswith("C5DDA"))]
    log=events(control)
    check(log==events(trial) and len(log)==(261 if expanded else 351),"Shifted item dispatch timing")
    out=dict(pairs=len(old),events=len(log),portraits=0)
    check(old.keys()==new.keys(),"Different selected items")
    for key,sample in old.items():
        item=sample["item"]
        expected=bytearray((control/(key+".state")).read_bytes())
        if expanded and item in items and items[item]["slot"] in HOLD:
            check(expected[-1]==8+16*(len(items[item]["native"])-1),"Unexpected original height")
            expected[-1]+=16
        check(expected==(trial/(key+".state")).read_bytes(),
              "Actor, inventory, RNG or HDMA state changed on "+key)
        other=new[key]
        check(all(sample[k]==other[k] for k in ("frame","start","item")),"Input or selection changed")
        check(other["end"]==sample["end"],"Shifted item display end")
        a,b=(status_panel.screenshot(d,key) for d in (control,trial))
        diff=ImageChops.difference(a,b)
        if items.get(item,{}).get("lines"):
            diff.paste((0,0,0),(272,334,480,334+32*len(items[item]["lines"])))
            if expanded and items[item]["slot"] in HOLD:
                # Only the blue tint of the native rounded border extends beyond the ink.
                n=len(items[item]["lines"])
                box=(264,294+32*n,482,332+32*n)
                hashes={2:"68fd9d0775d5766b03e6d70f0c3206b84c1d1c8ed6a3aef24f330fde316fcd94",
                        3:"4f27ff4885a84b253c878689889f1562c52cce67aa914572b423848104c5e435"}
                check(r.sha(diff.crop(box).tobytes())==hashes[n],"Unexpected expanded help border")
                diff.paste((0,0,0),box)
        if skill and item in WEAPONS:
            diff.paste((0,0,0),(320,366,480,366+32*len(WEAPONS[item])))
        box=(64,32,96,96) if key.startswith(("case","stack")) or key=="inventory" else (42,22,86,86)
        if diff.crop(box).getbbox():
            allowed=item_stats_check.PORTRAITS if box[0]==64 else {
                "1c4421b0c29856c2","1afaa27687a5e427","f0048350b2650100","46082ec982e9266a"}
            check(all(r.sha(p.crop(box).tobytes())[:16] in allowed for p in (a,b)),"Unknown portrait")
            diff.paste((0,0,0),box)
            out["portraits"]+=1
        if key=="replacement":
            box=(60,106,92,134)
            check(all(r.sha(p.crop(box).tobytes())[:16] in item_stats_check.HANDS for p in (a,b)),
                  "Unexpected picker cursor")
            diff.paste((0,0,0),box)
        check(diff.getbbox() is None,f"Unexpected differences on {key} at {diff.getbbox()}")
    return out


def direct(image):
    """Private direct-transfer alternative for the nine observed weapon skill IDs."""
    cart=bytearray(build(image))
    check(image[BASE:BASE+0x4000]==image[BASE-0x400000:BASE-0x400000+0x4000],
          "Weapon skill mirror occupied")
    check(image[0x56c6a:0x56c73]==bytes.fromhex("e220a9fd8577202dde"),"Unexpected weapon skill reader")
    code=name_entry.assemble("item_help_fast")
    check(len(code)<=0x70 and len(name_entry.assemble("item_help_trial"))<=0x90,"Overlapping helpers")
    cart[BASE+0x90:BASE+0x90+len(code)]=code
    cart[0x56c6a:0x56c73]=bytes.fromhex("2290005ab003202dde")
    cart[BASE+0x3dc0:BASE+0x3fc0]=bytes(512)
    masks={}
    for group in sources(image)[0].values():
        for row in group:
            k=row["skill"]
            ptr=0x27c0+10*k
            idx=ptr&255
            check(idx%2==0,"Unaligned skill")
            mask=bytes(shop_prompts.cell_data(row["text"],10,int(k==30)))
            if mask not in masks:
                start=0x29c0+len(masks)*640
                masks[mask]=start
                cart[BASE+start:BASE+start+640:2]=mask
                cart[BASE+start+1:BASE+start+640:2]=bytes(320)
            pos=BASE+0x3dc0+idx
            check(struct.unpack_from("<H",cart,pos)[0] in (0,ptr),"Ambiguous skill pointer")
            struct.pack_into("<H",cart,pos,ptr)
            struct.pack_into("<H",cart,pos+0x100,masks[mask])
    check(len(masks)==8,"Unexpected weapon skill count")
    total=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total and r.sha(cart)==DIRECT,"Unexpected weapon skill cartridge")
    return bytes(cart)


def replay(root,juniper,parent):
    """Cold boots, no writes outside the selected output directory."""
    check(r.sha(juniper)==JUNIPER and r.sha(parent)==PARENT,"Unexpected item cartridge")
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    for path,cart,mode in (("juniper",juniper,0),("plain",parent,2),("prose",build(parent),2),
                           ("direct",direct(parent),2),("fast-full",direct(parent),0)):
        creation_cedar.capture(root/path,cart,mode,driver="item_help_menu.lua")


def verify(root,juniper,parent):
    check(r.sha(juniper)==JUNIPER and r.sha(parent)==PARENT,"Unexpected item cartridge")
    prose=build(parent)
    fast=direct(parent)
    data=records(juniper)
    weapons,secondary=sources(juniper)
    images={}
    for path,cart,mode in (("juniper",juniper,0),("plain",parent,2),("prose",prose,2),
                           ("direct",fast,2),("fast-full",fast,0)):
        images[path]=inspect(root/path,cart,full=mode==0,english=cart in (prose,fast),skill=cart==fast)
    report=dict(source=JUNIPER,parent=PARENT,prose=PROSE,direct=DIRECT,items=data,
                weapon_skills=weapons,secondary=secondary,frames={k:len(v) for k,v in images.items()})
    for target in ("prose","direct"):
        report[target+"_comparison"]=pairs(root/"plain",root/target,images["plain"],images[target],
                                            data,skill=target=="direct")
    return report


def gallery(root,report):
    """Link unmodified emulator frames, separating assistance from the equipped route."""
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Item help · Juniper and private trial</title>
<style>
body{max-width:1080px;margin:auto;padding:2rem 1rem 5rem;background:#101b28;color:#eef2f7;font:17px/1.5 system-ui}
h1,h2{line-height:1.15;margin-bottom:.35em}h2{color:#f3c583;margin-top:2em}
p{max-width:76ch;color:#c5d1dd;margin:.5em 0 1em}a{color:#92d3ff}figure{margin:0}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}img{width:100%;image-rendering:pixelated}
figcaption{font-weight:600;margin:.4em 0}hr{border:0;border-top:1px solid #495a6b;margin:2rem 0}
@media(max-width:660px){section{grid-template-columns:1fr}}
</style>
<small>INVENTORY AND EQUIPMENT · MESEN</small><h1>What was still in Japanese?</h1>
<p>Juniper shows English names above Japanese descriptions for 30 items. On 14 weapons
in this loadout, a separate Japanese technique name follows the English Skill label.</p>
<p>The private trial fits 24 complete Steam descriptions in the original number of rows.
Six still need more room. Click any image for the full screenshot.
<a href="report.json">Open the source IDs and measurements</a>.</p>''']
    def row(title,detail,left,right,left_label="Juniper",right_label="English trial"):
        parts.append(f"<h2>{escape(title)}</h2><p>{escape(detail)}</p><section>")
        for path,label in ((left,left_label),(right,right_label)):
            check((root/path).exists(),"Missing item image")
            parts.append(f'<figure><figcaption>{escape(label)}</figcaption><a href="{path}"><img loading="lazy" src="{path}" alt="{escape(title)} · {escape(label)}"></a></figure>')
        parts.append("</section>")
    row("Balm in Katarina’s equipment","Steam item_help 1. This is Katarina’s starting loadout, before adding any test stacks.",
        "plain/balm.png","direct/balm.png","Expanded control")
    row("Quality Balm in the bag","Steam item_help 2. The second line uses 206 of the 208 measured pixels. Bag stacks are seeded for coverage.",
        "juniper/stack001.png","fast-full/stack001.png")
    row("Card","Steam item_help 245. The complete sentence wraps onto two lines.",
        "juniper/stack244.png","fast-full/stack244.png")
    row("Masquerade","The bottom Skill field uses the game’s own skill ID 104. Its Steam name is Alarm.",
        "juniper/equipped.png","fast-full/equipped.png")
    row("Staff of Vivacity","Two techniques share this weapon panel. The English trial keeps both rows.",
        "juniper/stack046.png","fast-full/stack046.png")
    row("Still in Japanese","Panacea needs more than two rows. Faerie Stone has only one row for two lines. The inventory heading also remains in Japanese.",
        "fast-full/stack003.png","fast-full/stack005.png","Panacea · trial","Faerie Stone · trial")
    parts.append('''<hr><p>These are private experiments. The screenshots establish the tested menus and loadout.
The other gear panels use generated attributes. The game does not request a prose description there.</p></html>''')
    (root/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    (root/"index.html").write_text("".join(parts))


if __name__=="__main__":
    image=(r.WORK/"juniper2/test.sfc").read_bytes()
    parent=(r.WORK/"elm-tests/trial.sfc").read_bytes()
    result=verify(ROOT,image,parent)
    gallery(ROOT,result)
    print(result["frames"],result["prose_comparison"],result["direct_comparison"])
