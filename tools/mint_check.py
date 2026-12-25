"""Verify the five-cell bow menu and both layout orders against Chive."""
import json
from PIL import Image
from . import caraway_check as old,caper_clock,mint_replay as p
from .fennel_preview import STYLE,pic
from .remaster import check

m,root=p.m,p.root


def compare(case):
    keys,shots,state=p.inputs(case)
    start=int(state.stem[1:]) if state else 0
    ref=None if start else m.m.ROOT/case/'trial/field.tsv'
    panels=p.PANELS.get(case,{})
    if state:
        hero,at,row,button=p.BACK[case]
        labels=p.PANELS[hero][at]
        panels={shots[0]:{n:s for n,s in labels.items() if n!=row},shots[1]:labels}
    result=old.compare_pair(root/case,keys,shots,start,ref,m.m.SHA,m.SHA,panels,limit=112)
    if state:
        result.update(state=m.r.sha(state.read_bytes()),restored=labels[row],
                      command='Defend'if button==10 else 'Flee')
        for t,title in zip(shots,[result['command'],result['restored']]):
            b=Image.open(root/case/'trial'/f't{t}.png').convert('RGB')
            ink=m.c.q.brook.latin.compose(title,m.c.q.brook.batch.FONT)[0]
            observed={(x,y)for x in range(80)for y in range(16)
                      if b.getpixel((32+x,31+16*row+y))==(222,)*3}
            check(observed==ink,'Wrong selection '+case)
    return result


def visits(hero):
    keys=p.inputs(hero)[0]
    logs=[(root/hero/k/'field.tsv').read_bytes().splitlines()for k in ('control','trial')]
    changes={i for i,(a,b)in enumerate(zip(*logs))if a!=b}
    result=[]
    for t,labels in p.visits(hero).items():
        d=root/'visits'/hero/str(t)
        start,end=t-12,t+18
        info=old.compare_pair(d,keys[:end],[end],start,None,m.m.SHA,m.SHA,{end:labels},limit=112)
        for name,log in zip(('control','trial'),logs):
            check((d/name/'field.tsv').read_bytes().splitlines()==log[start:end],
                  f'Detached command {hero} {t} {name}')
        first=t-1 if t-1 in changes else t
        n=next(i for i in range(40)if first+i not in changes)
        check(25<=n<=34,'Unexpected panel duration')
        changes.difference_update(range(first,first+n))
        state=m.ROOT/'states'/hero/f's{start}.bin'
        result.append(dict(shot=end,first=first,frames=n,order=list(labels.values()),
                           state=m.r.sha(state.read_bytes()),fields=info['fields']))
    check(not changes,'Memory difference outside bow menu')
    return result


def verify():
    cart=m.build(m.image())
    check(m.r.sha(cart)==m.SHA and cart==(root/'test.sfc').read_bytes(),'Different bow cartridge')
    clock=caper_clock.verify_pair(root/'mesen',m.m.SHA,m.SHA,m.DELAYS,extra=p.EXTRA,aliases=p.ALIASES)
    for key in ('swap','late','axe','fourbow','widevolley','lastid'):
        check(not any(clock['draws'][key]),'Different draw timing '+key)
    routes={case:compare(case)for case in (*p.HEROES,*p.BACK)}
    check(routes['thomas']['changed_ram']==0,'Unexpected Thomas changes')
    return dict(parent=m.m.SHA,sha256=m.SHA,mesen=clock,routes=routes,
                visits={h:visits(h)for h in ('sarah','ellen')})


def gallery(data):
    runs=data['routes']
    visits=data['visits']
    check(data['sha256']==m.SHA and data['parent']==m.m.SHA and
          set(runs)==set((*p.HEROES,*p.BACK))and
          sum(runs[h]['frames']for h in p.HEROES)==541143 and
          [len(visits[h])for h in ('sarah','ellen')]==[49,63],'Missing menu comparisons')
    body=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Bow skill order</title>
<style>{STYLE}details{{margin-top:1em}}summary{{background:#193840}}td,th{{padding:.5em;text-align:right;border-bottom:1px solid #34525b;font-variant-numeric:tabular-nums}}th:first-child{{text-align:left}}</style>
<main><small>ROMANCING SAGA 3 / MINT / PRIVATE EMULATOR TRIAL</small>
<h1>Two orders for the same bow skills</h1>
<nav><a href="#pass">Snow pass</a><a href="#buttons">Defend and Flee</a><a href="#tests">Full recordings</a>
<a href="#visits">All 112 appearances</a><a href="../../cumin/progress.html">Project progress</a></nav>
<aside>Rapid Volley and Shadow Weave follow the order in which the character learned them. Each pair shows the same moment from power-on. The English labels use the existing five-cell window and the approved Bold font.</aside>"""]
    def pair(hero,n,title):
        body.append(f'<h3>{title}</h3><section>')
        for side,caption in [('control','Before · Chive'),('trial','After · Mint')]:
            body.append(pic(root,root/hero/side/f't{n}.png',caption+f' · {n:,}'))
        body.append('</section>')
    body.append('<h2>In the forest</h2>')
    pair('sarah',16283,'Thomas knows Rapid Volley')
    pair('sarah',23691,'Shadow Weave joins the list')
    pair('ellen',20453,'Rapid Volley comes last instead')
    body.append('<h2 id="pass">At the snow pass</h2>')
    pair('ellen',138800,'Sarah has Shadow Weave first')
    pair('sarah',119971,'Thomas has Rapid Volley first')
    pair('sarah',144306,'Thomas in a later battle')
    body.append('''<h2 id="buttons">Canceling Defend and Flee</h2>
<p>Both pictures in each pair come from Mint. The left shows the shortcut on the selected row. Pressing B restores that row on the right. These additional button sequences start from checkpoints.</p>''')
    for case,(hero,_,row,_)in p.BACK.items():
        record=runs[case]
        body.append(f"<h3>{hero.title()}’s route · row {row+1} · {record['restored']}</h3><section>")
        for n,title in zip(p.inputs(case)[1],[record['command'],'After B']):
            body.append(pic(root,root/case/'trial'/f't{n}.png',f'{title} · {n:,}'))
        body.append('</section>')
    body.append('''<h2 id="tests">From power-on to Julian</h2>
<p>Each pair agrees on all recorded controls, positions, field events, random cursor, party data and play time. All differences in work RAM fall within the 112 menu appearances. They clear after the menu redraws.</p>
<table><tr><th>Route</th><th>Frames</th><th>Picture pairs</th><th>Bow menus</th></tr>''')
    for h in p.HEROES:
        body.append(f"<tr><th>{h.title()}</th><td>{runs[h]['frames']:,}</td><td>{runs[h]['screens']}</td><td>{len(visits.get(h,[]))}</td></tr>")
    body.append(f'''</table><p>In Mesen, all {len(data['mesen']['draws'])} controlled draws returned in the same frame and all six width probes agreed. Some draws still finish at different times within that frame. The two shortest lists still need a wider window.</p>
<h2 id="visits">Every appearance of these five-cell bow lists</h2>
<p>Each pair below comes from a short replay. We checked each replay against the matching part of the full recording, including the work RAM digests. These pictures cover the same frames as the table.</p>''')
    for h,panels in visits.items():
        body.append(f'<details><summary>{h.title()} · {len(panels)} appearances</summary>')
        for entry in panels:
            n=entry['shot']
            body.append('<section>')
            for side,title in [('control','Before'),('trial','After')]:
                folder=root/'visits'/h/str(n-18)/side
                body.append(pic(root,folder/f't{n}.png',f'{title} · {n:,}'))
            body.append('</section>')
        body.append('</details>')
    body.append('''<nav><a href="results.json">Measurements</a><a href="../../../docs/mint.md">Test notes</a>
<a href="../../chive/paired/index.html">Seven-cell layout</a><a href="../../caper/verified/index.html">Shorter layouts under review</a></nav></main></html>''')
    return ''.join(body)


if __name__=='__main__':
    report=verify()
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(gallery(report))
