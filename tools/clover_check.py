"""Check the palace conversations, the throne approach and the return to play."""
from itertools import groupby
import json
from . import clover_run as t
from .fennel_preview import STYLE,pic
from .remaster import check

c=t.c
q=c.prior.q
ROOT,PARENT,SHA=t.ROOT,c.PARENT,t.SHA
EVENTS={0x402:(0x53ac38,0x53ac6d),0x415:(0x53ac6e,0x53ac97),
        0x416:(0x53ac98,0x53acc4),0x417:(0x53acc5,0x53acf6)}
DELAYS={0x402:(15,15),0x415:(13,13),0x416:(12,11),0x417:(11,13),0x909:(23,23)}
EXITS={'east':(264,368),'west':(184,352),'guard':(248,344),'stairs':(168,552),'table':(56,360),'throne':(136,168)}
LOOP_SHA='d6866345befc833a5f32b2a979cbf49455c0910118af963e872eb0ea119f23e2'


def read(d,sha,tape,shots,samples,cold,actor):
    lo=0 if cold else t.LO
    meta=json.loads((d/'core.json').read_text())
    check((d/'sha256.txt').read_text().strip()==sha and d.with_suffix('.keys').read_bytes()==tape and
          meta['core']=='Snes9x' and meta['frames']==len(tape)-lo and
          meta['captures']=={str(n-lo):f't{n}'for n in (*shots,len(tape))} and
          set(d.glob('*.png'))=={d/f't{n}.png'for n in (*shots,len(tape))},'Wrong palace capture')
    rows=[line.split()for line in (d/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-lo and all(len(v)==15 and int(v[0])==i and int(v[14])==tape[i]
          for i,v in enumerate(rows,lo)),'Wrong input schedule')
    required={*samples,t.START,len(tape)-1}
    if cold:
        check(c.r.sha((d/f's{t.LO}.bin').read_bytes())==t.STATE,'Wrong corridor state')
        required.add(t.LO)
    check(set(d.glob('w*.bin'))=={d/f'w{n}.bin'for n in required},'Missing palace memory')
    for tick in required:
        ram=(d/f'w{tick}.bin').read_bytes()
        row=rows[tick-lo]
        check(len(ram)==131072 and c.r.sha(ram)==row[13] and c.r.sha(ram[0xf000:0xf500])==row[12] and
              ram[0xf000]==7 and ram[0xf300:0xf308]==c.h('8791a99650505050'),'Wrong Katarina snapshot')
        if tick==t.START:
            check(ram[0xda12:0xda15]==ram[0xda52:0xda55]==c.h('0402ff') and
                  ram[0xda92:0xda95]==bytes([4,actor,0x46]) and ram[0xdad2:0xdad5]==c.h('041546'),
                  'Wrong guard assignment')
        if row[1]=='909':
            check(ram[0xf484:0xf486]==c.h('00fc') and ram[0xda12:0xda15]==c.h('0908fd'),'Wrong throne flags')
    return rows


def wait(rows,key,entry,press,trial):
    pc=({**EVENTS,0x909:(0x53aa00,0x53aacd)}[key][1] if trial else
        {**c.NATIVE,0x909:(0x3c57aa,0x3c57c8)}[key][1]+0xc00000)
    ready=entry+DELAYS[key][trial]
    offset=int(rows[0][0])
    segment=rows[entry-offset:press+6-offset]
    check(len(segment)==press+6-entry and all(v[1]==f'{key:X}'and v[7]=='1'for v in segment) and
          [int(v[0])for v in segment if v[5]==f'{pc:06X}']==list(range(ready,press+6)) and
          rows[press-offset][14]=='8' and rows[press+6-offset][7]=='0','Changed palace wait')
    if key==0x909:
        for v in segment:
            y=128+min(8,max(0,int(v[0])-10267))
            check(v[2:5]==['258','136',str(y)],'Changed throne step')


def ink(im,key,path):
    if key==0x909:
        return q.ink(im,(48,39),[line.replace('@','Mikhail')for line in c.m.REACTION])
    x,y={'table':(32,135),'stairs':(32,39)}.get(path,(64,135)if key==0x402 else (48,31))
    dx=dy=16 if key==0x415 else 0
    box=(x,y,x+144,y+48)
    seen={(i%144,i//144)for i,p in enumerate(im.crop(box).getdata())if p==(255,255,255)}
    expected={(u+dx,v+dy+16*n)for n,line in enumerate(c.LINES[key])
              for u,v in q.k.previous.latin.compose(line,c.s.a.batch.FONT)[0]}
    check(seen==expected,'Incorrect palace lettering '+path+' '+str(list(seen^expected)[:2]))
    return box


def compare(path,delay=0,key=None):
    cold=path in t.FLOORS or path=='loop'
    name=path if cold else t.case(path,delay,key)
    actor=key%256 if key else 0x15
    parent=c.m.PARENT if path in t.FLOORS else PARENT
    if path=='loop':
        tape,shots=t.loop(),t.SHOTS
        check(c.r.sha(tape)==LOOP_SHA,'Wrong palace tour')
        samples=[*shots,9053,9295,9545,9883]
        visits=[(0x402,8935,9047),(0x415,9175,9289),(0x402,9417,9539)]
        events='400 402 415 402 401 40D 412'
        maps='256 25F 257'
    else:
        if cold:
            _,k,entry,press,_=t.FLOORS[path]
            tape,shots=t.floor(path),[9460,press]
            samples=[9460,entry,press,press+6]
            maps={'throne':'256 255 258','table':'256 255 25B','stairs':'256 255'}[path]
        else:
            _,k,entry,_,_=t.PATHS[path]
            tape,press=t.schedule(path,delay)
            shots=[press]
            samples=[entry,press,press+6]
            maps='256'
        visits=[(key or k,entry,press)]
        events='400 908 909' if path=='throne'else f'400 {key or k:X}'
    a,z=[ROOT/side/name for side in ('control','trial')]
    old,new=[read(d,sha,tape,shots,samples,cold,actor)for d,sha in ((a,parent),(z,SHA))]
    for u,v in zip(old,new):
        check(u[:5]+u[7:8]+u[9:13]+u[14:]==v[:5]+v[7:8]+v[9:13]+v[14:] and
              (u[8]==v[8]or (path=='throne'and u[5].startswith('7ED5')and u[8]=='1'and v[8]=='0')),
              'Changed palace gameplay at '+u[0])
    section=new[t.START-int(new[0][0]):]
    for column,sequence in ((1,events),(2,maps)):
        check([k for k,g in groupby(v[column]for v in section)]==sequence.split(),'Different palace path')
    if path!='loop':
        check(tuple(map(int,new[-1][3:5]))==EXITS[path] and new[-1][7]=='0','Different walk after text')
    else:
        check(new[-1][5]==old[-1][5] and new[-1][1:3]==['412','257'],'Missing rescue')
    for k,entry,tick in visits:
        for trial,rows in enumerate((old,new)):
            wait(rows,k,entry,tick,trial)
        before,after=[q.k.v.pixels(d/f't{tick}.png')for d in (a,z)]
        box=ink(after,k,path)
        diff=q.k.ImageChops.difference(before,after)
        diff.paste((0,0,0),box)
        check(not diff.getbbox(),'Changed palace scenery')
    for n in set([*shots,len(tape)])-{tick for _,_,tick in visits}:
        check((a/f't{n}.png').read_bytes()==(z/f't{n}.png').read_bytes(),'Changed later image')
    return dict(path=name,frames=len(new),maps=maps,events=events,parent=parent,
                waits=[[f'{k:X}',entry+DELAYS[k][1],tick,tick+6] for k,entry,tick in visits])


def verify():
    base=c.parent()
    info=c.event(base)
    check(info['events']==EVENTS and c.r.sha(c.build(base))==SHA==c.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Clover')
    q.k.selectors(info,c.prior.ROOT,PARENT,ROOT,SHA,c.NATIVE,38)
    cold=[compare(path)for path in ['loop',*t.FLOORS]]
    tests=[compare(*args)for args in t.cases()]
    same=c.p.prior.unchanged
    paths=[f'{story}/{gap}/{name}'for story,gap,name in c.prior.t.cases()]
    earlier=sum(same(c.prior.ROOT/'trial'/path,ROOT/'earlier'/path,PARENT,SHA)for path in paths)
    return dict(sha256=SHA,parent=PARENT,records=c.RECORDS,cold=cold,cases=tests,earlier=earlier,
                full=sum(x['frames']for x in cold),extra=sum(x['frames']for x in tests))


def gallery(data):
    check(data['sha256']==SHA and len(data['cold'])==4 and len(data['cases'])==12,'Incomplete Clover evidence')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Katarina explores Loanne</title>
<style>{STYLE}nav{{margin:1em 0}}details{{padding:1em 0}}summary{{cursor:pointer;color:#95ded6}}</style>
<main><small>ROMANCING SAGA 3 / CLOVER / PRIVATE EMULATOR TRIAL</small>
<h1>Katarina explores the palace</h1>
<nav><a href="#throne">The throne</a><a href="#doors">Locked doors</a><a href="#guards">Three guards</a>
<a href="#extra">Other lines</a><a href="results.json">Measurements</a>
<a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Before returning to her room, Katarina can explore Loanne. Four routes start at power-on with a fresh save area and use only controller input. Each pair shows the earlier build first and Clover second.</p>
<aside>{data['full']:,} frames per side · two locked doors · three guards · one visit to Mikhail’s throne</aside>
<h2 id="throne">Katarina finds the throne</h2>
<p>Take the stairs at the northeast end of the corridor, then head south and turn west into the throne room. Walking up to the seat triggers Katarina’s reply. Mallow added this translation. We can now see it with Katarina herself in the room.</p>''']
    def pair(path,tick,label):
        out.append('<section>')
        for side,title in [('control','Salsify'if path in t.FLOORS else 'Mallow'),('trial','Clover')]:
            out.append(pic(ROOT,ROOT/side/path/f't{tick}.png',title+' · '+label))
        out.append('</section>')
    pair('throne',10366,'Mikhail’s throne')
    out.append('''<p>Katarina steps back eight pixels starting on frame 10,268. Both versions accept the same press and return control on frame 10,372.</p><section>''')
    for tick,label in ((9460,'At the foot of the stairs'),(10481,'Walking away from the throne')):
        out.append(pic(ROOT,ROOT/f'trial/throne/t{tick}.png',label))
    out.append('''</section><h2 id="doors">Two locked doors</h2>
<p>The doors on either side of the guard use the same line. The two visits end on frames 9,053 and 9,545. Katarina returns to her room and the recording continues through the arrest and into the rescue.</p>''')
    pair('loop',9047,'East door')
    pair('loop',9539,'West door')
    out.append('''<details><summary>After returning to her room</summary>''')
    pair('loop',11874,'In the dungeon')
    pair('loop',12474,'The rescue')
    out.append('''</details><h2 id="guards">One greeting in three rooms</h2>
<p>All three guards use Steam record 63087. The greeting stays on the middle line. The speech bubble changes position with Katarina’s approach.</p>''')
    for path,tick,label in [('loop',9289,'Between the doors'),('stairs',10460,'Near the stairs'),('table',10352,'At the table')]:
        pair(path,tick,label)
    out.append('''<h2 id="extra">Two more shouts · assisted checks</h2>
<p>These lines have matching Japanese and English records. To see them, the test changes the corridor guard’s dialogue number at a checkpoint. Their normal story triggers remain unknown. Each line passed three reading intervals.</p>''')
    pair('416_0',9151,'One line · ready one frame earlier')
    pair('417_0',9151,'Two lines · ready two frames later')
    out.append('''<p>The four ordinary walks have matching waits. Both assisted lines accept the same inputs and release movement at the original time.</p>
<p><a href="../../../docs/clover.md">Test notes</a> · <a href="../../mallow-throne/final/index.html">Earlier throne tests</a></p></main></html>''')
    return ''.join(out)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
