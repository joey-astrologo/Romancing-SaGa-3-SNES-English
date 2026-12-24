"""Inventory page counter in the post-shop field menu."""
from . import shop_page as page, shop_join as join
from .remaster import check

r=join.r


def build(image):
    check(r.sha(image)==page.SHA,"Expected shop Page parent")
    check(image[0x5a6020:0x5a6025]==bytes.fromhex("7afaabe220"),"Changed inventory heading")
    check(image[0x5ccd00:0x5cce00]==image[0x1ccd00:0x1cce00],"Occupied field space")
    code=page.digits.name_entry.assemble("field_page")
    check(0<len(code)<=256,"Field hook overlaps shop")
    cart=bytearray(image)
    cart[0x5a6020:0x5a6025]=bytes.fromhex("5c00cd5cea")
    cart[0x5ccd00:0x5ccd00+len(code)]=code
    return join.banner.checksum(cart)


SHA="eed70f29bdef18899a4924491bec63ec5cd1dc029d539734939be791b0c291bf"
PAGES=(10230,10350,10470)


def replay(root,parent,trial):
    from concurrent.futures import ThreadPoolExecutor
    root.mkdir(parents=True)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(join.skills.creation_cedar.capture,root/("field-"+key),image,index,driver=driver)
              for key,image,index,driver in (("base",parent,3,"shop_exit.lua"),("final",trial,3,"shop_exit.lua"),
                   ("menu",trial,2,"item_help_menu.lua"),("exit",trial,2,"item_help_exit.lua"))]
        for job in jobs:
            job.result()


def verify(root,trial):
    from PIL import Image,ImageChops
    check(r.sha(trial)==SHA,"Wrong page trial")
    a,b=(root/("field-"+key) for key in ("base","final"))
    for folder,digest in ((a,page.SHA),(b,SHA)):
        check((folder/"image.sha256").read_text().strip()==digest,"Unexpected field page recording")
    rows=r.read_trace(a)
    check(rows==r.read_trace(b) and rows[-1]==(10800,"done","10800"),"Changed state or interrupt timing")
    states={f:v.split() for f,k,v in rows if k=="state"}
    lines=[int(v) for f,k,v in rows if k=="line"]
    check(list(states)==list(range(7860,10801)) and len(lines)==2363 and min(lines)>=225 and max(lines)<=261,
          "Missing field return frames")
    check([states[t][6] for t in PAGES]==["00","01","02"],"Wrong inventory pages")
    h=join.skills.helptext
    for frame in range(7950,10800,120):
        name=str(frame)
        check((a/(name+".bin")).read_bytes()==(b/(name+".bin")).read_bytes()
              and (a/(name+".bin")).stat().st_size==1280,"Party or items changed")
        before,after=(Image.open(d/(name+".png")).convert("RGB") for d in (a,b))
        diff=ImageChops.difference(before,after)
        if frame in PAGES:
            check(h.pixels(after,368,14,48)==h.bold("Page",21) and diff.getbbox()==(369,16,414,44),
                  "Incorrect heading on "+name)
        else:
            if frame in (9510,9630,9750,10110,10710):
                diff.paste(0,(85,84,91,91))
            check(not diff.getbbox(),"Changed non-page graphics on "+name)
    heading=join.banner
    original=heading.ROOT/"join/Inventory"
    checks=heading.compare(original/"menu",root/"field-menu",join.skills.CART.read_bytes(),trial,
                           "Inventory",expanded=True)
    checks["exit"]=heading.rows.verify_exit_pair(heading.rows.ROOT/"exit-control",root/"field-exit",SHA)
    return dict(sha256=SHA,frames=len(states),interrupts=len(lines),pages=len(PAGES),menu=checks)


def gallery(root,stats):
    import json
    cards=[]
    for i,frame in enumerate(PAGES,1):
        panels="".join(f'<a href="{d}/{frame}.png">{label}<br><img alt="{label} {i}" src="{d}/{frame}.png"></a>'
                       for d,label in (("field-base","Before"),("field-final","After")))
        cards.append(f"<h2>Page {i} of 3</h2><div>{panels}</div>")
    (root/"field.html").write_text("""<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width">
<title>Pages in the field inventory</title><style>body{font:17px/1.55 system-ui;background:#141621;color:#eee;
max-width:1160px;margin:auto;padding:2vw}div{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
img{width:100%;image-rendering:pixelated}a{color:#92e2dc}@media(max-width:750px){div{grid-template-columns:1fr}}</style>
<h1>Inventory after shopping</h1>
<p>The same 19 items appear in the shop and here. Each pair shows one field-menu frame.
Only the Japanese page caption changes. Inventory counts retain the original spacing in this trial.</p>"""+
        "".join(cards))
    (root/"field.json").write_text(json.dumps(stats,indent=2)+"\n")


def main():
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capture",type=Path)
    args=cli.parse_args()
    root=args.capture.resolve() if args.capture else join.ROOT
    parent=page.build(join.build(join.elm.ROM.read_bytes()))
    trial=build(parent)
    if args.capture:
        replay(root,parent,trial)
    stats=verify(root,trial)
    gallery(root,stats)
    print(stats)


if __name__=="__main__":
    main()
