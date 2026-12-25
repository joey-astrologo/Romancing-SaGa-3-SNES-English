"""Wider battle command and speech layouts on the private centered candidate."""
from . import holly_center as parent
from .remaster import check

a=parent.a
r=parent.r
ROOT=r.WORK/"laurel-wide"
PAIR=ROOT/"final"
CART=parent.ROOT/"trial/test.sfc"
CODE=0x5bda80
ROWS={
    0xb0:("Dragon's Descent",4,7,18),
    0xbe:("Hypergravity",3,5,9),
    0xcb:("Ray of Hope",3,5,7),
    0xcc:("Parhelion",2,4,11),
    0xd1:("Lunar Mirror",4,5,2),
    0xd2:("Glamor Glow",3,5,3),
}
STRIPS={4:(176,231,112),5:(136,211,160),7:(128,225,208)}


def speech(name,w):
    ink=a.letters(name)
    first,mark,n=STRIPS[w]
    if name in ("Hypergravity","Lunar Mirror"):mark+=1
    x0=mark-4-max(x for x,y in ink)
    buf=bytearray(b"\x00\xff"*n)
    for x,y in ink|{(mark-x0,y)for y in MARK_Y}:
        x+=x0-first
        check(0<=x<n//2 and 0<=y<16,"Spell outside speech mask")
        p=y//8*n+x//8*16+2*(y%8)
        bit=128>>(x%8)
        buf[p]|=bit
        buf[p+1]^=bit
    return bytes(buf)


def edits(image):
    check(r.sha(image)==parent.SHA and parent.build(parent.CART.read_bytes())==image,
          "Expected centered parent")
    check(image[CODE:0x5bf000]==image[CODE-0x400000:0x1bf000],"Occupied expanded mirror")
    check(image[0x3fe113:0x3fe115]==b"\xd0\x10" and image[0x3fe130:0x3fe134]==bytes(4)
          and image[0x2a0fde:0x2a0fe0]==b"\xd0\x19" and image[0x2a0fc9:0x2a0fcd]==bytes(4),
          "Changed width gates")
    check(image[0x5ba022:0x5ba025]==bytes.fromhex("4c0f58") and
          image[0x5bd518:0x5bd51b]==bytes.fromhex("4cd450"),"Changed prior exit")
    yew=parent.short.yew
    source=yew.CART.read_bytes()
    names=yew.inventory.names(source)
    code=a.art.name_entry.assemble("laurel_wide")
    check(len(code)<0x580,"Reader overflow")
    check(code[0x482:0x4b7]==image[0x2cc1e:0x2cc22]+image[0x20707:0x20726]+image[0x2cc25:0x2cc37],
          "Changed native mark call")
    data=bytearray(code.ljust(0x580,b"\0"))
    for k,(name,width,w,cost)in ROWS.items():
        p=0x3d27c0+10*k
        check(names[k]["name"]==name and names[k]["glyphs"]==width and
              image[p:p+10]==source[p:p+10],"Changed spell")
        data.extend(a.label(name,w))
        data.extend(speech(name,w).ljust({4:288,5:320,7:416}[w],b"\0"))
    check(CODE+len(data)==0x5bef80,"Unexpected tile positions")
    check(image[0x3fe146:0x3fe150]==bytes.fromhex("c9c002d023a57ec90404"),"Early path")
    check(image[0x2a0f60:0x2a0f6c]==bytes.fromhex("d0f35ca0655b90ef5c80a35b") and
          image[0x2a0f6c:0x2a0f80]==bytes(20),"Changed Cedar exits")
    # 7-cell records miss Hasten Time at EA:0F60. Shorter commands already
    # have saved P and A, so transfer into FF:E146 without saving them twice.
    return [(0x2a0f61,b"\x11"),(0x2a0f67,b"\x04"),
            (0x2a0f6c,bytes.fromhex("a5aa c9b82f d004 5c00de5b 4868a5aa 5c46e1ff")),
            (0x2a0fc9,bytes.fromhex("5ca0da5b")),(0x2a0fdf,b"\xe9"),
            (0x3fe114,b"\x1b"),(0x3fe130,bytes.fromhex("5c80da5b")),
            (0x5ba023,b"\x20\xdb"),(0x5bd519,b"\x40\xdc"),(CODE,bytes(data))]


def apply(image):
    return parent.short.yew.yew.join(image,image,edits(image))


SHA="945d77a4268d8397b46c9c4aa2563b3aaee0fdd6f38a559b281357ff970c8017"
SCENES=("assisted","list","dim")
# Clear paper area without curved ends. Hypergravity has one spare pixel.
PAPER={4:(176,235),5:(134,221),7:(120,235)}
MARK_Y=(3,4,5,6,7,8,9,11,12)
TICKS={0xb0:11182,0xbe:11431,0xcb:11688,0xcc:11114,0xd1:11432,0xd2:11181}


def replay(root,base,image):
    import shutil
    check(image==apply(base) and r.sha(image)==SHA,"Expected Laurel test image")
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        if side=="control":
            d.mkdir(parents=True)
            shutil.copyfile(CART.parent/"start.mss",d/"start.mss")
            (d/"sha256.txt").write_text(parent.SHA+"\n")
        else:
            a.art.capture(d,rom)
        (d/"test.sfc").write_bytes(rom)
        for key in ROWS:
            for scene in SCENES:
                parent.short.yew.inventory.spell_menu.capture(
                    d/scene/f"{key:02x}",rom,script="laurel_wide.lua")


def _picture(left,right,name,w,active,cast):
    old,new=[a.art.picture(d/"command.png")for d in (left,right)]
    ink=a.letters(name)
    edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for tone,mask in zip((222,24) if active else (156,8),(ink,edge)):
        got={(x-32,y-31) for x in range(30,24+16*w) for y in range(31,47)
             if new.getpixel((x,y))==(tone,)*3}
        check(got==mask,"Changed command ink or outline")
    for tone in (222,24):
        marks=[{(x,y)for x in range(8,248)for y in range(2,52)
                if not(24<=x<24+16*w+16 and y>=26) and pic.getpixel((x,y))==(tone,)*3}
               for pic in (old,new)]
        check(marks[0]==marks[1] and any(x>=184 for x,y in marks[0]),"Changed costs or cursor")
    if not cast:
        return None
    left_edge,right_edge=PAPER[w]
    bubble=a.art.picture(right/"speech.png")
    mark=STRIPS[w][1]+int(name in ("Hypergravity","Lunar Mirror"))
    offset=mark-4-max(x for x,y in ink)
    written={(x+offset,y+151)for x,y in ink}
    expected=written|{(mark,151+y)for y in MARK_Y}
    for x in range(left_edge,right_edge+1):
        for y in range(151,167):
            want=(24,)*3 if (x,y) in expected else (123,107,90)
            check(bubble.getpixel((x,y))==want,"Changed speech ink, punctuation or fill")
    margins=[min(x for x,y in written)-left_edge,right_edge-mark]
    check(abs(margins[0]-margins[1])<=1 and mark-max(x for x,y in written)==4,"Changed centering")
    return margins


def _tiles(left,right,pc,start,mask):
    """Stage only inside the widened window, then require exactly the two expected tile strips."""
    early,late,frame=pc
    a0,a1=[(d/(early+".bin")).read_bytes()for d in (left,right)]
    check(len(a0)==len(a1)==12288 and a0[:frame]==a1[:frame]
          and a0[frame+2048:]==a1[frame+2048:],"Unexpected window staging")
    count=len(mask)//2
    expected=bytearray(a1)
    for j in range(2):
        pos=start+512*j
        expected[pos:pos+count]=mask[j*count:(j+1)*count]
    check(expected==(right/(late+".bin")).read_bytes(),"Changed transfer at "+late)


def _layers(left,right,command,speech,key,active):
    """Project only the expected changed bytes at their actual per-row upload times."""
    n=parent.parent.LAYER
    times=list(range(10571,10598))
    if speech:
        times+=list(range(speech-17,speech+1))
    for d in (left,right):
        check((d/"layer.tsv").read_text().splitlines()==
              [f"{t} 1 23 17 0 8192 6144 0 0" for t in times],"Changed PPU state")
    old,new=[(d/"layer.bin").read_bytes() for d in (left,right)]
    check(len(old)==len(new)==n*len(times),"Truncated display capture")
    expected=bytearray(old)
    if not active:
        # Native disabled-row BG3 attributes cover the expanded text span.
        # The window routine caps the dim range at twelve tiles.
        _,width,w,_=ROWS[key]
        for t in range(command,10598):
            for y in (0x109,0x149):
                for x in range(4*width,4*min(w,6),2):
                    p=(t-10571)*n+y+x
                    check(old[p]==0x20,"Changed disabled-row palette source")
                    expected[p]=0x24
    for pc,offset,first in (("C23817",0x800,command),("C2CC37",0x2600,speech and TICKS[key]+5)):
        if first is None:
            continue
        src,dst=[(d/(pc+".bin")).read_bytes()[offset:offset+2048]for d in (left,right)]
        check(len(src)==len(dst)==2048 and src!=dst,"Missing staged differences")
        for j,(u,v) in enumerate(zip(src,dst)):
            if u==v:
                continue
            at=offset+0xe00+j
            tick=first+int(pc=="C2CC37" and j>=1536)
            for i,t in enumerate(times):
                if t<tick or (pc=="C23817")!=(i<27):
                    continue
                p=i*n+at
                check(old[p]==u,"Changed original transfer")
                expected[p]=v
    check(expected==new,"Changed upload timing, VRAM, sprites or palette")
    return len(times)


def _registers(left,right,w):
    tables=[(d/"slots.tsv").read_text().splitlines()for d in (left,right)]
    check([len(v)for v in tables]==[3,3],"Missing command observer")
    changes=[]
    for j,(old,new)in enumerate(zip(*tables)):
        x,y=old.split(),new.split()
        check(x[1:5]==y[1:5] and x[5]==x[3] and int(y[5],16)==w and x[6:9]==y[6:9],
              "Changed command A, X, Y, record, width or origin")
        src,dst=[(d/("dp-"+x[1]+".bin")).read_bytes()for d in (left,right)]
        allow={0x7c,0x80,0xfa,0xfb,0xfc}
        if src[0x70]!=dst[0x70]:
            delta=dst[0x70]-src[0x70]
            check(1<=delta<=w-int(x[3],16) and dst[0x68]-src[0x68]==dst[0x76]-src[0x76]==4*delta,
                  "Changed disabled window geometry")
            allow.update({0x68,0x70,0x76})
        if not j:
            allow.update({0x66,0x67,0x72,0x74,0x75,0xa8,0xa9})
        check(len(src)==len(dst)==256 and all(i in allow or u==v for i,(u,v)in enumerate(zip(src,dst))),
              "Unrelated direct page change")
        changes.append([int(x[0]),int(y[0]),int(y[9])-int(x[9])])
    return changes


def compare(root,key,scene):
    left,right=[root/side/scene/f"{key:02x}" for side in ("control","trial")]
    name,width,w,cost=ROWS[key]
    start=parent.short.yew.MP[scene]
    active=start>=cost
    cast=scene=="assisted" or scene=="list" and key==0xd2
    final=start-cost if cast else start
    for d,digest in ((left,parent.SHA),(right,SHA)):
        check((d/"sha256.txt").read_text().strip()==digest,"Wrong capture image")
    gates=[s.split() for s in (right/"gate.tsv").read_text().splitlines()]
    pointer=f"{0x27c0+10*key:04X}"
    check([row[1:6] for row in gates if row[0]=="5B5380"]==
          [["0404",f"{w:04X}","1579","1B15",pointer]],"Changed command dispatch")
    origin,cells={4:("131A","0004"),5:("1315","0006"),7:("1313","0008")}[w]
    check([row[1:6] for row in gates if row[0]=="5BD500"]==
          [[origin,cells,"1579","1B15",pointer]]*cast,"Changed speech dispatch")
    x,y=[[s.split() for s in (d/"spell.tsv").read_text().splitlines()]for d in (left,right)]
    for row in y:
        if row[1]=="5BDF00":
            row[1]="C2CC1E"
    check(x[0]==["10400","before","0606","74","74","88","88"] and
          x[1]==["10400","battle",{99:"6363",6:"0606",0:"0600"}[start]]+
          (["999"]*4 if scene=="assisted" else x[0][3:]),"Changed fixture setup")
    check(x[:3]==y[:3] and x[2]==["10516","list","14E2","BF",f"{key:02X}"] and
          x[-1]==y[-1] and x[-1][1:3]==["end",f"{final:02X}"],"Wrong list selection or result")
    check([t[1]for t in x]==[t[1]for t in y] and any(t[1]=="C2CC37"for t in x)==cast,
          "Wrong activation or call order")
    for p,q in zip(x[3:-1],y[3:-1]):
        if p[1]=="C2E09C":
            check(p==q,"Changed victory")
            continue
        check(p[2]==q[2] and p[5:12]==q[5:12],"Changed actor, source or combat state")
        if p[1] in ("C2384B","C2384F","C2CBFF","C2CC03","C2CC37"):
            check(p[0]==q[0],"Changed activation or completion frame")
    if cast:
        check(int(next(t[0] for t in y if t[1]=="C2CC37"))==TICKS[key],"Changed speech completion")
    total=int(x[-1][0])-10400
    stride=parent.short.yew.STRIDE
    frames=(left/"frames.bin").read_bytes()
    check(len(frames)==total*stride and frames==(right/"frames.bin").read_bytes(),"Changed actors or RNG")
    mp=frames[0x49c::stride]
    check(set(mp)=={start,final} and mp==bytes(sorted(mp,reverse=True)),"Changed MP trajectory")
    speech_frame=int(next(t[0] for t in x if t[1]=="C2CC1E"))+18 if cast else None
    _tiles(left,right,("C2380F","C23817",0x800),0xa30,a.label(name,w))
    if cast:
        _tiles(left,right,("C2CC1A","C2CC37",0x2600),0x2800+2*STRIPS[w][0],speech(name,w))
    margin=_picture(left,right,name,w,active,cast)
    clocks=_registers(left,right,w)
    command=10577 if key==0xcc else 10578
    layers=_layers(left,right,command,speech_frame,key,active)
    return dict(name=name,slot=f"{key:02X}",scene=scene,frames=total,mp=[start,final],
                registers=clocks,blank=parent.parent.brightness(left,right),layers=layers,
                command_upload=command,speech=speech_frame,margins=margin,hp=list(map(int,x[-1][3:])))


def verify(root,base,image):
    check(image==apply(base) and r.sha(image)==SHA,"Wrong Laurel cartridge")
    for d,rom in ((root/"control",base),(root/"trial",image)):
        check((d/"test.sfc").read_bytes()==rom and (d/"sha256.txt").read_text().strip()==r.sha(rom),
              "Wrong recording")
    check((root/"control/start.mss").read_bytes()==(CART.parent/"start.mss").read_bytes(),
          "Wrong Holly checkpoint")
    a.prior(CART.parent,root/"trial","Squall",yew=True)
    for file in ("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png"):
        check((CART.parent/file).read_bytes()==(root/"trial"/file).read_bytes(),"Changed Squall "+file)
    cases=[compare(root,k,scene) for k in ROWS for scene in SCENES]
    return dict(parent=parent.SHA,sha=SHA,cases=cases,
                frames=sum(c["frames"] for c in cases),layers=sum(c["layers"] for c in cases),
                brightness=sum(c["blank"]["writes"] for c in cases),
                max_clocks=max(c["blank"]["max_clocks"] for c in cases))


def follow(root,image):
    from . import army_next
    import shutil
    check(r.sha(image)==SHA,"Wrong Laurel cartridge")
    d=root/"army"
    d.mkdir()
    shutil.copytree(parent.ROOT/"army/control",d/"control")
    army_next.capture(d/"trial",image,candidate=SHA)
    a.spells.follow(root,image)
    parent.short.yew.inventory.spell_menu.capture(root/"trial/c0",image,script="ash_actions.lua")


def verify_follow(root):
    from . import army_next,forest_outcome as fo
    army=army_next.verify_pair(root/"army",candidate=SHA)
    for file in ("trace.tsv","battle.tsv"):
        check((parent.ROOT/"army/trial"/file).read_bytes()==(root/"army/trial"/file).read_bytes(),
              "Changed army trace")
    frames=shots=0
    for item in range(8):
        old,new=[folder/"forest"/str(item) for folder in (parent.ROOT,root)]
        data=fo.record(old,parent.SHA,item)
        check(data==fo.record(new,SHA,item),f"Changed forest route {item}")
        frames+=len(data)//fo.S
        for key in fo.forest.frames(item,True,None).values():
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed item "+key)
            shots+=1
    old,new=CART.parent/"c0",root/"trial/c0"
    check((new/"sha256.txt").read_text().strip()==SHA,"Wrong Water of Life trial")
    a.command(*(a.art.picture(d/"command.png") for d in (old,new)),"Water of Life",5)
    for file in ["actions.tsv","speech.png"]+[p.name for p in old.glob("*.bin")]:
        check((old/file).read_bytes()==(new/file).read_bytes(),"Changed Water of Life "+file)
    times=(old/"clocks.tsv").read_text()
    for before,after in (("4131097694 222","4131097994 223"),("4131172516 15","4131172828 16")):
        check(times.count(before)==1,"Unknown prior Water of Life timing")
        times=times.replace(before,after)
    check(times==(new/"clocks.tsv").read_text(),"Changed Water of Life timing")
    return dict(army=army["battle_frames"],items=frames,screens=shots,water=2800)


def gallery(root,base,image,*,destination=None):
    import base64
    import json
    info=verify(root,base,image)
    destination=destination or root
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Six wider spells · Laurel</title>
<style>
body{max-width:1100px;margin:auto;padding:24px;background:#131920;color:#e7ebef;font:16px/1.45 system-ui}
header{max-width:760px}h1,h2{color:#ffdf98}h3,p{margin:.45em 0}
article{border-top:1px solid #607385;margin-top:32px}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
svg,img{display:block;width:100%;image-rendering:pixelated;margin:8px auto}
small,summary{color:#b1cedd}summary{cursor:pointer;margin:1em 0}
@media(max-width:640px){body{padding:10px}.pair{gap:5px}h3{font-size:15px}}
</style><header><h1>Six wider spells</h1>
<p>Thomas’s first spell row, before and after the change. Each announcement keeps three
clear pixels before the exclamation mark. The margins exclude the two curved pixels at
each end of the paper.</p>
<p>These are assisted Mesen captures. The spell list is substituted during battle.
For the main comparisons Thomas has 99 MP and the enemies have 999 HP each.
Expand the extra checks to see the six-MP and zero-MP versions.</p></header>''']
    def draw(d,file,bounds):
        src="data:image/png;base64,"+base64.b64encode((d/file).read_bytes()).decode()
        if bounds:
            page.append(f'<svg viewBox="{bounds}" role="img" aria-label="{file}"><image href="{src}" width="256" height="224"/></svg>')
        else:
            page.append(f'<img alt="Full frame" src="{src}">')
    for k,(name,width,w,cost)in ROWS.items():
        slot=f"{k:02X}"
        cases={c["scene"]:c for c in info["cases"] if c["slot"]==slot}
        c=cases["assisted"]
        ml,mr=c["margins"]
        page.append(f'<article><h2>{name}</h2><p>{slot} · Steam {k+1} · {cost} MP · '
                    f'{width} → {w} command cells · {ml} px left and {mr} px right</p><div class="pair">')
        for d,label in (("control","Japanese"),("trial","English")):
            path=root/d/"assisted"/slot.lower()
            page.append(f'<div><h3>{label}</h3><small>Command · 10597</small>')
            draw(path,"command.png","0 0 256 56")
            page.append(f'<small>Announcement · {c["speech"]}</small>')
            draw(path,"speech.png","96 136 160 48")
            draw(path,"speech.png",None)
            page.append('</div>')
        page.append('</div><details><summary>Opening stats and disabled commands</summary>')
        for scene,title in (("list","Opening stats"),("dim","No MP")):
            record=cases[scene]
            status="Disabled" if record["mp"][0]<cost else "Acted" if record["speech"] else "Battle ended first"
            page.append(f'<p>{title} · {status} · {record["mp"][0]} → {record["mp"][1]} MP</p><div class="pair">')
            for d in ("control","trial"):
                path=root/d/scene/slot.lower()
                page.append('<div>')
                draw(path,"command.png","0 0 256 56")
                if record["speech"]:
                    draw(path,"speech.png","96 136 160 48")
                page.append('</div>')
            page.append('</div>')
        page.append('</details></article>')
    page.append(f'<p>{info["frames"]:,} paired actor and random cursor samples · {info["layers"]:,} PPU comparisons '
                f'· {info["brightness"]:,} matched brightness writes</p><small>{SHA}</small></html>')
    (destination/"index.html").write_text("\n".join(page))
    (destination/"report.json").write_text(json.dumps(info,indent=2)+"\n")
    return info
