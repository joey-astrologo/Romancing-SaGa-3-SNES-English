"""Validate each rendered row, choice, route, companion and exit against Pepper."""
from itertools import groupby
import json
from . import sumac_run as run
from .remaster import check
from .fennel_preview import STYLE,pic

s,k,orders=run.s,run.orders.proof.k.k,run.orders
ROOT,SHA=run.ROOT,run.SHA
PARENT=orders.proof.SHA
FIELDS={'thomas':'8f0a122ae7b50e8529f595b99f5a94949bc6f3d888ea146baa7beba6fa68e98f',
        'khalid':'97fcc4b6908bd23fb6a7ca7ca7fda7d5ab74f6f120457a876aa8856ef2a2dbcf'}
FLAGS={('thomas',0):('c11a10','c11010'),('thomas',4):('11ca10','11c010'),
       ('khalid',0):('c111a0','c11100'),('khalid',4):('11c1a0','11c100'),('khalid',5):(None,'1c1a00')}
INK=((255,97,98),(255,121,123),(255,89,90),(255,113,115))


def expected(hero,role,name,choice,committed):
    tom=hero=='thomas'
    intro,yes,no,aboard,decline,bye=(48916,48937,48939,48949,48981,49002)if tom else (49318,49336,49338,49348,49380,49389)
    first,invite=s.LINES[intro]
    actor=s.NAMES[role][0]if name in ('typed','stock')else name
    full=(*first[1:],*invite)[-3:]
    trip=s.c.t.LINES[0x492 if tom else 0x490][role]if committed else ()
    pages=[((actor+',',*first[1:]),(),None),(full,(),None),
           (full,trip if committed else (*s.LINES[yes][0],*s.LINES[no][0]),None if committed else choice)]
    if not choice:
        return pages+[(s.LINES[aboard][0],(),None)]
    sender=(*(full if committed else ()),*s.LINES[decline][0])[-3:]
    answer=(*trip,*s.REPLIES[0x469 if tom else 0x472][role][1])[-3:]
    return pages+[(sender,trip,None),(sender,answer,None),((*sender,*s.LINES[bye][0])[-3:],answer,None)]


def background(diff,hero):
    if not diff.getbbox():
        return 0
    changed=[(i%256,i//256)for i,pixel in enumerate(diff.getdata())if pixel!=(0,0,0)]
    if hero=='thomas':
        check(len(changed)in (4,45,46)and all(y<23 and (104<=x<112 or 218<=x<230)for x,y in changed),'Thomas background')
    else:
        check(len(changed)in (26,58,62)and all(68<=y<95 and (56<=x<64 or 170<=x<182)for x,y in changed),'Khalid background')
    return len(changed)


def compare(a,b,n):
    old,new=[k.v.pixels(d/f't{n}.png')for d in (a,b)]
    return k.ImageChops.difference(old,new),new


def pictures(a,b,start,hero,role,name,choice,committed):
    left,right=((80,135),(48,39))if hero=='thomas'else ((80,31),(96,135))
    count=0
    deltas=[]
    for j,(speaker,player,red)in enumerate(expected(hero,role,name,choice,committed),1):
        n=start+150*j-15
        diff,im=compare(a,b,n)
        for (x,y),lines,color in ((left,speaker,None),(right,player,red)):
            if lines:
                k.lettering(im,x,y,lines,color,INK)
                count+=1
                diff.paste((0,0,0),(x,y,x+144,y+48))
        deltas.append(background(diff,hero))
    return count,deltas


def states(a,b,start,tape,directory):
    logs=[]
    for folder,digest in ((a,PARENT),(b,SHA)):
        meta=json.loads((folder/'core.json').read_text())
        check((folder/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x'and
              meta['frames']==len(tape)-start and meta['captures']=={str(t-start):f't{t}'for t in directory}and
              set(folder.glob('*.png'))=={folder/f't{t}.png'for t in directory}and
              folder.with_suffix('.keys').read_bytes()==tape,'Wrong input or capture')
        raw=(folder/'field.tsv').read_bytes()
        if not start and folder==b:
            check(s.r.sha(raw)==FIELDS[b.name],'Changed full recording')
        data=raw.splitlines()
        check(len(data)==len(tape)-start,'Short recording')
        first=start or 135851
        if not start:
            if not logs:
                early=s.r.sha(b'\n'.join(data[:first]))
            else:
                check(early==s.r.sha(b'\n'.join(data[:first])),'Different approach')
        rows=[x.decode().split()for x in data[first-start:]]
        check(all(len(x)==15 and int(x[0])==i and int(x[14])==tape[i]for i,x in enumerate(rows,first)),
              'Wrong buttons')
        logs.append(rows)
    old,new=logs
    # Speaker endings now live in the caller. Only the three helper IDs
    # may disappear. The text cursor, stack depth and scratch RAM can differ.
    for x,y in zip(old,new):
        check(x[:1]+x[2:5]+x[7:8]+x[9:13]+x[14:]==y[:1]+y[2:5]+y[7:8]+y[9:13]+y[14:]and
              {'B8D':'469','B8E':'472','B90':'472'}.get(x[1],x[1])==y[1],'Gameplay changed at '+x[0])
    return new


def waits(info,hero,choice,committed):
    code=0x466 if hero=='thomas'else 0x46f
    table=info['waits']
    plan=0x53e1b8 if code==0x466 else 0x53e0c1
    return table[code][:2]+[plan if committed else table[code][2]]+table[code+(3 if choice else 1)]


def pauses(rows,base,start,pcs):
    for i,pc in enumerate(pcs,1):
        t=start+150*i-base
        check(rows[t-35][5]==rows[t][5]==rows[t+1][5]==f'{pc:06X}'!=rows[t+2][5],'Different prompt '+str(t))


def snapshot(a,b,rows,start,tick):
    x,y=[(d/f'w{tick}.bin').read_bytes()for d in (a,b)]
    check(len(y)==len(x)==131072 and x[0xf000:0xf500]==y[0xf000:0xf500]and
          s.r.sha(y)==rows[tick-start][13]and s.r.sha(y[0xf000:0xf500])==rows[tick-start][12],'Party mismatch')
    return y


def assisted(case,info):
    hero,role,name,choice=case
    a,b=[ROOT/'names'/side/run.rel(*case)for side in ('control','trial')]
    tape,steps=run.schedule(hero,role,choice)
    start=steps[0]
    rows=states(a,b,start,tape,[*(n-15 for n in steps[1:]),len(tape)])
    end=start+(978 if choice else 623)
    check(all(int(x[7])==int(start+2<=n<end)for n,x in enumerate(rows,start)),'Late exit')
    pauses(rows,start,start,waits(info,hero,choice,role==5))
    for n in (*steps,len(tape)-1):
        ram=snapshot(a,b,rows,start,n)
        check(ram[0xf000]==s.NAMES[role][1]and ram[0xf4be]==role and
              ram[0xf300:0xf308]==run.actor_name(role,name),'Changed live name')
    flags=ram[0xf482:0xf485].hex()
    check(flags==FLAGS[hero,role][choice],'Unexpected outcome')
    count,bg=pictures(a,b,start,hero,role,name,choice,role==5)
    bg.append(background(compare(a,b,len(tape))[0],hero))
    return dict(hero=hero,role=role,name=name,choice=choice,flags=flags,windows=count,
                deltas=bg,frames=len(rows),pictures=2*len(bg))


def cold(hero,info):
    reference=orders.verify(hero)
    a,b=orders.ROOT/hero,ROOT/hero
    other='khalid'if hero=='thomas'else 'thomas'
    tape,first,second=orders.route(hero)
    points=[*orders.captures(hero),len(tape)]
    rows=states(a,b,0,tape,points)
    for n in points[:2]:
        check(not compare(a,b,n)[0].getbbox(),'Different initial view')
    check([e for e,g in groupby(x[1]for x in rows)]==reference['events'][:-1],'Wrong conversation order')
    pauses(rows,135851,first,waits(info,hero,0,False))
    pauses(rows,135851,second,waits(info,other,1,True))
    for tick in (135851,first,first+450,first+880,second,second+450,len(tape)-1):
        ram=snapshot(a,b,rows,135851,tick)
        check(ram[0xf080]==(reference['actor']if tick>first+450 else 0),'Lost companion')
    check(ram[0xf482:0xf485].hex()==reference['flags'],'Changed exit flags')
    n1,d1=pictures(a,b,first,hero,0,'stock',0,False)
    n2,d2=pictures(a,b,second,other,0,'stock',1,True)
    d1.append(background(compare(a,b,first+880)[0],hero))
    d2.append(background(compare(a,b,len(tape))[0],other))
    return dict(hero=hero,frames=len(tape),windows=n1+n2,pictures=2*len(points),deltas=d1+d2,
                fields=FIELDS[hero],return1=reference['return1'],return2=reference['return2'])


def late(info):
    a,b=[ROOT/'late'/side for side in ('control','trial')]
    start=len(run.approach('khalid'))
    tape=bytearray(run.approach('khalid'))+bytearray([255])*2300
    steps=[start+i*200 for i in range(10)]
    for n in steps:
        tape[n:n+3]=bytes([8])*3
    points=[*(n-20 for n in steps[1:7]),len(tape)]
    rows=states(a,b,start,tape,points)
    check(all(int(x[7])==int(2<=i<1806)for i,x in enumerate(rows))and
          [e for e,g in groupby(x[1]for x in rows)]==['B68','46E','474','470','B39','B3A','B3B']and
          rows[1200][5]==f"{info['waits'][0x470][0]:06X}",'Wrong shared directions')
    for n in (*steps,len(tape)-1):
        ram=snapshot(a,b,rows,start,n)
    check(ram[0xf080]==4 and ram[0xf482:0xf485]==s.h('0c00a0'),'Lost Khalid')
    for n in points:
        diff,im=compare(a,b,n)
        if n==steps[6]-20:
            k.lettering(im,80,31,s.LINES[49348][0])
            diff.paste((0,0,0),(80,31,224,79))
        check(not diff.getbbox(),'Changed surrounding dialogue')
    return dict(frames=len(rows),windows=1,pictures=2*len(points),returned=start+1806)


def verify():
    base=s.parent()
    check(s.r.sha(s.build(base))==SHA==s.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Sumac')
    info=s.event(base)
    k.selectors(info,orders.proof.k.ROOT,PARENT,ROOT,SHA,s.NATIVE,201)
    routes=[cold(h,info)for h in orders.FIRST]
    names=[assisted(case,info)for case in run.cases()]
    last=late(info)
    return dict(sha256=SHA,parent=PARENT,records=s.RECORDS,cold=routes,names=names,late=last,
                frames=sum(row['frames']for row in routes),extra=sum(row['frames']for row in names+[last]),
                windows=sum(row['windows']for row in routes+names+[last]),pictures=sum(row['pictures']for row in routes+names+[last]))


def gallery(data):
    check(data['sha256']==SHA and len(data['names'])==72 and len(data['cold'])==2,'Incomplete report')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Sumac · Two invitations in Loanne</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / SUMAC / PRIVATE EMULATOR TRIAL</small>
<h1>Two invitations in Loanne</h1>
<nav><a href="#thomas">Thomas first</a><a href="#khalid">Khalid first</a>
<a href="#names">Edited names</a><a href="#decline">Declining</a><a href="#shared">Ellen’s other route</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Julian accepts one offer. The next time someone asks, he explains his plans and says goodbye. Both routes start at power-on and use exactly the same buttons on Pepper and Sumac.</p>
<aside>{data['frames']:,} frames per build from power-on · 73 additional assisted pairs
<br>{data['pictures']:,} screenshots · {data['windows']:,} English windows checked
<br>15 Steam records in six scripts bring the trial to 526 records in 183 scripts.</aside>
<p>The party, quest flags and return to play agree. Some captures differ in the animated pub decorations. The two shared Japanese grammar routines remain available to other scenes.</p>''']
    for row in data['cold']:
        hero=row['hero']
        _,a,b=orders.route(hero)
        body.append(f'<h2 id="{hero}">{hero.title()} first</h2><p>Control returns at frames {row["return1"]:,} and {row["return2"]:,} on both builds.</p>')
        for i,label in enumerate(('Where to next?','The invitation','The choice','Ship directions',
                                  'The other offer','Second invitation','Julian’s plans','The response','Julian’s reply','Parting words')):
            tick=(a if i<4 else b)+150*(i+1 if i<4 else i-3)-15
            body.append('<section>')
            for folder,tag in ((orders.ROOT,'Pepper'),(ROOT,'Sumac')):
                body.append(pic(ROOT,folder/hero/f't{tick}.png',tag+' · '+label))
            body.append('</section>')
    def extra(hero,role,name,choice,page,label):
        step=run.schedule(hero,role,choice)[1][page]
        return pic(ROOT,ROOT/'names/trial'/run.rel(hero,role,name,choice)/f't{step-15}.png',label)
    body.append('''<h2 id="names">Edited names</h2><p>These assisted comparisons start at Julian’s two tables. They change the protagonist, name or party flags for the case shown. Each name and its comma use the same Bold lettering.</p>''')
    for hero,role,choice in [('thomas',0,0),('khalid',4,0),('khalid',5,1)]:
        actor=s.NAMES[role][0]
        body.append('<section>')
        for name in ('stock','typed','JulianA','WWWWWWWW'):
            title={'stock':'Default '+actor,'typed':'Typed '+actor}.get(name,actor+' as '+name)
            body.append(extra(hero,role,name,choice,1,title))
        body.append('</section>')
    body.append('''<h2 id="decline">Declining</h2><p>Julian and Sarah can turn down the invitations directly. In Ellen’s assisted case she has already joined Thomas. Her reply to Khalid follows automatically.</p>''')
    for hero,role in [('thomas',0),('thomas',4),('khalid',0),('khalid',4),('khalid',5)]:
        body.append('<section>')
        for page,label in ((3,'Travel plans'if role==5 else 'Decline'),(5,'Reply')):
            body.append(extra(hero,role,'stock',1,page,s.NAMES[role][0]+' with '+hero.title()+' · '+label))
        body.append('</section>')
    body.append('''<h2 id="shared">Ellen’s other route</h2>
<p>A different conversation calls Khalid’s ship directions while his previous line is still visible. Three English rows replace the whole message. The exchange below it is still Japanese.</p><section>''')
    for side,title in [('control','Pepper · the original window'),('trial','Sumac · all three rows')]:
        body.append(pic(ROOT,ROOT/'late'/side/'t137143.png',title))
    body.append('</section></main></html>')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)
    return {key:val for key,val in data.items()if key!='names'}


if __name__=='__main__':
    print(report())
