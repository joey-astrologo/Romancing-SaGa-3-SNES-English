"""Use the typed-name lettering on the default Monika camp lines."""
from . import holly, camp_aspen as old, camp_widths
from .remaster import check

r=holly.r
ROOT=r.WORK/"holly-monika"
CART=holly.ROOT/"paired/test.sfc"
camp=holly.larch.yew.ash.camp_spaces
LINES=("Monika,","Monika, I do not wish","Monika further north to")


def edits(image,*,delay=7):
    check(r.sha(image)==holly.SHA,"Expected Holly")
    check(image[0x21a940:0x21aa00]==old.masks(True) and
          r.sha(image[0x2f3a80:0x2f3b40])=="66f4c8cbf72d64d660a0596d83a25b8330951be93702bbaca05610e5854f4262",
          "Wrong default masks")
    check(image[0x453058:0x453061]==bytes.fromhex("c9f704d0045c7b58e1") and
          image[0x555000:0x555200]==image[0x155000:0x155200],"Unexpected warning handler")
    clone=image[0x215872:0x2158c3]
    check(clone.count(bytes.fromhex("bf40a9e1"))==1,"Changed greeting masks")
    clone=clone.replace(bytes.fromhex("bf40a9e1"),bytes.fromhex("bf005155"))
    # The original 3-cell name masks stop at x47. Include the beginning of
    # the next word there and let the script pick up at the x48 boundary.
    def masks(i):
        return old.name_window.default_masks(LINES[i],old.batch.FONT,3 if not i else 8)[:192]
    warning=old.blocks(LINES[1],8)[3:]
    escort=old.blocks(LINES[2],8)[3:]
    # Padding keeps each lookup and block address stable for custom names.
    warning[0]=bytes([warning[0][0]+4,128])+warning[0][1:]
    escort[-1]+=bytes([128,128])
    escort.append(bytes([0x52,128]))
    for pos,blocks in ((0x4204fa,warning),(0x42061f,escort)):
        for block in blocks:
            check(0x50<=image[pos]<=0x5f and all(x>=128 for x in image[pos+1:pos+len(block)]),
                  "Marker no longer matches the original span")
            pos+=len(block)
        check(image[pos]==0x24,"Changed text boundary")
    check(delay in range(0,32),"Unexpected warning timing")
    # This short bridge is entered only at the warning name. The third
    # block still leaves through the original fallback with its own cursor.
    target=bytes.fromhex("5c095055")
    bridge=[(0x555080,b"\xea"*delay+target)] if delay else []
    return bridge+[(0x21a940,masks(0)),(0x2f3a80,masks(2)),(0x45305d,bytes.fromhex("5c805055") if delay else target),
            (0x555000,clone),(0x555100,masks(1)),(0x4204fa,b"".join(warning)),(0x42061f,b"".join(escort))]


def build(image,*,delay=7):
    return holly.larch.yew.join(image,image,edits(image,delay=delay))


def capture(root,image):
    from concurrent.futures import ThreadPoolExecutor
    def typed():
        camp.capture(root/"camp",image)
        camp_widths.capture(root/"camp/widths",image,candidate=r.sha(image))
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        a=pool.submit(typed)
        b=pool.submit(holly.enemy.capture,root/"army",image,candidate=r.sha(image))
        a.result()
        b.result()


SHA="5dc62de75e9554b9975492bca09220cdcf7c39e978961b1bc1568ee0ee70e1b6"
CHANGED={"420063":0,"4200d8":0,"420549":1,"420650":2,"4206af":2}
AREAS=((26,15,61,30),(26,47,134,62),(16,47,150,60))


def army(folder,candidate):
    old=CART.parent/"trial"
    control=holly.enemy.army.read(old,holly.SHA)
    actual=holly.enemy.army.read(folder,candidate)
    check(control==actual,"Changed army timing or memory")
    check(all((old/(n+".png")).read_bytes()==(folder/(n+".png")).read_bytes()
              for n in control[2].values()),"Changed army image")
    return len(actual[1])


def compare(before,after,default,candidate,*,age_check=None):
    from PIL import Image,ImageChops
    from itertools import groupby
    for d,sha in ((before,holly.SHA),(after,candidate)):
        check((d/"sha256.txt").read_text().strip()==sha,"Wrong name image")
    def files(d):
        return {f.name for f in d.iterdir()if f.suffix in (".z",".json",".tsv",".png")}
    check(files(before)==files(after) and {"states.z","core.json"}<=files(after),"Missing name recordings")
    different=[]
    from . import dill,dill_weather,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel
    compared=dill_weather.monika(after) if candidate==dill.SHA and after.name=='monika' else set()
    if candidate in (marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA) and after.name=='monika':
        from . import marjoram_checks
        compared=marjoram_checks.monika(after,build=sorrel if candidate==sorrel.SHA else chervil if candidate==chervil.SHA else coriander if candidate==coriander.SHA else tarragon if candidate==tarragon.SHA else rosemary if candidate==rosemary.SHA else parsley if candidate==parsley.SHA else oregano if candidate==oregano.SHA else marjoram)
    if candidate==fennel.SHA and after.name=='monika':
        from . import fennel_checks
        compared=fennel_checks.monika(after)
    if candidate==fennel.SHA and after.name=='ellen':
        from . import fennel_ellen
        compared=fennel_ellen.verify(after)
    for f in sorted(files(after)-compared):
        a,b=before/f,after/f
        if a.read_bytes()==b.read_bytes():
            continue
        if f in ("states.z","trace.tsv","dialogue.tsv"):
            from . import thyme,thyme_names,sage,dill,fennel
            check(candidate in (thyme.SHA,thyme.TUNED,sage.SHA,dill.SHA,fennel.SHA,marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA),"Unrecognized change in name replay")
            if after.name=='julian':
                from . import thyme_julian
                thyme_julian.compare(before,after,f)
            else:
                thyme_names.compare(before,after,f)
            continue
        if f=="profile.png" and age_check is not None:
            actor=after.parent.name if after.name=="trial" else after.name
            age_check(before,after,actor)
            continue
        check(default and b.suffix==".png" and b.stem in CHANGED,"Changed timing, keyboard or unrelated line "+f)
        i=CHANGED[b.stem]
        diff=ImageChops.difference(*[Image.open(q).convert("RGB")for q in (a,b)])
        check(diff.getbbox()==AREAS[i],"Pixels outside the name line")
        row=camp.names.line_mask(b,16,AREAS[i][1],208)
        check(row==camp.names.glyphs(LINES[i]),"Wrong name or following words")
        columns={x for x,y in row}
        runs=[len(list(g))for _,g in groupby(x in columns for x in range(1,max(columns)+1))]
        check(min(columns)==1 and runs[:11]==[8,1,5,1,5,1,2,1,5,1,5] and
              (not i or runs[13 if i==1 else 11]==5),"Wrong letter or word gap")
        different.append(b.stem)
    check(set(different)==(set(CHANGED) if default else set()),"Missing Monika comparison")
    return dict(changed=different,screens=sum(f.endswith(".png")for f in files(after)))


def verify(root,*,candidate=SHA,army_dir="army"):
    image=(root/"test.sfc").read_bytes()
    check(r.sha(image)==candidate and (candidate!=SHA or build(CART.read_bytes())==image),"Wrong camp build")
    data={}
    for hero,text in camp.camp.WALKS:
        a,b=[folder/"camp"/hero/text for folder in (CART.parent,root)]
        data[hero+"/"+text]=compare(a,b,hero!="monika",candidate)
    where=root/"camp/widths"
    widths=camp_widths.verify(where,image,candidate=candidate,controls=root/"camp")
    for key in ("420549","4206af"):
        default=root/"camp/sarah/Luna"/(key+".png")
        typed=where/("Monika-"+key+".png")
        check(camp.names.line_mask(default,16,47,208)==camp.names.line_mask(typed,16,47,208),
              "Different default and typed names")
    frames=army(root/army_dir,candidate)
    return dict(sha256=candidate,routes=data,joins=widths["gaps"],army=frames)


def gallery(root,report):
    import json,os
    check(report["joins"]==64 and report["army"]==19700,"Missing tests")
    page=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Monika · approved camp lettering</title>
<style>
body{max-width:1180px;margin:auto;padding:3vw;background:#11212b;color:#edf1e9;font:17px/1.5 system-ui}
h1,h2,strong{color:#ffda98}h1{font:clamp(2rem,6vw,4.5rem) Georgia;margin:.25em 0}
p{max-width:75ch}a,small{color:#90e3ca}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:1.5em}
img{display:block;image-rendering:pixelated;width:100%}figure{margin:0}figcaption{margin:.8em 0}
.zoom{aspect-ratio:144/20;overflow:hidden;margin-bottom:10px}.zoom img{width:177.77778%}
</style><small>WAR CAMP &nbsp; / &nbsp; IN-GAME CAPTURES</small><h1>Monika</h1>
<p><strong>B is the approved version.</strong> The name now starts on the same column as the other dialogue. The letters have one blank pixel between them. Five pixels separate words in the warning and the escort request.</p>
<p>Both sides show the default name on Sarah’s route. Each enlarged detail comes from the full frame underneath. Open any frame for its native size.</p>''']
    def panel(file,title,top):
        path=os.path.relpath(file,root)
        page.append(f'<figure><figcaption>{title}</figcaption><a href="{path}"><div class="zoom"><img alt="" style="transform:translate(-3.125%,-{(top-2)*100/224}%)" src="{path}"></div><img src="{path}" alt="{title}"></a></figure>')
    for key,title in (("4206af","The escort request"),("420549","The warning"),("420063","The greeting")):
        page.append(f"<h2>{title}</h2><section>")
        top=AREAS[CHANGED[key]][1]
        panel(CART.parent/"camp/sarah/Luna"/(key+".png"),"A · Previous default · two pixels",top)
        panel(root/"camp/sarah/Luna"/(key+".png"),"B · New default · one pixel",top)
        page.append("</section>")
    page.append('<h2>Same spelling, two renderers</h2><p>The right-hand image uses a checkpoint with Monika entered as a custom name. Every foreground pixel on the selected line matches.</p><section>')
    panel(root/"camp/sarah/Luna/4206af.png","Default name · Sarah’s route",47)
    panel(root/"camp/widths/Monika-4206af.png","Custom name · assisted replay",47)
    page.append('''</section><p>Six keyboard runs · 238 screenshots · 64 word gaps · 19,700 army memory checks. <a href="results.json">Measurements</a></p></html>''')
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text("\n".join(page))
