"""Private follow-up to item_help_trial. Exercise a third native help row."""
from . import item_help_trial as base
from .remaster import check
import struct

r=base.r
ROOT=r.WORK/"item-help-rows"
SHA="d1a472649ce93de38d833dfd082f0a75a181e4202770edc2a58256184c091b02"
LINES={
    8:("Potion, 1-Handed","Restores HP slightly. Cures","symptoms other than petrifaction."),
    9:("Potion, 1-Handed","Restores HP slightly.","Cures petrifaction."),
    164:("Item, 1-Handed","Deals damage to an enemy in battle."),
    182:("Damages rats.","Effective while in inventory.")}
INDEX={8:(0x6279,0x4200),9:(0x6299,0x4210),164:(0x70f3,0x4220),182:(0x725e,0x4230)}
HOOKS=((0x569e5,"e220a930","2220415a"),(0x56b3e,"e220a538","2200405a"),(0x5dd91,"2200005a","2280405a"),(0x5dda3,"2220005a","22a0405a"))


def pack(records):
    code=base.name_entry.assemble("item_help_rows")
    check(len(code)<0x200,"Unexpected item help wrapper size")
    output=bytearray(0x400)
    output[:len(code)]=code
    for slot,(ptr,address) in INDEX.items():
        lines=LINES[slot]
        rows=[v for v in records.values() if v["slot"]==slot]
        check(rows and all(row["native"][0][0]==ptr and row["en"].replace("\n"," ")==" ".join(lines)
                           for row in rows),"Changed item source")
        offset=address-0x4000
        src=b"P".join([b"Q"]*len(lines))
        output[offset:offset+len(src)]=src
        size=0
        for i,line in enumerate(lines):
            count=1+max(x for x,y in base.bold(line))//16
            size+=count
            check(count<=13 and size<=28,"Oversized panel")
            pos=0x300+2*((address&255)+2*i)
            struct.pack_into("<HH",output,pos,count,len(output)+0x4000)
            mask=bytearray(count*64)
            mask[::2]=base.shop_prompts.cell_data(line,count,0)
            output.extend(mask)
    check(len(output)==0x1800,"Unexpected row data size")
    return output


def build(image):
    check(r.sha(image)==base.DIRECT,"Expected 28bace80")
    check(image[0x5a4000:0x5a6000]==image[0x1a4000:0x1a6000],"Occupied item row mirror")
    out=bytearray(image)
    blob=pack(base.records(image))
    out[0x5a4000:0x5a4000+len(blob)]=blob
    for pc,old,new in HOOKS:
        check(image[pc:pc+4]==bytes.fromhex(old),"Unexpected item call")
        out[pc:pc+4]=bytes.fromhex(new)
    total=sum(out)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",out,pos,total^65535,total)
    check(sum(out)&65535==total and r.sha(out)==SHA,"Unexpected three-row cartridge")
    return bytes(out)


def row_data(image):
    items=base.records(image)
    for row in items.values():
        if row["slot"] in LINES:
            row["lines"]=LINES[row["slot"]]
    check(all(" ".join(v["lines"])==v["en"].replace("\n"," ") for v in items.values()),
          "Missing or edited Steam wording")
    return items


HEIGHTS=((8312,8370,8),(8739,8910,24),(9039,9210,24),(9339,9510,8),(9639,9810,8))


def verify_exit(root):
    return verify_exit_pair(root/"exit-control",root/"exit-check",SHA)


def verify_exit_pair(control,trial,candidate):
    rows=[]
    for folder,digest in ((control,base.PARENT),(trial,candidate)):
        check((folder/"image.sha256").read_text().strip()==digest and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong exit inputs")
        trace=r.read_trace(folder)
        check(trace[0]==(0,"sram","8192") and trace[-1]==(10200,"done","10200"),"Incomplete exit")
        check([(f,v)for f,k,v in trace if k=="item"]==[(8700+300*i,str(v)) for i,v in enumerate((3,4,5,240))],
              "Incorrect items on exit")
        check([(f,v)for f,k,v in trace if k=="hidden"]==[(f,f"{h:02X}")for _,f,h in HEIGHTS],
              "Incorrect height after hiding menu")
        check([(f,v.split()[1])for f,k,v in trace if k=="hide"]==[
            (f,f"{h+16*len(rows):02X}")for _,f,h in HEIGHTS],"Unexpected active height")
        states=[(f,v) for f,k,v in trace if k=="state"]
        check([f for f,v in states]==list(range(8200,10201)),"Incomplete per-frame state")
        rows.append(states)
    for (f,old),(_,new) in zip(*rows):
        expected=old.split()
        for start,stop,height in HEIGHTS:
            if start<=f<=stop:
                check(expected[-1]==f"{height:02X}","Unexpected original panel height")
                expected[-1]=f"{height+16:02X}"
        check(expected==new.split(),f"Different clock, RNG, position or HDMA on frame {f}")
    check((control/"return.png").read_bytes()==(trial/"return.png").read_bytes(),
          "Different field return")
    return len(rows[0])


def verify(root,plain,parent):
    check(r.sha(parent)==base.PARENT,"Unexpected control")
    trial=build(base.direct(parent))
    add={slot:(0x5a0000+ptr,LINES[slot]) for slot,(_,ptr) in INDEX.items()}
    old=base.inspect(plain,parent,full=False)
    new=base.inspect(root/"main",trial,full=False,english=True,skill=True,additional=add)
    items=row_data(trial)
    report=base.pairs(plain,root/"main",old,new,items,skill=True,expanded=True)
    report.update(exit_frames=verify_exit(root),items=len(items),
                  exact=sum(row["en"]=="\n".join(row["lines"]) for row in items.values()))
    return report


def replay(root,parent):
    trial=build(base.direct(parent))
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    for d,image in (("plain",parent),("main",trial),("exit-control",parent),("exit-check",trial)):
        script="item_help_exit.lua" if d.startswith("exit") else "item_help_menu.lua"
        base.creation_cedar.capture(root/d,image,2,driver=script)
    return root/"plain"


def gallery(root,plain,parent):
    import os
    report=verify(root,plain,parent)
    controls=os.path.relpath(plain,root)
    pages=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Complete item descriptions</title>
<style>body{font:17px/1.5 system-ui;background:#122032;color:#edf2fa;max-width:1080px;margin:auto;padding:2em 1em}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}img{width:100%;image-rendering:pixelated}
h2{color:#face89;margin-top:2em}p{max-width:75ch}a{color:#9ad5ff}
@media(max-width:580px){section{grid-template-columns:1fr}}</style>
<small>PRIVATE ITEM HELP TRIAL · MESEN</small><h1>All 30 inventory descriptions in English</h1>
<p>The six remaining items fit without automatic paging. These paired screenshots show
the original Japanese help and the trial with the full Steam wording. Select any image for the full frame.
The first example uses the original starting equipment. The bag examples use test stacks.</p>''']
    items=row_data(parent)
    for key in ("stone","case003","case004","case006","case007","case024"):
        row=items[base.SPOT[key]]
        pages.append(f'<h2>{row["name"]} · {len(row["lines"])} rows</h2><p>Steam item_help {row["item_help"]}</p><section>')
        for folder,title in ((controls,"Original help"),("main","English trial")):
            path=f"{folder}/{key}.png"
            pages.append(f'<div>{title}<a href="{path}"><img src="{path}" alt="{row["name"]} · {title}"></a></div>')
        pages.append("</section>")
    pages.append('<p>The comparison also checks five closes through the <a href="exit-check/return.png">return to the field</a>.</p></html>')
    (root/"index.html").write_text("".join(pages))
    return report


if __name__=="__main__":
    print(gallery(ROOT,base.ROOT/"plain",(r.WORK/"elm-tests/trial.sfc").read_bytes()))
