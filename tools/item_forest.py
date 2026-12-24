"""Serial Snes9x replays of Julian using all eight combat items in the forest."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zlib

from . import core_boot as core, help_packet as packet, item_attack, regression as r
from .remaster import check

ROOT=r.WORK/"item-forest"
BASE="9b420b13395df18a22d740002d188e17ed04c1bcfa7cd726f7361b723929e656"
SHA="caca82367123013bfcc97a8cfd045600b84281b7aaf52b1159869ac645a63801"
# Observations on the control: combat slot clears, field slot clears, B44 resumes.
EVENTS=((11890,14261,14387),(12133,13570,13696),(12133,13630,13758),(12133,13391,13517),
        (12133,13360,13486),(11747,12374,12499),(11890,13451,13577),(11890,13302,13429))
FIRST=9300
# Include entire party, flags and bag, all active combat records, commands,
# RNG, event ID and field coordinates. Do not include text scratch buffers.
SLICES=((0xf000,0x500),(0x2000,0x580),(0x153d,0x50),(0x914,2),(0xd51b,2),(0xd9aa,4))
SIZE=sum(n for _,n in SLICES)


def control():
    image=bytearray((packet.ROOT/"test.sfc").read_bytes())
    check(r.sha(image)==packet.SHA,"Unexpected help image")
    prior=item_attack.p
    base=prior.weapon.apply(prior.weapon.CART.read_bytes())
    for pos,data in prior.edits(base):
        check(image[pos:pos+len(data)]==data,"Changed joined potion code")
        image[pos:pos+len(data)]=base[pos:pos+len(data)]
    result=prior.use.heading.checksum(image)
    check(r.sha(result)==BASE,"Unexpected restored control")
    return result


def inputs(t,end,standard=core.button):
    if 1200<=t<1650:
        return core.A if t%4==0 else None
    if 5940<=t<6000 or 8550<=t<8850:
        return None
    if 10250<=t<10530:
        return core.A if 10320<=t<10324 or 10440<=t<10444 else None
    if t>=end:
        keys={120:core.SELECT,240:core.A,330:core.A,480:0,570:0,660:core.DOWN,720:core.DOWN,
              780:core.DOWN,840:core.A,990:0,1080:0}
        delta=t-end
        return keys.get(delta-delta%30) if delta%30<4 else None
    return standard(t,"field-julian")


def shots(item):
    spent,cleared,end=EVENTS[item]
    return {3300:"intro",9540:"before",10375:"command",10490:"target",spent+17:"action",
            cleared-55:"victory",end+90:"field",end+198:"party",end+414:"gear",
            end+932:"bag",end+1220:"back"}


def setup(item):
    return [(0xf047,bytes((item,8,9,255))),(0xf32a,bytes((item,2)))]+([(0xf020,bytes((49,)))] if item>=5 else [])


JP_END=14568


def native_inputs(t,delay):
    """Rev 1 comparison within the Japanese game. Delay only the last B press."""
    if 8640<=t<8850:
        return core.A if t%30<4 else None
    if t>=JP_END+1080:
        return inputs(t-delay,JP_END)
    if t>=JP_END:
        return inputs(t,JP_END)
    return inputs(t-330 if t>=10277 else t,18000)


def frames(item,follow,native):
    end=JP_END if native is not None else EVENTS[item][2]
    screens=shots(item)
    if follow:
        screens.update({end+1470:"roaming",end+2570:"later"})
    if native is not None:
        check(item==2 and follow and native in (0,1),"Unsupported Rev 1 trial")
        screens={3300:"intro",10705:"command",10820:"target",11854:"action",
                 end+414:"gear",end+932:"bag",end+1220:"back",end+2570:"later"}
    return screens


def worker(item,*,follow=False,native=None):
    ram=None
    sample=core.opening_state
    comp=zlib.compressobj(level=1)
    end=JP_END if native is not None else EVENTS[item][2]
    screens=frames(item,follow,native)
    def observe(ptr):
        nonlocal ram
        ram=ptr
        return sample(ptr)
    def drive(t,route):
        if t>=FIRST:
            if t==9600:
                check(ctypes.string_at(ram+0xf047,4)==bytes.fromhex("0809ff00")
                      and ctypes.string_at(ram+0xf32a,2)==b"\xff\x00","Unexpected starting gear")
                for addr,buf in setup(item):
                    ctypes.memmove(ram+addr,buf,len(buf))
            data=b"".join(ctypes.string_at(ram+addr,n) for addr,n in SLICES)
            if follow:
                if t in (end+95,end+1180,end+1220,end+1280,end+1470):
                    Path(str(t-end)+".bin").write_bytes(ctypes.string_at(ram,131072))
                data+=ctypes.string_at(ram+0xd000,4096)
            log.write(comp.compress(data))
        return native_inputs(t,native) if native is not None else inputs(t,end)
    with open("party.z","wb") as log,patch.object(core,"button",drive),patch.object(core,"opening_state",observe), \
            patch.dict(core.NATURAL,{"forest-item":screens}):
        core.run(r.CORES/"snes9x_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],"forest-item")
        log.write(comp.flush())


def capture(root,side,image,item,*,follow=False,native=None):
    folder=root.resolve()/side/str(item)
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.item_forest",str(item),*(["follow"] if follow else []), *([str(native)] if native is not None else [])],cwd=tmp,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),RS3_CORES=str(r.CORES)),
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        check(path.read_bytes()==image,"Cartridge changed")
        for f in Path(tmp).iterdir():
            if f.suffix in (".png",".json",".z",".bin"):
                f.rename(folder/f.name)
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


# First sample of the next fight's reloaded Julian record, not the collision,
# enemy contact, or command prompt. None denotes end of the recording first.
NEXT=((None,None),(15823,15459),(15571,15155),(None,None),
      (15375,15199),(14186,14186),(15848,16018),(15318,15374))
NATIVE_NEXT=(17009,16278)
NEXT_HP=(((),()),((74,),(74,110,110)),((74,88),(74,110)),((),()),
         ((74,88),(74,110)),((74,74),(74,74)),((74,88),(74,74,88)),
         ((74,88),(74,110)),((74,74,88,110),(74,88,110)))
# First difference in the 128-byte roaming entity block at DA20.
ROAM=(None,13801,14900,14664,13590,None,14719,14575)
STRIDE=SIZE+4096


def gallery(root=ROOT):
    """Use the actual emulator images. Keep the two experiments distinct."""
    rows=item_attack.p.records(r.rom_bytes())
    parts=['''<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Supreme Balm • Sinon Forest</title>
<style>
body{background:#10191f;color:#edf3f3;font:17px/1.52 system-ui;margin:0 auto;padding:3vw;max-width:1080px}
h1,h2{line-height:1.2}h1{margin-top:0}h2{margin:2em 0 .4em}
a,em,strong{color:#fcd790}small,td,p{color:#c0d5da}b{color:#84dfd0}p{max-width:80ch}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2vw}
figure{margin:0;background:#1b2b33;border-radius:6px;overflow:hidden}
figcaption,summary,td,th{padding:.6em}figcaption{font-size:.91em}
img{display:block;image-rendering:pixelated;width:100%;height:auto}
summary{cursor:pointer}table{border-collapse:collapse;width:100%;font-size:.93em}
td,th{text-align:right;border-bottom:1px solid #43545c}th:first-child,td:first-child{text-align:left}
@media(max-width:660px){.pair{gap:1vw}body{font-size:14px}td,th{padding:3px}}
</style><main>
<h1>Supreme Balm in Sinon Forest</h1>
<p><strong>Julian uses one equipped balm and keeps two in the bag.</strong>
The first fight plays out the same on both English builds. After exiting the menu and standing still,
the next battle loads about seven seconds earlier on Cypress, with a different enemy group.</p>
<p><a href="#english">A · Same buttons, two builds</a> &nbsp; <a href="#native">B · Same Japanese game, one frame apart</a> &nbsp; <a href="#all">All eight items</a></p>
<p>All times are Snes9x frames from boot. The next battle is timed at the first sample showing Julian’s
equipment reloaded into the combat record. Contact and the command prompt are separate moments.
Each pair uses a blank save, an assisted loadout and real battle and menu inputs. No buttons are pressed
after the last B release. Tap a screenshot to open its original.</p>
<h2 id="english">A · Same buttons, two builds</h2>
<p>The control keeps the English inventory and Japanese battle item names. Cypress adds the English
battle labels. Both runs start with the same equipment and use the same controller input throughout.
The last B press starts at frame <b>14,838</b> in both.</p>''']

    def pair(key,caption,left,right,item=2,native=False):
        paths=(["native-bag/0/2","native-bag/1/2"] if native else
               [f"follow/control/{item}",f"follow/trial/{item}"])
        tags=(["B1 · Japanese Rev 1 · B at 15,648","B2 · Japanese Rev 1 · B at 15,649"] if native else
              ["A1 · Pre-items","A2 · Cypress"])
        parts.append(f'<h3>{caption}</h3><div class="pair">')
        for path,tag,line in zip(paths,tags,[left,right]):
            src=path+'/'+key+'.png'
            check((root/src).is_file(),"Missing "+src)
            parts.append(f'<figure><figcaption><b>{tag}</b><br>{line}</figcaption>'
                         f'<a href="{src}"><img alt="{tag} • {caption}" src="{src}" loading="lazy"></a></figure>')
        parts.append('</div>')

    pair("back","Frame 14,978 · Back in the forest","Next battle loads at 15,571","Next battle loads at 15,155 · 416 frames earlier")
    pair("roaming","Frame 15,228 · Same elapsed time","Still waiting in the forest","Already in the transition to battle")
    pair("later","Frame 16,328 · Second battle","Two enemies · 74 and 88 HP","Two enemies · 74 and 110 HP")
    parts.append('''<p>Each first battle starts with three enemies at 74, 88 and 88 HP. Julian targets himself while
already at 75 HP. He spends the balm at frame 12,133. His field slot clears at 13,630 and the forest
event returns at 13,758. The sampled battle random cursor, party, inventory, commands and combat records
match through 14,978. A roaming enemy’s movement record starts to differ at 14,900. The later
encounter times show a gameplay difference even though the first battle and bag are unchanged.</p>''')
    pair("action","Frame 12,150 · First fight","Original Japanese action label","English Supreme Balm")
    pair("bag","Frame 14,690 · Inventory","Two balms, one Spirit Liquor","Two balms, one Spirit Liquor")
    parts.append('''<h2 id="native">B · Same Japanese game, one frame apart</h2>
<p>Both runs use the original Japanese Rev 1 cartridge with the same assisted Supreme Balm setup.
The first encounter differs from A, so compare only within this pair. One input changes.
The four-frame B press to leave the party menu starts one frame later on the right.
The next battle loads <strong>731 frames earlier</strong> in B2, about 12 seconds.</p>''')
    pair("back","Frame 15,788 · Back in the forest","Next battle loads at 17,009","Next battle loads at 16,278 · 731 frames earlier",native=True)
    pair("later","Frame 17,138 · Second battle","Four enemies · 74, 74, 88 and 110 HP","Three enemies · 74, 88 and 110 HP",native=True)
    pair("bag","Frame 15,500 · Inventory","Two balms","Two balms",native=True)
    parts.append('''<p>Within B, the initial enemies have 74, 88 and 110 HP. Both spend the equipped balm at 11,837,
clear the field slot at 14,441 and return at 14,568. Identical combat and inventory values before the B press
show how sensitive enemy movement is to timing in the Japanese game. This comparison does not explain the
exact cause of the same-input difference in A.</p>
<h2 id="all">All eight items · Same buttons, two builds</h2>
<p>First battle and inventory outcomes match on every route. Depetrifier returns to the field one frame
earlier. The other seven first returns match. Each column gives the next load frame and the HP of the enemies that load. The table records the next battle only when it loads during
the 2,570-frame follow-up. A dash means no load observed. A negative difference means Cypress is earlier.</p>
<table><tr><th>Item</th><th>Pre-items</th><th>Cypress</th><th>Difference</th></tr>''')
    for i,(first,second) in enumerate(NEXT):
        times=['—']*3 if first is None else [f'{first:,}',f'{second:,}',f'{second-first:+,}']
        if first is not None:
            for idx,group in enumerate(NEXT_HP[i]):
                times[idx]+='<br><small>'+' + '.join(map(str,group))+' HP</small>'
        parts.append(f'<tr><td>{rows[i]["name"]}</td>'+''.join(f'<td>{t}</td>' for t in times)+'</tr>')
    parts.append('''</table><p>Faerie Stone strikes both remaining enemies on consecutive frames. Their HP change from 74 and 66
to 0 and 3. Celestial Dust and Everfrost Crystal switch from a defeated target to the wolf. All attacks use a speed
adjustment before battle to ensure Julian acts. The potion routes leave speed untouched.</p>''')
    for i,row in rows.items():
        spent,_,end=EVENTS[i]
        parts.append(f'<details><summary>{row["name"]} · battle and inventory</summary>')
        for key,time in [("command",10375),("action",spent+17),("gear",end+414),("bag",end+932),("back",end+1220)]:
            pair(key,key.title(),f'Frame {time:,}',f'Frame {time:,}',i)
        parts.append('</details>')
    parts.append('<p><small>Snes9x 1.63 af870e0 · pre-items 9b420b13 · private Cypress caca8236 · Japanese Rev 1</small></p></main></html>')
    path=root/'index.html'
    path.write_text(''.join(parts),encoding="utf-8")
    return path


# Pins for complete paired histories, including the reported divergence.
# The two native histories deliberately differ in the last B press.
PINS={
    "control":("f95b2e88228dc6dd079775dca6b2e34d0d5e34d1f581be60e330904877426b2f",
               "fb433c279166f0907774481e5a9ecb725e2f1e486cb7381287683629a597a91b"),
    "trial":("b7538ce21519acb13bf096b54aa67ae808e960a88f7a4bfeec2c531bc8e226a1",
             "32bc42d097d40af932a2928a162b42b2e3e465f295a18ded4367b8c1ec0bb212"),
    "0":("c6b36ba54a1d1a010a29e49f60f5621908878f0ac4664119b09a53257467a4a8",
         "6bc42df8bad6713c28e7d162e5204f998cad649ebd26ae3c33d540e0b55de31c"),
    "1":("0b83b366f2f0997e508753b3a56fd3b8d2e1840e54b06087a77ea8b4810dac05",
         "b7410b7ed8660943eea5e566fb4956ee65887935dc4e052c041ffb615da8d2c0")
}


def sample(data,t,offset,length):
    start=(t-FIRST)*STRIDE+offset
    check(t>=FIRST and 0<=offset<=STRIDE-length and start+length<=len(data),"Bad frame or field")
    return data[start:start+length]


def hp(data,t):
    return tuple(int.from_bytes(sample(data,t,0x514+128*i,2),"little") for i in range(3))


def check_route(data,item,side):
    native=side in ("0","1")
    spent,cleared,end=(11837,14441,JP_END) if native else EVENTS[item]
    check(len(data)==STRIDE*(end+2571-FIRST),"Incomplete forest recording")
    chosen=10771 if native else 10441
    target=1 if item<5 else 128 if item==5 else 130
    action=8 if item<5 else item+5
    check(hp(data,chosen)==(74,88,110 if native else 88),"Wrong first formation")
    check(sample(data,chosen,0xa94,6)==bytes((target,255,0,action,255,item)),"Wrong command")
    check(sample(data,spent,0xa94,6)==bytes((1 if item<5 else 128,255,0,action,255,item)),"Wrong live target")
    check(sample(data,spent,0x814,2)==bytes((75,0)),"Unexpected Julian HP before use")
    if item==5:
        check([hp(data,t) for t in range(11789,11792)]==[(74,66,0),(0,66,0),(0,3,0)]
              and [sample(data,t,0xa94,1)[0] for t in (11789,11790,11792)]==[128,129,130],
              "Group damage or target order changed")
    if item in (6,7):
        check(hp(data,11399)[2]==0 and hp(data,11933)==(74,60,0) and hp(data,11934)==(0,60,0),
              "Retarget or damage changed")
    equipped=bytes((item,8,9,255))
    empty=bytes((255,8,9,255))
    # The combat records become transient display scratch on field entry.
    for t in range(10277 if native else 9947,cleared+1):
        check(sample(data,t,0x847,4)==(equipped if t<spent else empty),"Battle equipment changed")
    for t in range(9600,end+2571):
        check(sample(data,t,0x47,4)==(equipped if t<cleared else empty),"Field equipment changed")
        check(sample(data,t,0x32a,2)==bytes((item,2)),"Reserve stack changed")
    rewards={1:"ea01",2:"e601",4:"e501"}
    check(sample(data,end+932,0x32c,2)==bytes.fromhex("ff00" if native else rewards.get(item,"ff00")),
          "Wrong post-battle drop")
    back=next((t for t in range(cleared,end+1) if sample(data,t,0xad2,2)==b"\x44\x0b"),None)
    check(back==end-int(item==4 and side=="trial"),"Unexpected field return")
    load=next((t for t in range(end+1221,end+2571) if sample(data,t,0x847,4)==empty),None)
    check(load==(NATIVE_NEXT[int(side)] if native else NEXT[item][side=="trial"]),"Changed next battle load")
    group=()
    if load is not None:
        check(sample(data,load,0x514,2)==bytes(2),"Unexpected actor reload")
        group=tuple(int.from_bytes(sample(data,load+50,0x514+128*i,2),"little") for i in range(5))
        group=tuple(h for h in group if h)
    check(group==NEXT_HP[8 if native else item][side in ("trial","1")],"Changed next formation")
    return {"spent":spent,"field_slot":cleared,"return":back,"next":load,"hp":group}


def label(before,after,name,item,action):
    from PIL import ImageChops
    check(before.size==after.size==(256,224),"Unexpected battle dimensions")
    cells=(2,5,5,3,4,5,5,7)[item]
    x,y=(248-16*cells,7) if action else (32,31)
    width=min(104,16*cells)
    brook=item_attack.p.battle_brook
    ink,_=brook.latin.compose(name,brook.batch.FONT)
    outline={(i+dx,j+dy) for i,j in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,wanted in (((222,222,222),ink),((24,24,24),outline)):
        got={(i,j) for i in range(-2,width) for j in range(16) if after.getpixel((x+i,y+j))==color}
        check(got==wanted,"Wrong "+name+" outline or ink")
    diff=ImageChops.difference(before,after)
    check(diff.getbbox(),"Missing changed label")
    diff.paste(0,(x-8,3,254,27) if action else (30,27,32+width+6,51))
    check(not diff.getbbox(),"Changed pixels outside item label")


def compare(a,b,item,native=False):
    end=JP_END if native else EVENTS[item][2]
    until=end+1080 if native else end+1220
    for t in range(FIRST,until+1):
        left,right=(sample(buf,t,0,SIZE) for buf in (a,b))
        if not native and item==4:
            # The field loader starts one frame sooner. Combat records are
            # reused as scratch here. The dialog and play clocks resync.
            if t==13414 or 13418<=t<=13425:
                left,right=(row[:0x500]+row[0xa80:] for row in (left,right))
            if 13451<=t<=13529:
                check(all(i in (0x30c,0x30d,0x4c2,0xad2) for i,(j,k) in enumerate(zip(left,right)) if j!=k),
                      "Unexplained Depetrifier field change")
                continue
        check(left==right,f"Battle, party, RNG cursor or event change at {t}")
    if native:
        check(a[:(until-FIRST+1)*STRIDE]==b[:(until-FIRST+1)*STRIDE],"Japanese control changed before B")
    roam=next((t for t in range(end,end+2571)
               if sample(a,t,SIZE+0xa20,128)!=sample(b,t,SIZE+0xa20,128)),None)
    check(roam==(15706 if native else ROAM[item]),"Unexpected roaming record divergence")
    return roam


def verify(root=ROOT):
    """Reproduce the results, including the specific known timing differences."""
    import hashlib
    from PIL import Image
    jp=r.rom_bytes()
    rows=item_attack.p.records(jp)
    hashes={key:(hashlib.sha256(),hashlib.sha256()) for key in PINS}
    results={}
    for native,item in [(False,i) for i in range(8)]+[(True,2)]:
        records=[]
        screens=[]
        key="Japanese B" if native else rows[item]["name"]
        report=results[key]={}
        for side in (("0","1") if native else ("control","trial")):
            folder=root/("native-bag" if native else "follow")/side/str(item)
            digest=r.sha(jp) if native else BASE if side=="control" else SHA
            check((folder/"image.sha256").read_text().strip()==digest,"Wrong forest cartridge")
            run=json.loads((folder/"core.json").read_text())
            expected=frames(item,True,0 if native else None)
            check(run["core"]=="Snes9x" and run["version"]=="1.63 af870e0" and run["route"]=="forest-item"
                  and run["frames"]==max(expected) and run["captures"]=={str(k):v for k,v in expected.items()},
                  "Wrong forest replay")
            data=zlib.decompress((folder/"party.z").read_bytes())
            records.append(data)
            report[side]=check_route(data,item,side)
            hashes[side][0].update(data)
            files=sorted(folder.glob('*.png'))
            check({f.stem for f in files}==set(expected.values()),"Missing or extra screens")
            images={}
            for f in files:
                with Image.open(f) as source:
                    images[f.stem]=source.convert("RGB")
                hashes[side][1].update(images[f.stem].tobytes())
            screens.append(images)
        report["first_roaming_change"]=compare(*records,item,native)
        for tag in screens[0]:
            a,b=[images[tag] for images in screens]
            if not native and tag in ("command","action"):
                label(a,b,key,item,tag=="action")
            elif tag not in ("back","roaming","later") or (not native and ROAM[item] is None):
                check(a.size==b.size and a.tobytes()==b.tobytes(),"Unexpected screen difference "+tag)
    for side,values in hashes.items():
        check(tuple(h.hexdigest() for h in values)==PINS[side],"Different recorded history or pixels on "+side)
    return results


def replay(root,image):
    check(r.sha(image)==SHA,"Unexpected Cypress control")
    base=control()
    for item in range(8):
        for side,cart in (("control",base),("trial",image)):
            capture(root/"follow",side,cart,item,follow=True)
    for delay in (0,1):
        capture(root/"native-bag",str(delay),r.rom_bytes(),2,follow=True,native=delay)
    result=verify(root)
    gallery(root)
    return result


if __name__=="__main__":
    worker(int(sys.argv[1]),follow="follow" in sys.argv,native=int(sys.argv[3]) if len(sys.argv)>3 else None)
