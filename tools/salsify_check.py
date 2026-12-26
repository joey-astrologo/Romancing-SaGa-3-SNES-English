"""Compare the seated pause, eight voices, three redirects and earlier pub scenes."""
from itertools import groupby
import json
from . import salsify_run as t
from .fennel_preview import STYLE,pic
from .remaster import check

p=t.p
q=p.prior.q
ROOT,PARENT,SHA=t.ROOT,t.PARENT,t.SHA
STATES={'yes':'089fe0f2053a3efd32c03726542807bd8da5fa544fdc94802fc9b8cb09372d63',
        'later':'31c1cb293862a5b570a49890723d58a8575d04be48f37b4d9ebf392d565241fa'}
REDIRECTS={0x909:'B5B 908 909',0x90a:'B5B 908 90A',0x90b:'B5B 90B 954 955 95E 959 95A 956'}


def capture(d,digest,mode,key,cold):
    tape,shots,samples=t.route(mode)
    delay=300 if mode=='later'else 0
    lo=0 if cold else t.SEAT
    if key in REDIRECTS:
        tape,shots,samples=tape[:136430],[],[136325,136360]
    meta=json.loads((d/'core.json').read_text())
    check((d/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x' and
          meta['frames']==len(tape)-lo and meta['captures']=={str(n-lo):f't{n}'for n in (*shots,len(tape))}
          and set(d.glob('*.png'))=={d/f't{n}.png'for n in (*shots,len(tape))}
          and d.with_suffix('.keys').read_bytes()==tape,'Wrong throne recording')
    raw=(d/'field.tsv').read_bytes().splitlines()
    check(len(raw)==len(tape)-lo,'Short throne recording')
    required={*shots,*samples,len(tape)-1}
    start=t.SEAT+delay
    if cold:
        check(p.r.sha(b'\n'.join(raw[:t.t.START])+b'\n')==q.FIELDS[mode][1] and
              p.r.sha((d/f's{t.t.START}.bin').read_bytes())==t.t.prior.STATES[mode] and
              p.r.sha((d/f's{start}.bin').read_bytes())==STATES[mode],'Wrong approach to throne')
        required.update((t.t.START,start))
    check(set(d.glob('w*.bin'))=={d/f'w{i}.bin'for i in required},'Missing throne snapshot')
    for tick in required:
        ram=(d/f'w{tick}.bin').read_bytes()
        row=raw[tick-lo].decode().split()
        check(len(ram)==131072 and p.r.sha(ram)==row[13]and p.r.sha(ram[0xf000:0xf500])==row[12],
              'Changed throne snapshot')
        if key in REDIRECTS:
            check(ram[0xf484:0xf486]==p.h(t.REDIRECT[key]),'Wrong palace branch')
        else:
            check(ram[0xf4be]==key and ram[0xf000]==0 and ram[0xf482:0xf488]==p.h('c00000000000'),
                  'Changed speaker or flags')
    rows=[r.decode().split()for r in raw[start-lo:]]
    check(all(len(row)==15 and int(row[0])==i and int(row[14])==tape[i]for i,row in enumerate(rows,start)),
          'Changed input')
    return rows,p.r.sha(b'\n'.join(raw[:start-lo]))


def animation(rows,delay,trial,key):
    def times(pc):
        return [int(r[0])-delay for r in rows if r[5]==pc]
    first,pause,last=('53A922','53A92E','53A9D2')if trial else ('FC5788','FC5794','FC57A0')
    early=136340 if trial else 136339
    late=(136469,136469,136469,136465,136465,136466,136467,136468)[key]if trial else 136467
    check(times(first)==list(range(early,136433))and times(last)==list(range(late,136646)),'Different advance')
    check(times(pause)==list(range(136438,136456)),'Changed seated hold')
    for row in rows:
        tick=int(row[0])-delay
        check(row[7]==str(int(136325<=tick<136652))and row[8]=='0','Changed throne return')
        if tick>=136325:
            y=128-min(max(tick-136440,0),8)+min(max(tick-136653,0),8)
            check(row[2:5]==['04F','136',str(y)],'Changed seat movement at '+str(tick))
    return early+delay,late+delay


def visit(mode,key=0,cold=False):
    pair=[]
    for tag,cart in [('control',PARENT),('trial',SHA)]:
        d=ROOT/tag/mode if cold else ROOT/'branches'/tag/f'{key:X}'
        rows,approach=capture(d,cart,mode,key,cold)
        pair.append((d,rows,approach))
    (a,old,x),(z,new,y)=pair
    check(x==y and len(old)==len(new),'Changed route to throne')
    for u,v in zip(old,new):
        check(u[:5]+u[7:13]+u[14:]==v[:5]+v[7:13]+v[14:],'Throne gameplay changed at '+u[0])
    events=[k for k,g in groupby(v[1]for v in new)]
    check(events==REDIRECTS.get(key,'B5B 908').split(),'Different throne events')
    delay=300 if mode=='later'else 0
    result=dict(mode=mode,role=key,frames=len(new)if not cold else len(t.route(mode)[0]),events=events)
    if key not in REDIRECTS:
        for trial,rows in enumerate((old,new)):
            ready=animation(rows,delay,trial,key)
        result.update(ready=list(ready),returned=136652+delay)
        for i,tick in enumerate(t.route(mode)[1]):
            before,after=[q.k.v.pixels(d/f't{tick}.png')for d in (a,z)]
            lines=[p.LINE]+([p.REPLIES[key]]if i==2 else [])
            box=q.ink(after,(48,39),lines)
            diff=q.k.ImageChops.difference(before,after)
            diff.paste((0,0,0),box)
            check(not diff.getbbox(),'Changed throne scenery')
    end='t'+str(int(new[-1][0])+1)+'.png'
    check((a/end).read_bytes()==(z/end).read_bytes(),'Changed throne exit')
    return result


def pub(root=ROOT,parent=PARENT,trial=SHA):
    cases=[(who,mode)for who,harness,mode in t.pub_cases()]+[('thomas',name)for name in ('stock','Luna','WWWWWWWW')]
    frames=pictures=0
    for who,mode in cases:
        a,z=[root/'pub'/side/who/mode for side in ('control','trial')]
        check((a/'sha256.txt').read_text().strip()==parent and (z/'sha256.txt').read_text().strip()==trial,
              'Wrong pub image')
        files=lambda d:{f.name for f in d.iterdir()if f.suffix in ('.tsv','.png','.bin','.json')}
        old=files(a)
        check('field.tsv'in old and 'core.json'in old and old==files(z) and
              all((a/f).read_bytes()==(z/f).read_bytes()for f in old),'Changed pub recording')
        rows=(a/'field.tsv').read_text().splitlines()
        expected={'ellen':{'481'},'julian':{'48C','491'},'thomas':{'491'}}[who]
        check(expected<={x.split()[1]for x in rows},'Missing earlier dialogue')
        frames+=len(rows)
        pictures+=len(list(a.glob('*.png')))
    return dict(pairs=len(cases),frames=frames,pictures=pictures)


def verify():
    base=p.parent()
    check(p.r.sha(p.build(base))==SHA==p.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Salsify')
    q.k.selectors(p.event(base),p.prior.ROOT,PARENT,ROOT,SHA,p.NATIVE,36)
    check(p.r.sha((p.ROOT/'sit/s136300.bin').read_bytes())==STATES['yes'],'Wrong voice checkpoint')
    cold=[visit(mode,cold=True)for mode in t.t.ROUTES]
    voices=[visit('yes',i)for i in range(8)]
    redirects=[visit('yes',k)for k in REDIRECTS]
    return dict(parent=PARENT,sha256=SHA,records=p.RECORDS,cold=cold,voices=voices,redirects=redirects,
                frames=sum(r['frames']for r in cold),extra=sum(r['frames']for r in voices+redirects),pub=pub())


def gallery(data):
    check(data['sha256']==SHA and len(data['voices'])==8 and len(data['redirects'])==3,'Incomplete throne report')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · A seat on the throne</title>
<style>{STYLE}nav{{margin:1em 0}}details{{padding:1em 0}}summary{{cursor:pointer;color:#95ded6}}</style>
<main><small>ROMANCING SAGA 3 / SALSIFY / PRIVATE EMULATOR TRIAL</small>
<h1>Julian tries the throne</h1>
<nav><a href="#seat">The movement</a><a href="#voices">Four replies</a>
<a href="#other">Other routes</a><a href="results.json">Measurements</a>
<a href="../../cumin/progress.html">Overall progress</a></nav>
<p>After he joins the Princess Guard, Julian can climb the steps and try Mikhail’s seat. Steam has four ways to react. The SFC gives the ordinary visit one shared reply.</p>
<aside>Two routes from power-on · {data['frames']:,} frames per build<br>
Eight speaker checks · three alternate branches · {data['pub']['pairs']} earlier Loanne visits</aside>
<h2 id="seat">From the steps to the seat</h2>
<p>Cress comes first in each pair. Salsify adds the English text. Julian moves eight pixels toward the throne, pauses and stands up. The 18-frame hold, the movement and the return to play agree exactly with Cress.</p>''']
    for row in data['cold']:
        mode=row['mode']
        if mode=='later':
            body.append('<details><summary>After Monika persuades Julian</summary>')
        tape,shots,_=t.route(mode)
        for n,label in zip([*shots,len(tape)],['Looking at the throne','During the seated pause','Julian’s verdict','Back on his feet']):
            body.append('<section>')
            for tag,title in [('control','Cress'),('trial','Salsify')]:
                body.append(pic(ROOT,ROOT/tag/mode/f't{n}.png',title+' · '+label))
            body.append('</section>')
        body.append(f"<p>The event ends at frame {row['returned']:,} on both builds.</p>")
        if mode=='later':
            body.append('</details>')
    body.append('''<h2 id="voices">Four replies across eight characters</h2>
<p>These tests change only the speaker setting at a checkpoint. Julian stays on screen so that the movement and background can be compared directly. They do not establish which characters can visit the throne in ordinary play.</p>
<p>The first English line is ready one frame later. The reply varies by up to two frames in either direction. Both advances use the same buttons as the Japanese scene.</p>''')
    for line in dict.fromkeys(p.REPLIES):
        body.append('<section>')
        for k,word in enumerate(p.REPLIES):
            if line==word:
                n=data['voices'][k]['ready'][1]-136467
                label=p.s.c.t.show.NAMES[k]+' · '+('same frame'if n==0 else f'{n:+d} frame'+('s'if abs(n)>1 else ''))
                body.append(pic(ROOT,ROOT/f'branches/trial/{k}/t136625.png',label))
        body.append('</section>')
    body.append('''<h2 id="other">Other routes</h2><p>Three story conditions redirect the conversation before Julian’s ordinary reply. The assisted tests follow each one through the first screen. Their original text remains for a later batch.</p>''')
    for k in REDIRECTS:
        body.append('<section>')
        for tag,title in [('control','Cress'),('trial','Salsify')]:
            body.append(pic(ROOT,ROOT/f'branches/{tag}/{k:X}/t136430.png',title+f' · {k:X}'))
        body.append('</section>')
    body.append('''<p><a href="../../../docs/salsify.md">Test notes and placement</a> · <a href="#seat">Back to the throne</a></p></main></html>''')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
