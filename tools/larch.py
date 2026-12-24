"""Combine guarded Yew translations for private testing."""
from . import juniper_merge, yew_rumors as forest, yew_loanne as palace, yew_equipment as gear
from .remaster import check

yew=forest.yew
r=forest.r
ROOT=r.WORK/"larch"


def build(base):
    out=bytearray(forest.build(base))
    scene=palace.build(base)
    check(r.sha(scene)==palace.SHA,"Unexpected palace")
    juniper_merge.overlay(out,base,scene,[(palace.SLOT,palace.SLOT+5),(0x533978,0x53397c),
        (0x534000,0x535000),(0x540800,0x540a00),(0x542320,0x542322),(0x542467,0x542469),
        (0x542370,0x542374),(0x5423f0,0x5423f4)])
    return yew.join(out,base,gear.edits(base))

SHA="cbe28246593ec92d6085aa3dc9d3af92340bc5c7653a4b787e2fb95f44013bb5"


def combined(base):
    from . import yew_defense as defense, yew_magic as magic
    first=build(base)
    equipment=gear.apply(base)
    check(r.sha(first)==SHA and r.sha(magic.apply(base))==magic.SHA,"Unexpected intermediate overlay")
    a,b=defense.edits(equipment),magic.edits(base)
    last=yew.join(yew.join(first,equipment,a),base,b)
    check(last==yew.join(yew.join(first,base,b),equipment,a),"Interacting overlays")
    return last


FULL="f35a29351c7f0e08aed11466bec3b92d6ce537f9d6db0e0a091c3d3222855df6"


def replay(root,image):
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    from . import yew_magic as magic
    check(r.sha(image)==FULL,"Unexpected joint trial")
    root.mkdir(parents=True,exist_ok=True)
    check(not (root/"test.sfc").exists() or (root/"test.sfc").read_bytes()==image,"Existing test ROM")
    (root/"test.sfc").write_bytes(image)
    def halls():
        dest=root/"palace"
        palace.capture(dest/"trial",image,candidate=FULL)
        for text in palace.EDITS:
            palace.capture(dest/"assisted"/text,image,dest/"trial/entry.bin",text,candidate=FULL)
    def names(hero):
        shutil.copytree(forest.ROOT/"paired"/hero/"before",root/hero/"before")
        forest.capture(root/hero/"after",image,hero)
    def spells():
        d=root/"magic"
        magic.a.art.capture(d,image)
        (d/"test.sfc").write_bytes(image)
        for slot in magic.ROWS:
            for scene in magic.SCENES:
                magic.inventory.spell_menu.capture(d/scene/f"{slot:02x}",image,script="yew_magic.lua")
        for k in magic.a.PINS:
            magic.inventory.spell_menu.capture(d/f"{k:02x}",image,script="ash_actions.lua")
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(halls),pool.submit(spells),
              pool.submit(yew.ash.army_next.capture,root/"army",image,candidate=FULL),
              pool.submit(magic.a.spells.follow,root,image)]
        jobs.extend(pool.submit(names,h) for h in forest.HEROES)
        for job in jobs:
            job.result()


def regression(root,image,parts):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(image)==FULL,"Unexpected joint trial")
    ash=yew.ash
    def battles():
        for name,index,script,_ in yew.items.cypress.battles():
            yew.items.cypress.join.skills.creation_cedar.capture(root/name,image,index,driver=script)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(ash.pine.join.compatibility,root/"safety",*parts[:2],image),
              pool.submit(yew.items.intro.capture_pair,root/"opening",ash.pine.join.elm.ROM.read_bytes(),image),
              pool.submit(battles)]
        for job in jobs:
            job.result()


def story(root):
    image=(root/"test.sfc").read_bytes()
    check(r.sha(image)==FULL,"Wrong Larch")
    data=dict(army=forest.campaign(root/"army",FULL),heroes={h:forest.pair(root,h,FULL) for h in forest.HEROES})
    # The longer run switches to palace logging one frame before the short run stops.
    trial=root/"palace/trial"
    reference=palace.ROOT/"evidence"
    for n in ("trace.tsv","battle.tsv"):
        check((trial/n).read_bytes().splitlines()==(root/"army"/n).read_bytes().splitlines()[:-1],
              "Campaign changed before the palace")
    scene=palace.verify_pair(reference)
    for p in (reference/"trial").iterdir():
        if p.name!="trace.tsv" and p.suffix in (".bin",".json",".tsv",".png"):
            check(p.read_bytes()==(trial/p.name).read_bytes(),"Changed palace "+p.name)
    check(palace.panels(trial)==scene["pixels"],"Wrong palace pixels")
    data["palace"]=scene
    data["names"]=palace.assisted(root/"palace",candidate=FULL)
    return data


def safety(root,parts,image):
    ash=yew.ash
    row,parent,source,_,expanded=parts
    info=ash.pine.army.compile_events(ash.pine.join.skills.CART.read_bytes())
    return ash.pine.join.verify_safety(root/"safety",row,parent,source,expanded,image,candidate=FULL,
                          orders=info,radom=True,loanne=True,compact=ash.party.menu,larch=True)


def encounters(root,image):
    from . import forest_outcome as fo
    check(r.sha(image)==FULL,"Wrong item cartridge")
    frames=shots=0
    check(image[:0xffdc]==forest.ROM.read_bytes()[:0xffdc] and
          image[0xffe0:0x50000]==forest.ROM.read_bytes()[0xffe0:0x50000],"Changed RNG or battle code")
    cases=[]
    fo.schedule()
    for i in range(8):
        old,new=[d/"forest"/str(i) for d in (yew.ROOT/"trial",root)]
        recorded=fo.record(old,yew.SHA,i)
        case=fo.compare(recorded,fo.record(new,FULL,i),i)
        cases.append(case)
        frames+=len(recorded)//fo.S
        for label in fo.forest.frames(i,True,None).values():
            if (old/(label+".png")).read_bytes()!=(new/(label+".png")).read_bytes():
                offset={"back":1220,"roaming":1470,"later":2570}.get(label)
                check(offset and case["roaming"] and case["roaming"]<=fo.forest.EVENTS[i][2]+offset,
                      "Unexpected item image "+label)
                case.setdefault("changed_later",[]).append(label)
            shots+=1
    fo.check_shift(v["next_delta"]for v in cases)
    return dict(frames=frames,screens=shots,cases=cases)


def exits(root,*,capture=False):
    from concurrent.futures import ThreadPoolExecutor
    from . import ash_roam as walk
    from unittest.mock import patch
    with patch.dict(walk.CARTS,{"larch":(root,FULL)}):
        if capture:
            with ThreadPoolExecutor(3) as pool:
                list(pool.map(lambda i:walk.capture(root/"delays",("larch",i)),range(8)))
        results=[]
        for i in range(8):
            old=walk.samples(walk.ROOT,i,"after")
            new=walk.samples(root/"delays",i,"larch")
            results.append([walk.pair(a,b)for a,b in zip(old,new)])
        return results


def openings(root):
    original=yew.items.intro
    f=original.f
    ref=yew.ROOT/"trial/opening"
    report=original.verify_pair(ref,yew.ash.pine.join.elm.SHA,yew.SHA)
    for hero,hold in original.CAMP_HOLD.items():
        dirs=[p/f"{hold}-300"/hero for p in (ref,root/"opening")]
        a,b=[bytes(f.read(folder,sha,hero,"wait"))for folder,sha in zip(dirs,(yew.SHA,FULL))]
        if hero=="julian":
            start,stop,n,digest=25069,25165,97,"eb9d337604e97bb370f870cf48424cf9c1fb9fd6c814d07b682175c7db70f40d"
        else:
            start,stop,n,digest=22819,22888,52,"ee365379870af59a66603be66e3388d1f15264280e34833e9be5974ff356c867"
        check(r.sha(b)==digest,"Unrecognized forest route")
        changed=[i for i in range(0,len(a),f.SIZE)if a[i:i+f.SIZE]!=b[i:i+f.SIZE]]
        check(len(changed)==n and all(start<=f.FIRST+i//f.SIZE<=stop and
              a[i:i+1280]==b[i:i+1280] and a[i+1281:i+1294]==b[i+1281:i+1294] and
              a[i+1300:i+f.SIZE]==b[i+1300:i+f.SIZE] for i in changed),"Changed opening outside script")
        check(f.supplies(b,hero)==report[hero]["inventory"] and
              all((dirs[0]/(tag+".png")).read_bytes()==(dirs[1]/(tag+".png")).read_bytes()
                  for tag in f.shots(hero,"wait").values()),"Changed opening inventory or screen")
        report[hero]["script_frames"]=n
    return report


def spells(root):
    from . import yew_magic as magic
    d=root/"magic"
    source=magic.ROOT/"pair"
    check(r.sha((d/"test.sfc").read_bytes())==FULL,"Wrong magic image")
    cases=[]
    for slot in magic.ROWS:
        for scene in magic.SCENES:
            item=magic.compare(source,slot,scene,trial=d,candidate=FULL)
            shift=magic.INTERRUPTS.get((slot,scene))
            check(item["interrupt"]==([(pc,*shift) for pc in ("C23813","C23817")] if shift else []),
                  "Unexpected magic interrupt")
            cases.append(item)
    for slot in (None,*magic.a.PINS):
        sub="" if slot is None else f"{slot:02x}"
        left,right=source/"trial"/sub,d/sub
        check((left/"sha256.txt").read_text().strip()==magic.SHA and
              (right/"sha256.txt").read_text().strip()==FULL,"Wrong spell candidate")
        files=("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png") if not slot else (
               "battle.bin","actions.tsv","speech.png")
        if slot in (None,0xc0):
            magic.a.prior(left,right,"Squall" if not slot else "Water of Life",yew=True)
        else:
            _,_,name,width,_=magic.a.ROWS[slot]
            magic.a.command(*(magic.a.art.picture(p/"command.png") for p in (left,right)),name,width)
        check(all((left/k).read_bytes()==(right/k).read_bytes()for k in files),"Changed previous spell "+sub)
    return dict(cases=cases,frames=sum(v["frames"]for v in cases),previous=14000)


def names(root,image):
    from . import camp_widths
    check(r.sha(image)==FULL,"Unknown Larch")
    yew.ash.camp_spaces.capture(root/"camp",image)
    camp_widths.capture(root/"camp/widths",image,candidate=FULL)


def camp_names(root,image):
    from itertools import groupby
    from PIL import Image,ImageChops
    import zlib
    from . import camp_widths
    c=yew.ash.camp_spaces
    events=c.camp.literal.compile_events(r.rom_bytes())
    camp=root/"camp"
    check(r.sha(image)==FULL and image==(camp/"test.sfc").read_bytes(),"Wrong keyboard image")
    result={}
    def changes(s):
        return [key for key,g in groupby(s)]
    for h,t in c.camp.WALKS:
        left,right=[d/h/t for d in (yew.ROOT/"trial/camp",camp)]
        check((left/"sha256.txt").read_text()==yew.SHA,"Wrong keyboard control")
        data,_=c.camp.verify_one(camp,image,h,t,events[c.names.OUTCOME[h]],candidate=FULL,five=True)
        def route(path):
            rows=[v.split()for v in (path/"trace.tsv").read_text().splitlines()]
            state=zlib.decompress((path/"states.z").read_bytes())
            check(len(state)==1283*len(rows),"Incomplete keyboard run")
            index=next(i for i,x in enumerate(rows)if x[1]=="84F")
            start=next(i for i,x in enumerate(rows)if x[1]=="852")
            party=changes(state[k:k+778]+state[k+782:k+1282]for k in range(0,len(state),1283))
            milestones=[int(next(v[0]for v in rows if v[1]==event))for event in ("852","853","B35")]
            return (rows[:index],state[:1283*index],party,changes(v[1]for v in rows),
                    changes(tuple(v[1:])for v in rows[start:])),milestones
        a,old=route(left)
        b,new=route(right)
        delta=31 if (h,t) in (("monika","Luna"),("sarah","WWWWWWWW")) else 0
        check(a==b and [n-o for n,o in zip(new,old)]==[delta,30 if delta else 0,delta],"Different camp, party or RNG "+h+t)
        check({x.name for x in left.glob("*.png")}=={x.name for x in right.glob("*.png")},"Changed captures")
        for x in left.glob("*.png"):
            y=right/x.name
            if x.read_bytes()!=y.read_bytes():
                check((h,t,x.name)==("monika","Luna","end.png") and
                      ImageChops.difference(*[Image.open(q).convert("RGB")for q in (x,y)]).getbbox()==(242,18,256,42),
                      "Unexpected keyboard image "+x.name)
        result[h+"-"+t]=dict(data,delay=delta)
    widths=camp_widths.verify(camp/"widths",image,candidate=FULL,controls=camp)
    return dict(walks=result,widths=widths)


def complete(root):
    from . import larch_menus,ash_roam
    image=combined(forest.ROM.read_bytes())
    check(r.sha(image)==FULL and image==(root/"test.sfc").read_bytes(),"Wrong Larch evidence")
    parts=yew.ash.pine.join.elm.builds()
    check(yew.images()[1]==forest.ROM.read_bytes(),"Changed Yew parent")
    data=story(root)
    data.update(sha256=FULL,camp=camp_names(root,image),openings=openings(root),
                spells=spells(root),forest=encounters(root,image))
    data["menus"]=larch_menus.verify(larch_menus.ROOT,image)
    data["items"]=yew.items.cypress.verify_battles(root,image,candidate=FULL)
    pairs=exits(root)
    data["delays"]=dict(total=ash_roam.counts(sum(pairs,[])),items=[ash_roam.counts(x)for x in pairs],runs=pairs)
    data["safety"]=safety(root,parts,image)
    return data


def stage(image):
    import tempfile,os
    from pathlib import Path
    check(r.sha(image)==FULL,"Wrong Larch image")
    target=r.WORK/"larch-hardware/RS3-Larch-ExHiROM.sfc"
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent)as tmp:
            file=Path(tmp)/target.name
            file.write_bytes(image)
            check(file.read_bytes()==image,"Staging failed")
            os.link(file,target)
    check(target.read_bytes()==image,"Another test ROM has this name")
    return target


if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    from . import larch_review
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--capture",type=Path)
    group.add_argument("--recheck",type=Path)
    parser.add_argument("--stage",action="store_true")
    args=parser.parse_args()
    root=(args.capture or args.recheck).resolve()
    if args.capture:
        check(not root.exists(),"Choose an unused evidence folder")
        image=combined(forest.ROM.read_bytes())
        replay(root,image)
        regression(root,image,yew.ash.pine.join.elm.builds())
        names(root,image)
        exits(root,capture=True)
    report=complete(root)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    larch_review.render(root,report)
    print(report["sha256"],report["delays"]["total"])
    if args.stage:
        print(stage((root/"test.sfc").read_bytes()))
