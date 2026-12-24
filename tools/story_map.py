"""Index unique Steam dialogue records independently of the events reached by a controller."""
from contextlib import closing
from pathlib import Path
from collections import defaultdict
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from . import regression as r, core_boot as core, laurel, camp_elm, camp_juniper, tavern_84c
from . import army_orders, army_radom, yew_loanne, pilot_fidelity, larch_palace, script_progress
from .remaster import check

ROOT=r.WORK/'story-map'
EXTRA={'julian':'julian','mikhail':'mikhail','katarina':'field-katarina'}


def worker(hero):
    from unittest.mock import patch
    lib=yew_loanne.library()
    route=EXTRA[hero]
    frames=dict(julian=core.opening_shots('julian'),katarina=core.NATURAL['field-katarina'],
                mikhail=camp_elm.shots('mikhail',False,True))[hero]
    default=core.button
    def control(f,key):
        if f>=1001:
            row=core.opening_state(lib.retro_get_memory_data(2))
            trace.write(f"{f-1} {row['event']} {row['pc']} {row['hero']}\n")
        return camp_elm.field.press(f,key) if hero=='mikhail' else default(f,'wait' if hero=='katarina' else key)
    with open('opening.tsv','w') as trace,patch.object(core,'button',control), \
         patch.dict(core.NATURAL,{route:frames}),patch.object(core,'natural_shots',return_value=frames):
        core.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],route)


def record(root,image):
    for hero in EXTRA:
        d=root/hero
        d.mkdir(parents=True)
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            path=Path(tmp)/'test.sfc'
            path.write_bytes(image)
            with (d/'log').open('w') as log:
                subprocess.run([sys.executable,'-B','-m','tools.story_map','--worker',hero],cwd=tmp,
                               env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                        PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),
                               stdout=log,stderr=subprocess.STDOUT,timeout=160,check=True)
            check(path.read_bytes()==image,'Wrong test cartridge')
            for f in path.parent.iterdir():
                if f.suffix in ('.tsv','.png','.json'):
                    f.rename(d/f.name)
        (d/'sha256.txt').write_text(r.sha(image)+'\n')


if __name__=='__main__' and sys.argv[1:2]==['--worker']:
    worker(sys.argv[2])
    sys.exit()


def ledger(base,throne=False):
    """Map compounds to every participating event, counting source IDs once."""
    check(len(base)==130 and len(set(base.values()))==52,'Wrong post-pilot baseline')
    rows={}
    def add(line,*events):
        ids=tuple(sorted(events))
        check(ids and rows.get(line,ids)==ids,'Conflicting scene for '+str(line))
        rows[line]=ids
    for n,lines in pilot_fidelity.IDS.items():
        for line in lines:
            if line!=59701:
                add(line,n)
    for line,n in base.items():
        add(line,n)
    check(len(rows)==152,'Wrong Juniper count')
    for line in camp_juniper.SPEECH:
        add(line,0x858)
    for line,(pc,_) in camp_elm.SPANS.items():
        add(line,next(n for n,(lo,hi,_) in camp_elm.EVENTS.items() if lo<=pc<hi))
    check(len(rows)==180,'Wrong Elm count')
    for line,(start,_) in tavern_84c.SPEECH.items():
        if line!=60257:
            add(line,next(n for n,(lo,hi) in tavern_84c.ORIG.items() if lo<=0x3c0000+start<hi))
    # Alternate non-player surnames live in their own Steam archive records.
    for line in (60552,60568,60591):
        add(line,0x84c)
    for line,(pc,_) in army_orders.SITES.items():
        add(line,next(n for n,(lo,hi,_) in army_orders.TARGETS.items() if lo<=pc<hi))
    for line in army_radom.SPANS:
        add(line,0x85b)
    add(62031,0x85c)
    for line,text in yew_loanne.ROWS.items():
        if text:
            add(line,0x860)
    add(60795,0x84f,0x850)
    add(60829,0x850,0x851)
    add(60840,0x850,0x851)
    if throne:
        for line in larch_palace.PAGES:
            add(line,0x861)
    check(len(rows)==241+3*throne,'Wrong source record count')
    return rows


def spans(folder,digest):
    d=folder/'safety/routing/selector'
    check((d/'sha256.txt').read_text().strip()==digest,'Wrong directory trace')
    result=[]
    for row in (d/'lookups.tsv').read_text().splitlines():
        n,bank,start,end,valid=[int(s,16) for s in row.split()]
        check(n==len(result) and valid==1,'Missing event')
        result.append((bank*65536+start,bank*65536+end))
    check(len(result)==3072,'Incomplete directory')
    return result


def visits(folder,extra,digest,slots,throne=False):
    # Membership uses the current script address. The event register can
    # retain the most recent callee after the interpreter has returned.
    from bisect import bisect_right
    records=defaultdict(dict)
    routes=defaultdict(list)
    for hero in EXTRA:
        routes[hero].append((extra/hero/'opening.tsv',2))
    for hero in ('julian','ellen','sarah','monika'):
        routes[hero].append((folder/hero/'dialogue.tsv',2))
    routes['thomas'].append((folder/'thomas/trial/trace.tsv',5))
    routes['khalid'].extend([(folder/'trial/trace.tsv',5),
        (folder/('throne/trial/field.tsv' if throne else 'reunion/trial/field.tsv'),5)])
    check(set(routes)==set(r.ROUTES),'Wrong opening set')
    intervals=sorted((lo,hi,n)for n,(lo,hi) in enumerate(slots)if lo<hi)
    starts=[lo for lo,_,_ in intervals]
    # Reject overlapping ranges rather than mislabel a shared script.
    check(all(a[1]<=b[0]for a,b in zip(intervals,intervals[1:])),'Shared event intervals')
    counts={}
    for hero,sources in routes.items():
        total=0
        for path,col in sources:
            check((path.parent/'sha256.txt').read_text().strip()==digest,'Mixed route images')
            prior=None
            for line in path.read_text().splitlines():
                fields=line.split()
                frame,pc=int(fields[0]),int(fields[col],16)
                check(prior is None or frame==prior+1,'Discontinuous '+hero+' trace')
                prior=frame
                if pc==0:
                    continue
                j=bisect_right(starts,pc)-1
                if j<0 or pc>=intervals[j][1]:
                    continue
                n=intervals[j][2]
                records[n].setdefault(hero,frame)
                total+=1
        counts[hero]=sum(hero in info for info in records.values())
        check(counts[hero] and total,'Missing opening '+hero)
    return records,counts


def assemble(folder,extra,digest,base,*,throne=False):
    check(r.sha((folder/'test.sfc').read_bytes())==digest,'Wrong story cartridge')
    slots=spans(folder,digest)
    seen,counts=visits(folder,extra,digest,slots,throne)
    lines=ledger(base,throne)
    installed=defaultdict(list)
    leads=defaultdict(list)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        texts={n:(label,en)for n,label,en in db.execute('SELECT line,label,en FROM messages')}
        for line,events in sorted(lines.items()):
            label,en=texts[line]
            check(any(c.isalpha() for c in en),'Empty Steam text')
            for n in events:
                check(slots[n][0]<slots[n][1],'Installed text in empty slot')
                installed[n].append([line,label,en])
        for line,n in db.execute("SELECT line,event_id FROM event_review WHERE status='unique_candidate' ORDER BY line"):
            if line not in lines:
                check(0<=n<len(slots),'Unrecognized script candidate')
                leads[n].append([line,*texts[line]])
    rows=[dict(event=f'{n:03X}',start=f'{a:06X}',limit=f'{b:06X}',seen=seen.get(n,{}),
               translated=installed.get(n,[]),leads=leads.get(n,[])) for n,(a,b) in enumerate(slots)]
    measured=dict(records=len(lines),scripts=len(installed),observed=len(seen),
                  both=len(set(seen)&set(installed)),leads=sum(map(len,leads.values())),
                  nonempty=sum(a<b for a,b in slots),routes=counts)
    return dict(sha256=digest,stats=measured,events=rows)


def render(result,title):
    import html
    s=result['stats']
    data=json.dumps(result['events'],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    options=''.join(f'<option value="{k}">{k.capitalize()} · {v} scripts</option>' for k,v in s['routes'].items())
    return f'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>RS3 · {html.escape(title)} story coverage</title>
<style>
body{{background:#0d1e26;color:#edf1ed;max-width:1150px;margin:auto;padding:1.5em;font:16px/1.5 system-ui}}
h1,h2,summary,strong{{color:#f4d79e}} h1{{font:clamp(2rem,6vw,4.8rem) Georgia;margin:0}}a,small,b{{color:#92dfce}}
header,nav{{display:flex;flex-wrap:wrap;gap:1em}}header div{{flex:1;min-width:160px;padding:1em;background:#193743;border-radius:10px}}
strong{{display:block;font-size:2em}}p{{max-width:85ch}}nav{{position:sticky;top:0;padding:1em 0;background:#0d1e26}}
input,select,button{{font:inherit;border:1px solid #68918f;color:white;background:#15323c;padding:.45em;border-radius:5px}}
button,summary{{cursor:pointer}}details{{padding:.75em 0;border-bottom:1px solid #415762}}summary{{font-weight:bold}}pre{{white-space:pre-wrap;font:inherit;margin:.5em 0;padding-left:1em}}code{{overflow-wrap:anywhere}}small{{display:block;margin:.3em 0}}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; {html.escape(title.upper())} &nbsp; / &nbsp; PRIVATE TEST</small>
<h1>Story coverage</h1><p>Which English passages have made it into the cartridge, and where have our controller recordings taken us?</p>
<header><div><strong>{s['records']}</strong>Steam text records used</div><div><strong>{s['scripts']}</strong>scripts with English</div>
<div><strong>{s['observed']}</strong>scripts reached in these runs</div><div><strong>{s['both']}</strong>scripts in both groups</div></header>
<p>Juniper uses 152 text records including the pilot. Elm uses 180. We count each Steam record once even if two scripts share it. A record can contain multiple pages, an alternate name or part of a sentence. Pause-only records are excluded.</p>
<p>Eight openings are sampled from power-on. A visit means the instruction pointer entered the script. Some calls are too brief to sample. Seeing a script does not prove we saw every line, branch or ending. Frame numbers refer to individual recordings and are not a continuous playthrough.</p>
<p>There are {s['nonempty']:,} nonempty slots in the 3,072-entry directory. Many control game logic. The {s['leads']:,} remaining unique Japanese text matches are leads for review. Other text still needs manual matching. These counts cannot measure the percentage of the game translated.</p>
<details><summary>Where the counts come from</summary><p>Text below shows the Steam source. The SFC may use live names, different wrapping or earlier edits. Screenshots and the script audits document those differences. The event list uses the actual selector output for this ROM.</p>
<a href="records.json">All recorded entries</a> · <a href="../pilot-fidelity/index.html">Pilot differences</a> · <a href="../steam-fidelity/index.html">Earlier dialogue audit</a>
<small>SHA-256 <code>{result['sha256']}</code></small></details>
<nav><select id=filter aria-label="Coverage"><option value=translated>English installed</option><option value=observed>Reached in play</option>
<option value=unseen>English without a visit</option><option value=todo>Visited without tracked English</option><option value=leads>Source leads</option><option value=all>All event slots</option></select>
<select id=hero aria-label="Protagonist"><option value="">Any protagonist</option>{options}</select>
<input id=q type=search placeholder="Event, line, word or label" aria-label="Find a record">
<button id=reset>Reset</button></nav><b id=count></b><main></main>
<script type=application/json id=data>{data}</script>'''+'''
<script>
const all=JSON.parse(document.querySelector('#data').textContent), $=s=>document.querySelector(s);
const text=(p,k,v)=>{let e=document.createElement(k);e.textContent=v;p.append(e);return e};
function render(){
 const m=$('main'), h=$('#hero').value, filter=$('#filter').value, search=$('#q').value.toLowerCase().trim();
 m.replaceChildren();let n=0, lines=new Set();
 for(const r of all){
  const seen=Object.keys(r.seen), has=r.translated.length>0;
  if(h&&!seen.includes(h))continue;
  if(!({translated:has,observed:seen.length,unseen:has&&!seen.length,todo:!has&&seen.length,leads:r.leads.length,all:true})[filter])continue;
  if(search&&!(r.event+' '+r.translated.flat().join(' ')+' '+r.leads.flat().join(' ')).toLowerCase().includes(search))continue;
  n++;r.translated.forEach(t=>lines.add(t[0]));
  let e=text(m,'details','');text(e,'summary',r.event+'  ·  '+r.translated.length+' English  ·  '+r.leads.length+' leads  ·  '+(seen.join(', ')||'No recorded visit'));
  text(e,'small',r.start===r.limit?'Empty slot':r.start+' to '+r.limit+' (exclusive)');
  if(seen.length)text(e,'p',seen.map(k=>k+' at '+r.seen[k]).join('  ·  '));
  for (const [group,title] of [[r.translated,'Installed · Steam source'],[r.leads,'Unconfirmed Japanese matches']]){
   if(group.length)text(e,'b',title);
   for (const [line,label,copy] of group)text(e,'pre',line+'  '+label+'  '+copy)
  }
  if(search)e.open=true;
 }
 $('#count').textContent=n+' event slots  ·  '+lines.size+' unique installed text records';
}
for(const id of ['#q','#hero','#filter'])$(id).oninput=render;
$('#reset').onclick=()=>{$('#q').value=$('#hero').value='';$('#filter').value='translated';render()};render();
</script></html>'''


def write(folder,extra,digest,title,*,throne=False,base=None):
    if base is None:
        from . import rowan_build
        base=script_progress.translated(rowan_build.build())
    result=assemble(folder,extra,digest,base,throne=throne)
    target=ROOT/title.lower()
    target.mkdir(exist_ok=True)
    page=render(result,title).replace('href="../','href="../../')
    (target/'index.html').write_text(page)
    (target/'records.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    return result['stats']
