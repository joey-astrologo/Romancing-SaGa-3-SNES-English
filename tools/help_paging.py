"""Private, reversible display timing study for the two high-resolution help rows."""
from html import escape
import json
from pathlib import Path

from . import help_fidelity as helptext, regression as r, spell_menu
from .remaster import check

OUT=r.WORK/"help-paging"
CASES={"skills":(82,83,113),"spells":(208,203,204)}
DURATIONS=(0,120,180,270)


def masks(data,row):
    parts=data[row["k"]][1:]
    cells=tuple(p[1] for p in parts)
    lines=helptext.wrap(row["steam"],cells*2)
    check(lines and 2<=len(lines)<=4 and len(cells)==2,"Changed paging fixture")
    result=bytearray()
    for _,count,text in parts:
        result.extend(helptext.mask(text,count))
    for i,text in enumerate(lines):
        result.extend(helptext.mask(text,cells[i%2]))
    if len(lines)==3:
        result.extend(bytes(32*cells[1]))
    return bytes(result),lines


def replay(root,image,*,checkpoint=True):
    check(r.sha(image)==helptext.source.ROWAN,"Expected Rowan")
    if checkpoint:
        spell_menu.capture(root/"start",image,script="help_paging_start.lua",last=13310)
    check((root/"start/sha256.txt").read_text().strip()==r.sha(image),"Changed checkpoint ROM")
    rows={x["k"]:x for x in helptext.measure(image)}
    fields=helptext.fields(image)
    for case,ids in CASES.items():
        folder=root/case
        folder.mkdir(parents=True,exist_ok=True)
        table=[]
        for k in ids:
            blob,lines=masks(fields,rows[k])
            check((len(lines)==2)==(k==ids[-1]),"Unexpected page count")
            table.append(f"{k} %d %d\n"%tuple(rows[k]["budgets"]))
            (folder/f"{k}.bin").write_bytes(blob)
        (folder/"masks.tsv").write_text("".join(table))
        for frames in DURATIONS:
            spell_menu.capture(folder/str(frames),image,script="help_paging.lua")
        clash=root/"race"/case
        clash.mkdir(parents=True)
        for file in ["masks.tsv",*(f"{k}.bin" for k in ids)]:
            (clash/file).write_bytes((folder/file).read_bytes())
        for frames in (0,120):
            spell_menu.capture(clash/str(frames),image,script="help_paging.lua")


BEGIN,END=13620,15630
ENTRY={"skills":13713,"spells":13692}
ACTOR={"skills":4,"spells":3}
RESUME={"skills":14943,"spells":14952}
REOPEN={"skills":15423,"spells":15312}
SIZE=544+4*26+1664


def schedule(case,race=False):
    """Inclusive map-visibility spans in the assisted no-paging recording."""
    a=ACTOR[case]
    first,alternate,single=CASES[case]
    due=ENTRY[case]+600 if race else 14311
    return ((ENTRY[case],due-1,a,first),(due+1,14340,a,alternate),
            (14342,14640,a,single),(14642,14670,a,alternate),(14672,14762,a,first),
            (RESUME[case],15182,a,first),(REOPEN[case],15542,a-1,first))


def expected(case,duration,race=False):
    state={}
    previous=None
    shown=0
    for first,last,actor,k in schedule(case,race):
        if previous!=(actor,k):
            previous=actor,k
            shown=0
        for frame in range(first,last+1):
            if duration and k!=CASES[case][2]:
                page,elapsed=divmod(shown,duration)
                shown+=1
                state[frame]=(actor,k,page%2+1,elapsed+1)
            else:
                state[frame]=(actor,k,1,0)
    return state


def read_clock(path):
    rows=[tuple(map(int,line.split())) for line in path.read_text().splitlines()]
    check(len(rows)==END-BEGIN+1 and all(len(row)==8 and row[0]==BEGIN+j for j,row in enumerate(rows)),
          "Missing timer samples")
    return rows


def check_frames(case,duration,control,trial,blobs):
    base=read_clock(control/"timer.tsv")
    rows=read_clock(trial/"timer.tsv")
    old=(control/"graphics.bin").read_bytes()
    new=(trial/"graphics.bin").read_bytes()
    check(len(new)==len(old)==SIZE*len(rows),"Missing sprite or tile samples")
    visible=expected(case,duration,trial.parent.parent.name=="race")
    changes=[]
    # Inactive foreground bytes can retain the previous page until the next draw.
    # Track each old/new pair. Unrelated writes must match the control.
    residue={}
    for index,(a,b) in enumerate(zip(base,rows)):
        t,actor,k,on,page,age,cursor,who=b
        check(a[:4]+a[6:]==b[:4]+b[6:] and a[4:6]==(1,0),"Menu state changed")
        check(on==int(t in visible),"Panel visibility changed")
        start=index*SIZE
        x,y=old[start:start+SIZE],new[start:start+SIZE]
        check(x[:648]==y[:648] and x[649::2]==y[649::2],"Sprite, map or background drift")
        before,after=x[648::2],y[648::2]
        n=0
        if on:
            check((actor,k,page,age)==visible[t] and who==actor and cursor==CASES[case].index(k),
                  f"Unexpected selection or page at {t}")
            if age==1 and t-1 in visible:
                changes.append(t)
            original,*pages=blobs[k]
            target=pages[page-1]
            n=len(original)
            check(before[:n]==original and after[:n]==target,"Wrong help plane")
            # The native upload carries two extra cells of the preceding
            # staging row when switching from 22 cells to 20. The automatic
            # flip touched only VRAM, so the tail now contains page one.
            if case=="skills" and t in (14312,14314) and k==83:
                residue.update(enumerate(zip(*blobs[82][:2])))
            residue.update(enumerate(zip(original,target)))
        else:
            previous=rows[index-1] if index else b
            if b[1:3]==previous[1:3]:
                check((page,age)==previous[4:6],"Hidden timer advanced")
            else:
                check((page,age)==(1,0),"Selection failed to reset")
        for j in range(n,len(before)):
            if before[j]!=after[j]:
                check(residue.get(j)==(before[j],after[j]),"Unrelated foreground changed")
    return changes


def shots(case):
    return [t for t in range(BEGIN,END+1) if
            ENTRY[case]<=t<=14300 and (t-ENTRY[case])%15==10 or t>14300 and t%30==20]


def check_shots(case,duration,base,trial,rows):
    from PIL import Image,ImageChops
    visible=expected(case,duration,trial.parent.parent.name=="race")
    lines={k:helptext.wrap(rows[k]["steam"],rows[k]["budgets"]*2) for k in CASES[case]}
    poses=[]
    for t in shots(case):
        with Image.open(base/f"{t}.png") as original,Image.open(trial/f"{t}.png") as modified:
            control,study=original.convert("RGB"),modified.convert("RGB")
        check(control.size==study.size==(512,448),"Unexpected display size")
        diff=ImageChops.difference(control,study)
        if t in visible:
            _,k,page,_=visible[t]
            for j,n in enumerate(rows[k]["budgets"]):
                top=350+32*j
                text=lines[k][2*(page-1)+j]
                ink={(271+x,top+2*y+i) for x,y in helptext.latin.compose(text,helptext.FONT)[0] for i in (0,1)}
                found={(x,y) for x in range(272,272+16*n) for y in range(top,top+32)
                       if study.getpixel((x,y)) in ((8,8,8),(8,8,132))}
                check(ink==found,f"Unexpected help pixels in {trial.name} at {t}")
                diff.paste(0,(272,top,272+16*n,top+32))
        if diff.getbbox():
            # Direct OAM, map and cursor checks above are frame-exact. The
            # asynchronous PNG API can sample the next walking animation pose.
            rect=(36,22,92,88) if t in visible else (36,22,104,416)
            diff.paste(0,rect)
            check(diff.getbbox() is None,f"Unrelated image difference at {t}")
            poses.append(t)
    return poses


def verify(root,image):
    check(r.sha(image)==helptext.source.ROWAN,"Expected Rowan")
    rows={x["k"]:x for x in helptext.measure(image)}
    fields=helptext.fields(image)
    report={}
    for case,ids in CASES.items():
        directory=root/case
        blobs={}
        for k in ids:
            blob,_=masks(fields,rows[k])
            check((directory/f"{k}.bin").read_bytes()==blob,"Wrong paging proof input")
            size=32*sum(rows[k]["budgets"])
            blobs[k]=[blob[i:i+size] for i in range(0,len(blob),size)]
        base=directory/"0"
        events=(base/"events.tsv").read_bytes()
        actor=(base/"party.bin").read_bytes()
        check(len(actor)==384*(END-BEGIN+1),"Missing party records")
        for duration in DURATIONS:
            trial=directory/str(duration)
            check((trial/"sha256.txt").read_text().strip()==r.sha(image),"Wrong cartridge")
            check((trial/"events.tsv").read_bytes()==events and
                  (trial/"party.bin").read_bytes()==actor,"Input, menu timing or actor state changed")
            if duration:
                flips=check_frames(case,duration,base,trial,blobs)
                poses=check_shots(case,duration,base,trial,rows)
                report[f"{case}/{duration}"]=dict(frames=END-BEGIN+1,flips=flips,shots=len(shots(case)),
                                                  poses=poses)
        race=root/"race"/case
        base,trial=race/"0",race/"120"
        for name in ("events.tsv","party.bin","sha256.txt"):
            check((base/name).read_bytes()==(trial/name).read_bytes(),"Race control mismatch")
        check((base/"sha256.txt").read_text().strip()==r.sha(image),"Wrong collision image")
        due=ENTRY[case]+5*120
        pressed=f"{due-1} input down"
        event=f"{due-1} select {ACTOR[case]} {ids[1]} 1"
        log=(base/"events.tsv").read_text().splitlines()
        check(pressed in log and event in log,"Missing selection at expiry")
        flips=check_frames(case,120,base,trial,blobs)
        poses=check_shots(case,120,base,trial,rows)
        report[f"race/{case}/120"]=dict(frames=END-BEGIN+1,flips=flips,shots=len(shots(case)),
                                        poses=poses,expiry=due)
    return report


def gallery(root,image,report):
    rows={x["k"]:x for x in helptext.measure(image)}
    views={}
    for case,(k,alt,static) in CASES.items():
        state=expected(case,120)
        medium=expected(case,180)
        timeline=[]
        slow=expected(case,270)
        for t in shots(case):
            if t not in state:
                text="Help hidden · timer paused"
            else:
                actor,entry,_,_=state[t]
                name=helptext.source.party_names.NAMES[actor]
                text=name+" · "+rows[entry]["field"].split(" · ")[1]
            timeline.append([t,text,state[t][2] if t in state else 0,medium[t][2] if t in medium else 0,slow[t][2] if t in slow else 0])
        views[case]=dict(frames=timeline,name=rows[k]["field"].split(" · ")[1],
                         steam=rows[k]["steam"],source=rows[k]["source"],
                         first=ENTRY[case],actor=REOPEN[case],end=END,
                         samples=[rows[j]["field"].split(" · ")[1] for j in (k,alt,static)])
    html='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Automatic help pages · three reading speeds</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:22px 3%;max-width:1230px;font:16px/1.5 system-ui;background:#f9f6ee;color:#182d37}
h1{font:38px Georgia,serif;margin:8px 0}h2{font-size:1.14em;margin:.5em 0}p{max-width:92ch;margin:.6em 0}
small{display:block;color:#536465}button,select{cursor:pointer;font:inherit;border:1px solid #9eadae;border-radius:6px;padding:7px 14px;background:white;color:#173342}
button:hover,button[aria-pressed=true],#play{background:#164b56;color:white}
nav,section,.bar{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:.8em 0}
section{align-items:start}article{flex:1;min-width:0}article img{display:block;width:100%;image-rendering:pixelated}
.bar{justify-content:space-between}strong{color:#0c555c}input{min-width:150px;flex:1;accent-color:#164b56}
a{color:#0b6064}aside{background:white;border-left:4px solid #577479;padding:10px 16px}
output{font-variant-numeric:tabular-nums}summary{cursor:pointer}
@media(max-width:680px){body{font-size:14px}section{display:block}article{max-width:510px}}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; ROWAN &nbsp; / &nbsp; PRIVATE DISPLAY STUDY</small>
<h1>Automatic help at two seconds</h1>
<p>Press Play and read at your own pace. Both sides start on page one and use the same controller inputs. You can also pause, drag the slider, or open a frame at its original resolution.</p>
<nav><button id="skills">Skills</button><button id="spells">Spells</button>
<select id="mode" aria-label="Review sequence"><option value="read">Read the first entry</option><option value="all">Full controller replay</option>
<option value="cursor">Change selection</option><option value="hide">Hide and resume</option><option value="actor">Change character</option></select>
<button id="play">Play</button><button id="reset">Restart</button></nav>
<section><article><div class="bar"><b>2 seconds</b><strong id="fast"></strong></div>
<a id="link1"><img id="image1" alt="Mesen trial with 120 frames per page"></a></article>
<article><div class="bar"><select id="alternate" aria-label="Comparison speed"><option value="180">3 seconds</option><option value="270">4.5 seconds</option></select><strong id="slow"></strong></div>
<a id="link2"><img id="image2" alt="Alternate Mesen timing"></a></article></section>
<nav><input type="range" id="time" aria-label="Replay time" min="0" value="0"><output id="elapsed"></output></nav>
<div class="bar"><b id="state"></b><a id="control">Open original Rowan frame</a></div>
<aside id="explanation"></aside>
<h2>What this tests</h2>
<p>These are assisted Mesen captures from an unchanged cartridge. A temporary Lua script supplied matching loadouts and replaced help graphics in memory. The display samples use the original game’s timing at approximately 60 frames per second. The walking sprites are sampled at intervals, so their movement looks stepped.</p>
<p>The first view changes every 120 visible frames. Compare it with 180 or 270 frames. Each selection begins immediately. Returning to the same selection resumes the countdown. Changing characters starts over. No input advances the pages.</p>
<p>All eight trials matched the control inputs, cursor and party records. The verifier compared the sprite memory, help map and graphics planes on 2,011 consecutive frames per trial. It checked 668 paired screenshots, allowing walking animation differences. Two additional input sequences selected the next entry just as page one expired. The new selection took priority both times. These are debugger trials.</p>
<p><a href="report.json">Detailed checks</a> · <a href="../help-fidelity/index.html">All 145 help layouts</a></p>
<script>
const cases=DATA, el=id=>document.getElementById(id);
let scene='skills', start=0, end=0, playing=false, stamp=0, shown=-1;
const descriptions={
 cursor:'The cursor moves down twice, half a second apart. The second entry resets to page one. The next entry fits a single panel and stays still.',
 hide:'Watch the panel disappear, then return to the same selection. The first 91 visible frames still count, so each side resumes with a shorter wait.',
 actor:'The second character has the same first entry. The label starts on page one with a fresh timer, regardless of the previous character’s page.',
 all:'First the pages loop, then the controller moves to two other entries, returns, hides the panel, and changes characters.'};
function show(){
 const view=cases[scene],t=start+Number(el('time').value);
 const row=view.frames.filter(x=>x[0]<=t).pop()||view.frames[0];
 el('elapsed').textContent=((t-start)/60).toFixed(1)+' / '+((end-start)/60).toFixed(1)+' s';
 if(row[0]===shown)return;
 shown=row[0];
 for(let i=0;i<2;i++){
  const alt=Number(el('alternate').value)||180;
  const url=scene+'/'+[120,alt][i]+'/'+row[0]+'.png';
  el('link'+(i+1)).href=url; el('image'+(i+1)).src=url;
  const pg=row[i===0?2:alt===180?3:4];
  el(i?'slow':'fast').textContent=pg?'Page '+pg:'Paused';
 }
 el('control').href=scene+'/0/'+row[0]+'.png';
 el('state').textContent=row[1]+' · frame '+row[0];
}
function pause(){playing=false;el('play').textContent='Play';}
function reset(){
 pause();shown=-1;
 const mode=el('mode').value, view=cases[scene];
 [start,end]=({read:[view.first+10,14300],all:[view.first+10,15620],
 cursor:[14288,14750],hide:[14690,15170],actor:[15170,15530]})[mode];
 el('time').max=end-start;el('time').value=0;
 for(const s of ['skills','spells'])el(s).setAttribute('aria-pressed',String(s===scene));
 el('explanation').textContent=descriptions[mode]||view.source+' · '+view.steam;
 show();
}
function tick(now){
 if(!playing)return;
 const elapsed=Math.max(0,Math.floor((now-stamp)*.06));
 el('time').value=Math.min(end-start,elapsed);show();
 if(elapsed>=end-start){pause();return;}
 requestAnimationFrame(tick);
}
el('play').onclick=()=>{
 if(playing){pause();return;}
 if(Number(el('time').value)>=end-start)el('time').value=0;
 stamp=performance.now()-Number(el('time').value)/.06;playing=true;
 el('play').textContent='Pause';requestAnimationFrame(tick);
};
el('time').oninput=()=>{pause();show();};
el('mode').onchange=el('alternate').onchange=reset;
for(const s of ['skills','spells'])el(s).onclick=()=>{scene=s;reset();};
el('reset').onclick=reset;
reset();
</script></body></html>'''
    if (root/"native/index.html").is_file():
        html=html.replace('<a href="report.json">','<a href="native/index.html">Grand Slam cartridge trial</a> · <a href="report.json">')
    (root/"index.html").write_text(html.replace("cases=DATA","cases="+json.dumps(views).replace("<","\\u003c")),
                                  encoding="utf-8")
    (root/"report.json").write_text(json.dumps(dict(cartridge=r.sha(image),assisted=True,
        measurements=report,views=views),indent=2)+"\n")


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture",action="store_true",help="Record a fresh assisted set")
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    image=(r.WORK/"rowan4/test.sfc").read_bytes()
    if args.capture:
        replay(args.output,image)
    report=verify(args.output,image)
    gallery(args.output,image,report)
    print(report)


if __name__=="__main__":
    main()
