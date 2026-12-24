"""Verify the live Caldawing name and ten more spells together on Larch."""
from . import larch, larch_magic as magic, yew_caldawing as enemy
from .remaster import check

r=larch.r
ROOT=r.WORK/"holly"


def build(base):
    check(r.sha(base)==larch.FULL,"Expected Larch")
    forest=enemy.SOURCE.read_bytes()
    c=enemy.build(forest)
    check(r.sha(c)==enemy.SHA,"Wrong monster overlay")
    previous=magic.CART.read_bytes()
    spells=magic.edits(previous)
    check(r.sha(magic.apply(previous))==magic.SHA,"Wrong spell overlay")
    def merge(cart):
        out=bytearray(cart)
        larch.juniper_merge.overlay(out,forest,c,[(enemy.SLOT,enemy.SLOT+5),
            (enemy.SHARED,enemy.SHARED+35),(0x535800,0x536800),(0x540a8e,0x540a93),
            (0x540b00,0x540d00),(0x3a5b04,0x3a5b08),(0x3a5b42,0x3a5b43)])
        return enemy.rumors.a.inventory_heading.checksum(out)
    image=larch.yew.join(merge(base),previous,spells)
    check(image==merge(larch.yew.join(base,previous,spells)),"Interacting overlays")
    return image


SHA="ad557b5ca9872325bc4de20c0e82b62614a80ae66d187b5dd4942715f8a7e6c0"


def campaign(root,image,*,candidate=SHA,prepared=False,spell_checks=None):
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(image)==candidate,"Wrong Holly cartridge")
    if not prepared:
        root.mkdir(parents=True)
    check(not (root/"test.sfc").exists(),"Existing trial")
    (root/"test.sfc").write_bytes(image)
    def route(mode,path):
        shutil.copytree(enemy.ROOT/"evidence"/path/"control",root/path/"control")
        enemy.capture(root/path/"trial",image,mode,candidate=candidate)
    def spells():
        d=root/"magic"
        magic.a.art.capture(d,image)
        (d/"test.sfc").write_bytes(image)
        if spell_checks:
            return spell_checks(d,image)
        for k in (*magic.ROWS,*magic.parent.ROWS):
            for scene in magic.parent.SCENES:
                magic.parent.inventory.spell_menu.capture(d/scene/f"{k:02x}",image,script="larch_magic.lua")
        for k in magic.a.PINS:
            magic.parent.inventory.spell_menu.capture(d/f"{k:02x}",image,script="ash_actions.lua")
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(halls,root,image,candidate=candidate),pool.submit(spells)]
        jobs.extend(pool.submit(route,k,p) for k,p in (("pulse",""),("slow","slow"),("thomas","thomas")))
        jobs.extend(pool.submit(larch.forest.capture,root/h,image,h)for h in enemy.HEROES)
        jobs.append(pool.submit(magic.a.spells.follow,root,image))
        for job in jobs:
            job.result()


def additional(root,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    from . import camp_widths
    check(r.sha(image)==candidate,"Wrong Holly cartridge")
    ash=larch.yew.ash
    parts=ash.pine.join.elm.builds()
    def names():
        ash.camp_spaces.capture(root/"camp",image)
        camp_widths.capture(root/"camp/widths",image,candidate=candidate)
    def items():
        cy=larch.yew.items.cypress
        for name,index,script,_ in cy.battles():
            cy.join.skills.creation_cedar.capture(root/name,image,index,driver=script)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(ash.pine.join.compatibility,root/"safety",*parts[:2],image),
              pool.submit(names),pool.submit(items)]
        for job in jobs:
            job.result()


def safety(root,image,*,candidate=SHA,throne=False):
    ash=larch.yew.ash
    row,parent,source,_,expanded=ash.pine.join.elm.builds()
    info=ash.pine.army.compile_events(ash.pine.join.skills.CART.read_bytes())
    return ash.pine.join.verify_safety(root/"safety",row,parent,source,expanded,image,candidate=candidate,
                         orders=info,radom=True,loanne=True,compact=ash.party.menu,larch=True,caldawing=True,throne=throne)


def approach():
    """The matching last forest press leaves the street clear, with a fight inside the gate."""
    palace=larch.palace
    keys,_,start=palace.actions()
    step=palace.CORE
    for f in range(start-palace.FIRST):
        if f<560:
            key=step.UP
        elif f<576 or f>=8842:
            key=None
        elif f%60<4:
            key=step.A
        else:
            key=step.UP if f>=3000 and f%60<15 else None
        keys[f]=key
    shots={palace.FIRST+i:label for i,label in ((-1,"loanne"),(300,"street"),(1200,"gate"),
           (3400,"guard"),(7640,"hall"),(8790,"walk"),(14401,"idle"))}
    keys=keys[:start-palace.FIRST-2668]+keys[start-palace.FIRST:]
    shots[14401+palace.FIRST-2668]=shots.pop(14401+palace.FIRST)
    return keys,shots,start-2668


def halls(root,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    palace=larch.palace
    before=(larch.ROOT/"full/test.sfc").read_bytes()
    check(r.sha(before)==larch.FULL and r.sha(image)==candidate,"Wrong city cartridges")
    d=root/"reunion"
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(palace.capture,d/side,cart,candidate=r.sha(cart),caldawing=True)
              for side,cart in (("control",before),("trial",image))]
        for job in jobs:
            job.result()
    for text in palace.EDITS:
        palace.capture(d/"assisted"/text,image,d/"trial/entry.bin",text,candidate=candidate,caldawing=True)


def forest(root,image):
    from . import forest_outcome as fo,camp_widths
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong Holly image")
    fast=enemy.verify_pair(root,candidate=SHA)
    slow=enemy.slow_pair(root/"slow",candidate=SHA)
    names={h:enemy.same_route(enemy.SOURCE.parent/h/"after",root/h,candidate=SHA)for h in enemy.HEROES}
    names["thomas"]=enemy.same_route(root/"thomas/control",root/"thomas/trial",candidate=SHA)
    for hero,text in larch.yew.ash.camp_spaces.camp.WALKS:
        before,after=[d/"camp"/hero/text for d in (larch.ROOT/"full",root)]
        check((before/"sha256.txt").read_text()==larch.FULL and (after/"sha256.txt").read_text()==SHA and
              all(p.read_bytes()==(after/p.name).read_bytes()for p in before.iterdir()
                  if p.suffix in (".png",".tsv",".json",".z")),"Changed keyboard route "+hero+text)
    widths=camp_widths.verify(root/"camp/widths",image,candidate=SHA,controls=root/"camp")
    frames=shots=0
    for i in range(8):
        a,b=[d/"forest"/str(i)for d in (larch.ROOT/"full",root)]
        data=fo.record(a,larch.FULL,i)
        check(data==fo.record(b,SHA,i),"Changed encounter gameplay")
        frames+=len(data)//fo.S
        for label in fo.forest.frames(i,True,None).values():
            check((a/(label+".png")).read_bytes()==(b/(label+".png")).read_bytes(),"Changed forest "+label)
            shots+=1
    return dict(campaign=fast,slow=slow,routes=names,widths=widths["gaps"],frames=frames,panels=shots)


def magic_panels(root,*,candidate=SHA):
    d=root/"magic"
    check(r.sha((d/"test.sfc").read_bytes())==candidate,"Wrong Thomas image")
    rows=[]
    for slot in magic.ROWS:
        for scene in magic.parent.SCENES:
            info=magic.compare(magic.ROOT,slot,scene,trial=d,candidate=candidate)
            check(not info["interrupt"],"Changed interrupt on new spell")
            rows.append(info)
    for sub in ("",*[f"{k:02x}"for k in magic.a.PINS],
                *(f"{scene}/{k:02x}"for k in magic.parent.ROWS for scene in magic.parent.SCENES)):
        left,right=magic.ROOT/"trial"/sub,d/sub
        check((left/"sha256.txt").read_text().strip()==magic.SHA and
              (right/"sha256.txt").read_text().strip()==candidate,"Wrong spell data")
        files=[f for f in left.iterdir()if f.suffix in (".bin",".tsv") or f.name in ("speech.png","11199-label.png")]
        check(len(files)>=3 and all(f.read_bytes()==(right/f.name).read_bytes()for f in files),"Changed "+sub)
        if sub in ("","c0"):
            magic.a.prior(left,right,"Water of Life" if sub else "Squall",yew=True)
        elif "/" in sub:
            scene,slot=sub.split("/")
            magic.parent.draw(left,right,int(slot,16),scene=="dim",False)
        else:
            _,_,name,cells,_=magic.a.ROWS[int(sub,16)]
            magic.a.command(*(magic.a.art.picture(p/"command.png")for p in (left,right)),name,cells)
    return dict(rows=rows,frames=sum(v["frames"]for v in rows),previous=11)


def reunion(root,*,candidate=SHA):
    palace=larch.palace
    folder=root/"reunion"
    left,right=folder/"control",folder/"trial"
    for d,sha,early in ((left,larch.FULL,"control"),(right,candidate,"trial")):
        rows,shots=palace.read(d,sha,earlier=2668)
        for file in ("trace.tsv","battle.tsv"):
            check((d/file).read_bytes().splitlines()==(root/early/file).read_bytes().splitlines()[:-1],
                  "Different campaign before Loanne")
    for f in left.iterdir():
        if f.name!="trace.tsv" and f.suffix in (".bin",".png",".tsv",".json"):
            check(f.read_bytes()==(right/f.name).read_bytes(),"Changed Loanne "+f.name)
    check([int(v[0])for v in rows if v[1]=="B45"]==[54553,58633,60013] and
          rows[60471-51629][1:4]==["860","050","224"] and
          rows[62815-51629][7]=="1" and all(v[1:5]==["B49","04C","248","424"] and v[7]=="0"
                                         for v in rows[62816-51629:]),"Changed palace entrance or return")
    info=palace.compile_event()
    return dict(frames=len(rows),battles=3,entry=60471,idle=62816,
                stops=palace.stops(rows,shots,info["waits"],earlier=2668),pixels=palace.panels(right),
                live=palace.live(rows,info,None),edits=palace.assisted(folder,candidate=candidate,earlier=2668))


def verify(root):
    image=build((larch.ROOT/"full/test.sfc").read_bytes())
    check(r.sha(image)==SHA,"Wrong joint image")
    result=dict(sha256=SHA,forest=forest(root,image),palace=reunion(root),magic=magic_panels(root))
    result["items"]=larch.yew.items.cypress.verify_battles(root,image,candidate=SHA)
    result["safety"]=safety(root,image)
    return result
