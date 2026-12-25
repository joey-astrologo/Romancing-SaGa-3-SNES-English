"""Compare both power-on trips with the original Mint party outcome."""
import json
from itertools import groupby
from . import pepper_walk as walk
from .fennel_preview import STYLE,pic
from .remaster import check

r,k,root=walk.r,walk.pepper,walk.PAIRED
SHA=k.SHA
MINT=k.p.c.mint.SHA
FIELDS={'sarah':('c146c5fc5a2268546ea323b05c00952d0c1e304c2ee14102513d9ff49d8a9d8a',
                 '352d48f2cf652d68bd360f3852c37337019f6407116dea6158bff72194def102'),
        'ellen':('e81aa369e5591d9b564478785d045dda717fcc0dc1147c4ccb54b0723d979d77',
                 '813eef67be9d3414c3cf02015abac72d90a058d91d80ca5ba8758386ee5f8db9')}
MAPS='253 2A3 06F 254 21F 220 21F 254 06F 07A 06F 254 21F 220 04F 252 04C 04F 04B 05A'.split()
WAIT={'sarah':('FB2D73 FB2D82 FB2D96','53E360 53E295 53E38E 53E3C2'),
      'ellen':('FB292B FB2946 FB2950 FB295A FB2975 FB29C6 FB29D7 FB2987 FB2996 FB29AC',
               '53E739 53E7A7 53E7CE 53E7EC 53E83E 53E945 53E98E 53E871 53E295 53E89F 53E90C')}


def pictures(hero,steps,frames):
    before,after=[root/hero/side for side in ('control','trial')]
    for n in walk.shots(hero):
        if n<steps[0]:
            file=f't{n}.png'
            check((before/file).read_bytes()==(after/file).read_bytes(),'Changed approach '+file)
    ink=k.k.lettering
    count=0
    for j,t in enumerate(steps[1:]):
        im=k.k.v.pixels(after/f't{t-15}.png')
        if hero=='sarah':
            # At this side of the table Sarah speaks in the lower window.
            lines=k.p.c.LINES
            ink(im,80,135,lines[49976 if j<3 else 49998])
            if j in (1,2):
                plan=lines[50701]
                ink(im,48,39,plan if j==1 else (plan[1],*lines[49986],*lines[49990]),
                    None if j==1 else 1,((255,89,90),))
                count+=1
        else:
            upper,lower=k.windows(0x493,'stock',0,0)[j]
            ink(im,32,39,upper)
            if lower:
                ink(im,64,135,lower,1 if j in (4,9)else None,((255,165,164),(255,89,90)))
                count+=1
        count+=1
    diff=k.k.ImageChops.difference(*(k.k.v.pixels(d/f't{frames}.png')for d in (before,after)))
    shift=48 if hero=='sarah'else 0
    delta={(i%256-shift,i//256)for i,x in enumerate(diff.getdata())if x!=(0,0,0)}
    check(len(delta)==62 and all(36<=y<=62 and (56<=x<64 or 170<=x<182)for x,y in delta),
          'Unexplained final view')
    return count,delta


def compare(hero,opening):
    start=len(walk.approach(hero))
    actor,flags,x,y,end=(2,'c1a110','192','168',136662)if hero=='sarah'else (1,'ca1110','240','168',137584)
    tail=[]
    prefix=None
    for trial,(side,digest)in enumerate((('control',MINT),('trial',SHA))):
        d=root/hero/side
        tape=walk.tape(hero,trial)
        frames=len(tape)
        steps=walk.schedule(hero,trial)
        shots=[*walk.shots(hero),frames]
        if not trial:
            shots.pop(-4)
        meta=json.loads((d/'core.json').read_text())
        check((d/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x'and meta['frames']==frames and
              meta['captures']=={str(n):f't{n}'for n in shots}and set(d.glob('*.png'))=={d/f't{n}.png'for n in shots}and
              d.with_suffix('.keys').read_bytes()==tape,'Unexpected power-on run')
        raw=(d/'field.tsv').read_bytes()
        check(r.sha(raw)==FIELDS[hero][trial],'Wrong field trace')
        data=raw.splitlines()
        check(len(data)==frames,'Missing samples')
        earlier=r.sha(b'\n'.join(data[:start]))
        check(prefix in (None,earlier),'Changed approach')
        prefix=earlier
        locations=[]
        for i,row in enumerate(data):
            fields=row.split()
            check(len(fields)==15 and int(fields[0])==i and int(fields[14])==tape[i],'Wrong controller input')
            if 3300<=i<28600:
                check([fields[j]for j in (0,1,5,6,8,9,12)]==opening[i-3300],'Different forest route')
            if i>=28600 and (not locations or fields[2]!=locations[-1]):
                locations.append(fields[2])
        check([v.decode()for v in locations]==MAPS,'Unexpected maps')
        for tick,address in ((134600,b'FCD095'),(134900,b'FCD0B5')):
            check(data[tick].split()[5]==address and tape[tick-50:tick-47]==bytes([5])*3 and
                  tape[tick:tick+3]==bytes([8])*3,'Missing refusal')
        for tick in (28600,48798,71702,130077,134600,134900,135253,135851,start,frames-1):
            ram=(d/f'w{tick}.bin').read_bytes()
            row=data[tick].decode().split()
            check(len(ram)==131072 and r.sha(ram)==row[13]and r.sha(ram[0xf000:0xf500])==row[12],'Detached RAM')
            if tick>=135253:
                done=tick==frames-1
                check(ram[0xf000]==ram[0xf4be]==0 and ram[0xf300:0xf308]==bytes.fromhex('a6a982ae50505050')and
                      ram[0xf482:0xf485].hex()==(flags if done else 'c11110')and
                      ram[0xf080]==(actor if done else 0),'Different party')
        rows=[line.decode().split()for line in data[start:]]
        check(rows[0][2:5]==['05A',x,y]and all(v[7]==str(int(start+1<i<end))for i,v in enumerate(rows,start)),
              'Wrong table or return')
        check([event for event,g in groupby(row[1]for row in rows)]==
              ['B68',*(['483']if hero=='sarah'else ['478','479']),'493','B39','B3A','B3B'],'Different conversation')
        waits=WAIT[hero][trial].split()
        check(len(waits)==len(steps)-1 and all(rows[n-start-35][5]==rows[n-start][5]==addr==rows[n-start+1][5]!=rows[n-start+2][5]
              for n,addr in zip(steps[1:],waits)),'Missed prompt')
        tail.append(rows)
    check(all(a[:5]+a[7:8]+a[9:13]==b[:5]+b[7:8]+b[9:13]for a,b in zip(*tail)),'Changed play')
    advance=steps[-3]
    check([i for i,(a,b)in enumerate(zip(*tail),start)if a[14]!=b[14]]==list(range(advance,advance+3)),
          'Unexpected button differences')
    count,delta=pictures(hero,steps,frames)
    return dict(frames=frames,talk=start,advance=advance,returned=end,windows=count,recruit=actor,flags=flags,
                approach=prefix,background=len(delta)),delta


def verify():
    check(r.sha(k.p.build(k.p.parent()))==SHA,'Changed Pepper')
    opening=[x.split()for x in (k.p.c.t.c.FINAL/'routes/julian/dialogue.tsv').read_bytes().splitlines()]
    check(len(opening)==25300,'Different opening length')
    a,left=compare('sarah',opening)
    b,right=compare('ellen',opening)
    check(left==right,'Unrelated background movement')
    return dict(parent=MINT,sha256=SHA,sarah=a,ellen=b,per_build=a['frames']+b['frames'])


def gallery(data):
    check(data['sha256']==SHA and data['per_build']==274682,'Different trial')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Julian returns to Loanne</title>
<style>{k.STYLE}</style><main><small>ROMANCING SAGA 3 / PEPPER / CONTROLLER REPLAYS</small>
<h1>Julian returns to Loanne</h1>
<nav><a href="#sarah">Sarah</a><a href="#ellen">Ellen</a><a href="results.json">Measurements</a>
<a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Two routes start from power-on with Julian’s default name. Each declines the Princess Guard offer twice, walks into the pub and recruits one companion. The four recordings use fresh saves and controller buttons throughout.</p>
<aside>274,682 frames per build · 23 English dialogue windows checked<br>
The player regains control on the same frame in each pair. The only extra button press advances Julian’s reply about his plans.</aside>
<h2>The road from Sinon</h2><section>''']
    def shot(hero,side,tick,label):
        return k.pic(root,root/hero/side/f't{tick}.png',label)
    for n,title in [(28600,'The forest'),(46374,'On the road'),(69379,'The snowy pass'),(73302,'Meeting Leonid'),
                    (130078,'News of Mikhail’s victory'),(131367,'The audience in Loanne')]:
        body.append(shot('sarah','trial',n,title))
    body.append('''</section><h2>The job offer</h2><p>These two questions still appear in Japanese. Both lower answers are needed to take this route into town.</p><section>''')
    for n,title in [(134585,'First refusal'),(134883,'Second refusal'),(135254,'Outside the castle'),(135852,'Inside the pub')]:
        body.append(shot('sarah','trial',n,title))
    body.append('</section>')
    for hero,labels,reply in [('sarah',['Sarah asks about Julian’s plans','Julian’s reply','The invitation','Sarah agrees'],1),
        ('ellen',['Ellen asks about the marquis','The offer','Julian turned it down','Ellen wants to know why',
                  'First choice','Ellen’s reaction','Her explanation','What comes next','Julian’s reply','The invitation','Ellen agrees'],8)]:
        body.append(f'<h2 id="{hero}">{hero.title()} joins</h2>')
        if hero=='sarah':
            body.append('<p>Julian approaches from the left. Sarah speaks in the lower window and Julian replies above her.</p>')
        else:
            body.append('<p>Julian approaches from the right and chooses “I’d rather be with you.” Ellen replies above him.</p>')
        steps=walk.schedule(hero,True)[1:]
        for j,(n,label)in enumerate(zip(steps,labels)):
            body.append('<section>')
            desc='Mint · '+label
            if j==reply:
                desc='Mint · already at the choice'
                n=steps[j+1]
            body.append(shot(hero,'control',n-15,desc))
            body.append(shot(hero,'trial',steps[j]-15,'Pepper · '+label))
            body.append('</section>')
        row=data[hero]
        body.append(f'<p>Both versions return control at frame {row["returned"]:,}. The same 62 background pixels differ in the animated pub decorations on each route.</p><section>')
        for side,tag in [('control','Mint'),('trial','Pepper')]:
            body.append(shot(hero,side,row['frames'],tag+' · after recruitment'))
        body.append('</section>')
    body.append('</main></html>')
    return ''.join(body)


if __name__=='__main__':
    data=verify()
    page=gallery(data)
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text(page)
