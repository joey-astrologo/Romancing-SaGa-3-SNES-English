"""Reproduce a natural Faerie Stone and isolate its English reward on a trial copy."""
from contextlib import closing
import sqlite3
import struct

from . import battle_brook, name_entry, regression as r, rowan_expansion, spell_menu
from .remaster import check

HOOK=0x18de9b
CODE=0x452000
TILES=CODE+64


def lines():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        source,=db.execute("SELECT en FROM strings WHERE category='system' AND id=339").fetchone()
        name,unity=db.execute("SELECT archive_en,unity_en FROM slots WHERE category='items' AND slot=5").fetchone()
    check(name==unity=="Faerie Stone" and source=="You receive\n{I_NAME}!","Unexpected reward text")
    return source.replace("{I_NAME}",name).splitlines()


def apply(image):
    check(r.sha(image) in (rowan_expansion.EXPANDED,rowan_expansion.ALIGNED),"Expected Rowan expansion")
    first,second=[battle_brook.tiles(text,5,False) for text in lines()]
    code=name_entry.assemble("juniper_drop")
    check(len(code)<=64 and len(second)==352 and
          image[0x23f94c:0x23f9fc]+image[0x2ff84b:0x2ff8fb]==first and
          image[HOOK:HOOK+4]==bytes.fromhex("c9dbd04c"),"Wrong drop hook or assets")
    check(image[CODE:TILES+352]==image[CODE-4194304:TILES+352-4194304],"Occupied reward bank")
    cart=bytearray(image)
    cart[HOOK:HOOK+4]=bytes.fromhex("5c002045")
    cart[CODE:CODE+len(code)]=code
    cart[TILES:TILES+len(second)]=second
    checksum=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Drop checksum")
    return bytes(cart)


def capture(folder,image):
    spell_menu.capture(folder,image,script="juniper_drop.lua",last=13300)


def reward_pictures(folder):
    # The opening harness also samples an unrelated moving sprite before
    # the final attack. Compare the complete final attack and reward set.
    names={f"{t}.png" for t in range(12784,13137,8)}
    check({p.name for p in folder.glob("[0-9]*.png")}==names,"Missing reward images")
    return names


def verify_pair(control,trial):
    from PIL import Image, ImageChops
    from . import batch, latin
    changed=[]
    check(reward_pictures(control)==reward_pictures(trial),"Incomplete pair")
    for name in sorted(reward_pictures(trial)):
        with Image.open(control/name) as a, Image.open(trial/name) as b:
            check(a.size==b.size==(256,224),"Unexpected forest resolution")
            diff=ImageChops.difference(a.convert("RGB"),b.convert("RGB"))
            if diff.getbbox() is None:
                continue
            changed.append(name)
            diff.paste(0,(30,31,112,63))
            check(diff.getbbox() is None,"Changed pixels outside receipt")
            for y,text in zip((31,47),lines()):
                region=b.convert("RGB").crop((32,y,112,y+16))
                actual={(x,j) for j in range(16) for x in range(80)
                        if region.getpixel((x,j))==(222,222,222)}
                check(actual==latin.compose(text,batch.FONT)[0],"Changed receipt spelling or spacing")
    check(changed==["13024.png","13032.png","13040.png"],"Wrong item window duration")
    return changed


def read(folder,image):
    check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Wrong forest image")
    check(r.read_trace(folder)[-1]==(13300,"done","0"),"Incomplete forest replay")
    return (folder/"reward.tsv").read_text().splitlines()


def verify(root,parent):
    import json
    standard=parent[1]
    base=rowan_expansion.relocate(parent)[0]
    aligned=rowan_expansion.relocate(parent,align_miss=True)[0]
    updated=apply(base)
    controls=read(root/"control",base)
    ordinary=read(root/"standard",standard)
    check(len(ordinary)==277 and len(controls)==279,"Unexpected forest samples")
    check(ordinary==read(root/"aligned",aligned)==read(root/"aligned-drop",apply(aligned)),
          "Aligned rolls or party changed")
    check(controls==read(root/"trial",updated),"Reward code changed a roll or award")
    check("13010 C2E09C 034F 2500 0043 E9 0000 00FF 0300" in ordinary and
          "13010 C2E09C 0350 2500 0043 58 0000 00FF 0300" in controls and
          "13010 C2E0C4 0355 2080 0005 00 0000 0105 0300" in controls,
          "Unexpected native drop evidence")
    for name,when in (("standard",13108),("aligned",13108),("aligned-drop",13108),
                      ("control",13136),("trial",13136)):
        trace=r.read_trace(root/name)
        check([t for t,k,v in trace if k=="event" and v.startswith("804 ")]==[when],
              "Changed forest return")
    def panel(path):
        return (path/"panel.tsv").read_text().splitlines()
    expected=[f"{tick} {where} FD9A72 0604 0005 05 0105"
              for tick,where in [(13013,"C2CEE6"),(13014,"D8DE74"),(13014,"D8DE9B"),
                                 (13014,"D8DEEB"),(13014,"C2CEEA")]]
    check(panel(root/"control")==expected and panel(root/"trial")==expected[:3]+[
          "13014 452000 FD9A72 0604 0005 05 0105"]+expected[3:],"Wrong item draw")
    check(r.read_trace(root/"control")==r.read_trace(root/"trial"),"Changed drop route")
    changed=verify_pair(root/"control",root/"trial")
    checks={}
    for kind,item in (("fish",0xdb),("dragon",0xdc),("other",6)):
        left,right=root/kind/"control",root/kind/"trial"
        check(read(left,base)==read(right,updated) and r.read_trace(left)==r.read_trace(right),
              "Changed alternate receipt path")
        check(any(f"C2CEEA FD9A72 0604 0005 {item:02X} 01{item:02X}" in s for s in panel(right)),
              "Missing alternate award")
        files=reward_pictures(left)
        check(files==reward_pictures(right) and all((left/f).read_bytes()==(right/f).read_bytes()
              for f in (*files,"sprites_11072.bin","sprites_12752.bin")),"Changed alternate item pixels")
        checks[kind]=len(files)
    result=dict(sha256=r.sha(updated),aligned=r.sha(aligned),natural=changed,
                samples=len(ordinary),alternate=checks)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Faerie Stone · Forest victory</title>
<style>body{background:#122425;color:#fbf5df;max-width:1100px;margin:auto;padding:20px;font:17px/1.55 system-ui}
h1,h2{font:36px Georgia,serif}a,b{color:#ffcf79}figure{margin:0;flex:1}section{display:flex;gap:18px}
img{width:100%;image-rendering:pixelated;margin-top:8px}p{max-width:80ch}small{color:#90d2bf}
@media(max-width:650px){section{display:block}}</style>
<small>PRIVATE EXPERIMENT &nbsp; / &nbsp; JULIAN &nbsp; / &nbsp; SINON WOODLANDS</small>
<h1>One extra roll in the forest</h1>
<p>The same controller inputs returned Julian to the field 28 frames later in the first expanded trial.
The difference appeared during the game’s transfer to the sound processor. A battle update finished one
frame earlier, advancing the random sequence before the native item check.</p>''']
    def pair(title,items):
        page.append(f'<h2>{escape(title)}</h2><section>')
        for folder,label in items:
            page.append(f'<figure><figcaption>{escape(label)}</figcaption><img src="{folder}/13032.png" alt="{escape(label)}"></figure>')
        page.append('</section>')
    pair("Where the 28 frames went",[("standard","4 MiB · No item, roll index 034F"),("control","8 MiB · Slot 05, roll index 0350")])
    page.append('<p>Two extra instructions in the event lookup restore the timing on this replay. All 277 sampled records agree with the standard build. The game still determines every drop.</p>')
    pair("Same inputs after adjusting the lookup",[("standard","4 MiB · Field return at 13108"),("aligned","Adjusted 8 MiB · Field return at 13108")])
    page.append('<p>The earlier replay provides a natural test for the English receipt. Both sides below give Julian one Faerie Stone at frame 13010 and return to the field at 13136. The English version keeps the exact wording of system message 339.</p>')
    pair("Same item, different lettering",[("control","Original Japanese receipt"),("trial","Steam English in Bold")])
    page.append('<p>These tests are independent. The 4 MiB Rowan download is unchanged. <a href="results.json">Open verification data</a></p></html>')
    (root/"index.html").write_text("\n".join(page))
