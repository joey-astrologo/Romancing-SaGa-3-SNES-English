"""Display English default actor labels in the party and equipment menus."""
import base64
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image
from . import name_entry, regression as r
from .remaster import check

NAMES=("Julian","Ellen","Sarah","Thomas","Khalid","Mikhail","Monika","Katarina")
TABLE=0x529A0
CODE=0x52A30
HOOKS=(0x5DA27,0x5DABA)
BASE="fe17eff2683472a4dc5dc26c909220768b09126271082730547e8942428af189"


def edits(image):
    code=name_entry.assemble("party_names")
    table=b"".join(name_entry.encode(name.ljust(8)) for name in NAMES)
    check(len(table)==64 and code[0x70:0x74]==bytes.fromhex("BF 00 F0 7E")
          and len(code)<=0xd0,"Party names overflow")
    check(image[0x52900:0x52905]==bytes.fromhex("08 DA 5A C2 20"),"Missing keyboard renderer")
    check(image[0x3D1480:0x3D14C0]==bytes.fromhex(
          "a6a982ae50505050 85abae5050505050 8ca8505050505050 95e5a08e50505050 "
          "9ba9e5d950505050 a18785aa50505050 a497875050505050 8791a99650505050"),"Changed actor data")
    for pos,data in ((TABLE,table),(CODE,code)):
        check(image[pos:pos+len(data)]==bytes([255])*len(data),"Occupied party names storage")
    check(all(image[pos:pos+3]==bytes.fromhex("20 80 28") for pos in HOOKS),"Changed party name calls")
    return [(TABLE,table),(CODE,code)]+[(pos,bytes.fromhex("20 A0 2A")) for pos in HOOKS]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    checksum=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,checksum^65535,checksum)
    return bytes(result)


def capture(folder,image,*,state=None,actor=None,name=None,member=None):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"party.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"party_names.lua"))
        script="opening.lua"
        if state is not None:
            env.update(RS_PARTY_STATE=str(state),RS_PARTY_ACTOR=str(actor),RS_PARTY_NAME=name.hex())
            script="party_names_case.lua"
            if member is not None:
                env["RS_PARTY_MEMBER"]=str(member)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=180",target,r.TEST/script],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=190,check=True)
        check(target.read_bytes()==image,"Changed party cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def defaults(image,actor):
    start=0x3D1480+8*actor
    return image[start:start+8]


def cases(image):
    from . import player_check
    return {
        **{f"lead-{i}":(i,defaults(image,i),None) for i in range(7)},
        **{f"member-{i}":((i+1)%8,defaults(image,(i+1)%8),i) for i in range(8)},
        "english":(7,name_entry.encode("Abcdefgh"),None),
        "wide":(7,name_entry.encode("WWWWWWWW"),None),
        "kana":(7,bytes.fromhex(player_check.KANA),None),
        "other":(7,defaults(image,0),None),
        "last-byte":(7,defaults(image,7)[:7]+b"\x51",None),
    }


CORES=("snes9x","bsnes","bsnes2014_accuracy")


def additional_runs(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    def run(job):
        side,key=job
        prefix=root/side
        cart=base if side=="control" else image
        if key in CORES:
            folder=prefix/key
            folder.mkdir()
            r.launch_core(folder,cart,key,r.fills()["FF"],"equipment")
            (folder/"image.sha256").write_text(r.sha(cart)+"\n")
        else:
            actor,name,member=cases(base)[key]
            capture(prefix/key,cart,state=prefix/"field.mss",actor=actor,name=name,member=member)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,[(s,k) for k in (*CORES,*cases(base)) for s in ("control","trial")]))


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(capture,(root/"control",root/"trial"),(base,image)))
    additional_runs(root,base,image)


def ink(text):
    from . import latin,batch
    result=set()
    for i,c in enumerate(text):
        points,w=latin.letter(c,batch.FONT)
        result.update((16*i+9-w+x*2+dx,y) for x,y in points for dx in (0,1))
    check(all(0<=x<128 and 0<=y<16 for x,y in result),"Name exceeds eight cells")
    return result


def tiles(text):
    """Native high-resolution destination in 7E:2B28, including blank padding."""
    result=bytearray(512)
    for x,y in ink(text):
        pos=64*(x//16)+32*(y//8)+16*((x%16)//8)+2*(y%8)
        result[pos]|=128>>(x%8)
    return bytes(result)


def frame(path,size):
    with Image.open(path) as im:
        check(im.size==size,"Changed menu resolution")
        return im.convert("RGB")


def core_check(a,b,key):
    import json
    from PIL import ImageChops
    report=json.loads((b/"core.json").read_text())
    check(report==json.loads((a/"core.json").read_text()) and report["frames"]==8160 and
          report["route"]=="equipment" and report["captures"]=={"8160":"equipped"},"Changed gear route")
    old,new=(frame(folder/"equipped.png",(512,224)) for folder in (a,b))
    expected=ink("Katarina")
    actual=set()
    for y in range(16):
        prev=False
        for x in range(128):
            rgb=new.getpixel((112+x,15+y))
            if key=="bsnes":
                # bsnes blends adjacent columns over three background tones.
                if rgb in ((75,75,56),(75,66,38),(87,87,75)):
                    prev=not prev
                else:
                    check((rgb==(2,2,2))==prev,"Wrong blended name edge")
            else:
                prev=rgb==(8,8,8)
            if prev:
                actual.add((x,y))
    check(actual==expected,f"Changed Katarina in {key}")
    diff=ImageChops.difference(old,new)
    diff.paste((0,0,0),(112,15,240,31))
    check(diff.getbbox() is None,"Changed core equipment pixels outside name")


def verify_case(a,b,case,data):
    from PIL import ImageChops
    actor,name,member=data
    control,trial=r.read_trace(a),r.read_trace(b)
    check(trial[-1]==control[-1]==(8560,"done","8560"),"Incomplete party replay")
    if case:
        fixture=f"{actor:02X} {name.hex()} {member if member is not None else '-'}"
        check(trial[0]==(7800,"fixture",fixture),"Changed assisted party input")
    else:
        check(trial[0]==(0,"sram","8192") and [v for _,k,v in trial if k=="scene"]==
              ["800","840","841","401","842","B48","B3A"],"Wrong native Katarina route")
    def events(rows):
        return [(t,k,v.rsplit(" ",1)[0] if k=="header" else v)
                for t,k,v in rows if k!="tiles"]
    check(events(control)==events(trial),"Changed actor menu timeline or pointers")
    shots=[(7960,"party"),(8050,"selected"),(8150,"equipment"),(8250,"replacement"),(8550,"back")]
    saved=f"{actor:02X} {1+(member is not None):02X} {name.hex().upper()}"
    expected=[(t,s+" "+saved) for t,s in shots]
    if not case:
        expected.insert(0,(7800,"field "+saved))
    check([(t,v) for t,k,v in trial if k=="screen"]==expected,"Changed name or actor bytes")
    lead=NAMES[actor]
    if case in ("english","wide"):
        lead="Abcdefgh" if case=="english" else "WWWWWWWW"
    if case in ("kana","other","last-byte"):
        lead=None
    roster=[(0,actor,"7EF300",lead)]
    if member is not None:
        roster.append((128,member,f"FD{0x1480+8*member:04X}",NAMES[member]))
    draws=roster+[roster[-1]]*2
    headers=[v.split() for t,k,v in trial if k=="header"]
    after=[bytes.fromhex(v)for t,k,v in trial if k=="tiles"]
    before=[bytes.fromhex(v)for t,k,v in control if k=="tiles"]
    check(len(headers)==2*len(draws) and len(draws)==len(before)==len(after),"Wrong number of header draws")
    for i,(x,who,ptr,text) in enumerate(draws):
        entry,exit=headers[2*i:2*i+2]
        call,ret=("C5DA27","C5DA2A") if i<len(roster) else ("C5DABA","C5DABD")
        offset=i*512 if i<len(roster) else 0
        check(entry[:6]==[call,f"{x:04X}",f"{who:02X}",ptr,"0008",f"{offset:04X}"] and
              exit[:7]==[ret,*entry[1:4],f"{offset+512:04X}",*entry[5:7]]
              and all((int(row[-1],16)&0x30)==0 for row in (entry,exit)),"Wrong actor or draw state")
        check(after[i]==(tiles(text) if text else before[i]),f"Wrong staging for {case} / {i}")
        if case in ("english","wide"):
            check(before[i]==after[i],"Changed custom English name")
    for _,shot in shots:
        old,new=(frame(folder/(shot+".png"),(512,448)) for folder in (a,b))
        diff=ImageChops.difference(old,new)
        gear=shot in ("equipment","replacement")
        for row,(_,_,_,text) in enumerate(roster[-1:] if gear else roster):
            top=30 if gear else 46+64*row
            if text:
                actual={(x,y) for x in range(128) for y in range(32)
                        if new.getpixel((112+x,top+y))==(8,8,8)}
                check(actual=={(x,y*2+d) for x,y in ink(text) for d in (0,1)},
                      f"Wrong {case} name in {shot} row {row}")
                diff.paste((0,0,0),(112,top,240,top+32))
        # Animated portraits and the pulsing glove can differ by a frame.
        if gear:
            diff.paste((0,0,0),(40,20,88,88))
            diff.paste((0,0,0),(60,104,104,136))
        else:
            diff.paste((0,0,0),(0,28,102,166))
            diff.paste((0,0,0),(256,50,288,84))
        check(diff.getbbox() is None,f"Changed pixels outside names in {case} {shot}: {diff.getbbox()}")
    return len(draws)


def verify(root,base,image):
    control,trial=root/"control",root/"trial"
    check(all(base[pos:pos+3]==bytes.fromhex("20 80 28") and image[pos:pos+3]==bytes.fromhex("20 A0 2A")
              for pos in HOOKS),"Wrong party control")
    for start,end in ((0x595D4,0x595D7),(name_entry.GRID,name_entry.GRID+198),
                      (name_entry.DATA,name_entry.DATA+162),(0x3D1480,0x3D14C0)):
        check(base[start:end]==image[start:end],"Changed profile, keyboard or source names")
    inputs={"":(7,defaults(base,7),None),**cases(base)}
    for folder,cart in ((control,base),(trial,image)):
        digest=r.sha(cart)
        for sub in (*CORES,*inputs):
            check((folder/sub/"image.sha256").read_text().strip()==digest,"Changed party image")
    for key in CORES:
        core_check(control/key,trial/key,key)
    draws=sum(verify_case(control/key,trial/key,key,data) for key,data in inputs.items())
    return dict(menu_pairs=len(inputs),draws=draws,cores=len(CORES),names=list(NAMES))


def gallery(root):
    html=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Default party names</title>
<style>body{background:#10191e;color:#eef4ee;font:17px/1.45 system-ui;max-width:1024px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}h2{font-size:1.2em}img{width:100%;image-rendering:pixelated;display:block}
small,figcaption{color:#b9d6ca}figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figcaption{padding-bottom:.4em}@media(max-width:560px){section{grid-template-columns:1fr}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · PARTY AND EQUIPMENT</small><h1>Default party names in English</h1>
<p>Katarina fills all eight cells. These first two pairs follow her ordinary opening route.
The game still stores the original Japanese bytes.</p>"""]
    def pair(title,left,right):
        html.append(f"<h2>{title}</h2><section>")
        for file,label in (left,right):
            data=base64.b64encode((root/(file+".png")).read_bytes()).decode()
            html.append(f'<figure><figcaption>{label}</figcaption><img alt="{title} · {label}" '
                        f'src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")
    for shot in ("party","equipment"):
        pair(shot.title(),("control/"+shot,"Previous name renderer"),("trial/"+shot,"English default"))
    html.append("""<p>The remaining screens use a test checkpoint. Actor IDs and names change while the
portrait, equipment and stats come from Katarina. The second row checks the game’s companion lookup.</p>""")
    for i in (0,2,4,6):
        pair(NAMES[i+1]+" and "+NAMES[i],(f"trial/member-{i}/party","Party list"),
             (f"trial/member-{i}/equipment",NAMES[i]+" selected"))
    pair("Custom names",("trial/english/party","English · Abcdefgh"),("trial/kana/party","Japanese · あいう"))
    pair("An exact match also requires the right actor",("trial/lead-0/party","Julian’s default name"),
         ("trial/other/party","The same Japanese bytes on Katarina"))
    html.append("</body></html>")
    (r.WORK/"party-names.html").write_text("\n".join(html),encoding="utf-8")


def main():
    from . import player_names
    _,base,*_=player_names.build()
    check(r.sha(base)==BASE,"Expected Names preview")
    image=apply(base)
    root=Path(tempfile.mkdtemp(dir=r.WORK,prefix="party-names-"))
    print(root,flush=True)
    replay(root,base,image)
    print(verify(root,base,image))
    gallery(root)


if __name__=="__main__":
    main()
