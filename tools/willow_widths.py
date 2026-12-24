"""Five wider action panels in Mesen, with temporary writes to video staging and positioning."""
from argparse import ArgumentParser
from pathlib import Path
import tempfile

from . import action_willow, battle_brook, batch, latin, post_combat, regression as r
from . import willow_build, willow_gallery
from .comparison import comparison
from .remaster import check


def samples(base):
    for label,key,num in willow_gallery.PENDING:
        folder=base/"boss"/("menus"+key)
        name=f"action-{num}"
        src=action_willow.EXPECTED[key][num-1][1]
        _,_,addr,_,cells,actor,_=(folder/"actions.tsv").read_text().splitlines()[num*2-2].split()
        check(addr==f"FD{src:04X}" and (actor=="153D")==(label=="Mirage Blade"),"Wrong action")
        old=int(cells,16)
        width=latin.compose(label,batch.FONT)[1]
        count=(width+15)//16
        # The native frame at six cells has only eleven interior tiles.
        pixels=16*count-(8 if count==6 else 0)
        check(16*old<width<=pixels,"Action no longer fits the measured window")
        frame=(folder/(name+"-input.bin")).read_bytes()
        data=battle_brook.tiles(label,count,False)
        output=bytearray()
        for row in range(2):
            edge=512*row+64+32*old
            start=row*len(data)//2+16
            output.extend(data[start:start+2*pixels])
            output.extend(frame[edge:edge+16])
        yield label,key,num,src,old,count,pixels,bytes(output)


def capture(base,dest,trial):
    for _,_,_,src,_,_,_,data in samples(base):
        (dest/f"{src}.bin").write_bytes(data)
    post_combat.capture(dest,trial,("menus",),wrapper=r.TEST/"willow-widths.lua")


def verify_screen(old,new,label,width,pixels,right):
    from PIL import ImageChops
    check(new.size==old.size==(256,224),"Wrong action resolution")
    start=248-pixels if right else 32
    prev=248-width if right else 32
    # Compare the solid pixels of the rounded ends. The transparent
    # corners reveal different scenery once the edge moves.
    for y in range(3,27):
        distance=min(y-3,26-y)
        inset=(4,2,1,0)[min(distance,3)]
        for x in range(inset,6 if distance>=4 else 8):
            check(old.getpixel((prev-8+x,y))==new.getpixel((start-8+x,y)),"Left edge "+label)
        for x in range(6-inset):
            check(old.getpixel((prev+width+x,y))==new.getpixel((start+pixels+x,y)),"Right edge "+label)
        if distance<4:
            check(all(new.getpixel((x,y))==old.getpixel((prev,y)) for x in range(start,start+pixels)),
                  "Broken horizontal edge "+label)
    ink,_=latin.compose(label,batch.FONT)
    outline={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for v,expected in ((222,ink),(24,outline)):
        got={(x,y) for x in range(pixels) for y in range(16)
             if new.getpixel((start+x,7+y))==(v,v,v)}
        check(got==expected,"Clipped letters or outline on "+label)
    diff=ImageChops.difference(old,new)
    diff.paste(0,(start-8,2,start+pixels+8,28))
    check(diff.getbbox() is None,"Changed surrounding scene on "+label)


def verify(base,dest):
    from PIL import Image
    rows=[]
    expected={key:[] for key in post_combat.SCENES}
    for label,key,num,src,old,count,pixels,data in samples(base):
        path="menus"+key
        check((dest/f"{src}.bin").read_bytes()==data,"Changed trial graphics")
        for i,(_,code) in enumerate(action_willow.EXPECTED[key],1):
            if code!=src:
                continue
            shot=f"action-{i}"
            prev=base/"boss"/path
            now=dest/path
            tick=int((prev/"actions.tsv").read_text().splitlines()[2*i-1].split()[0])
            offset=0xff28+16*count if label=="Mirage Blade" else 0
            expected[key].append(f"{tick} {src:04X} {old} {count} {offset:04X}")
            with Image.open(prev/(shot+".png")) as a,Image.open(now/(shot+".png")) as b:
                verify_screen(a.convert("RGB"),b.convert("RGB"),label,16*old,pixels,bool(offset))
            if i==num:
                rows.append((label,str(prev/shot),str(now/shot)))
    for key,log in expected.items():
        sub="menus"+key
        check((dest/sub/"sizes.tsv").read_text().splitlines()==log,"Changed width schedule "+key)
        for file in ("trace.tsv","script.tsv","enemy.tsv","actions.tsv","rewards.tsv"):
            check((dest/sub/file).read_bytes()==(base/"boss"/sub/file).read_bytes(),
                  "Changed width trial log "+file)
    page,compare=comparison(dest,"Action widths","Willow",(("panels","Five comparisons"),),switchable=True)
    compare("panels","Can the full English names fit?",
            "This is a display experiment. Willow still shows these five names in Japanese. "
            "Mesen replaces the finished lettering and right border in memory before the game displays them. "
            "The test keeps the original battle actions and damage. A cartridge implementation will also need time to copy the tiles.",
            "Choose an attack",rows,captions=("Playable Willow","Emulator experiment"))
    page.append(willow_gallery.width_guide(base))
    page.append('</body></html>')
    (r.WORK/"willow-widths.html").write_text("\n".join(page)+"\n")


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,default=r.WORK/"willow5")
    parser.add_argument("--recheck",type=Path)
    args=parser.parse_args()
    trial=willow_build.build()
    base=args.base.resolve()
    check((base/"test.sfc").read_bytes()==trial[1],"Expected Willow controls")
    dest=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="widths-"))
    if not args.recheck:
        capture(base,dest,trial)
    verify(base,dest)
    print("PASS",dest,"Open work/willow-widths.html")


if __name__=="__main__":
    main()
