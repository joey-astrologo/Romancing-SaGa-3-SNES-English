"""Private 145-entry exact Steam help trial. No distribution outputs."""
from pathlib import Path
import json

from . import help_multi as multi, help_paging as demo, name_entry, regression as r, rowan_expansion as rx, spell_menu
from .remaster import check

OUT=r.WORK/"help-atlas"
HOOKS=(*multi.HOOKS[:5],(0x53ca7,"8dde3f8dde3d","22a06345eaea"),multi.HOOKS[6],
       (0x542cb,"a9fd8577","22d06345"))
WIDTH=13
SIZE=832


# Keep possessives, phrasal verbs and their objects together at page turns.
PAUSE_AFTER={28:"sword",41:"technique",48:"weapon",50:"attack",77:"strength",
             97:"shockwave",179:"barrier",199:"speed",201:"enemies"}


def balance(text,dual,*,pause_after=None):
    """Retain words, spaces and descriptor. Prefer a complete sentence per page."""
    descriptor,body=text.split("]",1)
    words=body[1:].rstrip().split(" ")
    if not words[0]:
        words[0:2]=[" "+words[1]]
    if text.endswith(" "):
        words[-1]+=" "
    words=[descriptor+"]",*words]
    check(" ".join(words)==text,"Changed whitespace")
    width=demo.helptext.width
    limit=16*WIDTH
    weak={"a","an","the","at","and","by","with","to","of","your","in","for","that","or","its","from","into","on"}
    def lines(fragment):
        full=" ".join(fragment)
        if width(full)<=limit:
            return (full,)
        pairs=[]
        for i in range(1,len(fragment)):
            x,y=" ".join(fragment[:i])," ".join(fragment[i:])
            wx,wy=width(x),width(y)
            if max(wx,wy)>limit:
                continue
            score=abs(wx-wy)+(45 if fragment[i-1].lower() in weak else 0)
            if x.endswith("."):
                score-=130
            if x.endswith("]"):
                score-=55
            pairs.append((score,(x,y)))
        return min(pairs)[1] if pairs else None
    if not dual:
        return list(lines(words))
    options=[]
    for j in range(2,len(words)):
        if pause_after and words[j-1]!=pause_after:
            continue
        first,second=lines(words[:j]),lines(words[j:])
        if not first or not second or len(first)!=2:
            continue
        score=abs(sum(map(width,first))-sum(map(width,second)))
        if first[-1].endswith("."):
            score-=400
        elif first[-1].endswith(","):
            score-=100
        if words[j-1].lower() in weak:
            score+=250
        if words[j].lower() in ("to","and","with","for","by","at","that","or","while","when"):
            score-=75
        if first[0].endswith("]"):
            score-=40
        options.append((score,first+second))
    check(options,"Cannot fit exact text")
    return list(min(options)[1])


def entries(rowan):
    result={}
    for row in demo.helptext.measure(rowan):
        k=row["k"]
        native_slot=rowan[0x3e94c3+k]
        offset=0x3d6000+2*native_slot
        original=0x6200+int.from_bytes(rowan[offset:offset+2],"little")
        check(native_slot!=255 and row["native"]==f"FD:{original:04X}","Unexpected native help slot")
        lines=balance(row["steam"],len(row["lines"])>2,pause_after=PAUSE_AFTER.get(k))
        row=dict(row,lines=lines)
        check(" ".join(lines)==row["steam"] and 2<=len(lines)<=4,"Changed source")
        masks=b"".join(demo.helptext.mask(s,WIDTH) for s in lines)
        if len(lines)==3:
            masks+=bytes(SIZE//2)
        result[k]=(row,tuple(masks[i:i+SIZE] for i in range(0,len(masks),SIZE)))
    check(len(result)==145,"Missing entries")
    return result


def parts(rowan):
    code=name_entry.assemble("help_atlas")
    check(len(code)<0x7c0,"Code overflow")
    table=bytearray(2048)
    pages={}
    for k,(row,masks) in entries(rowan).items():
        ptr=[]
        for data in masks:
            for bank in range(0x46,0x50):
                start=(bank<<16)+(0x2000 if bank<0x48 else 0)
                chunk=pages.setdefault(start,bytearray())
                if start+len(chunk)+SIZE<=bank*65536+0x8000:
                    break
            else:
                raise ValueError("No room for help")
            ptr.append((start+len(chunk)).to_bytes(3,"little"))
            chunk.extend(data)
        mode=3 if row["group"]=="Skill help" else 4
        table[8*k:8*k+8]=bytes([mode,len(masks)-1])+ptr[0]+ptr[-1]
    descriptor=bytes([0x60]*13+[0x50]+[0x60]*13)
    return ((0x456000,code),(0x4567c0,descriptor),(0x456800,table),*pages.items())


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
    check(r.sha(out)==TRIAL,"Unexpected expanded trial")
    return bytes(out)


def sweep(case,records):
    """Paired inputs. Begin with an unmodified opening party, then switch lists."""
    skill=case=="skills"
    keys=({13320:"select",13440:"down",13470:"a",13500:"down",13530:"down",
           13560:"down",13590:"down"} if skill else
          {13320:"select",13440:"down",13470:"down",13500:"a",13560:"down",
           13590:"down",13620:"down"})
    start=13620 if skill else 13680
    initial=(15,17,110) if skill else (191,)
    ids=[k for k in sorted(records) if (k<170)==skill]
    length=8 if skill else 7
    sections=[initial]+[ids[i:i+length] for i in range(0,len(ids),length)]
    seeds={}
    visits=[]
    for j,page in enumerate(sections):
        if j:
            seeds[start-10]=page
        keys[start]="a"
        if skill:
            keys[start+90]="left"
        move=start+(90 if skill else 0)
        for slot,k in enumerate(page):
            if slot:
                keys[move]="down"
            onset=move+(2 if slot else 3 if skill else 12)
            visits.append((onset,k,slot,bool(j)))
            move+=150
        keys[move]="b"
        if skill:
            keys[move+60]="b"
        start=move+(120 if skill else 60)
    keys[start]="b"
    return keys,seeds,visits,start+40


def capture_sweep(d,case,image,rowan):
    keys,seeds,visits,last=sweep(case,entries(rowan))
    files=[f"stop {last}\n"]
    for t,key in sorted(keys.items()):
        files.append(f"input {t} {key}\n")
    for t,page in seeds.items():
        files.append(f"seed {t} "+" ".join(map(str,page))+"\n")
    for t,k,slot,assisted in visits:
        for page in range(2):
            files.append(f"shot {t+9+120*page} {t}-{page}\n")
    (d/(case+".txt")).write_text("".join(files))
    spell_menu.capture(d/case,image,script="help_atlas.lua")


def side(d,image,rowan):
    spell_menu.capture(d/"start",image,script="help_paging_start.lua",last=13310)
    for case in ("spells","skills"):
        capture_sweep(d,case,image,rowan)


TRIAL="fabd5fd95995658ea14c131ee2c4dc6ae0c3e2cfe2e3e3651c22b278b4f93a32"


def focus(d,image,rowan,*,paged=False):
    check((d/"start/sha256.txt").read_text().strip()==r.sha(image),"Incorrect checkpoint")
    for case in ("spells","skills"):
        folder=d/"race"/case
        folder.mkdir(parents=True)
        data=multi.entries(rowan)
        rows=[]
        for k in demo.CASES[case]:
            row,_,blob,_=data[k]
            # Only map visibility is observed by this helper. Validation uses
            # the raw 1,664 bytes read from the PPU without any substitutions.
            if paged or r.sha(image)==TRIAL:
                n,m=WIDTH,WIDTH
                blob=bytes(3*SIZE)
            else:
                n,m=row["budgets"]
            (folder/f"{k}.bin").write_bytes(blob)
            rows.append(f"{k} {n} {m}\n")
        (folder/"masks.tsv").write_text("".join(rows))
        spell_menu.capture(folder/"0",image,script="help_atlas_focus.lua")


def replay(root,aligned,rowan):
    for name,image in (("control",aligned),("trial",build(aligned,rowan))):
        side(root/name,image,rowan)
        focus(root/name,image,rowan)


FRAME_SIZE=384+544+3+112+1664


def tilemap(widths,length=14):
    # Each 16x16 cell uses four high-resolution tiles. Check the unused
    # fourteenth column too, so the right edge cannot silently spill.
    return b"".join((0x2376+4*((0 if j<2 else widths[0])+col)+2*(j%2)
                     if col<(list(widths)+[0])[j//2] else 0x2000).to_bytes(2,"little")
                    for j in range(4) for col in range(length))


def originals(rowan):
    # Five earlier menu handlers inset ink one pixel. Later packed rows
    # begin at the cell origin.
    return {k:b"".join(demo.helptext.shop_prompts.cell_data(s,n,int(k in (15,17,56,110,191)))
                      for _,n,s in fields[1:]) for k,fields in demo.helptext.fields(rowan).items()}


def shot(before,after,lines,*,pointer=None):
    from PIL import Image,ImageChops
    with Image.open(before) as a,Image.open(after) as b:
        first,second=a.convert("RGB"),b.convert("RGB")
    check(first.size==second.size==(512,448),"Changed screenshot dimensions")
    for j in range(2):
        top=350+j*32
        text=lines[j] if j<len(lines) else ""
        expected={(271+x,top+2*y+i) for x,y in demo.helptext.latin.compose(text,demo.helptext.FONT)[0]
                  for i in (0,1)} if text else set()
        ink={(x,y) for x in range(272,480) for y in range(top,top+32)
             if second.getpixel((x,y)) in ((8,8,8),(8,8,132))}
        check(ink==expected,"Bad ink on "+str(after))
    diff=ImageChops.difference(first,second)
    diff.paste(0,(264,350,482,414))
    pose=diff.getbbox() is not None
    diff.paste(0,(36,22,92,88))
    if pointer is not None and diff.getbbox() is not None:
        pointer(diff,first,second)
    check(diff.getbbox() is None,"Unrelated pixels on "+str(after))
    return pose


def compare_visible(a,b,t,k,p,records,control,*,columns=14):
    row,masks=records[k]
    before=control[k]
    start=8*columns
    check(a[:start]==tilemap(row["budgets"],columns) and b[:start]==tilemap((WIDTH,WIDTH),columns),
          f"Unexpected help map on {k} at {t}")
    check(a[start::2][:len(before)]==before and b[start::2]==masks[p-1],
          f"Unexpected page {p} on {k} at {t}")


def trace(folder):
    return (folder/"events.tsv").read_text().splitlines()


def inputs(lines):
    return [line for line in lines if line.split()[1] in ("seed","select","input")]


def audit(line,last,trial):
    t,tag,count,other,staging=line.split()
    check(int(t)==last and tag=="audit" and (int(count)>0)==trial and other==staging=="0",
          "Foreign timer or stage access")
    return int(count)


def verify_sweep(root,case,records,control):
    a,b=root/"control"/case,root/"trial"/case
    first,second=trace(a),trace(b)
    keys,seeds,visits,last=sweep(case,records)
    actor=4 if case=="skills" else 3
    check(inputs(first)==inputs(second),"Controller or selection drift")
    check([line for line in first if " select " in line]==
          [f"{t-2} select {actor} {k} {slot}" for t,k,slot,_ in visits],"Wrong menu selection")
    check([line for line in first if " input " in line]==
          [f"{t+j} input {key}" for t,key in sorted(keys.items()) for j in range(4)],"Changed input trace")
    check([line for line in first if " seed " in line]==
          [f"{t} seed {page[0]}" for t,page in sorted(seeds.items())],"Changed assisted lists")
    check([line for line in second if " row " in line]==
          [f"{t-2} row {row}" for t,*_ in visits for row in ("4567c0 13 0","4567ce 13 832")],
          "Unexpected native cell geometry")
    turns=[t+120 for t,k,*_ in visits if len(records[k][1])==2]
    check([line for line in second if " secondary " in line]==
          [f"{t-1} secondary 3bb0 832" for t in turns],"Unexpected transfer count or timing")
    audit(first[-1],last,False)
    accesses=audit(second[-1],last,True)
    old,new=[(d/"frames.bin").read_bytes() for d in (a,b)]
    count=last-demo.BEGIN+1
    check(len(old)==len(new)==count*FRAME_SIZE,"Missing PPU data")
    active={}
    for i,(t,k,slot,_) in enumerate(visits):
        nxt=visits[i+1][0] if i+1<len(visits) else last
        end=min(nxt,min(j+3 for j,key in keys.items() if j>t and key=="b"))
        for frame in range(t,end):
            # The cursor leads the replacement graphics by one frame.
            active[frame]=(k,slot+int(frame+1==nxt),1+int(frame>=t+120 and len(records[k][1])==2))
    for i in range(count):
        pos=i*FRAME_SIZE
        t=i+demo.BEGIN
        x,y=old[pos:pos+FRAME_SIZE],new[pos:pos+FRAME_SIZE]
        check(x[:931]==y[:931] and x[1044::2]==y[1044::2],f"State or sprite drift at {t}")
        if t in active:
            k,slot,p=active[t]
            check(x[928:931]==bytes((actor,slot,7-actor)),f"Changed actor, cursor or mode at {t}")
            compare_visible(x[931:],y[931:],t,k,p,records,control)
        else:
            check(x[931:1043]==y[931:1043],"Help map remained after exit")
    poses=[]
    for t,k,slot,assisted in visits:
        row,pages=records[k]
        for index in (0,1):
            f=f"{t}-{index}.png"
            line=2*min(index,len(pages)-1)
            if shot(a/f,b/f,row["lines"][line:line+2]):
                poses.append(f)
    return dict(frames=count,active=len(active),shots=len(visits)*2,turns=turns,
                visits=visits,poses=poses,clock=accesses)


def verify_focus(root,case,records,control):
    a,b=[root/d/"race"/case/"0" for d in ("control","trial")]
    first,second=trace(a),trace(b)
    check(inputs(first)==inputs(second),"Changed expiry input or actor")
    check((a/"party.bin").read_bytes()==(b/"party.bin").read_bytes() and
          (a/"party.bin").stat().st_size==384*(demo.END-demo.BEGIN+1),"Changed party")
    states=demo.expected(case,120,True)
    turns=[t for t,v in states.items() if v[-1]==1 and t-1 in states]
    timeline=[f"{t-1} upload" for t in turns]
    due=demo.ENTRY[case]+599
    timeline.insert(4,f"{due} cancel")
    check(f"{due} input down" in first and
          f"{due} select {demo.ACTOR[case]} {demo.CASES[case][1]} 1" in first,
          "Missing expiry collision")
    logs=[(d/"audit.tsv").read_text().splitlines() for d in (a,b)]
    check(not logs[0][:-1] and logs[1][:-1]==timeline,"Changed native queue")
    audit(logs[0][-1],demo.END,False)
    accesses=audit(logs[1][-1],demo.END,True)
    old,new=[(d/"graphics.bin").read_bytes() for d in (a,b)]
    clocks=[demo.read_clock(d/"timer.tsv") for d in (a,b)]
    count=demo.END-demo.BEGIN+1
    check(len(old)==len(new)==count*demo.SIZE,"Incomplete sampling")
    for i,(v,w) in enumerate(zip(*clocks)):
        t=v[0]
        check(v[:3]+v[4:]==w[:3]+w[4:] and v[4:6]==(1,0),"Cursor or actor drift")
        off=i*demo.SIZE
        x,y=old[off:off+demo.SIZE],new[off:off+demo.SIZE]
        check(x[:544]==y[:544] and x[649::2]==y[649::2],"Changed sprites or background")
        if t in states:
            person,k,page,j=states[t]
            check(w[1:3]==(person,k) and v[3]==w[3]==1 and v[7]==person,"Incorrect live ability")
            compare_visible(x[544:],y[544:],t,k,page,records,control,columns=13)
        if t==due+1:
            check(y[648::2]==records[demo.CASES[case][0]][1][0],"Stale second page at expiry")
    poses=[]
    for t in demo.shots(case):
        if t in states:
            person,k,p,_=states[t]
            lines=records[k][0]["lines"][2*(p-1):2*p]
            if shot(a/f"{t}.png",b/f"{t}.png",lines):
                poses.append(t)
        else:
            from PIL import Image,ImageChops
            with Image.open(a/f"{t}.png") as aa,Image.open(b/f"{t}.png") as bb:
                diff=ImageChops.difference(aa.convert("RGB"),bb.convert("RGB"))
            if diff.getbbox():
                diff.paste(0,(36,22,104,416))
                check(diff.getbbox() is None,"Hidden menu changed")
                poses.append(t)
    return dict(frames=count,shots=len(demo.shots(case)),poses=poses,turns=turns,cancel=due,clock=accesses)


def verify(root,aligned,rowan):
    image=build(aligned,rowan)
    check(r.sha(image)==TRIAL,"Cartridge changed")
    return verify_pair(root,aligned,image,rowan)


def verify_pair(root,aligned,image,rowan):
    """Compare the actual recorded pair, including post-merge ROMs."""
    records=entries(rowan)
    base=originals(rowan)
    report=dict(trial=r.sha(image),control=r.sha(aligned),single=sum(len(p)==1 for _,p in records.values()),
                dual=sum(len(p)==2 for _,p in records.values()))
    for side,digest in (("control",report["control"]),("trial",report["trial"])):
        for child in ("start","spells","skills","race/spells/0","race/skills/0"):
            d=root/side/child
            check((d/"sha256.txt").read_text().strip()==digest,"Wrong recording")
            log=(d/"run.log").read_text().lower()
            check(not any(f"uninitialized memory read: $7e{x:04x}" in log for x in range(0x3d97,0x3d9b)),
                  "Clock access before initialization")
    a,b=root/"control/start",root/"trial/start"
    check(r.read_trace(a)[-1]==(13310,"done","0") and
          (a/"trace.tsv").read_bytes()==(b/"trace.tsv").read_bytes(),"Opening divergence")
    touched=[]
    for case in ("spells","skills"):
        report[case]=verify_sweep(root,case,records,base)
        report["race/"+case]=verify_focus(root,case,records,base)
        touched.extend(k for t,k,slot,assisted in report[case]["visits"] if assisted)
    check(sorted(touched)==sorted(records),"Lost or duplicate assisted entry")
    return report


STYLE="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skills &amp; Spells · Steam wording</title>
<style>
body{background:#f6f3ea;color:#1c3843;margin:0 auto;max-width:1280px;padding:2rem 4% 5rem;font:16px/1.5 system-ui}
h1,h2{font:clamp(1.8rem,4vw,2.7rem) Georgia,serif;line-height:1.14;margin:.35em 0}
h2{font-size:1.58rem}p{max-width:90ch}small{letter-spacing:.08em;color:#3a6254}
a{color:#14564d;text-underline-offset:3px}nav{position:sticky;top:0;background:#f6f3ea;padding:1em 0;border-bottom:1px solid #bac0b6;display:flex;gap:.7rem;flex-wrap:wrap;align-items:center}
input,select{font:inherit;border:1px solid #778f89;border-radius:.3rem;padding:.35rem;background:#fffdf8;color:inherit}
section{padding:1.25rem 0;border-bottom:1px solid #b2bdaf;scroll-margin-top:6rem}
article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,335px),1fr));gap:1rem}
figure{margin:0}figcaption{font-size:.9rem;font-weight:600;padding-bottom:.25rem}
img{width:100%;image-rendering:pixelated;display:block}
details{margin-top:.8rem}summary{cursor:pointer}output{font-weight:bold}
@media(max-width:650px){nav{position:static}}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE CARTRIDGE STUDY</small>"""


def figure(root,path,title):
    from html import escape
    check((root/path).is_file(),"Missing image "+path)
    return (f'<figure><figcaption>{escape(title)}</figcaption><a href="{path}">'
            f'<img src="{path}" alt="{escape(title)}" loading="lazy"></a></figure>')


def breaks(root,rowan):
    """Optional comparison with the initial greedy Mesen experiment."""
    earlier=root.parent/"a"
    if not (earlier/"spells/0/sha256.txt").is_file():
        return False
    rows={x["k"]:x for x in demo.helptext.measure(rowan)}
    current=entries(rowan)
    out=[STYLE,'''<h1>Choosing where to turn the page</h1>
<p>Each pair uses the same Steam words and two seconds per page. The first trial fills the lines in order. The revised trial keeps the targeting information together and prefers a complete thought at the page break.</p>
<a href="index.html">All 145 entries</a>''']
    for case,k in (("spells",208),("skills",82)):
        check((earlier/case/"0/sha256.txt").read_text().strip()==
              "bd4596dc12a9f00024947edc3c5e20e679bb9cbf1b759eafb7466d9f372482af","Changed early trial")
        out.append(f'<section><h2>{rows[k]["field"]}</h2>')
        for label,prefix,lines in (("First trial","../a",rows[k]["lines"]),
                                   ("Balanced pages","trial/race",current[k][0]["lines"])):
            out.append(f"<h3>{label}</h3><article>")
            for i in (0,1):
                t=demo.ENTRY[case]+10+120*i
                path=f"{prefix}/{case}/0/{t}.png"
                ref=root/f"control/race/{case}/0/{t}.png"
                shot(ref,root/path,lines[2*i:2*i+2])
                out.append(figure(root,path,f"Page {i+1} · frame {t}"))
            out.append("</article>")
        out.append("</section>")
    (root/"breaks.html").write_text("".join(out)+"</body></html>",encoding="utf-8")
    return True


def gallery(root,rowan,report):
    from html import escape
    records=entries(rowan)
    label="Expanded Rowan" if report["control"]==rx.ALIGNED else "Elm · earlier help"
    out=[STYLE,f'''<h1>All 145 descriptions</h1>
<p>These Mesen captures compare the earlier descriptions with the private trial. All 103 skills and 42 spells use Steam wording. A total of 61 entries stay on one page. The other 84 turn after 120 visible frames, about two seconds.</p>
<p>The first four examples come from the unmodified opening party. The remaining comparisons use assisted loadouts. Select a frame to open the full image.</p>
<p><a href="report.json">Detailed checks</a>''']
    if breaks(root,rowan):
        out.append(' · <a href="breaks.html">Compare the original and balanced page breaks</a>')
    out.append('''</p><nav><label>Find <input id="query" type="search" placeholder="Lunar Light or 208"></label>
<select aria-label="Menu" id="menu"><option value="">Both menus</option><option value="spells">Spells</option><option value="skills">Skills</option></select>
<select aria-label="Pages" id="pages"><option value="">Any length</option><option value="1">One page</option><option value="2">Two pages</option></select>
<select aria-label="Loadout" id="scope"><option value="">All captures</option><option value="natural">Opening party</option><option value="assisted">Assisted</option></select><output id="total"></output></nav>''')
    for assisted in (False,True):
        for case in ("skills","spells"):
            for t,k,slot,seed in report[case]["visits"]:
                if seed!=assisted:
                    continue
                row,pages=records[k]
                scope="assisted" if seed else "natural"
                label="Assisted" if seed else "Opening party"
                out.append(f'<section id="{scope}-{k}" data-menu="{case}" data-pages="{len(pages)}" data-scope="{scope}">'
                           f'<small>{case.upper()} &nbsp; / &nbsp; {label} · slot {slot+1} · {escape(row["source"])}</small>'
                           f'<h2>{escape(row["field"])}</h2><article>')
                out.append(figure(root,f"control/{case}/{t}-0.png",label))
                out.append(figure(root,f"trial/{case}/{t}-0.png","Page 1" if len(pages)>1 else "Single page"))
                out.append(figure(root,f"trial/{case}/{t}-1.png","Page 2" if len(pages)>1 else "Still visible after two seconds"))
                out.append(f'</article><details><summary>Steam wording and frame numbers</summary>'
                           f'<p>{escape(row["steam"])}</p><p>Frames {t+9} and {t+129}'
                           f' · <a href="control/{case}/{t}-1.png">Second control sample</a></p></details></section>')
    out.append('''<script>
const byId=id=>document.getElementById(id), names=['menu','pages','scope'];
function filter(){
 const query=byId('query').value.trim().toLowerCase();let n=0;
 for(const el of document.querySelectorAll('section')){
  el.hidden=!el.textContent.toLowerCase().includes(query)||names.some(id=>byId(id).value&&byId(id).value!==el.dataset[id]);
  if(!el.hidden)n++;
 }
 byId('total').textContent=n+' comparisons';
}
for(const id of [...names,'query'])byId(id).addEventListener('input',filter);
filter();
</script></body></html>''')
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
    print(report["single"],"single-page,",report["dual"],"two-page entries")


if __name__=="__main__":
    main()
