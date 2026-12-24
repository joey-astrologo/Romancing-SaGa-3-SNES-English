"""Field-use and assisted battle comparisons on the two joined menu variants."""
from concurrent.futures import ThreadPoolExecutor
import json
from PIL import Image,ImageChops

from . import inventory_heading as heading,item_help_trial as items
from .remaster import check

r=items.r
ROOT=r.WORK/"item-help-use"/"verified"
HASHES={"Elm":items.PARENT,**heading.JOINED}
CASES=("field","balm","panacea")
HP={"balm":[(8099,999),(8910,664),(9431,400),(9650,500)],
    "panacea":[(8099,999),(8945,663),(9521,389),(9653,589)]}
CONSUME={"balm":9607,"panacea":9610}
PINS={"balm":{1140:"f3dbb04e09ea881b",1200:"a91fe83d700a48d9",
              1740:"a2ea6e1e5c42db73",1890:"1d30ed0a996769ad"},
      "panacea":{1230:"f93c75839188b738",1290:"a91fe83d700a48d9",
                 1800:"1c290fc3905f8161",1890:"1d30ed0a996769ad"}}


def image(label):
    path=r.WORK/"elm-tests/trial.sfc" if label=="Elm" else heading.ROOT/"join"/label/"test.sfc"
    data=path.read_bytes()
    check(r.sha(data)==HASHES[label],"Changed item-use trial")
    return data


def capture(root,label,case):
    folder=root.resolve()/label
    folder.mkdir(parents=True,exist_ok=True)
    items.creation_cedar.capture(folder/case,image(label),CASES.index(case),driver="item_help_use.lua")


def replay(root):
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root,label,case) for case in CASES for label in HASHES]
        for job in jobs:
            job.result()


def changes(samples,column):
    last=None
    seq=[]
    for frame,fields in samples:
        if fields[column]!=last:
            last=fields[column]
            seq.append((frame,last))
    return seq


def inputs(folder,label,mode):
    check((folder/"image.sha256").read_text().strip()==HASHES[label] and
          (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong image or SRAM")
    rows=r.read_trace(folder)
    stop=10440 if mode==0 else 10148
    check(rows[0]==(0,"sram","8192") and rows[-1]==(stop,"done",str(stop)),"Incomplete item test")
    if mode==0:
        expected=[(7800,0xf32a+j,v) for j,v in enumerate((0,2,3,2,224,2,5,2))]
        expected.extend(((7800,0xf014,60),(7800,0xf01a,1)))
    else:
        item=0 if mode==1 else 3
        expected=[(7861,0x8d,0xe6),(7861,0x8e,6)]
        expected.extend((8098,0xf000+p,x) for p,x in ((0x16,231),(0x17,3),(0x20,1),
            (0x47,item),(0x48,item),(0x49,255),(0x4a,255),(0x4b,0x6a),(0x4c,0xaf),(0x4d,0xbb),(0x4e,255)))
    check([(f,v)for f,k,v in rows if k=="setup"]==[(f,f"{p:04X} {v:02X}")for f,p,v in expected],
          "Changed temporary item or character fixture")
    return rows


def samples(rows,kind,start,end,columns):
    seq=[(f,tuple(int(i,16) for i in v.split())) for f,k,v in rows if k==kind]
    check([f for f,_ in seq]==list(range(start,end+1)) and all(len(v)==columns for _,v in seq),
          "Missing item runtime frame")
    return seq


def field(rows,label):
    translated=label!="Elm"
    seq=samples(rows,"state",7800,10440,14)
    level=changes(seq,7)
    check([v for _,v in level]==list(range(0x1a01,0x1a1b)) and level[1][0]==9503
          and level[-1][0]==9578,"Unexpected SP gain")
    check(changes(seq,5)==[(7800,60)] and changes(seq,6)==[(7800,145)]
          and changes(seq,8)==[(7800,0x2e0),(9604,0x1e0)],"Incorrect field HP or quantity")
    check(changes(seq,3)==[(7800,0x128)] and changes(seq,4)==[(7800,112)]+[(10291+i,112+i) for i in range(1,9)]
          and seq[-1][1][11]==8,"Field controls did not resume")
    check(changes(seq,9)==[(7800,48),(8169,16),(9091,48),(9189,16),(9391,48),(9611,16),(10051,48)],
          "Incorrect panel visibility")
    height=[(7800,255),(7891,40),(8169,24)]
    height+=([(8552,40),(8912,8),(9782,40),(10051,24)] if translated else [(8912,8),(9782,24)])
    check(changes(seq,10)==height+[(10166,255)],"Incorrect help height or restoration")
    calls=[(f,*map(lambda i:int(i,16),v.split())) for f,k,v in rows if k=="call"]
    def hits(pc):
        return [(f,a) for f,p,a,*_ in calls if p==pc]
    check(hits(0xc573d6)==[(8370,0),(8730,3),(9090,224),(9390,224)] and
          hits(0xc573d9)==[(8370,0),(8730,0),(9090,1),(9390,1)] and
          hits(0xc573e4)==[(8370,127),(8730,127)] and
          hits(0xc578b4)==[(9181,2),(9481,1)] and hits(0xc5745f)==[(9481,1)],
          "Incorrect rejection, target cancellation or authorization")
    check([(f,p,h) for f,p,*_,h in calls if p in (0xc569e5,0xc569eb)]==
          [(9090,0xc569e5,8),(9090,0xc569eb,8),(9390,0xc569e5,8),(9390,0xc569eb,8),
           (10050,0xc569e5,40 if translated else 24),(10050,0xc569eb,24)],
          "Late hidden height correction")
    return [(f,v[:10]+v[11:]) for f,v in seq],[(f,p,x,m) for f,p,a,x,m,h in calls]


def shot(d,f):
    return Image.open(d/f"{f}.png").convert("RGB")


def field_pixels(ref,folder,label,cart):
    records=heading.rows.row_data(cart)
    frames={8250:0,8430:0,8640:3,8790:3,8970:224,9240:224,9690:224,9840:3,10020:3}
    for f in (*frames,9120,9450,9570,10110,10440):
        old,new=shot(ref,f),shot(folder,f)
        check(old.size==new.size,"Changed menu resolution")
        diff=ImageChops.difference(old,new)
        if f in frames:
            lines=records[frames[f]]["lines"]
            ink={(x-272,y-14) for x in range(272,352) for y in range(14,46) if new.getpixel((x,y))==(8,8,8)}
            check(ink==items.bold(label,heading.OFFSET[label]),"Changed inventory heading")
            for i,line in enumerate(lines):
                check(items.pixels(new,272,334+32*i,208)==items.bold(line),"Incorrect description")
            diff.paste(0,(272,14,352,46))
            diff.paste(0,(264,334,482,334+32*len(lines)))
            box=(64,32,96,96)
            check(all(r.sha(pic.crop(box).tobytes())[:16] in items.item_stats_check.PORTRAITS
                      for pic in (old,new)),"New portrait frame")
            diff.paste(0,box)
        elif f==10440:
            diff.paste(0,(85,84,91,91))  # flickering room decoration
        check(not diff.getbbox(),f"Unexpected screen difference at {f}: {diff.getbbox()}")
    return len(frames)


def gate(cart):
    # C5:780E sets the field-use flag only for IDs >= E0 whose entry has bit 7.
    check(cart[0x5780e:0x57833]==bytes.fromhex(
        "e2208538643aa538c9e0901638e9e00ac22029ff00aae220bf3897fe2980f002e63aa53a60"),
        "Changed field-use gate")
    table=cart[0x3e9738:0x3e9778]
    check(table==r.rom_bytes()[0x3e9738:0x3e9778],"Changed field effects")
    return [k for k in range(224,256) if table[2*(k-224)]&128]


def combat(rows,case):
    check([(f,v) for f,k,v in rows if k=="battle"]==[(8098,"447A2E")],"Incorrect encounter")
    seq=samples(rows,"combat",8099,10147,10)
    item=0 if case=="balm" else 3
    hp=changes(seq,1)
    check(hp==HP[case],"Unexpected battle HP changes")
    check(changes(seq,2)==changes(seq,3)==[(8099,999)] and
          changes(seq,6)==changes(seq,8)==[(8099,item)],"Incorrect battle setup or backing items")
    check(changes(seq,7)==[(8099,item),(8662,255)] and
          changes(seq,9)==[(8099,item),(CONSUME[case],255)],"Battle item cancellation or use failed")
    return seq


def battle_pixels(ref,folder,case):
    cmd="f3dbb04e09ea881b" if case=="balm" else "f93c75839188b738"
    target="a91fe83d700a48d9"
    pins={240:cmd,330:target,420:cmd,510:target,**PINS[case]}
    for f,digest in pins.items():
        image=shot(folder,f)
        check(image.size==(256,224) and r.sha(image.tobytes())[:16]==digest and
              image.tobytes()==shot(ref,f).tobytes(),f"Unexpected {case} panel at {f}")
    return len(pins)


def snapshots(ref,folder,case):
    field_case=case=="field"
    frames=range(8100,10441,30) if field_case else range(30,2050,30)
    for frame in frames:
        file=f"{frame}.bin"
        raw=(folder/file).read_bytes()
        check(len(raw)==(1280 if field_case else 128) and raw==(ref/file).read_bytes(),
              f"Party or actor record differs on {case} at {frame}")
        if field_case:
            check(raw[0x32a:0x332]==bytes((0,2,3,2,224,2 if frame<9604 else 1,5,2)),
                  "Incorrect bag contents")
    return len(frames)


def verify(root=ROOT):
    report={}
    reference={}
    for label,digest in HASHES.items():
        cart=image(label)
        check(gate(cart)==[*range(224,238),239],"Unexpected usable IDs")
        stats=report[label]={"sha256":digest}
        for index,case in enumerate(CASES):
            folder=root/label/case
            ref=root/"Elm"/case
            rows=inputs(folder,label,index)
            if not index:
                state,branches=field(rows,label)
                screens=field_pixels(ref,folder,label,cart) if label!="Elm" else 0
            else:
                state=combat(rows,case)
                branches=[]
                screens=battle_pixels(ref,folder,case)
            if label=="Elm":
                reference[case]=(state,branches)
            check((state,branches)==reference[case],"Elm mismatch on "+case)
            stats[case]=dict(frames=len(state),snapshots=snapshots(ref,folder,case),panels=screens)
    return report


def gallery(root,report):
    html=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Item use · Elm menu trials</title><style>
body{margin:2rem auto;max-width:1320px;padding:0 1rem;background:#111620;color:#efeee9;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:1rem}
h2{margin:1.8rem 0 .35rem;color:#ffeab5}p{max-width:72ch}figure{margin:0}
img{width:100%;height:auto;image-rendering:pixelated}figcaption{color:#bfcede}
</style><h1>Using items and backing out</h1><p>Private Mesen captures from Elm and two menu trials.
Select an image for the original. The fixture supplies the stacks, starting stats and battle encounter.
Menu input, item consumption, damage and healing run in the game.</p>''']
    def row(title,description,shots):
        html.append(f"<h2>{title}</h2><p>{description}</p><section>")
        for src,caption in shots:
            path=src+".png"
            check((root/path).exists(),"Missing screenshot")
            html.append(f'<figure><a href="{path}"><img src="{path}" alt="{caption}"></a>'
                        f'<figcaption>{caption}</figcaption></figure>')
        html.append("</section>")
    for tick,name in [(8430,"Balm"),(8790,"Panacea")]:
        row(name+" in the field","Both copies remain after attempting use. These potions work in battle.",
            [(f"{label}/field/{tick}",label+(" · control" if label=="Elm" else " · menu trial")) for label in HASHES])
    row("Cancel, then use Skill Salts","Canceling leaves two. Confirming the second attempt takes SP from 1 to 26 and consumes one.",
        [("Inventory/field/9120","Targeting · 1 of 26 SP"),("Inventory/field/9240","Canceled · two left"),
         ("Inventory/field/9690","Confirmed · one left")])
    row("Leaving the inventory","The taller Panacea box closes with its original hidden height restored. Down moves Katarina one step.",
        [("Items/field/10020","After canceling"),("Items/field/10110","Back to the party"),("Items/field/10440","After moving")])
    for case,frame in (("balm",1740),("panacea",1800)):
        name=case.title()
        before,after=[i for _,i in HP[case][-2:]]
        row(name+" in battle",f"B backs out of targeting. After reselecting, the first dose is spent at full HP. "
            f"Gwayne damages Katarina. A second dose heals {after-before} HP. The battle command still uses Japanese.",
            [(f"Inventory/{case}/{tick}",caption) for tick,caption in
             [(330,"Target selection"),(420,"Canceled · item still available"),(frame,f"{before} → {after} HP")]])
    html.append("<p>All three builds returned to Punch after the last equipped dose. The battle ends here for this check. "
                "No post-battle inventory or ailment result is asserted.</p></html>")
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text("".join(html))


if __name__=="__main__":
    gallery(ROOT,verify())
