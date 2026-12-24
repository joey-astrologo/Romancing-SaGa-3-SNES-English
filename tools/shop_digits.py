"""Compact, fixed-pitch numerals in shop transaction windows."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops

from . import digits_spruce, shop_prompts, weapon_skill_audit as skills
from . import digits_alder, inventory_heading, name_entry, regression as r
from .remaster import check

def masks(image):
    data=bytearray(6*0x600)
    for i in range(6):
        for n in range(10):
            base=0x600*i+32*(2+4*n)
            for x,y in digits_alder.glyph(image,n):
                x+=(10*i+1)%8
                data[base+32*(x//8)+2*y] |= 128>>(x%8)
    return bytes(data)


ROOT=r.WORK/"shop-digits/paired"
TRIAL="d19e56843d394f6558e73c4c2393189fb6261b166b0a20e930c2188cfe20e746"
MODES=("bulk","sell","buy","poor")
HOOKS={
    0x5af95:("20a8cba50b",0),
    0x5b136:("20a8cb2055f9",0x100),
    0x5ae65:("a50bc958",0x1500),
    0x5ae91:("850c20a8cb",0x1000),
    0x563b8:("850620a8cb",0x1040),
    0x5b04d:("640a20a8cb",0x1100),
    0x5aa0d:("640f20a8cb",0x1140),
    0x5ad8a:("841020a8cb",0x1180),
}


def edits(image):
    check(len(image)==8<<20 and image[0x5c0000:0x5d0000]==image[0x1c0000:0x1d0000],
          "Shop bank is not a free mirror")
    check(r.sha(image[0x3e97c8:0x3e9958])=="2a30f82f55e9fea0012af66e0bd5ad3424f1617588d834cc8a887256341ec4ae"
          and r.sha(image[0x3e9958:0x3e9b58])=="1d04e26f4bbb06389353eeca152c9fd76796e53b132e8e2a855e2784a3b95510",
          "Changed catalog or price table")
    code=name_entry.assemble("shop_digits")
    atlas=prices(image)
    check(len(code)<=0x4000 and len(atlas)<=0x9800,"Shop storage overflow")
    output=[(0x5c0000,code),(0x5c4000,masks(image)),(0x5c6800,atlas)]
    for addr,(old,offset) in HOOKS.items():
        data=bytes.fromhex(old)
        check(image[addr:addr+len(data)]==data,"Changed shop hook at %06X"%addr)
        output.append((addr,struct.pack("<BHB",0x22,offset,0x5c)+b"\xea"*(len(data)-4)))
    return sorted(output)


def apply(image):
    check(r.sha(image)==skills.TRIAL,"Expected mastery trial")
    cart=bytearray(image)
    for addr,buf in edits(image):
        cart[addr:addr+len(buf)]=buf
    trial=inventory_heading.checksum(cart)
    check(r.sha(trial)==TRIAL,"Changed compact shop trial")
    return trial


def prices(image):
    """Build separate buy and half-price rows. The sentinel keeps the native path."""
    p=bytearray(0x800)
    offsets={}
    for side in range(2):
        for i,n in enumerate(struct.unpack_from("<256H",image,0x3e9958)):
            n >>= side
            if n>9999:
                continue
            if n not in offsets:
                offsets[n]=0x6800+len(p)
                row=bytearray(192)
                for col,c in enumerate(reversed(str(n))):
                    for x,y in digits_alder.glyph(image,int(c)):
                        x+=35-10*col
                        row[(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)] |= 128>>(x%8)
                p.extend(row)
            struct.pack_into('<H',p,512*side+2*i,offsets[n])
    # Per-row tile ID, destination in WRAM, start of the DMA in VRAM and length.
    i=0
    for t,count in ((0x42,5),(0x7e,5),(0x26e,4),(0x368,4)):
        for j in range(count):
            for k,v in enumerate((0x2000+t+12*j,0x372c+j*192,0x2000+t*8,(j+1)*192)):
                struct.pack_into('<H',p,0x400+64*k+2*i,v)
            i+=1
    return bytes(p)


def capture(root,base,image,*,modes=MODES):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power fixture")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)

    def run(pair):
        side,mode=pair
        cart=(base,image)[side]
        folder=root/("trial" if side else "control")/mode
        folder.mkdir(parents=True)
        (folder/"initial.srm").write_bytes(r.fills()["FF"])
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
            env.update(HOME=tmp,RS_OUT=str(folder),RS_BUSINESS=str(r.TEST/("shop_catalogs.lua" if mode=="catalogs" else "shop_digits.lua")),
                       RS_POWER=str(r.POWER),RS_DRIVER=str(r.TEST/"shop_prompts.lua"),
                       RS_MODE="sell" if mode=="bulk" else mode,RS_BULK=str(int(mode=="bulk")))
            path=Path(tmp)/"shop.sfc"
            path.write_bytes(cart)
            with (folder/"run.log").open("w") as output:
                subprocess.run([r.MESEN,"--testrunner","--timeout=250",path,r.TEST/"opening.lua"],
                               env=env,cwd=tmp,stdout=output,stderr=subprocess.STDOUT,timeout=270,check=True)
            check(path.read_bytes()==cart,"Changed shop test cartridge")
            (folder/"sha256.txt").write_text(r.sha(cart))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(run,[(side,mode) for mode in modes for side in (1,0)]))


def fields(mode,key,money):
    """Right edge, first text row, digit capacity and live expected amount."""
    yield 128,270,5,money
    if key in ("shop","sell"):
        return
    offer=key=="offer" or key.startswith("qty")
    selling=offer or key in ("bag","sold")
    values=(4999,4999,4999,5,5,5,50,4500) if selling else (600,200,90,450,5000,550,150,200,80,30)
    for i,n in enumerate(values):
        yield 480,46+i*32,4,n
    if key in ("quote","two","repeat") or offer:
        qty=int(key[3:]) if key.startswith("qty") else 2 if key=="two" else 1
        yield 64,206,2,qty
        yield 176,206,6,qty*values[0]
        yield 240,142,2,(99 if mode=="bulk" else 2) if offer else 0
        if not offer:
            yield 176,174,2,0


def check_screen(root,mode,key,money,cart,*,boxes=None):
    shots=[Image.open(root/side/mode/(key+".png")).convert("RGB") for side in ("control","trial")]
    return compare_ink(shots,mode,key,cart,fields(mode,key,money) if boxes is None else boxes)


def compare_ink(shots,mode,key,cart,boxes):
    check(all(x.size==(512,448) for x in shots),"Wrong shop screen size")
    diff=ImageChops.difference(*shots)
    count=0
    for edge,top,width,n in boxes:
        area=(edge-16*width,top,edge,top+32)
        for pitch,shot in zip((16,10),shots):
            expected=set()
            for i,c in enumerate(reversed(str(n))):
                d=int(c)
                if pitch==10:
                    ink=digits_alder.glyph(cart,d)
                    left=edge-13-i*pitch
                else:
                    start=digits_spruce.DIGITS+64*d
                    ink={(x,y) for y in range(16) for x in range(16)
                         if cart[start+32*(y//8)+16*(x//8)+2*(y%8)] & (128>>(x%8))}
                    left=edge-16-i*pitch
                expected.update((left+x,top+2*y+j) for x,y in ink for j in (0,1))
            actual={(x,y) for x in range(area[0],edge) for y in range(top,top+32)
                    if shot.getpixel((x,y))==(8,8,8)}
            # The native hand covers the lower left of the tens digit 3.
            if edge==64 and n in (30,31) and pitch==16:
                for y in (226,227):
                    check(shot.getpixel((35,y))==(49,49,49),"Changed cursor overlap")
                    expected.remove((35,y))
            check(actual==expected,f"{mode} {key} pitch {pitch} at {area} expected {n}, "
                  f"extra {sorted(actual-expected)[:3]}, missing {sorted(expected-actual)[:3]}")
            for point in expected:
                diff.putpixel(point,(0,0,0))
        count+=1
    check(diff.getbbox() is None,f"{mode} {key} changed outside digits at {diff.getbbox()}")
    return count


def verify(root,base,image,*,expected=TRIAL):
    check(r.sha(base)==skills.TRIAL and r.sha(image)==expected and (root/"test.sfc").read_bytes()==image,
          "Changed shop verification inputs")
    report={"control":skills.TRIAL,"trial":expected,"routes":{}}
    for mode in MODES:
        results=[]
        for side,digest in (("control",skills.TRIAL),("trial",expected)):
            folder=root/side/mode
            check((folder/"sha256.txt").read_text()==digest,"Unrelated shop trace")
            rows=r.read_trace(folder)
            actions=[row for row in rows if row[1]!="blank"]
            blanks=[(f,*map(int,v.split())) for f,k,v in rows if k=="blank"]
            end=9430 if mode=="bulk" else shop_prompts.SCENES[mode][-1][0]+10
            check([b[0] for b in blanks]==list(range(7904,end)) and all(225<=b[1]<=261 for b in blanks),
                  "Shop transfer late or missing")
            if mode!="bulk":
                shop_prompts.verify_trace(mode,actions)
            else:
                check(actions[:2]==[(0,"sram","8192"),(7877,"menu","00 00")] and actions[-1]==(9430,"done","9430"),
                      "Incomplete bulk route")
                scenes=[(7950,"shop"),(8100,"list"),(8640,"sell"),(8820,"bag"),(8895,"qty01")]
                scenes.extend((8919+12*i,f"qty{i+2:02d}") for i in range(30))
                scenes.append((9420,"sold"))
                check([(f,v.split()[0]) for f,k,v in actions if k=="screen"]==scenes,"Wrong quantity steps")
                check(blanks[-1][2:]==(10000,13997,2,68),"Wrong wallet, bank or quantity")
                check(31*4999+100==10000+13997+2*65536,"Bank carry")
            results.append((actions,[(f,*state) for f,line,*state in blanks]))
        check(results[0]==results[1],"Changed shop input timing, wallet, bank or inventory")
        scenes=[]
        for frame,k,v in actions:
            if k=="screen":
                key,money,bag=v.split()
                fields_checked=check_screen(root,mode,key,int(money),image)
                scenes.append(dict(frame=frame,key=key,money=int(money),bag=bag,fields=fields_checked))
        report["routes"][mode]=dict(frames=len(blanks),last_line=max(b[1] for b in blanks),scenes=scenes)
    return report


def gallery(root,report):
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    panels=[]
    for mode,route in report["routes"].items():
        for scene in route["scenes"]:
            key=scene["key"]
            caption={"buy":"Purchase","sell":"Sale","bulk":"Bulk sale","poor":"Insufficient funds"}[mode]
            desc=key.title()
            if key.startswith("qty"):
                n=int(key[3:])
                desc=f"{n} × 4,999 = {n*4999:,}"
            shots="".join(f'<figure><figcaption>{label}</figcaption><a href="{side}/{mode}/{key}.png">'
                          f'<img loading="lazy" src="{side}/{mode}/{key}.png" alt="{label} {caption} {desc}"></a></figure>'
                          for side,label in (("control","Before · 16 pixels"),("trial","After · 10 pixels")))
            panels.append((mode+"-"+key,f'<section id="{mode}-{key}"><h2>{caption} · {desc}</h2>'
                           f'<p>Frame {scene["frame"]:,} · Wallet {scene["money"]:,}</p><div>{shots}</div></section>'))
    first=["buy-two","sell-offer","bulk-qty31","bulk-sold","poor-refused"]
    body="".join(dict(panels)[k] for k in first)+"".join(text for k,text in panels if k not in first)
    (root/"index.html").write_text("""<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width">
<title>Shop numerals · Private trial</title><style>
body{font:17px/1.5 system-ui;background:#141621;color:#f4f1e7;max-width:1160px;margin:auto;padding:2vw}
a{color:#92e2dc}section{border-top:1px solid #485061;margin:2em 0}h2{margin-bottom:0}
p,figcaption{color:#c6cada}div{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated} @media(max-width:750px){div{grid-template-columns:1fr}}
</style><h1>Compact shop numbers</h1>
<p>Compare the same Mesen frames. The rightmost digit and currency mark stay in place. The test
loads a shop and inventory, then uses the controller to select, cancel and confirm.</p>
<p><a href="#buy-two">Two broadswords</a> · <a href="#sell-offer">Sell one</a> ·
<a href="#bulk-qty31">Six-digit total</a> · <a href="#bulk-sold">Wallet limit</a> ·
<a href="#poor-refused">Insufficient funds</a> · <a href="results.json">Verification</a></p>
<p>The stress test starts with 99 shields and 100 in the wallet. Selling 31 for 154,969 leaves
68 shields, 10,000 on hand and 145,069 credited to the bank. Bottom-panel stats are unchanged.</p>"""+body)


def catalogs(root,base,image):
    check((root/"test.sfc").read_bytes()==image and r.sha(image)==TRIAL and r.sha(base)==skills.TRIAL,
          "Unknown catalog cartridge")
    table=struct.unpack_from("<256H",base,0x3e9958)
    for side,cart in (("control",base),("trial",image)):
        folder=root/side/"catalogs"
        check((folder/"sha256.txt").read_text()==r.sha(cart),"Wrong catalog trace")
        rows=r.read_trace(folder)
        actions=[(k,v) for _,k,v in rows if k!="line"]
        check(actions==[("sram","8192")]+[entry for i in range(40) for entry in
              (("shop",str(i)),("list",base[0x3e97c8+i*10:0x3e97d2+i*10].hex()))]+[("done","40")],
              "Catalog stock mismatch")
        lines=[int(v) for _,k,v in rows if k=="line"]
        check(len(lines)==40*197 and min(lines)>=225 and max(lines)<=261,"Catalog VBlank overrun")
    count=0
    panels=[]
    for i in range(40):
        stock=base[0x3e97c8+i*10:0x3e97d2+i*10].rstrip(b"\xff")
        boxes=[(128,270,5,100)]+[(480,46+32*j,4,table[n]) for j,n in enumerate(stock)]
        count+=check_screen(root,"catalogs",str(i),100,image,boxes=boxes)-1
        panels.append(f'<h2>Catalog {i} · {len(stock)} entries</h2><div>'+ "".join(
            f'<a href="{side}/catalogs/{i}.png"><img src="{side}/catalogs/{i}.png" '
            f'loading="lazy" alt="{side} catalog {i}"></a>' for side in ("control","trial"))+"</div>")
    return dict(prices=count,frames=len(lines),last_line=max(lines)),panels


def catalog_gallery(root,stats,panels):
    (root/"index.html").write_text("""<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width">
<title>Shop catalogs · Private trial</title><style>body{background:#141621;color:#f4f1e7;font:16px system-ui;
max-width:1120px;margin:auto;padding:2vw}div{display:grid;grid-template-columns:1fr 1fr;gap:1em}
img{width:100%;image-rendering:pixelated}@media(max-width:750px){div{grid-template-columns:1fr}}</style>
<h1>Every shop catalog · Before and after</h1>
<p>The first screenshot uses the original 16-pixel spacing. The second uses 10 pixels.
Each cartridge starts from its own pre-menu checkpoint. The test enables stock flags for records 32–39.
Some records repeat. These are catalog entries, not a count of towns.</p>"""+
        f'<p>{stats["prices"]} prices and 40 wallet displays checked.</p>'+"".join(panels))


def main():
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--capture",type=Path)
    group.add_argument("--recheck",type=Path)
    cli.add_argument("--catalogs",action="store_true")
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    base=skills.apply(skills.CART.read_bytes())
    trial=apply(base)
    if args.capture:
        capture(root,base,trial,modes=("catalogs",) if args.catalogs else MODES)
    if args.catalogs:
        stats,panels=catalogs(root,base,trial)
        catalog_gallery(root,stats,panels)
        print(stats)
        return
    report=verify(root,base,trial)
    gallery(root,report)
    for mode,row in report["routes"].items():
        print(mode,row["frames"],row["last_line"],len(row["scenes"]),sum(s["fields"] for s in row["scenes"]))


if __name__=="__main__":
    main()
