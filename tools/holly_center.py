"""Centered Sparkling Mist and Flashfire, with three pixels before the mark."""
from . import holly_short as short
from .remaster import check

r=short.r
a=short.a
parent=short.parent
ROOT=short.ROOT
CART=short.CART
CODE=0x5bd940
# Left paper edge, new mark, command exit, previous transfer source.
LABELS={0xc3:(92,209,0x5ba0fa,0x5bace0),0xb2:(106,195,0x5ba1f6,0x5bba60)}


def shift(key):
    name,width,cost=parent.ROWS[key]
    first,old,n=parent.STRIPS[width]
    paper,mark,_,_=LABELS[key]
    ink=a.letters(name)
    x0=mark-4-max(x for x,y in ink)
    check(x0+min(x for x,y in ink)-paper==40 and old-mark==23,"Changed ink bounds")
    blob=bytearray(b"\0\xff"*n)
    for x,y in ink:
        x+=x0-first
        check(0<=x<n//2 and 0<=y<16,"Clipped centered spell")
        j=y//8*n+(x//8)*16+2*(y%8)
        m=128>>(x%8)
        blob[j]|=m
        blob[j+1]^=m
    return bytes(blob)


def edits(image):
    check(r.sha(image)==short.SHA,"Expected Holly short spells")
    patch=a.art.name_entry.assemble("holly_center")
    check(image[0x19e57c:0x19e580]==bytes.fromhex("2200f0ff") and
          patch[64:117]==image[0x2cc1e:0x2cc22]+image[0x20707:0x20726]+image[0x2cc25:0x2cc37],
          "Changed native mark call")
    check(CODE+len(patch)<0x5bf000 and image[CODE:0x5bf000]==image[CODE-0x400000:0x1bf000],"Occupied mirror")
    changes=[(CODE,patch)]
    for key,(_,_,pc,src) in LABELS.items():
        name,w,_=parent.ROWS[key]
        stock=parent.speech(name,w)
        check(image[src:src+len(stock)]==stock and image[pc:pc+3]==bytes.fromhex("4cc259"),
              "Unexpected speech strip or exit")
        changes.extend(((pc+1,bytes.fromhex("40d9")),(src,shift(key))))
    return sorted(changes)


def apply(image):
    return short.yew.yew.join(image,image,edits(image))


SHA="ce0c84a72a46709158264b6b5d53c98016c0838787e285737eb523ff37b69b3a"


def build(base):
    return apply(short.apply(base))


def placement(previous,after,key):
    """Compare every pixel in the displayed frame to the approved preview."""
    p,mark,_,_=LABELS[key]
    source,target=[a.art.picture(d/"speech.png")for d in (previous,after)]
    expected=source.copy()
    stop=mark+40
    points=[]
    for x in range(p,stop+1):
        for y in range(151,167):
            rgb=source.getpixel((x+23,y))if x+23<=stop else (123,107,90)
            expected.putpixel((x,y),rgb)
            if rgb==(24,)*3:
                points.append(x)
    check(min(points)==p+40 and max(points)==mark and stop-mark==40 and
          mark-max(x for x in points if x!=mark)==4,"Changed approval geometry")
    check(a.art.ImageChops.difference(target,expected).getbbox() is None,"Centering differs from B")


def compare(root,k,scene,*,trial=None):
    left,right=[d/scene/f"{k:02x}"for d in (parent.PAIR/"trial",trial or root/"trial")]
    name,cells,cost=parent.ROWS[k]
    cast=scene=="assisted"
    info=short.state(left,right,k,scene,cast,cost)
    for pc in ("C2380F","C23817"):
        short.stage(left,right,pc,0,None)
    parent.draw(left,right,k,scene=="dim",False)
    check((left/"layer.tsv").read_bytes()==(right/"layer.tsv").read_bytes(),"Changed PPU settings")
    old,new=[(d/"layer.bin").read_bytes()for d in (left,right)]
    n=parent.LAYER
    check(len(old)==len(new)==n*(27+18*cast) and old[:n*27]==new[:n*27],"Changed command reveal")
    tail=(right/"tail.tsv").read_text().splitlines()
    if cast:
        y="0001" if k==0xc3 else "0010"
        tick=info["speech"]-18
        check(tail==[f"{tick} 5BD940 1F5D FF00 FFFE {y} E57F 1DD9 C2CC",
                     f"{tick} 5BD980 1F68 A9FD {0x27c0+k*10:04X} {y} 81C8 7C6A 7962",
                     f"{tick} C2CC37 1F68 A9FD 9B25 {y} 81C8 7C6A 7962"],"Changed nested return")
        short.stage(left,right,"C2CC1A",0,None)
        src=bytearray((left/"C2CC1E.bin").read_bytes())
        first,_,count=parent.STRIPS[cells]
        strip=shift(k)
        for row in (0,1):
            off=0x2800+first*2+512*row
            src[off:off+count]=strip[count*row:count*(row+1)]
        check(src==(right/"5BD980.bin").read_bytes(),"Changed transfer")
        mark=LABELS[k][1]
        for line in (3,4,5,6,7,8,9,11,12):
            at=0x2800+mark//8*16+512*(line//8)+2*(line%8)
            for byte in (at,at+1):
                src[byte]^=128>>(mark%8)
        check(src==(right/"C2CC37.bin").read_bytes(),"Changed exclamation mark")
        final=bytearray(old)
        for i in range(31,45):
            p=i*n+0x3600
            final[p:p+1024]=src[0x2800:0x2c00]
        check(final==new,"Changed speech reveal")
        placement(left,right,k)
    else:
        check(old==new and not tail,"Unexpected centering")
    info.update(name=name,margins=[40,40]if cast else None)
    return info


def replay(root,base,image):
    import shutil
    check(image==build(base) and r.sha(image)==SHA,"Unexpected centered trial")
    root.mkdir(parents=True)
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        if side=="control":
            d.mkdir()
            shutil.copyfile(CART.parent/"start.mss",d/"start.mss")
            (d/"sha256.txt").write_text(parent.SHA+"\n")
        else:
            a.art.capture(d,rom)
        (d/"test.sfc").write_bytes(rom)
        keys=short.ROWS if side=="control" else (*short.ROWS,*LABELS)
        for k in keys:
            script="holly_short.lua" if k in short.ROWS else "holly_center.lua"
            for scene in short.yew.SCENES:
                short.yew.inventory.spell_menu.capture(d/scene/f"{k:02x}",rom,script=script)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Unexpected centered trial")
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        check((d/"test.sfc").read_bytes()==rom and (d/"sha256.txt").read_text().strip()==r.sha(rom),
              "Wrong source recording")
    check((root/"control/start.mss").read_bytes()==(CART.parent/"start.mss").read_bytes(),
          "Wrong Thomas checkpoint")
    a.prior(CART.parent,root/"trial","Squall",yew=True)
    for file in ("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png",
                 "10572-C23817.bin"):
        check((CART.parent/file).read_bytes()==(root/"trial"/file).read_bytes(),"Changed ordinary Squall")
    result=[]
    for k in (*LABELS,*short.ROWS):
        for scene in short.yew.SCENES:
            left=CART.parent if k in LABELS else root/"control"
            for d,want in ((left,parent.SHA),(root/"trial",SHA)):
                check((d/scene/f"{k:02x}"/"sha256.txt").read_text().strip()==want,"Wrong test image")
            result.append((compare if k in LABELS else short.compare)(root,k,scene))
    return dict(sha256=SHA,frames=sum(x["frames"]for x in result),
                brightness=sum(x["blank"]["writes"]for x in result),cases=result)


def gallery(root,base,image):
    """Self-contained actual screenshots for both placements and short labels."""
    import base64
    import json
    info=verify(root,base,image)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle spells · centered names and three-cell commands</title>
<style>
*{box-sizing:border-box}body{max-width:1510px;margin:0 auto;padding:1rem 2%;color:#e9f2fc;background:#0d1b28;font:17px/1.48 system-ui}
h1,h2{color:#ffdc91;line-height:1.2}h2{margin:1.6em 0 .5em}h3{margin:.2em 0 .65em}p{max-width:90ch}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
article{background:#183146;border:1px solid #33536f;padding:.9em;border-radius:10px}
article:last-child{border-color:#daa452}small{color:#9cdae4}svg,img{display:block;width:100%;image-rendering:pixelated}
svg{margin:.65rem 0}img{max-width:512px;margin:1rem auto 0}
@media(max-width:870px){.grid{grid-template-columns:1fr}article{max-width:580px}}
</style>
<h1>Centered spell announcements</h1>
<p>All three views come from Mesen. Moving the English name and exclamation mark 23 pixels left
leaves 40 pixels of clear space on each side and three before the mark. The right column matches
the approved preview pixel for pixel.</p>
<p>Thomas’s temporary spell list is assisted. The announcement examples give him 99 MP and
both enemies 999 HP so the battle lasts long enough to cast.</p>''']
    def show(file,alt,bounds,full=False):
        src="data:image/png;base64,"+base64.b64encode(file.read_bytes()).decode()
        page.append(f'<svg viewBox="{bounds}" aria-label="{alt}"><image href="{src}" width="256" height="224"/></svg>')
        if full:
            page.append(f'<img src="{src}" alt="{alt} full frame">')
    for k in LABELS:
        name=parent.ROWS[k][0]
        key=f"{k:02x}"
        case=next(x for x in info["cases"] if x["slot"]==key.upper() and x["scene"]=="assisted")
        page.append(f'<h2>{name}</h2><small>Mesen frame {case["speech"]} · {key.upper()}</small><div class="grid">')
        for title,d in (("Japanese",parent.PAIR/"control"),("A · 63 px left, 17 right",CART.parent),
                         ("B · 40 px left, 40 right",root/"trial")):
            page.append(f'<article><h3>{title}</h3>')
            show(d/"assisted"/key/"speech.png",name+" "+title,"80 140 176 42",True)
            page.append("</article>")
        page.append("</div>")
    page.append("<h1>Three-cell commands</h1><p>Each pair shows Japanese above English. The opening test keeps six MP. The disabled test uses zero.</p>")
    for k,(name,_,cost) in short.ROWS.items():
        key=f"{k:02x}"
        page.append(f'<h2>{name} · {cost} MP</h2><div class="grid">')
        for scene,title in (("list","Opening stats"),("dim","No MP"),("assisted","Display test")):
            info0=next(x for x in info["cases"]if x["slot"]==key.upper() and x["scene"]==scene)
            amount="Disabled" if not info0["speech"] else " → ".join(map(str,info0["mp"]))+" MP"
            page.append(f'<article><h3>{title} · {amount}</h3>')
            for event,crop,frame in (("command","0 0 256 55",10597),("speech","128 140 128 42",info0["speech"])):
                if frame:
                    page.append(f'<small>{event.capitalize()} · {frame}</small>')
                    for d in ("control","trial"):
                        show(root/d/scene/key/f"{event}.png",name+" "+d+" "+event,crop)
            page.append("</article>")
        page.append("</div>")
    page.append(f'<p>{info["frames"]:,} paired actor and RNG samples matched across twelve cases.</p></html>')
    (root/"index.html").write_text("\n".join(page))
    (root/"report.json").write_text(json.dumps(info,indent=2)+"\n")
    return info


FALLBACK={"be":650,"cb":634,"cc":246,"d2":660}


def follow(root,image):
    from . import army_next
    import shutil
    check(r.sha(image)==SHA,"Unexpected centered cartridge")
    d=root/"army"
    d.mkdir()
    shutil.copytree(parent.PAIR/"army/control",d/"control")
    army_next.capture(d/"trial",image,candidate=SHA)
    a.spells.follow(root,image)
    short.yew.inventory.spell_menu.capture(root/"trial/c0",image,script="ash_actions.lua")
    for slot in FALLBACK:
        for side,rom in (("control",CART.read_bytes()),("trial",image)):
            short.yew.inventory.spell_menu.capture(root/side/"assisted"/slot,rom,script="holly_short.lua")


def verify_follow(root):
    from . import army_next,forest_outcome as fo
    army=army_next.verify_pair(root/"army",candidate=SHA)
    for file in ("trace.tsv","battle.tsv"):
        check((parent.PAIR/"army/trial"/file).read_bytes()==(root/"army/trial"/file).read_bytes(),
              "Changed army trace")
    frames=shots=0
    for i in range(8):
        old,new=[folder/"forest"/str(i) for folder in (parent.PAIR,root)]
        data=fo.record(old,parent.SHA,i)
        check(data==fo.record(new,SHA,i),f"Changed forest route {i}")
        frames+=len(data)//fo.S
        for key in fo.forest.frames(i,True,None).values():
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed item "+key)
            shots+=1
    left,right=CART.parent/"c0",root/"trial/c0"
    check((right/"sha256.txt").read_text().strip()==SHA,"Wrong Water of Life replay")
    for file in ["actions.tsv","speech.png"]+[p.name for p in left.glob("*.bin")]:
        check((left/file).read_bytes()==(right/file).read_bytes(),"Changed water state")
    a.command(*(a.art.picture(d/"command.png") for d in (left,right)),"Water of Life",5)
    clocks=(left/"clocks.tsv").read_text()
    for before,after in (("4131097584 222","4131097694 222"),("4131172412 15","4131172516 15")):
        check(clocks.count(before)==1,"Unknown water timing")
        clocks=clocks.replace(before,after)
    check((right/"clocks.tsv").read_text()==clocks,"Changed water timing")
    count=0
    for key,extra in FALLBACK.items():
        left,right=[root/side/"assisted"/key for side in ("control","trial")]
        for d,want in ((left,parent.SHA),(right,SHA)):
            check((d/"sha256.txt").read_text().strip()==want,"Wrong fallback replay")
        for file in ["gate.tsv","spell.tsv","layer.tsv"]+[p.name for p in left.glob("*.bin")]:
            check((left/file).read_bytes()==(right/file).read_bytes(),"Changed short fallback "+file)
        check(parent.registers(left,right)["clocks"]==[0,0,extra],"Changed command cost")
        parent.brightness(left,right)
        count+=(left/"frames.bin").stat().st_size//short.yew.STRIDE
    return dict(army=army["battle_frames"],items=frames,screens=shots,other_short=count,water=2800)
