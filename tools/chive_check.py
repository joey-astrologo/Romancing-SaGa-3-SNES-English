"""Check natural and assisted bow panels against the standalone fifth-row fix."""
import json
from PIL import Image
from . import caper_clock,caraway_check as old,chive_replay as play
from .fennel_preview import STYLE,pic
from .remaster import check

m=play.m
root=m.ROOT
ROWS={2:'Rapid Volley',3:'Id Break'}


def compare(case):
    keys,shots,state=play.inputs(case)
    start=int(state.stem[1:]) if state else 0
    ref=None if start else m.fifth.ROOT/case/'field.tsv'
    panels={}
    if case=='ellen':
        panels[play.BOW]=ROWS
    if case in play.BACK:
        row,button=play.BACK[case]
        panels={shots[0]:{n:s for n,s in ROWS.items() if n!=row},shots[1]:ROWS}
    result=old.compare_pair(root/case,keys,shots,start,ref,m.fifth.SHA,m.SHA,panels)
    if state:
        # The button label should be identical in both versions and B
        # should restore the original menu, including both new rows.
        result['state']=m.r.sha(state.read_bytes())
        result['command']='Defend' if button==10 else 'Flee'
        result['restored']=ROWS[row]
        image=Image.open(root/case/'trial'/f't{shots[0]}.png').convert('RGB')
        ink=m.c.q.brook.latin.compose(result['command'],m.c.q.brook.batch.FONT)[0]
        check(ink=={(x,y)for x in range(104)for y in range(16)
                    if image.getpixel((32+x,31+16*row+y))==(222,)*3},'Wrong shortcut lettering')
    return result


def appearances():
    logs=[(root/'ellen'/k/'field.tsv').read_bytes().splitlines() for k in ('control','trial')]
    before,after=logs
    changes={i for i,(a,b) in enumerate(zip(before,after))if a!=b}
    rows=[]
    keys=play.inputs('ellen')[0]
    for t in play.appearances():
        duration=next(i for i in range(32) if t+i not in changes)
        check(duration in (26,31),'Unexpected bow duration')
        changes.difference_update(range(t,t+duration))
        folder=root/'panels'/str(t)
        start,end=t-13,t+20
        state=root.parent/'states/ellen'/f's{start}.bin'
        info=old.compare_pair(folder,keys[:end],[end],start,None,m.fifth.SHA,m.SHA,{end:ROWS})
        for name,log in zip(('control','trial'),logs):
            check((folder/name/'field.tsv').read_bytes().splitlines()==log[start:end],
                  'Detached panel replay')
        rows.append(dict(first=t,frames=duration,shot=end,state=m.r.sha(state.read_bytes()),fields=info['fields']))
    check(not changes,'Memory difference outside bow intervals')
    return rows


def verify():
    cart=m.build(m.image())
    check(m.r.sha(cart)==m.SHA and cart==(root/'test.sfc').read_bytes(),'Changed wide bow image')
    clock=caper_clock.verify_pair(root/'mesen',m.fifth.SHA,m.SHA,m.DELAYS)
    check(all(not any(v)for k,v in clock['draws'].items() if k not in (*m.DELAYS,'wrong')),
          'Unexpected change in prior clocks')
    routes={case:compare(case)for case in (*play.HEROES,*play.BACK)}
    return dict(sha256=m.SHA,parent=m.fifth.SHA,mesen=clock,routes=routes,panels=appearances())


def gallery(data):
    rows=data['routes']
    check(data['sha256']==m.SHA and data['parent']==m.fifth.SHA and
          set(rows)==set((*play.HEROES,*play.BACK))and len(data['panels'])==20 and
          sum(rows[h]['frames'] for h in play.HEROES)==541143 and
          sum(rows[h]['screens']for h in play.HEROES)==59,'Missing wide bow evidence')
    body=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Chive · Bow commands</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / CHIVE / PRIVATE EMULATOR TRIAL</small>
<h1>Thomas’s bow commands</h1>
<nav><a href="#back">Pressing B</a><a href="#routes">Long replays</a>
<a href="../../caper/verified/index.html">Earlier experiment</a><a href="../../cumin/progress.html">Project progress</a></nav>
<aside>On Ellen’s route through the pass, Thomas has learned four commands. Rapid Volley and Id Break now fill the last two rows in Bold. The window, cursor, costs and other two rows keep their original pixels.</aside>
<h2>From power-on · frame {play.BOW:,}</h2><section>"""]
    for side,caption in [('control','Before · fifth-row fix'),('trial','After · Chive')]:
        body.append(pic(root,root/'ellen'/side/f't{play.BOW}.png',caption))
    body.append('''</section><h2 id="back">Canceling Defend and Flee</h2>
<p>Each pair starts from a checkpoint on the same approach to the pass. The first picture shows the shortcut in the selected row. The second shows the command restored after B. All four pairs come from Chive.</p>''')
    for case in play.BACK:
        row=rows[case]
        body.append('<section>')
        for n,label in zip(play.inputs(case)[1],(row['command'],'B · '+row['restored'])):
            body.append(pic(root,root/case/'trial'/f't{n}.png',label+f' · {n:,}'))
        body.append('</section>')
    body.append('''<h2 id="routes">Three complete walks to Julian</h2>
<p>All 541,143 frames per build agreed on the recorded controls, party, timer, field and random cursor. Of 59 picture pairs, only the two new command rows in the pass capture changed. The four button checks above are counted separately.</p>''')
    for name in play.HEROES:
        row=rows[name]
        body.append(f"<p><b>{name.title()}</b> · {row['frames']:,} frames · {row['screens']} picture pairs</p>")
    body.append('''<details><summary>All 20 appearances on Ellen’s route</summary>
<p>The work RAM digests diverged for 26 or 31 frames at each appearance and matched again afterwards. Each short replay matches the power-on recording for the same build, including its work RAM digests. These are additional views of the same route.</p>''')
    for panel in data['panels']:
        body.append('<section>')
        for side,title in [('control','Before'),('trial','After')]:
            path=root/'panels'/str(panel['first'])/side/f"t{panel['shot']}.png"
            body.append(pic(root,path,f"{title} · {panel['shot']:,}"))
        body.append('</section>')
    body.append('</details>')
    body.append('''<p>In Mesen, 32 controlled draws returned on the same frame. Some finished at different points within that frame. All six width probes agreed. The separate Caper trial that widens the shortest menus is still on hold.</p>
<nav><a href="results.json">Measurements</a><a href="../../../docs/chive.md">Test notes</a>
<a href="../../chervil/cage/index.html">Playable Chervil trial</a></nav></main></html>''')
    return ''.join(body)


if __name__=='__main__':
    report=verify()
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(gallery(report))
