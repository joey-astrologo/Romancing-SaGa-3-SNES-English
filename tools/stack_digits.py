"""Field inventory stack quantities, including both digits through 99."""
from . import field_page as field, shop_digits as digits
from .remaster import check

r=digits.r


def tiles(cart,n):
    check(0<=n<=99,"Quantity outside two-digit layout")
    out=bytearray(128)
    for i,c in enumerate(reversed(str(n))):
        for x,y in digits.digits_alder.glyph(cart,int(c)):
            x+=19-10*i
            out[(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)] |= 128>>(x%8)
    return bytes(out)


def apply(image):
    check(r.sha(image)==field.SHA,"Wrong field Page control")
    check(image[0x56398:0x5639f]==bytes.fromhex("ad413dc912d03a"),"Changed stock panel")
    check(image[0x5e0000:0x5e4200]==image[0x1e0000:0x1e4200],"Stack mirror occupied")
    code=digits.name_entry.assemble("stack_digits")
    check(len(code)<0x1000,"Stack code overlaps tile data")
    cart=bytearray(image)
    cart[0x56398:0x5639f]=bytes.fromhex("5c00005eeaeaea")
    cart[0x5e0000:0x5e0000+len(code)]=code
    cart[0x5e1000:0x5e4200]=b"".join(tiles(image,n) for n in range(100))
    return digits.inventory_heading.checksum(cart)


ROOT=r.WORK/"stack-digits"
SHA="0f74ff319384ef189f169345a557c9a0497cee1b5139e0a67c2b22f83244dfdf"


def replay(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(trial)
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(field.join.skills.creation_cedar.capture,root/key,cart,idx,driver=script) for key,cart,idx,script in (
            ("control",base,2,"stack_digits.lua"),("trial",trial,2,"stack_digits.lua"),
            ("visit",trial,3,"shop_exit.lua"),("field",trial,0,"item_help_use.lua"),
            ("menu",trial,2,"item_help_menu.lua"),("exit",trial,2,"item_help_exit.lua"))]
        for job in jobs:
            job.result()


def watch(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(field.join.skills.creation_cedar.capture,root/key,cart,idx,driver="stack_watch.lua")
              for key,cart,idx in (("before",base,2),("after",trial,2),("cursor",trial,3),("earlier",base,3))]
        for job in jobs:
            job.result()


def compare_bag(a,b,key,counts,cart):
    from PIL import Image
    pictures=[Image.open(p/(key+".png")).convert("RGB") for p in (a,b)]
    # Exclude only the previously verified animation frames for the field actor.
    box=(64,32,96,96)
    if pictures[0].crop(box).tobytes()!=pictures[1].crop(box).tobytes():
        known=field.join.skills.helptext.item_stats_check.PORTRAITS
        check(all(r.sha(im.crop(box).tobytes())[:16] in known for im in pictures),"Actor changed")
        for im in pictures:
            im.paste(0,box)
    return digits.compare_ink(pictures,"bag",key,cart,[(496,46+32*i,2,n) for i,n in enumerate(counts)])


def states(folder):
    return [row for row in r.read_trace(folder) if row[1]!="line"]


def recordings(root,image):
    from . import item_help_use as use
    from PIL import ImageChops,Image
    check((root/"test.sfc").read_bytes()==image and r.sha(image)==SHA,"Unexpected count trial")
    for key in ("control","trial","menu","exit","field","visit"):
        folder=root/key
        expected=field.SHA if key=="control" else SHA
        check((folder/"image.sha256").read_text().strip()==expected,"Unrelated "+key)
    a,b=root/"control",root/"trial"
    rows=states(a)
    check(rows==states(b) and rows[-1]==(11940,"done","11940"),"Changed inventory state")
    check([t for t,k,v in rows if k=="state"]==list(range(8130,11941)),"Stack replay incomplete")
    bags=[(t,list(map(int,v.split()))) for t,k,v in rows if k=="bag"]
    check(bags==[(8280+270*i,[1+(8*i+j)%99 for j in range(8)]) for i in range(13)],"Count coverage")
    total=0
    for i,(_,counts) in enumerate(bags):
        total+=compare_bag(a,b,str(i),counts,image)
    a,b=field.join.ROOT/"field-final",root/"visit"
    check(states(a)==states(b),"Changed field pages or post-shop state")
    for frame in range(7950,10800,120):
        key=str(frame)
        check((a/(key+".bin")).read_bytes()==(b/(key+".bin")).read_bytes(),"Changed party")
        if frame in field.PAGES:
            start=21+8*field.PAGES.index(frame)
            total+=compare_bag(a,b,key,range(start,min(start+8,40)),image)
        else:
            left,right=(Image.open(d/(key+".png")).convert("RGB") for d in (a,b))
            diff=ImageChops.difference(left,right)
            if frame in (9510,9630,9750,10110,10710):
                diff.paste(0,(85,84,91,91))
            if frame in (9870,9990,10590) and diff.crop((64,32,96,96)).getbbox():
                check(all(r.sha(im.crop((64,32,96,96)).tobytes())[:16] in
                          field.join.skills.helptext.item_stats_check.PORTRAITS for im in (left,right)),
                      "Unrecognized hero pose")
                diff.paste(0,(64,32,96,96))
            check(not diff.getbbox(),"Changed shop or field graphics on "+key)
    a,b=field.join.ROOT/"field-menu",root/"menu"
    check(r.read_trace(a)==r.read_trace(b),"Menu section timing changed")
    menu=[key for t,k,key in r.read_trace(a) if k=="screen"]
    check(len(menu)==60,"Missing inventory screenshots")
    for key in menu:
        check((a/(key+".state")).read_bytes()==(b/(key+".state")).read_bytes(),"Inventory state "+key)
        if key.startswith("case"):
            total+=compare_bag(a,b,key,range(1,9),image)
        else:
            check((a/(key+".png")).read_bytes()==(b/(key+".png")).read_bytes(),"Changed equipment")
    exit_frames=field.join.banner.rows.verify_exit_pair(field.join.banner.rows.ROOT/"exit-control",root/"exit",SHA)
    original=use.ROOT/"Inventory/field"
    actions=use.inputs(original,"Inventory",0)
    check(r.read_trace(root/"field")==actions,"Changed field item use")
    use.field(actions,"Inventory")
    files=list(original.glob("*.bin"))
    check(len(files)==79 and all(f.read_bytes()==(root/"field"/f.name).read_bytes() for f in files),
          "Stack text altered actor data")
    return dict(sha256=SHA,amounts=total,menu=len(menu),exit=exit_frames,use=len(files),stacks=len(bags))


def beam(folder):
    rows=[v.split() for v in (folder/"beam.tsv").read_text().splitlines()]
    check(len(rows)>0 and len(rows)%2==0,"Incomplete transfer log")
    ends={}
    for start,end in zip(rows[::2],rows[1::2]):
        check(start[0]==end[0] and start[1]=="C5F4F1" and end[1]=="C5F4F7","Bad map brackets")
        t=int(end[0])
        check(t not in ends and end[4]=="1" and start[4]=="1","Unblanked write")
        ends[t]=int(end[2])
    return ends


def verify(root,image):
    report=recordings(root,image)
    for key,baseline in (("before","control"),("after","trial"),("cursor","menu"),("earlier","menu")):
        folder=root/key
        check((folder/"image.sha256").read_text().strip()==(field.SHA if key in ("before","earlier") else SHA),
              "Wrong beam cartridge")
        check(r.read_trace(folder)==r.read_trace(root/baseline),"Beam observer affected script")
        lines=beam(folder)
        expected={8168+i*270:0 for i in range(13)} if key in ("before","after") else {7988:11,8379:11,8971:0}
        check({f:y for f,y in lines.items() if y<225}==expected,"Changed late transfer")
        report[key]=len(lines)
    return report


def gallery(root,stats):
    import json
    out=["""<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width">
<title>Field quantities · Private tests</title><style>body{font:17px/1.5 system-ui;background:#141621;color:#eee;
max-width:1160px;margin:auto;padding:2vw}div{display:grid;grid-template-columns:1fr 1fr;gap:1em}
img{width:100%;image-rendering:pixelated}a{color:#92e2dc}@media(max-width:750px){div{grid-template-columns:1fr}}</style>
<h1>Field inventory · Quantities 1 to 99</h1><p>Each pair shows the same frame. The left column uses
16 pixels per digit. The right uses 10. The three-line Panacea description stays open.
The final bag wraps to 1 after 99 to exercise the transition back to one digit.</p>
<p><a href="results.json">Measurements</a></p>"""]
    for i in [1,12,0,*range(2,12)]:
        title=f"{8*i+1} to {8*i+8}" if i<12 else "97 to 99 and 1 to 5"
        out.append(f"<h2>{title}</h2><div>")
        for side,label in (("control","Before"),("trial","After")):
            out.append(f'<a href="{side}/{i}.png">{label}<br><img src="{side}/{i}.png" alt="{label} {title}"></a>')
        out.append("</div>")
    (root/"index.html").write_text("".join(out))
    (root/"results.json").write_text(json.dumps(stats,indent=2)+"\n")


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capture",type=Path)
    args=cli.parse_args()
    root=args.capture.resolve() if args.capture else ROOT
    base=field.build(field.page.build(field.join.build(field.join.elm.ROM.read_bytes())))
    trial=apply(base)
    if args.capture:
        replay(root,base,trial)
        watch(root,base,trial)
    report=verify(root,trial)
    gallery(root,report)
    print(report)
