"""Isolated Skills and Spells cartridge experiment on expanded, aligned Rowan."""
from pathlib import Path
import json
from struct import pack

from . import help_cart as cart, help_paging as demo, name_entry, regression as r, rowan_expansion as rx, spell_menu
from .remaster import check

OUT=r.WORK/"help-multi"
HOOKS=(cart.HOOKS[0],cart.HOOKS[1],(0x5567e,"c901d0ad","22006145"),
       (0x542a1,"bfc394fe","22006245"),(0x5f4af,"a9018f004300","22006345b030"),
       (0x53ca7,"8dde3f8dde3d","22806345eaea"),(0x53ae7,"a9018d7f3d","22c06345ea"))


def entries(rowan):
    rows={x["k"]:x for x in demo.helptext.measure(rowan)}
    fields=demo.helptext.fields(rowan)
    return {k:(rows[k],fields[k][1:],*demo.masks(fields,rows[k])) for v in demo.CASES.values() for k in v}


def parts(rowan):
    code=name_entry.assemble("help_multi")
    check(len(code)<0x600,"Code overflow")
    table=bytearray()
    pages=bytearray()
    for k,(row,fields,blob,lines) in entries(rowan).items():
        (a,n,_),(b,m,_)=fields
        size=(m+n)*32
        start=len(pages)
        dual=int(len(lines)>2)
        check(len(blob)==(2+dual)*size and " ".join(lines)==row["steam"],"Page mismatch")
        check(not dual or 2*size in (1280,1408),"Unexpected DMA length")
        table.extend(pack("<BBBBHHHHHH",k,n,m,dual,a,b,n*64,m*64,start,start+2*size*dual))
        pages.extend(bytes(2*(len(blob)-size)))
        pages[start::2]=blob[size:]
    check(len(pages)<=0x4000 and len(table)==96,"Page overflow")
    return ((0x456000,code),(0x456600,table),(0x460000,pages))


def build(aligned,rowan):
    check(r.sha(aligned)==rx.ALIGNED and r.sha(rowan)==rx.PARENT,"Expected aligned Rowan and its source")
    out=bytearray(aligned)
    for p,blob in parts(rowan):
        n=len(blob)
        check(aligned[p:p+n]==rowan[p-0x400000:p-0x400000+n],"Unexpected mirror use")
        out[p:p+n]=blob
    for p,before,after in HOOKS:
        old,new=bytes.fromhex(before),bytes.fromhex(after)
        check(len(old)==len(new) and out[p:p+len(old)]==old,"Changed paging hook")
        out[p:p+len(old)]=new
    total=sum(out)&65535
    for p in (0xffdc,0x40ffdc):
        out[p:p+4]=(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little")
    check(r.sha(out)==TRIAL,"Unexpected expanded menu experiment")
    return bytes(out)


TRIAL="23b4e1756f7c1e86a67a66678c693c9cd54742643796134a571db8afe21a16e7"
CASES=("spells","race/spells","other/spells","skills","race/skills","other/skills")


def replay_side(root,image,rowan):
    spell_menu.capture(root/"start",image,script="help_paging_start.lua",last=13310)
    records=entries(rowan)
    (root/"other/start").mkdir(parents=True)
    (root/"other/start/start.mss").write_bytes((root/"start/start.mss").read_bytes())
    for name in CASES:
        d=root/name
        d.mkdir(parents=True)
        table=[]
        for k in demo.CASES[d.name]:
            row,_,blob,_=records[k]
            (d/f"{k}.bin").write_bytes(blob)
            table.append(f"{k} %d %d\n"%tuple(row["budgets"]))
        (d/"masks.tsv").write_text("".join(table))
        spell_menu.capture(d/"0",image,script="help_multi.lua")


def replay(root,aligned,rowan):
    trial=build(aligned,rowan)
    replay_side(root/"trial",trial,rowan)
    replay_side(root/"control",aligned,rowan)


def scenario(name):
    case=Path(name).name
    ids=demo.CASES[case]
    swap=name.startswith("other/")
    actual=(ids[1],ids[0],ids[2]) if swap else ids
    replacement=dict(zip(ids,actual))
    expected=demo.expected(case,120,name.startswith("race/"))
    return actual,{t:(a,replacement[k],p,j) for t,(a,k,p,j) in expected.items()}


def audit(first,second,name):
    ids,visible=scenario(name)
    turns=[t for t,v in visible.items() if v[3]==1 and t-1 in visible]
    size=1408 if ids[0]==82 else 1280
    expected=[f"{t-1} upload 3bb0 {size}" for t in turns]
    collide=name.startswith("race/")
    if collide:
        t=demo.ENTRY[Path(name).name]+599
        expected.insert(4,f"{t} cancel")
        events=(second/"events.tsv").read_text().splitlines()
        check(f"{t} input down" in events and
              f"{t} select {visible[t][0]} {ids[1]} 1" in events,"Missing same-tick move")
    logs=[(d/"audit.tsv").read_text().splitlines() for d in (first,second)]
    check(logs[0]==["15630 clock 0 0","15630 buffer 0 0 0"],"Unexpected control WRAM traffic")
    lines=logs[1]
    leave=15620 if name.endswith("skills") else 15600
    check(lines[:-2]==["13359 initialize",*expected,f"{leave} clear",f"{leave+1} initialize"],
          "Wrong menu lifetime, DMA timeline or invalidated page")
    writes=(len(turns)+int(collide))*size
    reads=len(turns)*size
    check(lines[-1]==f"15630 buffer {writes} {reads} 0","Foreign buffer access")
    when,field,ops,foreign=lines[-2].split()
    check(when=="15630" and field=="clock" and int(ops)>0 and foreign=="0","Unexpected timer access")
    return dict(turns=turns,clock_ops=int(ops),writes=writes,reads=reads,collision=collide)


def frames(first,second,name,records):
    ids,visible=scenario(name)
    case=Path(name).name
    old=(first/"graphics.bin").read_bytes()
    new=(second/"graphics.bin").read_bytes()
    check(len(old)==len(new)==demo.SIZE*(demo.END-demo.BEGIN+1),"Incomplete PPU capture")
    clocks=demo.read_clock(second/"timer.tsv")
    masks={}
    for k in ids:
        row,_,blob,_=records[k]
        size=32*sum(row["budgets"])
        masks[k]=[blob[i:i+size] for i in range(0,len(blob),size)]
    due=demo.ENTRY[case]+600 if name.startswith("race/") else 14311
    trail={}
    for i,(t,actor,k,on,page,age,cursor,who) in enumerate(clocks):
        # Two rows with equal first-row widths can share a map for one tick.
        check(on==int(t in visible or t in (due,14671)) and (page,age)==(1,0),
              f"Unexpected map or debugger timer at {t}")
        n=i*demo.SIZE
        a,b=old[n:n+demo.SIZE],new[n:n+demo.SIZE]
        check(a[:648]==b[:648] and a[649::2]==b[649::2],f"OAM, map or background change at {t}")
        x,y=a[648::2],b[648::2]
        used=0
        if t in visible:
            person,ability,p,_=visible[t]
            check(actor==person==who and k==ability and cursor==ids.index(k),f"Wrong actor or cursor at {t}")
            src,dst=masks[k][0],masks[k][p]
            used=len(src)
            check(x[:used]==src and y[:used]==dst,f"Wrong visible help at {name} {t}")
            trail.update(enumerate(zip(src,dst)))
        for j in range(used,len(x)):
            if x[j]!=y[j]:
                check(trail.get(j)==(x[j],y[j]),f"Unrelated tile change at {name} {t} byte {j}")


def verify(root,aligned,rowan):
    trial=build(aligned,rowan)
    check(r.sha(trial)==TRIAL,"Wrong native paging prototype")
    records=entries(rowan)
    report=dict(control=r.sha(aligned),trial=r.sha(trial),sources={k:row["source"] for k,(row,*_) in records.items()})
    a,b=root/"control",root/"trial"
    for d,cart_image in ((a,aligned),(b,trial)):
        for path in (d/"start",*(d/name/"0" for name in CASES)):
            check((path/"sha256.txt").read_text().strip()==r.sha(cart_image),"Wrong capture ROM")
        check((d/"other/start/start.mss").read_bytes()==(d/"start/start.mss").read_bytes(),
              "Changed alternate checkpoint")
    check(r.read_trace(a/"start")[-1]==(13310,"done","0") and
          (a/"start/trace.tsv").read_bytes()==(b/"start/trace.tsv").read_bytes(),"Opening divergence")
    check(r.sha(b"".join((a/name/"0/events.tsv").read_bytes() for name in CASES))==
          "7de0c9c9d4a5bdd3009f7dfa8f63177c28cf984e8b027f650493a12243c56ecf",
          "Unexpected controller or row trace")
    for name in CASES:
        first,second=a/name/"0",b/name/"0"
        for file in ("events.tsv","party.bin","timer.tsv"):
            check((first/file).read_bytes()==(second/file).read_bytes(),f"Changed {name} {file}")
        check((first/"party.bin").stat().st_size==384*(demo.END-demo.BEGIN+1),"Truncated actor data")
        log=(second/"run.log").read_text()
        for p in (0x3d97,0x3d98,0x3d99):
            check(f"Uninitialized memory read: $7E{p:04X}" not in log,"Uninitialized timer access")
        stats=audit(first,second,name)
        frames(first,second,name,records)
        ids,_=scenario(name)
        case=first.parent.name
        rows={k:records[id_][0] for k,id_ in zip(demo.CASES[case],ids)}
        poses=demo.check_shots(case,120,first,second,rows)
        report[name]=dict(**stats,ids=ids,frames=demo.END-demo.BEGIN+1,shots=len(demo.shots(case)),poses=poses)
    return report


def gallery(root,rowan,report):
    from html import escape
    items=entries(rowan)
    frames_total=sum(report[k]["frames"] for k in CASES)
    pictures=sum(report[k]["shots"] for k in CASES)
    turns=sum(len(report[k]["turns"]) for k in CASES)
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skills and Spells · two-second cartridge study</title>
<style>
:root{color-scheme:light}body{max-width:1230px;margin:auto;padding:3% 4% 7%;background:#f6f3ea;color:#1c3843;font:16px/1.55 system-ui}
h1,h2{font:clamp(1.7rem,4vw,2.6rem) Georgia,serif;line-height:1.1;margin:.4em 0}
h2{font-size:1.65rem}p{max-width:78ch}small{letter-spacing:.1em;color:#31614f}
a{color:#155854;text-underline-offset:3px}nav{display:flex;gap:1rem;flex-wrap:wrap}
section{border-top:1px solid #b2bdaf;margin-top:2rem;padding-top:1.4rem}
article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:1rem}
figure{margin:0}figcaption{font-weight:650;font-size:.9rem;padding:.35rem 0}
img{width:100%;image-rendering:pixelated;display:block}summary{cursor:pointer}details{margin-top:.8rem}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE CARTRIDGE STUDY</small>
<h1>Two seconds per page</h1>
<p>The cartridge draws the full Steam descriptions. Long entries change after 120 visible frames. Short entries stay on one page. These Mesen runs use assisted loadouts and ordinary controller inputs. Select any frame to view it at its original size.</p>''']
    out.append(f'<p>{frames_total:,} matched frames · {pictures} screenshot pairs · {turns} automatic turns · <a href="report.json">Detailed checks</a></p>')
    out.append('<nav><a href="#spells">Spells</a><a href="#skills">Skills</a><a href="#input">Input and actor changes</a></nav>')

    def frame(side,name,t,title):
        path=f"{side}/{name}/0/{t}.png"
        check((root/path).is_file(),"Missing capture "+path)
        alt=f"{escape(title)} · frame {t}"
        return f'<figure><figcaption>{alt}</figcaption><a href="{path}"><img src="{path}" alt="{alt}" loading="lazy"></a></figure>'

    for case in ("spells","skills"):
        for j,k in enumerate(demo.CASES[case]):
            row,_,_,lines=items[k]
            name=("other/" if j==1 else "")+case
            t=14360 if j==2 else demo.ENTRY[case]+10
            _,states=scenario(name)
            check(states[t][1:3]==(k,1),"Wrong gallery sample")
            heading=f' id="{case}"' if j==0 else ""
            out.append(f'<section{heading}><small>{case.upper()} &nbsp; / &nbsp; {escape(row["source"])}</small><h2>{escape(row["field"].split(" · ")[1])}</h2><article>')
            out.append(frame("control",name,t,"Expanded Rowan"))
            out.append(frame("trial",name,t,"Page 1" if len(lines)>2 else "Single page"))
            if len(lines)>2:
                check(states[t+120][1:3]==(k,2),"Wrong second page sample")
                out.append(frame("trial",name,t+120,"Page 2"))
            out.append('</article><details><summary>Steam wording</summary><p>'+escape(row["steam"])+'</p></details></section>')
    out.append('''<section id="input"><h2>Input and actor changes</h2>
<p>Down on the expiry tick cancels the pending transfer. Each new row starts at page one. Returning to the same row on the same actor resumes the visible-frame count. Switching actors restarts it.</p>''')
    for case,before,after,actor in (("spells",14272,14330,15320),("skills",14293,14330,15440)):
        out.append('<article>'+frame("trial","race/"+case,before,"Before Down")+
                   frame("trial","race/"+case,after,"Next row")+frame("trial",case,actor,"Different actor")+'</article>')
    out.append('''</section><p>These examples cover two assisted menu routes. Other menu modes, repeated inputs, hardware behavior and remaining descriptions need separate checks. This experiment does not alter the released build.</p></body></html>''')
    (root/"index.html").write_text("".join(out),encoding="utf-8")
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=OUT/"paired")
    parser.add_argument("--capture",action="store_true")
    args=parser.parse_args()
    from . import rowan_build
    parent=rowan_build.build()
    aligned=rx.relocate(parent,align_miss=True)[0]
    if args.capture:
        replay(args.output,aligned,parent[1])
    report=verify(args.output,aligned,parent[1])
    gallery(args.output,parent[1],report)
    print(report)


if __name__=="__main__":
    main()
