"""Power-on guard visits and independent spelling checks in room 051."""
import json
from . import borage_run as t
from .fennel_preview import STYLE,pic
from .remaster import check

b=t.b
q=b.prior
ROOT,SHA,PARENT=t.ROOT,t.SHA,b.PARENT


STATES={'yes':'c08668741912465b71f6cbea6a2fc1c361cdbad0b8e3709de9f28dc15ef77afd',
        'later':'1f0ea7f136637c27faff34a89f1cf0c0b549f087dd6057b2758b2d93c972d3c9'}


def capture(d,cart,mode,guard,actor,name,cold):
    tape,tick=t.route(mode,guard)
    lo=0 if cold else t.START
    meta=json.loads((d/'core.json').read_text())
    check((d/'sha256.txt').read_text().strip()==cart and meta['core']=='Snes9x' and
          meta['frames']==len(tape)-lo and meta['captures']=={str(n-lo):f't{n}'for n in (tick,len(tape))}
          and set(d.glob('*.png'))=={d/f't{n}.png'for n in (tick,len(tape))}
          and d.with_suffix('.keys').read_bytes()==tape,'Wrong guard recording')
    raw=(d/'field.tsv').read_bytes().splitlines()
    check(len(raw)==len(tape)-lo,'Short guard recording')
    if cold:
        check(b.r.sha(b'\n'.join(raw[:t.START])+b'\n')==q.FIELDS[mode][1],'Changed palace journey')
    rows=[r.decode().split()for r in raw[t.START-lo:]]
    at=f'{guard:X}'
    x,y=('48','168')if guard==0x44b else ('136','184')
    for i,row in enumerate(rows,t.START):
        check(len(row)==15 and row[:3]==[str(i),'B5B'if i<tick-148 else at,'051'] and
              int(row[7])==int(tick-148<=i<tick+34) and int(row[14])==tape[i],'Guard timing at '+str(i))
        if i>=tick-148:
            check(row[3:5]==[x,y],'Guard position')
        if i>=tick:
            check(row[5][2:]==row[6] and row[8]=='0','Guard remained active')
    samples=[tick,len(tape)-1]
    if cold:
        check(b.r.sha((d/f's{t.START}.bin').read_bytes())==STATES[mode],'Changed guard checkpoint')
        samples.append(t.START)
    check(set(d.glob('w*.bin'))=={d/f'w{i}.bin'for i in samples},'Unexpected guard snapshots')
    for i in samples:
        ram=(d/f'w{i}.bin').read_bytes()
        row=rows[i-t.START]
        check(len(ram)==131072 and b.r.sha(ram)==row[13] and b.r.sha(ram[0xf000:0xf500])==row[12] and
              ram[0xf000]==actor and ram[0xf300:0xf308]==q.assist.encoded(actor,name) and
              ram[0xf482:0xf488]==b.c.h('c00000000000'),'Guard party changed')
    return rows


def lettering(folder,guard,tick,actor,name):
    words=dict(b.c.NAMES)
    if name not in ('stock','typed'):
        words[actor]=name
    lines=[v.replace('@',words[0]).replace('#',words[6])for v in b.LINES[guard]]
    xy=(16,31)if guard==0x44b else(88,135)
    return q.ink(q.k.v.pixels(folder/f't{tick}.png'),xy,lines)


def visit(mode,guard,actor=0,name='stock',cold=True):
    tape,tick=t.route(mode,guard)
    pair=[]
    for side,cart in [('control',PARENT),('trial',SHA)]:
        d=ROOT/side/mode/f'{guard:X}'if cold else ROOT/'assisted'/side/str(actor)/name
        pair.append((d,capture(d,cart,mode,guard,actor,name,cold)))
    (a,old),(z,new)=pair
    for x,y in zip(old,new):
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Guard gameplay changed at '+x[0])
        if x[8]!=y[8]:
            check(guard==0x44b and x[8]=='1'and y[8]=='0'and x[5].startswith('7E'),'Changed name lookup')
    box=lettering(z,guard,tick,actor,name)
    diff=q.k.ImageChops.difference(*(q.k.v.pixels(d/f't{tick}.png')for d in (a,z)))
    diff.paste((0,0,0),box)
    check(not diff.getbbox(),'Changed background')
    check((a/f't{len(tape)}.png').read_bytes()==(z/f't{len(tape)}.png').read_bytes(),'Changed final picture')
    return dict(route=mode,guard=f'{guard:X}',actor=actor,name=name,frames=len(tape)-(0 if cold else t.START),
                entered=tick-148,returned=tick+34,shot=tick)


def compare_spelling(stock,typed):
    # The 8 by 5 continue arrow is in its visible phase on the typed-name shot.
    diff=q.k.ImageChops.difference(stock,typed)
    check(diff.getbbox()==(232,82,240,87) and
          sum(p!=(0,0,0)for p in diff.getdata())==20 and
          sum(p==(255,255,180)for p in typed.crop((232,82,240,87)).getdata())==16,
          'Unexpected difference between default and typed names')


def verify():
    base=b.parent()
    check(b.r.sha(b.build(base))==SHA==b.r.sha((ROOT/'test.sfc').read_bytes()),'Changed Borage')
    q.k.selectors(b.event(base),q.ROOT,PARENT,ROOT,SHA,b.NATIVE,38)
    cold=[visit(mode,k)for mode in t.ROUTES for k in t.MOVES]
    extra=[visit('yes',0x44b,actor,name,False)for actor,names in t.NAMES.items()for name in names]
    for actor in t.NAMES:
        d=ROOT/'assisted/trial'/str(actor)
        file=f"t{extra[0]['shot']}.png"
        stock,typed=[q.k.v.pixels(d/n/file)for n in ('stock','typed')]
        compare_spelling(stock,typed)
    return dict(parent=PARENT,sha256=SHA,records=b.RECORDS,cold=cold,assisted=extra,
                frames=sum(v['frames']for v in cold),extra=sum(v['frames']for v in extra))


def gallery(data):
    check(data['sha256']==SHA and len(data['cold'])==4 and len(data['assisted'])==13,'Missing guard visit')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Two palace guards</title>
<style>{STYLE}nav{{margin:1em 0}}</style><main>
<small>ROMANCING SAGA 3 / BORAGE / PRIVATE EMULATOR TRIAL</small>
<h1>Two palace guards</h1>
<nav><a href="../../chicory-palace/paired/index.html#choices">Julian’s decision</a>
<a href="#yes">Accept at once</a><a href="#later">Reconsider</a><a href="#names">Name tests</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>After accepting the offer, Julian can talk to either guard. One asks him to protect Monika. The other has doubts. Select any picture to open the original emulator frame.</p>
<aside>Four trips from power-on · {data['frames']:,} frames per build<br>
13 checkpoint pairs · {data['extra']:,} additional frames per build<br>
Both guards return control after 182 frames with the recorded inputs.</aside>''']
    for route,title in [('yes','Julian accepts at once'),('later','Julian reconsiders')]:
        body.append(f'<h2 id="{route}">{title}</h2>')
        if route=='later':
            body.append('<p>Monika’s appeal delays arrival by 300 frames. Waiting that long before walking puts the guards in the same places along their patrol.</p>')
        for row in data['cold']:
            if row['route']!=route:
                continue
            guard=row['guard']
            label='Keep her safe'if guard=='44B'else 'Second thoughts'
            body.append(f"<h3>{label}</h3><p>Control returns at frame {row['returned']:,} in both recordings.</p><section>")
            for d,tag in [('control','Chicory'),('trial','Borage')]:
                body.append(pic(ROOT,ROOT/d/route/guard/f"t{row['shot']}.png",tag+' · '+guard))
            body.append('</section>')
    body.append('<h2 id="names">One name at a time</h2><p>The guard addresses Julian and mentions Monika. The game stores a single player-entered name. These checks set the active character and name in memory at the same checkpoint. Monika’s cases exercise the name substitution in isolation.</p>')
    for actor,names in t.NAMES.items():
        title=b.c.NAMES[actor]
        body.append(f'<h3>{title}</h3><section>')
        for name in names:
            label={'stock':'Default '+title,'typed':'Typed '+title}.get(name,name)
            body.append(pic(ROOT,ROOT/'assisted/trial'/str(actor)/name/f"t{data['assisted'][0]['shot']}.png",label))
        body.append('</section>')
    body.append('''<p>Default and typed names match pixel for pixel. Only the blinking advance arrow differs between each pair. All 17 pairs end on matching frames.</p>
<p><a href="../../../docs/borage.md">Test notes</a> · <a href="#yes">Back to the guards</a></p></main></html>''')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
