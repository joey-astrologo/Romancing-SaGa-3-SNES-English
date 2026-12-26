"""Verify the three throne redirects and the earlier Loanne recordings."""
from itertools import groupby
import json
from . import mallow_run as t
from .fennel_preview import STYLE,pic
from .remaster import check

m=t.m
q=m.prior.q
ROOT,PARENT,SHA=t.ROOT,m.PARENT,t.SHA
WORK='90C 90D 90F 955 95E 959 95A 956 911 912 913 910'
COLOR={(255,24,24),(255,48,49),(255,72,74),(255,97,98),(255,206,205)}


def capture(folder,sha,story,gap,name):
    tape,shots,advances=t.schedule(story,gap)
    end=len(tape)
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==sha and folder.with_suffix('.keys').read_bytes()==tape and
          meta['core']=='Snes9x' and meta['frames']==end-t.SEAT and
          meta['captures']=={str(n-t.SEAT):f't{n}'for n in (*shots,end)} and
          set(folder.glob('*.png'))=={folder/f't{n}.png'for n in (*shots,end)},'Wrong Mallow capture')
    rows=[line.split()for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==end-t.SEAT and all(len(row)==15 and int(row[0])==n and int(row[14])==tape[n]
          for n,row in enumerate(rows,t.SEAT)),'Wrong throne input')
    samples={*shots,*advances,136325,end-1}
    check(set(folder.glob('w*.bin'))=={folder/f'w{n}.bin'for n in samples},'Missing throne memory')
    for tick in samples:
        ram=(folder/f'w{tick}.bin').read_bytes()
        row=rows[tick-t.SEAT]
        check(len(ram)==131072 and m.r.sha(ram)==row[13] and m.r.sha(ram[0xf000:0xf500])==row[12] and
              ram[0xf484:0xf486]==m.h(t.t.REDIRECT[t.STORIES[story]]),'Wrong throne flags')
        check(ram[0xf000]==(0 if name=='stock'else 5) and
              (name=='stock'or ram[0xf300:0xf308]==q.assist.encoded(5,name)),'Wrong throne name')
    return rows


def timing(rows,story,gap,name,trial):
    def wait(pc,start,stop):
        check([int(r[0])for r in rows if r[5]==pc and r[7]=='1']==list(range(start,stop)),
              'Changed pause '+pc)
    govt=story in ('work','up')
    events=m.prior.REDIRECTS[t.STORIES[story]].split()
    if govt:
        events.extend(WORK.split())
    check([k for k,g in groupby(x[1]for x in rows)]==events,'Wrong throne sequence')
    end=t.SEAT+len(rows)
    if story=='awe':
        step=136351 if trial or name=='stock'else 136347+len(name)
        for row in rows[25:]:
            y=128+min(8,max(0,int(row[0])-step+1))
            check(row[2:5]==['04F','136',str(y)],'Wrong step back')
        wait('53AACD'if trial else 'FC57C8',step-2,136527)
        stop=136527
    elif story=='prayer':
        stop=136527+2*gap
        wait('53AB1A'if trial else 'FC57F1',136347 if trial else 136360,136523)
        wait('53AB55'if trial else 'FC580C',136538 if trial else 136543,136523+gap)
        wait('53ABC2'if trial else 'FC5826',(136551 if trial else 136550)+gap,stop)
    else:
        wait('53AC15'if trial else 'FC584A',136371,136523)
        if govt:
            wait('FC595E',136678,end)
        stop=end if govt else 136530
    check([int(r[0])for r in rows if r[7]=='1']==list(range(136325,stop)),'Changed return to play')
    return 136678 if govt else stop


def choice(im,selected):
    box=(72,23,200,55)
    seen={(i%128,i//128):p in COLOR for i,p in enumerate(im.crop(box).getdata())
          if p in COLOR or p==(255,255,255)}
    expected={(x,y+16*k):selected==k for k,line in enumerate(m.CHOICES)
              for x,y in q.k.previous.latin.compose(line,m.s.a.batch.FONT)[0]}
    check(seen==expected,'Wrong work menu or highlight')
    return box


def compare(story,gap,name):
    a,z=[ROOT/side/story/str(gap)/name for side in ('control','trial')]
    old,new=[capture(d,sha,story,gap,name)for d,sha in ((a,PARENT),(z,SHA))]
    end=timing(new,story,gap,name,True)
    check(end==timing(old,story,gap,name,False),'Different end')
    for u,v in zip(old,new):
        check(u[:4]+u[7:8]+u[9:13]+u[14:]==v[:4]+v[7:8]+v[9:13]+v[14:] and
              (u[4]==v[4]or (name!='stock' and 136348<=int(u[0])<136363)) and
              (u[8]==v[8]or (u[5].startswith('7ED5')and u[8]=='1'and v[8]=='0')),
              'Changed gameplay at '+u[0])
    tape,shots,_=t.schedule(story,gap)
    for i,tick in enumerate(shots):
        before,after=[q.k.v.pixels(d/f't{tick}.png')for d in (a,z)]
        if story=='awe':
            who='Mikhail'if name=='stock'else name
            box=q.ink(after,(48,39),[line.replace('@',who)for line in m.REACTION])
            if name=='Mikhail':
                check((z/f't{tick}.png').read_bytes()==(z.parent/'stock'/f't{tick}.png').read_bytes(),
                      'Different default Mikhail')
        elif story=='prayer':
            box=q.ink(after,(16,23),sum(m.PRAYER[max(i-1,0):i+1],()))
        else:
            box=choice(after,i%2)
        diff=q.k.ImageChops.difference(before,after)
        diff.paste((0,0,0),box)
        check(not diff.getbbox(),'Changed throne scenery')
    check((a/f't{len(tape)}.png').read_bytes()==(z/f't{len(tape)}.png').read_bytes(),'Wrong outcome')
    return dict(story=story,name=name,gap=gap,frames=len(new),shots=shots,outcome=end)


def earlier():
    same=m.p.prior.unchanged
    old=m.prior.ROOT
    folder=ROOT/'older'
    cold=[same(old/'trial'/mode,folder/mode,PARENT,SHA)for mode in t.t.t.ROUTES]
    voices=[same(old/'branches/trial'/str(i),folder/'throne'/str(i),PARENT,SHA)for i in range(8)]
    return dict(cold=sum(cold),voices=sum(voices),pub=m.prior.pub(ROOT,PARENT,SHA))


def verify():
    base=m.parent()
    check(m.r.sha(m.build(base))==SHA==m.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Mallow')
    q.k.selectors(m.event(base),m.prior.ROOT,PARENT,ROOT,SHA,m.NATIVE,83)
    check(m.r.sha((m.p.ROOT/'sit/s136300.bin').read_bytes())==m.prior.STATES['yes'],'Wrong seat')
    tests=[compare(*args)for args in t.cases()]
    return dict(parent=PARENT,sha256=SHA,records=m.RECORDS,tests=tests,earlier=earlier(),
                frames=sum(x['frames']for x in tests),screens=sum(len(x['shots'])for x in tests))


def gallery(data):
    check(data['sha256']==SHA and len(data['tests'])==13 and data['screens']==22,'Incomplete Mallow evidence')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Three throne visits</title>
<style>{STYLE}nav{{margin:1em 0}}details{{padding:1em 0}}summary{{cursor:pointer;color:#95ded6}}</style>
<main><small>ROMANCING SAGA 3 / MALLOW / PRIVATE EMULATOR TRIAL</small>
<h1>Three more visits to the throne</h1>
<nav><a href="#names">Katarina</a><a href="#prayer">Monika</a><a href="#menu">Mikhail</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>These Snes9x captures use Julian’s checkpoint with the story flags for each conversation. That’s why you see Julian at the throne. The first picture in each pair is from Salsify. The second shows Mallow.</p>
<aside>13 paired visits · {data['frames']:,} frames per build · {data['screens']} English windows checked pixel by pixel</aside>
<h2 id="names">Katarina steps back</h2>
<p>With Mikhail’s default name, the step back starts on frame 136,351 in both versions. Both return control on frame 136,527.</p>''']
    def pair(story,tick,label):
        out.append('<section>')
        for side,title in [('control','Before'),('trial','After')]:
            out.append(pic(ROOT,ROOT/f'{side}/{story}/183/stock/t{tick}.png',title+' · '+label))
        out.append('</section>')
    pair('awe',136496,'The default name')
    out.append('''<details open><summary>Compare the default name with typed names</summary>
<p>Typing the same name produces an identical image. Eight W’s leave the second line in place. These tests put Mikhail in the lead to exercise the name lookup. His step starts up to four frames earlier or three later than in Salsify. The button and return frames still match.</p><section>''')
    for name in t.NAMES:
        out.append(pic(ROOT,ROOT/f'trial/awe/183/{name}/t136496.png',
                       'Default · Mikhail'if name=='stock'else 'Typed · '+name))
    out.append('''</section></details><h2 id="prayer">Monika asks for strength</h2>
<p>All three screens wait for a button. The first two lines scroll away as the last two arrive. The full Steam prayer fits at all three tested reading intervals of 140, 183 and 250 frames.</p>''')
    for tick,label in zip(t.schedule('prayer')[1],['The burden','Ferdinand','Her brother']):
        pair('prayer',tick,label)
    out.append('''<h2 id="menu">Mikhail decides whether to work</h2>
<p>Moving down changes the highlighted row. Moving back up and confirming leads to the same menu as choosing work immediately. Choosing rest or pressing B returns control on frame 136,530.</p>''')
    pair('work',136496,'Work')
    pair('rest',136496,'Rest')
    out.append('<details><summary>Check the outcomes, including the untranslated government menu</summary>')
    pair('work',136831,'Government menu')
    pair('rest',136711,'After resting')
    pair('cancel',136711,'After pressing B')
    out.append('''</details><p>Earlier checks also matched on both routes from power-on, all eight speaker settings and 19 visits to the pub.</p>
<p><a href="../../salsify-throne/paired/index.html">Julian’s ordinary visit</a> · <a href="../../../docs/mallow.md">Test notes</a></p></main></html>''')
    return ''.join(out)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
