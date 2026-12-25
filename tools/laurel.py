"""Holly with the approved default Monika lettering. Keep the cost experiment separate."""
from . import holly_monika as spelling, larch_costs as costs
from .remaster import check

holly=spelling.holly
r=holly.r
ROOT=r.WORK/"laurel"


def costs_trial():
    base=costs.CART.read_bytes()
    old=holly.build(base)
    check(old==spelling.CART.read_bytes() and r.sha(costs.apply(base))==costs.SHA,"Wrong sources")
    image=holly.larch.yew.join(spelling.build(old),base,costs.edits(base))
    check(image==holly.larch.yew.join(holly.larch.yew.join(old,base,costs.edits(base)),old,spelling.edits(old)),
          "Overlapping changes")
    return image


COSTS_TRIAL="8b5e0f3c634a534d1ef418718d9399df99bf6d1f0df6965fb9d4a6669f18842b"


SHA=spelling.SHA


def build():
    parent=holly.build(costs.CART.read_bytes())
    image=spelling.build(parent)
    check(r.sha(image)==SHA,"Wrong Laurel")
    return image


def capture(root,image):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(image)==SHA and not root.exists(),"Expected Laurel and a new evidence folder")
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        first=pool.submit(holly.campaign,root,image,candidate=SHA,prepared=True)
        second=pool.submit(holly.additional,root,image,candidate=SHA)
        first.result()
        second.result()


def story(root,image,*,candidate=SHA,compare_items=None):
    check(r.sha(image)==candidate and (root/"test.sfc").read_bytes()==image,"Wrong Laurel image")
    report=spelling.verify(root,candidate=candidate,army_dir="trial")
    report["campaign"]=holly.enemy.verify_pair(root,candidate=candidate)
    report["reading"]=holly.enemy.slow_pair(root/"slow",candidate=candidate)
    report["palace"]=holly.reunion(root,candidate=candidate)
    heroes=(*holly.enemy.HEROES,"thomas/trial")
    report["forest"]={h.split("/")[0]:spelling.compare(spelling.CART.parent/h,root/h,
                      h not in ("julian","monika"),candidate)for h in heroes}
    report['encounters']=(compare_items or encounters)(root,candidate)
    return report


def encounters(root,candidate):
    from . import forest_outcome as fo
    count=screens=0
    fo.schedule()
    for i in range(8):
        a,b=[d/"forest"/str(i) for d in (spelling.CART.parent,root)]
        original=fo.record(a,holly.SHA,i)
        check(original==fo.record(b,candidate,i),"Changed encounter")
        count+=len(original)//fo.S
        for key in fo.forest.frames(i,True,None).values():
            check((a/(key+".png")).read_bytes()==(b/(key+".png")).read_bytes(),"Changed item "+key)
            screens+=1
    return dict(frames=count,panels=screens)


def verify(root):
    image=build()
    report=story(root,image)
    report["magic"]=holly.magic_panels(root,candidate=SHA)
    report["items"]=holly.larch.yew.items.cypress.verify_battles(root,image,candidate=SHA)
    report["safety"]=holly.safety(root,image,candidate=SHA)
    return report


def stage(image):
    import os,tempfile
    from pathlib import Path
    check(r.sha(image)==SHA,"Expected exact Laurel trial")
    target=r.WORK/"laurel-hardware/RS3-Laurel-ExHiROM.sfc"
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent)as tmp:
            source=Path(tmp)/target.name
            source.write_bytes(image)
            check(source.read_bytes()==image,"Staging changed the cartridge")
            os.link(source,target)
    check(target.read_bytes()==image,"Refusing to replace a different test image")
    return target


def gallery(root,report):
    import os,json
    check(report["sha256"]==report["safety"]["routing"]["sha256"]==SHA and
          report["army"]==19700 and report["magic"]["frames"]==28944,"Incomplete Laurel results")
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Laurel · Romancing SaGa 3</title><style>
:root{color-scheme:dark}body{max-width:1110px;margin:auto;background:#112125;color:#eff3ed;padding:3vw;font:17px/1.55 system-ui}
small,a{color:#a1e4cf}a{text-underline-offset:4px}h1,h2{color:#ffdc98;font:2em Georgia}
h1{font-size:clamp(4em,10vw,6em);margin:.15em 0}h2{border-top:1px solid #476962;padding-top:1em;margin-top:1.6em}
nav{display:flex;flex-wrap:wrap;gap:1.1em}p{max-width:76ch}code{overflow-wrap:anywhere}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:1em}figure{margin:0}
img{display:block;width:100%;image-rendering:pixelated}figcaption{margin:.9em 0 .5em}summary{cursor:pointer;color:#f8dc9b;padding:.7em 0}
</style>
<small>ROMANCING SaGa 3 &nbsp; / &nbsp; PRIVATE 8 MiB TRIAL</small>
<h1>Laurel</h1><p>All after images are emulator captures from this cartridge. Open an image for its native size. Some battle tests put a specific command in Thomas’s first slot to check its display.</p>
<nav><a href="#monika">Monika</a><a href="#forest">Khalid</a><a href="#palace">Loanne Palace</a><a href="#magic">Spells</a><a href="#checks">Checks</a></nav>''']
    def link(path):
        check(path.is_file(),str(path))
        return os.path.relpath(path,root)
    def pair(first,last,before,after):
        page.append("<section>")
        for file,label in ((first,before),(last,after)):
            path=link(file)
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img loading="lazy" src="{path}" alt="{label}"></a></figure>')
        page.append("</section>")
    page.append('<h2 id="monika">One spelling, one width</h2><p>The default now starts in the same column as the rest of the line. The new name has five one-pixel gaps between its letters. The warning and the request each have five pixels between words.</p>')
    for key,title in (("4206af","Escort"),("420549","Warning"),("420063","Greeting")):
        img="camp/sarah/Luna/"+key+".png"
        pair(holly.larch.ROOT/"full"/img,root/img,"Larch · "+title,"Laurel · "+title)
    pair(root/"camp/sarah/Luna/4206af.png",root/"camp/widths/Monika-4206af.png",
         "Laurel · Default name","Laurel · Custom name from an assisted checkpoint")
    page.append('<h2 id="forest">Khalid recognizes Caldawing</h2><p>The SFC reads the monster name from its original slot. Four pauses keep all of Steam’s English. A second run leaves three seconds between advances.</p>')
    pair(root/"control/page1.png",root/"trial/page1.png","Previous Japanese opening","Laurel · First pause")
    pair(root/"trial/page2.png",root/"trial/page3.png","Laurel · Second pause","Laurel · Third pause")
    pair(root/"control/page2.png",root/"trial/page4.png","Previous Japanese ending","Laurel · Fourth pause")
    page.append('<h2 id="palace">Back in Loanne</h2><p>The final forest button press matches on both cartridges. This timing leaves the street clear. The first fight starts inside the gate. All three fights, the timed greeting, eight advances and the return to control match on the two versions.</p>')
    for key,title in (("gate","First fight"),("page5","Khalid greets Katarina"),("idle","Control returns")):
        pair(root/"reunion/control"/(key+".png"),root/"reunion/trial"/(key+".png"),"Larch · "+title,"Laurel · "+title)
    page.append('<h2 id="magic">Ten more spells</h2><p>Thomas’s tested position now has 21 of the 42 English commands and announcements. The casts below use assisted selection, 99 MP and additional enemy HP. Separate tests exercise his original MP and unavailable commands.</p>')
    for slot,(name,_,_) in holly.magic.ROWS.items():
        for scene,file in (("list","command"),("assisted","speech"),("dim","command")):
            if scene=="assisted":
                page.append(f"<details><summary>{name} · Cast and disabled command</summary>")
            part=f"{scene}/{slot:02x}/{file}.png"
            label={"list":"Menu","assisted":"Cast","dim":"Disabled"}[scene]
            pair(holly.magic.ROOT/"control"/part,root/"magic"/part,"Previous · "+label,"Laurel · "+name)
        page.append("</details>")
    page.append('''<h2 id="checks">Coverage and limits</h2>
<p>The six protagonist comparisons include 189 screens outside the army route. The two army battles matched across 19,700 memory samples. The item runs matched across 54,517 frames. Three emulator cores passed 27 reloads. Physical validation is pending.</p>
<p>This build excludes the separate list costs, the newer throne-room scene, extra spell strips and second army report. Other routes, business text, menus and many later scenes still contain Japanese. Use a separate save.</p>''')
    page.append(f'<p><a href="results.json">Recorded checks</a> · <code>{SHA}</code></p></html>')
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text("\n".join(page))


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    task=cli.add_mutually_exclusive_group(required=True)
    task.add_argument("--capture",type=Path)
    task.add_argument("--recheck",type=Path)
    cli.add_argument("--stage",action="store_true")
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    if args.capture:
        capture(root,build())
    report=verify(root)
    gallery(root,report)
    print(SHA,report["safety"]["routing"])
    if args.stage:
        print(stage((root/"test.sfc").read_bytes()))
