"""Verify both Loanne menus and the three travel replies with Ellen."""
import json
from . import pepper_run as run
from .fennel_preview import STYLE,pic
from .remaster import check

p,u,ROOT=run.p,run.u,run.ROOT
k=p.previous
SHA='5bbdcfd5274a5bb23da32b49586eb56dc265726d9857311628d14ad6be2e3251'


def lines(n,page=0):
    return tuple(p.LINES[n][page].split('/'))


def windows(key,name,first,choice):
    initial=lines(49558)
    question=initial+lines(49576)
    answer=lines(49563)
    turn=answer[1:]+lines(49563,1)
    sentiment=lines(49626)+lines(49626,1)
    if first:
        sentiment=lines(49639)[:2]+(('Julian'if name=='stock'else name)+'.',)
    more=sentiment[2:]+lines(49591)
    travel=p.c.LINES[50701]if key==0x493 else p.c.t.LINES[key][0]
    return [(initial,()),(initial,answer),(initial,turn),(question,turn),
            (question,turn[2:]+lines(49582)+lines(49584)),(lines(49626),()),(sentiment,()),(more,()),
            (more,travel),(more,travel[1:]+lines(49597)+lines(49601)),(lines(49609),())]


def pictures(a,b,shots,key,name,first,choice):
    count=0
    pages=windows(key,name,first,choice)
    for page in shots.values():
        left,right=[k.v.pixels(d/(page+'.png'))for d in (a,b)]
        diff=k.ImageChops.difference(left,right)
        if page!='end':
            j=int(page[4:])
            top,bottom=pages[j]
            k.lettering(right,32,39,top)
            count+=1
            diff.paste((0,0,0),(32,39,176,87))
            if bottom:
                selected={4:first+1,9:choice+1}.get(j)
                k.lettering(right,64,135,bottom,selected,((255,157,156),(255,182,180),(255,56,57)))
                count+=1
                diff.paste((0,0,0),(64,135,208,183))
        check(not diff.getbbox(),'Changed outside the window '+str((b,page,diff.getbbox())))
    return count


def pair(key,name,gap,first,choice,root=ROOT):
    steps,shots,downs=run.plan(first,choice,gap)
    a,b=[root/side/run.rel(key,name,gap,first,choice)for side in ('control','trial')]
    old,new=[k.previous.trace(path,sha,shots,steps,downs)for path,sha in ((a,k.SHA),(b,SHA))]
    check(all(x[:5]+x[7:8]+x[10:12]+x[13:]==y[:5]+y[7:8]+y[10:12]+y[13:]for x,y in zip(old,new)),
          'Changed party, location, event, random cursor, input or control frame '+str(b))
    flags=bytearray(u.flags(key))
    for tick in (79463,79474,*steps,max(shots)):
        after=(b/f'w{tick}.bin').read_bytes()
        check(after==(a/f'w{tick}.bin').read_bytes()and len(after)==1280 and p.r.sha(after)==new[tick-k.v.TURN-1][11],
              'Wrong RAM sample')
        if tick>=79474:
            check(after[0]==after[0x4be]==0 and after[0x300:0x308]==u.encoded(name),'Different player')
        if tick==79474:
            check(after[0x482:0x485]==flags,'Wrong initial state')
    if not choice:
        flags[0]=0xca
    check(after[0x482:0x485]==flags,'Wrong invitation result')
    reply={0x493:'53E295',0x490:'53E0C1',0x492:'53E1B8'}[key]
    waits=['53E739','53E7A7','53E7CE','53E7EC','53E83E','53E945','53E9F9'if first else '53E98E',
           '53E871',reply,'53E89F','53E90C']
    for step in steps:
        j=(step-79465)//gap-1
        i=step-k.v.TURN
        check(new[i-35][5]==new[i][5]==waits[j]and new[i+1][5]!=waits[j],'Missed wait '+str((b,j,new[i][5])))
        if j==6:
            check(new[i][1]==('47A'if first else '479')and new[i][8]=='1','Wrong answer')
    count=pictures(a,b,shots,key,name,first,choice)
    return dict(key=f'{key:X}',name=name,gap=gap,first=first,choice=choice,frames=len(new),
                end=next(int(x[0])for x in new if int(x[0])>79466 and x[7]=='0'),pictures=2*len(shots),windows=count)


def sarah():
    visits=0
    for key in (0x490,0x492,0x493):
        for name in ('stock','JulianA','WWWWWWWW'):
            for choice in (0,1):
                sub=u.rel(key,name,150,choice,0x482)
                a,b=k.ROOT/'trial'/sub,ROOT/'sarah/trial'/sub
                check((a/'sha256.txt').read_text().strip()==k.SHA and
                      (b/'sha256.txt').read_text().strip()==SHA,'Incorrect Sarah builds')
                for path in a.iterdir():
                    if path.suffix in ('.bin','.tsv','.png','.json'):
                        check(path.read_bytes()==(b/path.name).read_bytes(),'Changed Sarah visit '+sub+'/'+path.name)
                visits+=1
    return visits


def verify():
    base=p.parent()
    check(p.r.sha(p.build(base))==SHA==p.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Pepper')
    k.selectors(p.event(base),k.ROOT,k.SHA,ROOT,SHA,p.NATIVE,146)
    cases=[pair(*case)for case in run.cases()]
    return dict(parent=k.SHA,sha256=SHA,cases=cases,records=list(p.LINES),sarah=sarah(),
                **{n:sum(row[n]for row in cases)for n in ('frames','pictures','windows')})


def gallery(data):
    check(len(data['cases'])==72 and data['sarah']==18 and data['sha256']==SHA,'Different visits')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Pepper · Julian and Ellen</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / PEPPER / PRIVATE EMULATOR TRIAL</small>
<h1>Julian visits Ellen</h1>
<nav><a href="#why">Two answers</a><a href="#names">Names</a><a href="#plans">Travel plans</a>
<a href="#invite">The invitation</a><a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Julian turned down the job. What he tells Ellen next changes her reply. Both paths still let him invite her along or say goodbye.</p>
<aside>72 paired visits · {data['frames']:,} frames per build · {data['pictures']:,} screenshots
<br>The same buttons reach the same outcome and return control on the same frame in each pair. We also replayed 18 visits with Sarah.</aside>
<p>These recordings use temporary party and story settings in the Loanne pub. The 11 Steam entries bring the emulator trial to 511 across 177 scripts. The opening ledger stays separate.</p>''']
    def show(side,n,title,answers='00',key=0x493,name='stock'):
        return pic(ROOT,ROOT/side/f'{key:x}'/name/'150'/answers/f'page{n}.png',title)
    def pair(n,title,answers='00'):
        body.extend(['<section>',show('control',n,'Carob · '+title,answers),show('trial',n,'Pepper · '+title,answers),'</section>'])
    body.append('<h2>The Princess Guard</h2>')
    for n,title in enumerate(('Ellen asks about the marquis','The offer','Turning it down','Why?')):
        pair(n,title)
    body.append('<h2 id="why">Two answers</h2>')
    pair(4,'First reply')
    pair(5,'Ellen’s reaction')
    pair(6,'Her explanation')
    pair(4,'Second reply','10')
    pair(6,'Ellen uses the player’s name','10')
    body.append('<h2 id="names">Default and edited names</h2><section>')
    for n in ('stock','Julian','JulianA','WWWWWWWW','I','W','Li','WW','Luna'):
        body.append(show('trial',6,'Default Julian'if n=='stock'else 'Typed '+n,'10',name=n))
    body.append('</section><h2 id="plans">Three travel plans</h2>')
    pair(7,'Ellen’s next question')
    body.append('<section>')
    for key,title in ((0x490,'Pidona with Tom'),(0x492,'North with Khalid'),(0x493,'Undecided')):
        body.append(show('trial',8,title,key=key))
    body.append('</section><h2 id="invite">The invitation</h2>')
    pair(9,'Invite Ellen')
    pair(10,'Ellen joins')
    pair(9,'Say goodbye','11')
    body.append('</main></html>')
    return ''.join(body)


def report():
    data=verify()
    page=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)
    return {n:value for n,value in data.items()if n!='cases'}


if __name__=='__main__':
    print(report())
