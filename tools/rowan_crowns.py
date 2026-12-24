"""Place WP and MP next to the Japanese crowns in the equipment panel."""
from . import digits_rowan as tech, digits_rowan_crowns as study, profile_guard
from . import regression as r, status_panel as panel
from .remaster import check

REPLACEMENTS={
    panel.DATA:"8dfcbcff51cf89ef211070577d587e65345a03e511fc9ea78094d6f5b9a7f617",
    panel.LAYOUT:"d83840a5c8e0102c89c6b972098936a78ed7c2140017b74a50eb58c8677901da",
}
WORDS=("WP","MP")
OLD=("Tech","Spell")
PREFIX=352


def labels(words=WORDS):
    return b"".join(panel.tiles(word,2) for word in words)


def _pieces(image,reverse):
    profile_guard.sources(image)
    data,layout=[bytearray(image[p:p+tech.lp.LENGTHS[p]]) for p in (panel.DATA,panel.LAYOUT)]
    src,dst=(WORDS,OLD) if reverse else (OLD,WORDS)
    check(data[PREFIX:PREFIX+128]==labels(src)[::2],"Changed equipment point labels")
    data[PREFIX:PREFIX+128]=labels(dst)[::2]
    for pos,prior in ((34,bytes.fromhex("70 02 74 02 64 02")),(43,bytes.fromhex("78 02 7c 02 64 02"))):
        moved=prior[-2:]+prior[:-2]
        check(layout[pos:pos+6]==(moved if reverse else prior),"Changed equipment point map")
        layout[pos:pos+6]=prior if reverse else moved
    out=[(panel.DATA,bytes(data)),(panel.LAYOUT,bytes(layout))]
    for p,block in out:
        check(r.sha(block if reverse else image[p:p+len(block)])==REPLACEMENTS[p],
              "Changed Rowan equipment panel")
    return out


def edits(image):
    return _pieces(image,False)


def apply(image):
    return tech._patch(image,edits(image))


def control(image):
    old=tech._patch(image,_pieces(image,True))
    check(apply(old)==image,"Incorrect WP/MP control")
    return old


def active(image):
    """Require the exact pair of full spans for either supported version."""
    if image[panel.DATA+PREFIX:panel.DATA+PREFIX+128]==labels()[::2]:
        _pieces(image,True)
        return True
    _pieces(image,False)
    return False


def replay(root,base,image):
    """Record the actual equipment code. No preview labels or video writes."""
    check(apply(base)==image,"Expected only the WP and MP changes")
    for variant,cart in (("trial",image),("control",base)):
        room=None
        for points,maximum in reversed(study.VALUES):
            folder=root/variant/str(points)
            study.capture(folder,cart,points,maximum,room=room)
            if room is None:
                room=folder/"room.mss"


def _compare(a,b,key):
    from PIL import ImageChops
    diff=ImageChops.difference(a,b)
    if key in study.KEYS:
        i=study.KEYS.index(key)
        for screen,variant in ((a,"current"),(b,"short")):
            check(tech._crown(screen)==study.ROWS[variant][i],"Wrong crown or point label")
        diff.paste(0,tech.CROWN_BOX)
    diff.paste(0,(32,30,112,98))
    check(diff.getbbox() is None,f"Unexpected crown pixels on {key} at {diff.getbbox()}")


def verify(root,base,image):
    """Check the earlier and approved pixel references on independent executions."""
    check(apply(base)==image,"Wrong crown control")
    for points,maximum in study.VALUES:
        before,after=[root/variant/str(points) for variant in ("control","trial")]
        for folder,cart in ((before,base),(after,image)):
            check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Wrong crown recording")
            study._trace(folder,"current",f"{points}/{maximum}")
            check(not (folder/"labels.bin").exists(),"Preview tiles in actual game test")
            for i,key in enumerate(study.KEYS):
                pairs=[(0,0),(0,0)]
                pairs[i]=(points,maximum)
                party=(folder/(key+".bin")).read_bytes()
                check(len(party)==256 and party[0]==7 and party[2]==4 and
                      party[26:30]==bytes(pairs[0]+pairs[1]),"Wrong Katarina fixture")
                study._numbers(panel.screenshot(folder,key),cart,"current",pairs)
        check(r.read_trace(before)==r.read_trace(after),"Changed crown visit timing")
        for i in (1,2):
            name=f"english{i}.bin"
            old,new=[(f/name).read_bytes() for f in (before,after)]
            check(len(old)==3072 and old[1792:2048]==labels(OLD) and
                  new==old[:1792]+labels()+old[2048:],"Changed WP/MP graphics packet")
        for _,key in panel.SCREENS:
            if key=="profile" and points!=255:
                continue
            name=key+".bin"
            check((before/name).read_bytes()==(after/name).read_bytes(),"Changed party at "+key)
            _compare(panel.screenshot(before,key),panel.screenshot(after,key),key)
    return dict(crowns=list(WORDS),x=304,clearance=4,screens=4,panels=11,
                values=list(study.VALUES),timing=[8050,8230])


def gallery(root,target):
    import base64
    rows=[]
    for points,maximum in reversed(study.VALUES):
        for key,word in zip(study.KEYS,WORDS):
            title=f"{word} crown · {points}/{maximum}"
            rows.append(f'<h2>{title}</h2><div class="pair">')
            for variant,caption in (("control","Previous labels"),("trial","WP and MP")):
                data=(root/variant/str(points)/(key+".png")).read_bytes()
                src=base64.b64encode(data).decode()
                img=f'<img src="data:image/png;base64,{src}" alt="{title}, {caption}">'
                rows.append(f'<figure><figcaption>{caption}</figcaption><div class="crop">{img}</div>'
                            f'<details><summary>Full screen</summary>{img}</details></figure>')
            rows.append('</div>')
    digest=(root/"trial/255/image.sha256").read_text().strip()
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Equipment · WP and MP crowns</title>
<style>body{max-width:1120px;margin:auto;padding:16px;background:#f5f4ed;color:#16313b;font:16px/1.5 system-ui}
header{padding:20px;background:#183c42;color:#fff9f0;border-radius:12px}
h1,h2{font:34px/1.2 Georgia,serif;margin:6px 0}h2{font-size:26px;margin-top:24px}p{max-width:84ch}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0}figcaption{font-weight:650}
summary{cursor:pointer;color:#00655c;margin:5px 0}img{width:100%;height:auto;image-rendering:pixelated;display:block}
.crop{position:relative;aspect-ratio:192/68;overflow:hidden}
.crop img{position:absolute;width:266.666667%;left:-137.5%;top:-182.352941%}
footer{margin-top:25px;overflow-wrap:anywhere}@media(max-width:680px){.pair{grid-template-columns:1fr}}</style>
<header><h1>WP and MP crowns</h1><p>Both labels now start four pixels after the crown.
The two cartridges draw identical numbers. Each pair shows the game’s Equipment screen with and without
the label change. Open a full screen to see Katarina’s panel.</p></header><main>"""+
        "".join(rows)+"""</main><footer><p>Assisted Mesen captures at frames 8050 and 8230.
Temporary point totals give Katarina each crown in turn and exercise three-digit values.
The game draws both panels and their crowns.</p>"""+f'Rowan SHA-256 <code>{digest}</code></footer></html>')
