"""Isolated two-second Grand Slam prototype. Runs on the aligned expanded Rowan."""
import json
from pathlib import Path

from . import help_paging as demo, name_entry, regression as r, rowan_expansion as rx, spell_menu
from .remaster import check

OUT=demo.OUT/"native"
TRIAL="7bca6cc443c00ca8b13682482108ce9cc997751213a5d2d376c6cda8644ac8a6"
HOOKS=((0x52993,"2200f3eb","22006045"),(0x54119,"c901d0c8","22006145"),
       (0x542a1,"bfc394fe","22806145"),(0x5f4af,"a9018f004300","22006245b030"),
       (0x54113,"2055f982fb00","2260624580eb"))


def entries(rowan):
    rows={x["k"]:x for x in demo.helptext.measure(rowan)}
    fields=demo.helptext.fields(rowan)
    return [(k,rows[k],*demo.masks(fields,rows[k])) for k in demo.CASES["skills"]]


def build(aligned,rowan):
    check(r.sha(aligned)==rx.ALIGNED and r.sha(rowan)==rx.PARENT,"Expected aligned Rowan and its source")
    check(aligned[0x456000:0x458000]==rowan[0x56000:0x58000],"Unexpected mirror use")
    out=bytearray(aligned)
    code=name_entry.assemble("help_cart")
    check(len(code)<=0x400,"Expanded help routine overflow")
    out[0x456000:0x456000+len(code)]=code
    k,row,blob,lines=entries(rowan)[0]
    check(k==82 and row["native"]=="FD:66EF" and row["budgets"]==[11,11] and
          len(lines)==4 and len(blob)==2112,"Changed Grand Slam help")
    out[0x456400:0x456f00:2]=blob[704:]
    out[0x456401:0x456f00:2]=bytes(1408)
    for p,old,new in HOOKS:
        original,replacement=map(bytes.fromhex,(old,new))
        check(len(original)==len(replacement) and out[p:p+len(original)]==original,"Changed paging hook")
        out[p:p+len(original)]=replacement
    total=sum(out)&65535
    for p in (0xffdc,0x40ffdc):
        out[p:p+4]=(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little")
    check(r.sha(out)==TRIAL,"Unexpected paging prototype")
    return bytes(out)


def replay_side(folder,image,rowan):
    spell_menu.capture(folder/"start",image,script="help_paging_start.lua",last=13310)
    samples=entries(rowan)
    for key in ("skills","race/skills"):
        d=folder/key
        d.mkdir(parents=True)
        table=[]
        for k,row,blob,_ in samples:
            (d/f"{k}.bin").write_bytes(blob)
            table.append(f"{k} %d %d\n"%tuple(row["budgets"]))
        (d/"masks.tsv").write_text("".join(table))
        spell_menu.capture(d/"0",image,script="help_cart.lua")


def replay(root,aligned,rowan):
    trial=build(aligned,rowan)
    replay_side(root/"trial",trial,rowan)
    replay_side(root/"control",aligned,rowan)


FLIPS=(13833,13953,14073,14193,14972,15092)
EVENTS={"skills":"d916fbc0e85e845e608c888b89129f0035d1f19b59d21389bf882c70d335847b",
        "race/skills":"9e390d691cfcdc2c6b340b8ddf44a2aa27a37e6ec142f8ec76d023f620f83767"}


def check_planes(base,trial,blob,race):
    old=(base/"graphics.bin").read_bytes()
    new=(trial/"graphics.bin").read_bytes()
    limit=demo.END-demo.BEGIN+1
    check(len(old)==len(new)==demo.SIZE*limit,"Incomplete graphics capture")
    native,one,two=[blob[i:i+704] for i in range(0,len(blob),704)]
    visible=demo.expected("skills",120,race)
    count=0
    for t in range(demo.BEGIN,demo.END+1):
        start=(t-demo.BEGIN)*demo.SIZE
        a,b=[v[start:start+demo.SIZE] for v in (old,new)]
        check(a[:648]==b[:648] and a[649::2]==b[649::2],"Unexpected sprite, tile map or background")
        x,y=a[648::2],b[648::2]
        check(x[704:]==y[704:],"Overflowed two 11-cell rows")
        if t in visible and visible[t][1]==82:
            page=visible[t][2]
            check(x[:704]==native and y[:704]==(one if page==1 else two),"Incorrect Grand Slam page")
            count+=1
        elif x!=y:
            # An unused tail follows Nutcracker until the native page clear.
            # A hidden panel can likewise retain the last complete help page.
            inactive=t not in visible
            if inactive and x[:704]==native and y[:704]==one:
                continue
            check(14312<=t<=14341 and x[:640]==y[:640] and
                  x[640:704]==native[640:] and y[640:704]==one[640:],"Unexpected menu residue")
    return count


def check_shots(base,trial,lines,race):
    from PIL import Image,ImageChops
    visible=demo.expected("skills",120,race)
    poses=[]
    paired=0
    for t in demo.shots("skills"):
        with Image.open(base/f"{t}.png") as a,Image.open(trial/f"{t}.png") as b:
            before,after=a.convert("RGB"),b.convert("RGB")
        check(before.size==after.size==(512,448),"Changed help resolution")
        diff=ImageChops.difference(before,after)
        if t in visible and visible[t][1]==82:
            page=visible[t][2]
            paired+=1
            for j in range(2):
                top=350+j*32
                line=lines[2*(page-1)+j]
                ink=demo.helptext.latin.compose(line,demo.helptext.FONT)[0]
                expected={(271+x,top+2*y+i) for x,y in ink for i in (0,1)}
                actual={(x,y) for x in range(272,448) for y in range(top,top+32)
                        if after.getpixel((x,y)) in ((8,8,8),(8,8,132))}
                check(actual==expected,f"Changed Grand Slam ink at {t}")
                diff.paste(0,(272,top,448,top+32))
        if diff.getbbox():
            diff.paste(0,(36,22,92,88) if t in visible else (36,22,104,416))
            check(diff.getbbox() is None,f"Changed surrounding pixels at {t}")
            poses.append(t)
    return paired,poses


def verify(root,aligned,rowan):
    trial=build(aligned,rowan)
    k,row,blob,lines=entries(rowan)[0]
    a,b=root/"control",root/"trial"
    check(r.read_trace(a/"start")[-1]==(13310,"done","0"),"Incomplete opening")
    check((a/"start/trace.tsv").read_bytes()==(b/"start/trace.tsv").read_bytes(),"Changed opening timeline")
    result=dict(control=r.sha(aligned),trial=r.sha(trial),source=row["source"],lines=lines)
    for name in ("skills","race/skills"):
        first,second=a/name/"0",b/name/"0"
        race=name.startswith("race/")
        for d,cart in ((a,aligned),(b,trial)):
            for rel in ("start",name+"/0"):
                check((d/rel/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong capture cartridge")
        for same in ("party.bin","events.tsv","timer.tsv"):
            check((first/same).read_bytes()==(second/same).read_bytes(),"State or timing differed in "+same)
        check(r.sha((first/"events.tsv").read_bytes())==EVENTS[name],"Incorrect controller or selection trace")
        visible=demo.expected("skills",120,race)
        for t,actor,skill,on,page,age,cursor,who in demo.read_clock(first/"timer.tsv"):
            # The map leads the ink by one frame on two row transitions.
            check(on==int(t in visible or t in (14313 if race else 14311,14671)) and
                  (page,age)==(1,0),"Changed map timeline or Lua paging enabled")
            if t in visible:
                check((actor,skill)==visible[t][:2] and who==actor and
                      cursor==demo.CASES["skills"].index(skill),"Changed selection")
        check(len((first/"party.bin").read_bytes())==384*(demo.END-demo.BEGIN+1),"Truncated party data")
        check((first/"transfer.tsv").read_text()=="15630 reads 0 0\n","Baseline queue active")
        transfer=[f"{t-1} upload 3bb0 0580" for t in FLIPS]
        if race:
            transfer.insert(4,"14312 cancel")
            events=(second/"events.tsv").read_text().splitlines()
            check("14312 input down" in events and "14312 select 4 83 1" in events,"Missing collision")
        check((second/"transfer.tsv").read_text().splitlines()==transfer+["15630 reads 8448 0"],
              "Changed native DMA count, address or reader")
        count=check_planes(first,second,blob,race)
        shots,poses=check_shots(first,second,lines,race)
        result[name]=dict(frames=demo.END-demo.BEGIN+1,active=count,shots=len(demo.shots("skills")),
                          grand_slam=shots,poses=poses,transfers=transfer)
    return result


def gallery(root,report):
    from html import escape
    head="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Grand Slam · native paging</title>
<style>body{max-width:1110px;margin:auto;padding:2rem 3%;font:16px/1.5 system-ui;background:#faf8f1;color:#173342}
h1{font:36px Georgia,serif}article{display:flex;gap:10px;flex-wrap:wrap}div{flex:1;min-width:min(320px,100%)}
img{width:100%;image-rendering:pixelated}p{max-width:88ch}a{color:#164b56}</style>
<small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE CARTRIDGE STUDY</small>
<h1>Grand Slam · two seconds per page</h1>
<p>The cartridge draws the complete Steam description and turns each page. These Mesen runs use an assisted loadout. No script writes the lettering. The game menu remains in control of the cursor.</p>
<p><a href="../index.html">Compare reading speeds in the display study</a> · <a href="report.json">Native transfer checks</a></p>"""
    if not (root.parent/"index.html").is_file():
        head=head.replace('<a href="../index.html">Compare reading speeds in the display study</a> · ',"")
    out=[head]
    for name,t,label in (("skills",13723,"First page"),("skills",13843,"Second page"),
                         ("skills",13963,"Back to the first page"),("race/skills",14330,"Cursor input wins at expiry"),
                         ("skills",14990,"Second page after returning"),("skills",15440,"Same entry on Thomas")):
        out.append(f"<h2>{escape(label)} · frame {t}</h2><article>")
        for d,title in (("control","Expanded Rowan"),("trial","Native two-second trial")):
            f=f"{d}/{name}/0/{t}.png"
            check((root/f).is_file(),"Missing gallery sample")
            out.append(f'<div>{title}<a href="{f}"><img src="{f}" alt="{title}"></a></div>')
        out.append("</article>")
    out.append("</html>")
    (root/"index.html").write_text("".join(out),encoding="utf-8")
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture",action="store_true")
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    from . import rowan_build
    parent=rowan_build.build()
    aligned=rx.relocate(parent,align_miss=True)[0]
    if args.capture:
        replay(args.output,aligned,parent[1])
    report=verify(args.output,aligned,parent[1])
    gallery(args.output,report)
    print(report)


if __name__=="__main__":
    main()
