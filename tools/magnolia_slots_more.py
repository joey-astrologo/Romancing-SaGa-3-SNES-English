"""Private follow-up for two unresolved spell positions on the protected parent."""
from . import magnolia_slots as m, magnolia_guard as guard
from .remaster import check

r=m.r
ROOT=m.ROOT/"more"
CART=guard.TRIAL/"test.sfc"
BASE=guard.FINAL
HOOKS=(
  (0x5b5015,"d019","d024"),(0x5b503b,"000000","4ca0f3"),
  (0x5b590a,"d003","d0da"),(0x5b58e6,"000000","4cd0f3"),
  (0x5b5395,"d028","d031"),(0x5b53c8,"000000","4c30f4"),
  (0x2a0f77,"4868a5aa5c46e1ff00","c9402ff0f75c00f55b"),
  (0x5bde42,"5c550fea","5c80f45b"),
  (0x5bdfb4,"d019","d01c"),
)

def edits(image):
    check(r.sha(image)==BASE,"Expected protected Magnolia")
    check(image[0x5bf360:0x5bf540]==image[0x1bf360:0x1bf540] and
          image[0x5bdfd2:0x5bdfe0]==bytes(14),"Occupied mirror or code")
    code=m.art.name_entry.assemble("magnolia_slots_more")
    check(len(code)<=0x1e0,"Code overlap")
    edits=m.edits(m.CART.read_bytes())
    for addr,before,after in HOOKS:
        check(image[addr:addr+len(before)//2]==bytes.fromhex(before),"Unexpected spell hook")
        edits.append((addr,bytes.fromhex(after)))
    # CMP, BEQ and NOP take the same seven cycles as the old BRL and BRA.
    edges=bytes.fromhex("c9362f f005 e220 ea 68 6b 4c60f3")
    return sorted(edits+[(0x5bf360,code),(0x5bdfd2,edges)])


def apply(image):
    return m.yew.join(image,image,edits(image))

SHA="710a57c10bb033b7e8edb0f20dd2c6c8bf70ee1fb67afcba0e5c53b994fd3a51"
PROOF=ROOT/"proof"
WIND_CONTROL="4bb40011cc08c2dcd79e30b7b20a91fc1b5a44044c99c8cba00c03b0327caa8f"
TIMINGS={
    "none":"d622e0a9da6d5dfb598e19888e7c351ae8a75b38e31d59c668c9dadfde662bcb",
    "life":"cd4e5b16a39a20280d8ef8735cda43904d10ad85df4533ccd581d6c92f667410",
    "sarah38":"19b50a629e1a898902fda43ae9ff841b284d0c49a105537933e3906a557b720b",
    "wind":"bf1fd218b6e8cb5ad85e9454115894db4607f720f3e410fd23dd7b879d0dc191",
    "plain38":"b2390d86b502e24fbf9a43f8a94f7f6594da44015e75fb0e554cb126dc711d80",
}


def capture(folder):
    """Each assisted comparison loads the same protected opening checkpoint."""
    from concurrent.futures import ThreadPoolExecutor
    from shutil import copyfile
    from . import cypress as cy
    base=CART.read_bytes()
    image=apply(base)
    check(r.sha(image)==SHA,"Unknown extra spell commands")
    def record(side,cart):
        d=folder/side
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(cart)
        copyfile(guard.TRIAL/"spells/trial/start.mss",d/"start.mss")
        for mode in m.CASES:
            m.art.spell_menu.capture(d/mode,cart,script="magnolia_slots.lua",tavern_hold=5850,last=12601)
        if side=="trial":
            m.art.capture(d/"ordinary",cart)
            cy.join.skills.creation_cedar.capture(d/"balm",cart,1,driver="item_potions.lua")
            m.art.spell_menu.capture(d/"c0",cart,script="ash_actions.lua")
            for slot,script in (("b0","laurel_wide"),("cc","laurel_wide"),("c6","larch_magic")):
                m.art.spell_menu.capture(d/"assisted"/slot,cart,script=script+".lua")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(record,side,cart)for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


def _state(left,right,k):
    _,draw,mp,start,win,assist=m.CASES[k]
    count=2950 if k=="none" else 2200
    for d,digest in ((left,BASE),(right,SHA)):
        check((d/"sha256.txt").read_text().strip()==digest,"Wrong slot replay")
        if k!="none":
            old,new=[(d/f).read_bytes()for f in ("before.bin","after.bin")]
            check(len(old)==len(new)==1280 and
                  {i:(x,y)for i,(x,y)in enumerate(zip(old,new))if x!=y}==assist,"Changed assistance")
    if k=="none":
        check((left/"trace.tsv").read_bytes()==(right/"trace.tsv").read_bytes(),"Changed Julian route")
    raw=(left/"frames.bin").read_bytes()
    check(r.sha(raw)==m.PINS[k][0] and raw==(right/"frames.bin").read_bytes() and
          len(raw)==2306*count,"Changed party, actors or random cursor")
    check(r.sha((left/"spell.tsv").read_bytes())==(WIND_CONTROL if k=="wind"else m.PINS[k][1]) and
          r.sha((right/"spell.tsv").read_bytes())==TIMINGS[k],"Changed spell timing")
    events=[s.split()for s in (right/"spell.tsv").read_text().splitlines()]
    check([int(s[0])for s in events if s[1]=="C2E09C"]==([win] if win else []),"Changed victory")
    first=12600-count
    values=raw[mp:2306*((win or 12600)-first):2306]
    check(values[draw-first-1]==start-1 and set(values)=={start,start-1} and
          list(values)==sorted(values,reverse=True),"Changed MP")
    return dict(frames=count,mp=[start,start-1],victory=win)


def _staging(left,right,k,pc):
    old,new=[(p/(pc+".bin")).read_bytes()for p in (left,right)]
    check(len(old)==len(new)==12288,"Truncated graphics")
    expected=bytearray(old)
    if k=="life" and pc in ("C2380F","C23817"):
        # Extend the frame by repeating the last full interior cell and
        # moving the end tile, across all six 8-pixel rows of this panel.
        for row in range(0x800,0x1400,512):
            expected[row+0xc0:row+0xf0]=old[row+0xa0:row+0xd0]
    if k=="life" and pc=="C23817":
        at,data=0xe30,CART.read_bytes()[0x5b5440:0x5b55a0]
    elif k=="sarah38" and pc=="C23817":
        at,data=0xa40,m.art.tiles()[0]
    elif k=="sarah38" and pc=="C2CC1E":
        at,data=0x1120,m.art.tiles()[1]
    elif k=="sarah38" and pc=="C2CC37":
        check(all(x==y or 0x1120<=i<0x11a0 or 0x1320<=i<0x13a0 for i,(x,y) in enumerate(zip(old,new))),
              "Changed surrounding punctuation tiles")
        return old,new
    else:
        data=None
    if data:
        n=len(data)//2
        for i in (0,1):
            p=at+i*512
            expected[p:p+n]=data[i*n:i*n+n]
    check(new==expected,"Unexpected text, border or other staging change")
    return old,new


def _video(left,right,k):
    from . import larch_strips as ls
    action,draw=m.CASES[k][:2]
    times=[*range(action+10,action+38),*range(draw,draw+19)]
    for d in (left,right):
        check((d/"layer.tsv").read_text().splitlines()==
              [f"{t} 1 23 17 0 8192 6144 0 0"for t in times],"Changed BG3 timing")
    old,new=[(d/"layer.bin").read_bytes()for d in (left,right)]
    check(len(old)==len(new)==len(times)*ls.LAYER,"Incomplete PPU observations")
    expected=bytearray(old)
    for pc in ("C2380F","C23817","C2CC1A","C2CC1E","C2CC37"):
        a,b=_staging(left,right,k,pc)
        if pc not in ("C23817","C2CC37"):
            continue
        for i,(x,y)in enumerate(zip(a,b)):
            if x==y:
                continue
            first=(10487 if pc=="C23817"else 11275) if k=="sarah38"else 10579+int(i>=0x1000)
            for tick,t in enumerate(times):
                if (tick<28)==(pc=="C23817")and t>=first:
                    p=tick*ls.LAYER+0xe00+i
                    check(expected[p]==x,"Wrong original upload")
                    expected[p]=y
    check(expected==new,"Changed video memory, palette, sprites or reveal")
    return dict(samples=len(times),**ls.brightness(left,right))


def _picture(left,right,k):
    if k=="sarah38":
        shot,name,y="command.png","Squall",31
        result=m.measure(right/"speech.png",name,55)
        check([result["left"],result["right"]]==[23,31],"Changed Squall margins")
        a,b=[m.art.picture(d/"speech.png")for d in (left,right)]
        check(all(a.getpixel((x,j))==b.getpixel((x,j))for x in range(256) for j in range(224)
                  if not(144<=x<208 and 55<=j<71)),"Changed speech surroundings")
    else:
        shot,name,y="second.png","Water of Life",47
        check((left/"speech.png").read_bytes()==(right/"speech.png").read_bytes(),"Changed speech")
        m.measure(right/"speech.png",name)
    a,b=[m.art.picture(d/shot)for d in (left,right)]
    ink=m.magic.a.letters(name)
    edge={(x+i,j+h)for x,j in ink for i,h in ((1,0),(0,1),(-1,0),(0,-1))}-ink
    for tone,want in ((222,ink),(24,edge)):
        labels=[{(x,j)for x in range(8,248)for j in range(2,66)if pic.getpixel((x,j))==(tone,)*3}
                for pic in (a,b)]
        check({(x-32,j-y)for x,j in labels[1] if 30<=x<(96 if y==31 else 112) and y<=j<y+16}==want,
              "Wrong command name")
        around=[{(x,j)for x,j in mask if not (y<=j<y+16 and 30<=x<112)
                 and not (k=="life"and 96<=x<119 and j>=27)}for mask in labels]
        check(around[0]==around[1] and any(x>184 for x,j in around[0]),"Changed cost, cursor or other command")


def compare(folder,k):
    left,right=[folder/side/k for side in ("control","trial")]
    data=_state(left,right,k)
    if k in ("life","sarah38"):
        _picture(left,right,k)
        video=_video(left,right,k)
    else:
        m._pictures(left,right,k)
        video=m._layers(left,right,k)
    return dict(data,video=video)


def item(folder):
    """The FD:9A0D lookup must preserve the hidden byte of the accumulator."""
    from . import cypress as cy
    name,index,_,ref=next(cy.battles())
    check((name,index)==("balm",1),"Unexpected Balm reference")
    d=folder/"trial"/name
    report=cy.join.compare_recording(d,ref,cy.attacks.TRIAL,[240,420,"action580",1140,"action1530"],
                                     candidate=SHA)
    old=guard.TRIAL/name
    check((old/"image.sha256").read_text().strip()==BASE,"Wrong protected Balm control")
    for file in ("draw.tsv","clocks.tsv"):
        check((d/file).read_bytes()==(old/file).read_bytes(),"Changed Balm drawing or timing")
    marked=[s.split()for s in (d/"draw.tsv").read_text().splitlines() if " C2384F FD9A0D "in s]
    check(marked[0]==["9111","C2384F","FD9A0D","1211","0002","00","0A","153D","0003","0010"],
          "Wrong long item lookup")
    return report


def earlier(folder):
    report={}
    for path in ("ordinary","c0","assisted/c6","assisted/cc","assisted/b0"):
        old=guard.TRIAL/"ordinary" if path=="ordinary" else guard.TRIAL/"spells/trial"/path
        new=folder/"trial"/path
        for d,digest in ((old,BASE),(new,SHA)):
            check((d/"sha256.txt").read_text().strip()==digest,"Changed spell replay")
        names=[p.name for p in old.iterdir()if p.suffix in (".tsv",".bin")or
               p.name in ("speech.png","11199-label.png")]
        check(any(f in names for f in ("frames.bin","battle.bin","combat.bin")),"Missing actors")
        for f in names:
            a,b=[(d/f).read_bytes()for d in (old,new)]
            if f=="clocks.tsv" and path=="c0":
                check(a.count(b"10572 C23817 3778311466 174")==1,"Unknown C0 event")
                a=a.replace(b"10572 C23817 3778311466 174",b"10572 C23817 3778312088 175")
            check(a==b,"Earlier spell changed at "+path+"/"+f)
        report[path]=len(names)
    return report


def verify(folder):
    base,image=[(folder/side/"test.sfc").read_bytes()for side in ("control","trial")]
    check(r.sha(image)==SHA and apply(base)==image,"Wrong protected position trial")
    for side in ("control","trial"):
        check((folder/side/"start.mss").read_bytes()==(guard.TRIAL/"spells/trial/start.mss").read_bytes(),
              "Different assisted checkpoint")
    return dict(parent=BASE,trial=SHA,slots={k:compare(folder,k)for k in m.CASES},
                item=item(folder),earlier=earlier(folder))


def gallery(folder):
    from base64 import b64encode
    import json
    report=verify(folder)
    sections={
        "sarah38":("Sarah · Squall","Assisted water school and six MP. The command and speech use the same lettering as Thomas."),
        "life":("Thomas · Water of Life after Squall","Assisted second spell. One extra cell allows the second command to fit. The announcement stays in place."),
        "none":("Julian · Sunshine","Controller only from power-on. Julian chooses None as his signature weapon and has five MP."),
        "wind":("Thomas · Squall after Wind Dart","Assisted school flags. Squall appears below Wind Dart in the seven-cell panel."),
        "plain38":("Thomas · Squall","Original first spell. There are no observer edits to this list."),
    }
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle spell positions · Five replays</title><style>
body{background:#10171f;color:#ecf4ff;margin:auto;max-width:1120px;font:16px/1.5 system-ui;padding:18px}
h1,h2,h3{color:#ffdd93;margin:8px 0}a,small{color:#ade1fc}
article{background:#1e2b37;border-radius:9px;padding:16px;margin:18px auto}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:14px}
img{display:block;width:100%;image-rendering:pixelated;margin:8px 0}
</style><h1>Battle spells · Five positions</h1>
<p>All five cases use the protected Magnolia reader as the control. Each column contains a Mesen command frame and the corresponding announcement.</p>
<a href="../../review.html">Review margins across 42 spells</a>''']
    for key,(title,explanation) in sections.items():
        shot="second" if key in ("wind","life")else "command"
        record=report["slots"][key]
        out.append(f'<article><h2>{title}</h2><p>{explanation}</p><small>{record["frames"]:,} matched frames · {record["mp"][0]} → {record["mp"][1]} MP</small><div class="pair">')
        for side,label in (("control","Protected Magnolia"),("trial","Position trial")):
            out.append(f'<div><h3>{label}</h3>')
            for name in (shot,"speech"):
                path=f"{side}/{key}/{name}.png"
                src=b64encode((folder/path).read_bytes()).decode()
                out.append(f'<a href="{path}"><img src="data:image/png;base64,{src}" alt="{label} {title} {name}"></a>')
            out.append('</div>')
        out.append('</div></article>')
    out.append('</html>')
    (folder/"index.html").write_text("\n".join(out))
    (folder/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report
