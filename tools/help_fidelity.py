"""Independent fit study for unabridged Steam Skills and Spells descriptions."""
from collections import Counter
from functools import lru_cache
from html import escape
import json
from pathlib import Path

from . import batch, latin, regression as r, shop_prompts, spell_menu, system_fidelity as source
from .remaster import check

OUT = r.WORK/"help-fidelity"
# Match Bold's double stroke at the height of its parentheses. No glyph is
# installed in the cartridge. The help reader supports rows 1 through 14.
FONT = {**batch.FONT, "[":(1,"0f"+"0c"*12+"0f"), "]":(1,"0f"+"03"*12+"0f")}
CASES = {"skills":(113,15990), "spells":(204,15840)}
COLUMNS = 13
FULL = (COLUMNS,COLUMNS)


@lru_cache(None)
def advance(char):
    return latin.letter(char,FONT)[1]


def width(line):
    # Zero inset like the compressed 14-pixel strips, leaving the advance
    # space after the final stroke outside the occupied area.
    return sum(advance(c) for c in line.rstrip())-1


def wrap(text,budgets):
    """Break only on ASCII spaces. Keep the complete descriptor as one unit."""
    descriptor,words = text.split("]",1)
    check(descriptor.startswith("[") and words.startswith(" "), "Missing descriptor")
    units = [descriptor+"]",*words[1:].rstrip().split(" ")]
    # Preserve Steam's extra space and trailing space when rejoining lines.
    if units[1]=="":
        units[1:3]=[" "+units[2]]
    if words.endswith(" "):
        units[-1] += " "
    check(" ".join(units)==text,"Changed source whitespace")
    result=[]
    for n in budgets:
        j = 0
        while j<len(units) and width(" ".join(units[:j+1]))<=16*n:
            j += 1
        if not j:
            break
        result.append(" ".join(units[:j]))
        units = units[j:]
        if not units:
            check(" ".join(result)==text,"Changed source words")
            return result
    return None


def mask(line,count):
    data=bytearray(count*32)
    for x,y in latin.compose(line,FONT)[0]:
        x-=1
        check(0<=x<16*count and 1<=y<=14, "Help shape overflow")
        data[(x//16)*32+(y//8)*16+((x//8)%2)*8+y%8] |= 128>>(x%8)
    return bytes(data)


def fields(image):
    result={}
    for module in (source.spell_list,source.tech_list,source.tech_more,source.tech_next,source.tech_final):
        result.update(module.fields(image))
    return result


def replay(folder,image):
    check(r.sha(image)==source.ROWAN,"Expected Rowan")
    data=fields(image)
    rows={int(x["field"].split()[0]):x for x in source.audit(image)["rows"] if x["group"].endswith("help")}
    folder.mkdir(parents=True,exist_ok=True)
    for key,(k,last) in CASES.items():
        parts=data[k][1:]
        strings=wrap(rows[k]["steam"],tuple(n for _,n,_ in parts))
        check(strings and len(strings)==len(parts)==2,"Assisted pair no longer fits")
        offset=0
        trace=[]
        for (p,n,old),new in zip(parts,strings):
            trace.append(f"{p} {n} {offset}\n")
            (folder/f"{key}-{p}-old.bin").write_bytes(shop_prompts.cell_data(old,n,0))
            (folder/f"{key}-{p}-new.bin").write_bytes(mask(new,n))
            offset+=64*n
        (folder/f"{key}-rows.tsv").write_text("".join(trace))
        spell_menu.capture(folder/key,image,script="help_fidelity.lua",last=last)


DESCRIPTORS = (
    {"攻撃":"Attack","防御":"Guard","弱体":"Debuff","強化":"Buff","回復":"Heal"},
    {"近":"Near","遠":"Long"},
    {"敵１体":"Single Foe","敵全体":"All Foes","敵複数":"Multi Foes","敵横列":"Horizontal",
     "敵縦列":"Vertical","自分自身":"Self","味方全体":"Party","味方１体":"Single Ally","敵味方全体":"All"},
)
NOTES = {
    57:"Both Japanese descriptions mention weakening the target. Steam English omits that effect.",
    135:"The SFC description also targets all enemies. Check the actual attack before deciding.",
    156:"The Japanese phrase describes speed. Check the attack element before treating lightning literally.",
    192:"Both Japanese descriptions mention curing sleep and paralysis later. Steam English omits this.",
    210:"Both Japanese descriptions mention attracting the opposite sex. Steam English omits this.",
}
EDITORIAL = {111:"Steam has a double space after the descriptor.",
             113:"Review the article in “a critical damage” later.",
             134:"Steam ends with a trailing space."}


def conflicts(en,ja):
    tags = ja.split("　",1)[0].split("／")
    english = en[1:en.index("]")].split("/")
    check(len(tags)==len(english)==3, "Unexpected targeting descriptor")
    expected = [mapping[x] for mapping,x in zip(DESCRIPTORS,tags)]
    return [f"{label} · Steam Japanese {a}, English {b}"
            for label,a,b in zip(("Type","Range","Target"),expected,english) if a!=b]


def measure(image):
    data=fields(image)
    result=[]
    for x in source.audit(image)["rows"]:
        if x["group"] not in ("Skill help","Spell help"):
            continue
        k=int(x["field"].split()[0])
        caps=tuple(n for _,n,_ in data[k][1:])
        text=x["steam"]
        current=wrap(text,caps)
        lines=wrap(text,FULL*2)
        check(lines is not None and len(lines)>=2,"Unexpected page size")
        flags=conflicts(text,x["steam_ja"])
        result.append(dict(x,k=k,budgets=list(caps),current=current,lines=lines,
                           widths=[width(line) for line in lines],conflicts=flags,
                           effects=NOTES.get(k),editorial=EDITORIAL.get(k)))
    check(len(result)==145,"Missing help")
    return result


def verify_counts(root,image):
    """Prove that the native cell budgets agree with all five menu traces."""
    draws={}
    for d in ("previous","clubs","skills","spells","final"):
        folder=root/d
        check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Different help cartridge")
        for row in (folder/("spells.tsv" if d=="spells" else "skills.tsv")).read_text().splitlines():
            if " C5DDA0 " not in row:
                continue
            _,_,a,n,where=row.split()
            address=int(a,16)
            pair=(int(n),int(where,16))
            check(draws.setdefault(address,pair)==pair,"Variable help length")
    for parts in fields(image).values():
        offset=0
        for p,n,_ in parts[1:]:
            check(draws.pop(p+0xFD0000)==(n,offset),"Help call changed")
            offset+=64*n
    check(not draws,"Unaccounted help draw")


def verify_buffers(recorded,trial,log,parts,lines):
    """Propagate the two replacement strips until later draws overwrite them."""
    expected={}
    start=0
    for (ptr,count,old),new in zip(parts,lines):
        expected[0xFD0000+ptr]=(start,count,shop_prompts.cell_data(old,count,0),mask(new,count))
        start+=64*count
    changes={}
    j=0
    for row in log:
        if " page " in row or " school " in row:
            changes.clear()  # Selecting a new list resets the staging area.
        if " C5D7A3 " not in row and " C5DDA0 " not in row:
            continue
        _,_,ptr,n,ofs=row.split()
        addr=int(ptr,16)
        n,ofs=int(n),int(ofs,16)
        j+=1
        for step in ("before","after"):
            path=f"{j}-{step}.bin"
            buf=bytearray((recorded/path).read_bytes())
            check(len(buf)==1920,"Unexpected menu buffer")
            if step=="after":
                for index in range(ofs,ofs+64*n,2):
                    changes.pop(index,None)
                if addr in expected:
                    start,count,old,new=expected.pop(addr)
                    check((ofs,n)==(start,count) and buf[start:start+64*n:2]==old,"Wrong original mask")
                    changes.update((ofs+2*i,value) for i,value in enumerate(new))
            for index,value in changes.items():
                buf[index]=value
            check((trial/path).read_bytes()==buf,"Unexpected buffer difference in "+path)
    check(not expected and j>0,"Missing replacement")
    return j


def verify(root,folder,image):
    from PIL import Image,ImageChops
    rows={x["k"]:x for x in measure(image)}
    data=fields(image)
    verify_counts(root,image)
    report={}
    for key,(k,_) in CASES.items():
        control,trial=root/key,folder/key
        check((trial/"sha256.txt").read_text().strip()==source.ROWAN,"Incorrect trial cartridge")
        for tsv in ("trace.tsv",key+".tsv"):
            check((control/tsv).read_bytes()==(trial/tsv).read_bytes(),"Changed menu or event timing")
        log=(control/(key+".tsv")).read_text().splitlines()
        parts=data[k][1:]
        trace="".join(f"{a} {b} {64*sum(p[1] for p in parts[:j])}\n" for j,(a,b,_) in enumerate(parts))
        check((trial/"changes.tsv").read_text()==trace,"Unexpected display substitution")
        lines=rows[k]["current"]
        calls=verify_buffers(control,trial,log,parts,lines)
        pose=(40,22,88,88) if key=="skills" else (36,22,92,88)
        shots=[x.split()[2] for x in log if " screen " in x]
        def screen(path,name):
            with Image.open(path/(name+".png")) as im:
                return im.convert("RGB")
        known={r.sha(screen(control,x).crop(pose).tobytes()) for x in shots}
        check(len(known)==3 and shots.count(str(k))==1,"Changed pose or sample coverage")
        changed=0
        for name in shots:
            dump=name+".bin"
            check((control/dump).read_bytes()==(trial/dump).read_bytes(),"Changed character")
            a,b=screen(control,name),screen(trial,name)
            check(a.size==b.size==(512,448),"Wrong help screen")
            diff=ImageChops.difference(a,b)
            if diff.crop(pose).getbbox():
                check(r.sha(b.crop(pose).tobytes()) in known,"Unknown portrait pose")
                diff.paste(0,pose)
                changed+=1
            if name==str(k):
                for j,(line,n) in enumerate(zip(lines,rows[k]["budgets"])):
                    top=350+32*j
                    wanted={(271+x,top+2*y+i) for x,y in latin.compose(line,FONT)[0] for i in (0,1)}
                    actual={(x,y) for x in range(272,272+16*n) for y in range(top,top+32)
                            if b.getpixel((x,y)) in ((8,8,8),(8,8,132))}
                    check(actual==wanted,"Incorrect text pixels")
                    diff.paste(0,(272,top,272+16*n,top+32))
            check(diff.getbbox() is None,f"Unexpected screen difference at {name}")
        report[key]=dict(shots=len(shots),draws=calls,actor_poses=changed,
                         widths=[width(line) for line in lines])
    return report


def diagrams(rows):
    """Standalone Bold typesetting samples. Never alter the captured frames."""
    defs=['<svg width="0" height="0" aria-hidden="true"><defs>']
    for c in sorted(set("".join(x["steam"] for x in rows))):
        pixels=latin.letter(c,FONT)[0]
        path="".join(f"M{x} {y*2}h1v2h-1Z" for x,y in sorted(pixels))
        defs.append(f'<path id="c{ord(c)}" d="{path}"/>')
    defs.append("</defs></svg>")
    for x in rows:
        tag="native" if x["current"] else "one" if len(x["lines"])==2 else "two"
        label={"native":"Current cells","one":"Wider allocation","two":"Two panels"}[tag]
        notes=x["conflicts"]+[msg for msg in (x["effects"],x["editorial"]) if msg]
        warn=int(bool(x["conflicts"] or x["effects"]))
        defs.append(f'<article data-fit="{tag}" data-warn="{warn}"><header><b>{escape(x["field"])}</b>'
                    f' · {label}</header><small>{x["source"]} · {x["native"]} · '
                    f'Native cells {" + ".join(map(str,x["budgets"]))}</small>')
        for msg in notes:
            defs.append(f'<p class="warning">{escape(msg)}</p>')
        lines=x["current"] or x["lines"]
        defs.append('<section>')
        for start in range(0,len(lines),2):
            page=lines[start:start+2]
            defs.append('<div><svg viewBox="0 0 208 64" shape-rendering="crispEdges" '
                        f'role="img" aria-label="{escape(" ".join(page))}">')
            for j,text in enumerate(page):
                left=0
                for c in text:
                    if c!=" ":
                        defs.append(f'<use href="#c{ord(c)}" x="{left}" y="{j*32}"/>')
                    left+=advance(c)
            widths=" + ".join(str(width(t)) for t in page)
            defs.append(f'</svg><small>Panel {start//2+1} · {widths} px</small></div>')
        defs.append('</section><p>'+escape(x["steam"])+'</p><details><summary>Compare the source text</summary>')
        for title,key in (("Steam Japanese","steam_ja"),("SFC Japanese","japanese"),("Rowan","installed")):
            defs.append(f'<p>{title} · {escape(x[key])}</p>')
        defs.append("</details></article>")
    return "".join(defs)


def gallery(folder,rows,proof):
    counts=Counter(len(x["lines"]) for x in rows)
    check(counts=={2:61,3:78,4:6},"Fit counts changed")
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Help text · Rowan study</title><style>
body{max-width:1080px;margin:auto;padding:2em 3%;font:16px/1.5 system-ui;color:#17313a;background:#f8f6ef}
h1,h2{font-family:Georgia,serif}h1{font-size:36px;margin:.3em 0}p{white-space:pre-wrap;max-width:88ch}
section{display:flex;gap:12px;flex-wrap:wrap}section div{flex:1;min-width:min(100%,350px)}
img{width:100%;image-rendering:pixelated;display:block}a{color:#18606a}summary{cursor:pointer}
small{display:block;color:#51616d;margin-bottom:.6em}article{border:1px solid #d7dbd5;padding:1em;margin:.8em 0;background:white}
article svg{display:block;background:#b9b1ff;max-width:100%;width:416px;fill:#080808}
.warning{color:#8b3d16}nav{position:sticky;top:0;background:#17313a;padding:10px;color:white}
select,input{padding:6px;margin:.2em;font:inherit;width:min(250px,90%)}nav output{margin-left:10px}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; ROWAN &nbsp; / &nbsp; DISPLAY STUDY</small>
<h1>Can the Steam help fit?</h1>
<p>Two descriptions fit the original line lengths. Giving both lines the full 208 pixels would fit another 59. The remaining 84 would take two panels with the current Bold font. This study keeps every word and the bracketed target information. No controls were added.</p>
<h2>Assisted Mesen comparisons</h2>
<p>Each pair uses the same Rowan cartridge. The trial replaces only the help lettering in temporary display memory during the assisted menu replay. The two square brackets are provisional additions. Open either image at native resolution.</p>''']
    for key,(k,_) in CASES.items():
        x=next(row for row in rows if row["k"]==k)
        out.append(f'<h3>{escape(x["field"])} · {x["source"]}</h3><section>')
        for path,title in (("../rowan4","Rowan"),("trial","Steam wording · RAM trial")):
            image=f"{path}/{key}/{k}.png"
            out.append(f'<div>{title}<a href="{image}"><img src="{image}" alt="{escape(x["field"])} · {title}"></a></div>')
        w=proof[key]["widths"]
        out.append(f'</section><small>Ink occupies {w[0]} and {w[1]} pixels in lines of '
                   f'{16*x["budgets"][0]} and {16*x["budgets"][1]} pixels.</small>')
    out.append('''<h2>All 145 descriptions</h2><p>The samples below are layout diagrams. Each panel shows two 13-cell rows. Current-cell examples keep the tested line breaks. The wider rows and second panels would require changes to the renderer. Eight entries flag a possible difference in effect or a disagreement within the Steam archive. <a href="report.json">View measurements</a></p>
<nav><select id="fit" aria-label="Filter"><option value="">All descriptions</option><option value="native">2 current allocations</option><option value="one">59 wider allocations</option><option value="two">84 two panels</option><option value="review">8 gameplay checks</option></select>
<input id="search" type="search" aria-label="Find text" placeholder="Name, effect or Steam ID"><output id="count"></output></nav>''')
    out.append(diagrams(rows))
    out.append('''<script>
const pick=document.getElementById('fit'), field=document.getElementById('search');
const entries=[...document.querySelectorAll('article')].map(el=>[el,el.textContent.toLowerCase()]);
function refresh(){
 let n=0;
 for(const [el,text] of entries){
  el.hidden=(!text.includes(field.value.toLowerCase()) ||
   (pick.value==='review' ? el.dataset.warn!=='1' : !!pick.value && el.dataset.fit!==pick.value));
  if(!el.hidden)n++;
 }
 document.getElementById('count').textContent=n+" descriptions";
}
pick.onchange=field.oninput=refresh;
refresh()
</script></body></html>''')
    (folder/"index.html").write_text("".join(out),encoding="utf-8")
    report=dict(sha256=source.ROWAN,verification=proof,lines=dict(counts),rows=rows)
    (folder/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture",action="store_true",help="Record the two Mesen trials into a new directory")
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    root=r.WORK/"rowan4"
    image=(root/"test.sfc").read_bytes()
    if args.capture:
        replay(args.output/"trial",image)
    proof=verify(root,args.output/"trial",image)
    gallery(args.output,measure(image),proof)
    print(proof)


if __name__=="__main__":
    main()
