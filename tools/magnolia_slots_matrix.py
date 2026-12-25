"""Compare all 116 spell replays directly with protected Magnolia."""
from . import magnolia_slots_more as slots, sycamore_wide as sw
from .remaster import check

r=slots.r
ROOT=slots.ROOT/"matrix"
BASE=slots.BASE
SHA=slots.SHA
PARENT=slots.CART.parent
CONTROL=PARENT/"spells/trial"


def capture(folder,workers=3):
    """Reuse the matched cold boots and common spell benchmark checkpoint."""
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    check(1<=workers<=3,"Unexpected Mesen concurrency")
    base=slots.CART.read_bytes()
    image=(slots.PROOF/"trial/test.sfc").read_bytes()
    check(image==slots.apply(base) and r.sha(image)==SHA,"Wrong guarded trial")
    cold=slots.PROOF/"trial/ordinary"
    sw.captured(cold,SHA)
    sw.captured(PARENT/"ordinary",BASE)
    check(r.sha((CONTROL/"start.mss").read_bytes())=="7c1daec67b2c326fa189ad8c4e0e978af52852bcffcbad9768aea3c0b0d72eaa",
          "Different control checkpoint")
    folder.mkdir(parents=True)
    shutil.copytree(cold,folder/"trial")
    shutil.copyfile(CONTROL/"start.mss",folder/"trial/start.mss")
    (folder/"trial/test.sfc").write_bytes(image)
    def run(job):
        _,path,script=job
        sw.h.levels.costs.spell_menu.capture(folder/"trial"/path,image,script=script)
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(run,[j for j in sw.jobs()if j[0]=="trial"]))


def timing(old,new):
    """Compare every draw probe, including the interrupt-return scratch bytes."""
    events={}
    for name in ("clocks.tsv","slots.tsv","light.tsv"):
        if not (old/name).exists():
            continue
        x,y=[(p/name).read_text().splitlines() for p in (old,new)]
        check(len(x)==len(y)>0,"Different probe count")
        changes=[]
        for i,(a,b) in enumerate(zip(x,y)):
            if a==b:
                continue
            first,second=a.split(),b.split()
            if name=="clocks.tsv":
                check(first[:2]==second[:2] and len(first)==len(second)==4,"Different action frame")
                changes.append([first[0],first[1],int(second[2])-int(first[2]),first[3],second[3]])
            elif name=="slots.tsv":
                check(first[:-1]==second[:-1],"Different command frame or register")
                changes.append([first[1],int(second[-1])-int(first[-1])])
            else:
                check(first[:4]+first[5:]==second[:4]+second[5:] and 225<=int(first[3])<=261,
                      "Different brightness, blanking or scanline")
                changes.append([i,int(second[4])-int(first[4])])
        if changes:
            events[name]=changes
    if (old/"slots.tsv").exists():
        saved={}
        for pc in ("C2380F","C23813","C23817"):
            a,b=[(p/("dp-"+pc+".bin")).read_bytes()for p in (old,new)]
            check(len(a)==len(b)==256 and a[:250]+a[253:]==b[:250]+b[253:],
                  "Changed command direct page")
            if a!=b:
                saved[pc]=[v[250:253][::-1].hex()for v in (a,b)]
        if saved:
            events["interrupt"]=saved
    return events


def paths():
    yield "ordinary",0xbf,""
    for side,path,_ in sw.jobs():
        if side!="trial":
            continue
        yield path.split("/")[0] if "/"in path else "assisted",int(path.split("/")[-1],16),path


def compare(folder,scene,k,path):
    old=CONTROL/path if path else PARENT/"ordinary"
    new=folder/"trial"/path
    sw.captured(old,BASE)
    sw.captured(new,SHA)
    def recorded(d):
        return {f.name for f in d.iterdir() if f.suffix in (".bin",".tsv") or
                f.name in ("command.png","speech.png","11199-label.png")}
    before=recorded(old)
    check(before==recorded(new) and "command.png" in before,"Incomplete spell recordings")
    for f in sorted(before):
        if f in ("command.png","slots.tsv","clocks.tsv","light.tsv") or f.startswith("dp-C238"):
            continue
        check((old/f).read_bytes()==(new/f).read_bytes(),"Changed "+path+"/"+f)
    timed=timing(old,new)
    if not path:
        check({"trace.tsv","use.tsv","labels.tsv","combat.bin","state.bin","11199-label.png"}<=before,
              "Missing ordinary recording")
        sw.wide.a.prior(old,new,"Squall",yew=True)
        return dict(name="Squall",slot="BF",scene=scene,cast=True,frames=2800,timing=timed)
    if k in sw.wide.a.PINS:
        check(r.sha((new/"battle.bin").read_bytes())==sw.wide.a.PINS[k][1] and
              "actions.tsv" in before and "clocks.tsv" in before,"Wrong action recording")
        name,cells=("Water of Life",5)if k==0xc0 else sw.wide.a.ROWS[k][2:4]
        sw.wide.a.command(*(sw.wide.a.art.picture(d/"command.png")for d in (old,new)),name,cells)
        outcome=dict(name=name,slot=f"{k:02X}",scene=scene,cast=True,frames=2800,timing=timed)
    else:
        check({"frames.bin","spell.tsv","slots.tsv","C23817.bin"}<=before,"Missing spell list data")
        cast="speech.png"in before
        if k in sw.SPELLS:
            name,w,cost=sw.SPELLS[k]
        else:
            name,_,w,cost=sw.wide.ROWS[k]
        start=sw.wide.parent.short.yew.MP[scene]
        enabled=start>0 if cost is None else start>=cost
        sw.wide._picture(old,new,name,9 if w==10 else w,enabled,False)
        raw=(new/"frames.bin").read_bytes()
        stride=sw.wide.parent.short.yew.STRIDE
        mp=raw[0x49c::stride]
        end=(0 if cost is None else start-cost) if cast else start
        check(len(raw)==stride*len(mp) and mp[0]==start and mp[-1]==end and
              set(mp)=={start,end},"Different MP or frame length")
        check(("C2CC37.bin" in before)==cast,"Speech capture missing")
        outcome=dict(name=name,slot=f"{k:02X}",scene=scene,cast=cast,frames=len(mp),
                     mp=[start,end],timing=timed)
    if outcome["cast"]:
        slots.m.measure(new/"speech.png",outcome["name"])
    return outcome


def compare_all(folder):
    base=slots.CART.read_bytes()
    image=(folder/"trial/test.sfc").read_bytes()
    check(image==slots.apply(base) and r.sha(image)==SHA,"Wrong position build")
    sw._match(folder/"trial",CONTROL,["start.mss"])
    rows=[compare(folder,*case)for case in paths()]
    names=sw.SOURCE.names(sw.SOURCE.CART.read_bytes())
    check({int(q["slot"],16):q["name"]for q in rows if q["cast"]}==
          {k:data["name"]for k,data in names.items()},"Missing Steam label")
    check(len(rows)==116 and sum(q["cast"]for q in rows)==57 and
          sum(q["frames"]for q in rows)==128510,"Wrong cases")
    return rows


def totals(rows):
    times=[q["timing"]for q in rows]
    probes=[c for t in times for c in t.get("clocks.tsv",[])]
    commands=[c for t in times for c in t.get("slots.tsv",[])]
    brightness=[c for t in times for c in t.get("light.tsv",[])]
    return dict(comparisons=len(rows),casts=sum(q["cast"]for q in rows),
                distinct=len({q["slot"]for q in rows}),frames=sum(q["frames"]for q in rows),
                clock_cases=sum(bool(t)for t in times),
                max_clock_change=max([abs(c[2])for c in probes]+[abs(c[1])for c in commands]),
                action_changes=len(probes),command_changes=len(commands),
                interrupt_changes=sum(len(t.get("interrupt",{}))for t in times),
                blank_changes=len(brightness),max_blank_change=max(abs(c[1])for c in brightness))


def verify(folder=ROOT):
    import json
    rows=compare_all(folder)
    digest=r.sha(json.dumps(rows,sort_keys=True).encode())
    check(digest==RESULT,"Unreviewed timing or state")
    return dict(parent=BASE,trial=SHA,summary=totals(rows),cases=rows)


def report(folder=ROOT):
    import json
    result=verify(folder)
    (folder/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result["summary"]

RESULT="b10671da764256fee8ef532e0f19e69f6224c6f6fdca3503df3ddfcea22119dc"
