"""The Page label in the shop's multi-page selling list."""
from concurrent.futures import ThreadPoolExecutor
from . import shop_join as join,shop_digits as digits
from .remaster import check

ROOT=join.ROOT/"page"
r=join.r


def build(image):
    check(r.sha(image)==join.SHA,"Expected combined shop trial")
    check(image[0x5a69e:0x5a6a4]==bytes.fromhex("2060f92055f9"),"Changed shop title upload")
    check(image[0x5cce00:0x5ccfc0]==image[0x1cce00:0x1ccfc0],"Occupied shop page region")
    check(image[0x561e4:0x561e9]==bytes.fromhex("a23200860e"),"Changed page map")
    code=digits.name_entry.assemble("shop_page")
    check(0<len(code)<=256,"Page code overflow")
    cart=bytearray(image)
    cart[0x5a69e:0x5a6a4]=bytes.fromhex("2200ce5ceaea")
    cart[0x5cce00:0x5cce00+len(code)]=code
    data=digits.shop_prompts.cell_data("Page",3,21)
    cart[0x5ccf00:0x5ccfc0:2]=data
    cart[0x5ccf01:0x5ccfc0:2]=bytes(96)
    return join.banner.checksum(cart)


def capture(folder,image):
    join.skills.creation_cedar.capture(folder,image,2,driver="shop_exit.lua")


SHA="c08e77c9f7e0d231e92fcb16624adb77a5f63a4b576fd26842b4620fffcf7819"
PAGES={8190:1,8310:2,8430:3,8550:3,8670:3,8790:2,8910:1}
PRICES={1:(4999,4999,4999,5,5,5,50,4500),2:(300,100,45,225,2500,275,75,100),3:(15,100,125)}
FRAMES=range(7950,10200,120)


def replay(root,image):
    base=join.potions.apply(join.skills.apply(join.skills.CART.read_bytes()))
    (root/"exit").mkdir(parents=True)
    jobs=((root/"exit/control",base),(root/"exit/trial",image),(root/"page",build(image)))
    with ThreadPoolExecutor(3) as pool:
        futures=[pool.submit(capture,*job) for job in jobs]
        for job in futures:
            job.result()


def boxes(frame):
    yield 128,270,5,100
    if frame in PAGES:
        for i,n in enumerate(PRICES[PAGES[frame]]):
            yield 480,46+32*i,4,n
    if frame==8550:
        yield 64,206,2,1
        yield 176,206,6,15
        yield 240,142,2,37
    if frame==9270:
        for i,n in enumerate((600,200,90,450,5000,550,150,200,80,30)):
            yield 480,46+32*i,4,n


def verify(root,image):
    from PIL import Image,ImageChops
    check(r.sha(image)==join.SHA and r.sha(build(image))==SHA,"Changed page build")
    folders=[root/"exit/control",root/"exit/trial",root/"page"]
    traces=[]
    for folder,sha in zip(folders,(join.POTION,join.SHA,SHA)):
        check((folder/"image.sha256").read_text().strip()==sha,"Wrong exit replay")
        rows=r.read_trace(folder)
        stamps=[(f,int(v)) for f,k,v in rows if k=="line"]
        check(len(stamps)==1703 and all(225<=line<=261 for _,line in stamps),"Transfer outside blank")
        traces.append([(f,k,v) for f,k,v in rows if k!="line"])
    check(traces[0]==traces[1]==traces[2],"Shop page changed field state")
    check(r.read_trace(folders[1])==r.read_trace(folders[2]),"Page altered transfer timing")
    states={f:tuple(int(n,16) for n in v.split()) for f,k,v in traces[0] if k=="state"}
    check(list(states)==list(range(7860,10201)) and traces[0][-1]==(10200,"done","10200"),
          "Incomplete shop visit")
    check([(f,v) for f,k,v in traces[0] if k=="visit"]==[(7877,"0"),(9797,"0")],"Missed menu return")
    check([states[f][4] for f in range(9661,9670)]==list(range(112,121)),"Lost field movement")
    check(all(states[f][6]==n-1 for f,n in PAGES.items()),"Wrong page")
    h=join.skills.helptext
    checked=0
    for frame in FRAMES:
        data=[(p/f"{frame}.bin").read_bytes() for p in folders]
        check(data[0]==data[1]==data[2] and len(data[0])==1280,"Changed party or inventory")
        old,compact,new=[Image.open(d/f"{frame}.png").convert("RGB") for d in folders]
        if frame<=9390:
            checked+=digits.check_screen(root/"exit","",str(frame),100,image,boxes=boxes(frame))
        else:
            delta=ImageChops.difference(old,compact)
            if frame in (9510,9630,9750,10110):
                delta.paste(0,(85,84,91,91))
            check(not delta.getbbox(),"Shop digits leaked on exit")
        diff=ImageChops.difference(compact,new)
        if frame in PAGES:
            check(h.pixels(new,368,14,48)==h.bold("Page",21),"Wrong Page pixels")
            diff.paste(0,(368,14,416,46))
        if frame in (9510,9630,9750,10110):
            diff.paste(0,(85,84,91,91))
        check(not diff.getbbox(),f"Changed outside Page on {frame}")
    return dict(sha256=SHA,frames=len(states),interrupts=len(stamps),screens=len(FRAMES),
                panels=len(PAGES),numbers=checked)


def gallery(root,report):
    import json
    out=["""<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width">
<title>Selling pages and return to the field</title>
<style>body{background:#141621;color:#f4f1e7;font:17px/1.5 system-ui;max-width:1140px;margin:auto;padding:2vw}
a{color:#97dbd2}div{display:grid;grid-template-columns:1fr 1fr;gap:1rem}img{width:100%;image-rendering:pixelated}
@media(max-width:750px){div{grid-template-columns:1fr}}</style>
<h1>Selling pages and return to the field</h1>
<p>This fixture opens a shop with 19 items. Compare the original spacing and Japanese heading with compact amounts
and the new Page label. Each pair shows the same controller frame. Open a picture to view it at full size.</p>
<p><a href="results.json">Measurements</a></p>"""]
    for f,title in [(8190,"Page 1"),(8310,"Page 2"),(8430,"Page 3"),(8550,"Offer for one Balm"),
                    (8670,"Cancel the offer"),(8910,"Back to the first page"),(9270,"Return to Buy"),
                    (9750,"Move one step"),(9870,"Reopen the field menu")]:
        out.append(f"<h2>{title} · Frame {f}</h2><div>")
        for side,caption in (("../exit/control","Before"),(".","After")):
            out.append(f'<a href="{side}/{f}.png">{caption}<br><img src="{side}/{f}.png" alt="{caption} {title}"></a>')
        out.append("</div>")
    (root/"page/index.html").write_text("".join(out))
    (root/"page/results.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    from pathlib import Path
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture",type=Path)
    args=parser.parse_args()
    root=args.capture.resolve() if args.capture else join.ROOT
    image=join.build(join.elm.ROM.read_bytes())
    if args.capture:
        replay(root,image)
    results=verify(root,image)
    gallery(root,results)
    print(results)
