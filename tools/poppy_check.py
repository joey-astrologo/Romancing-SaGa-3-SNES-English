"""Compare every equipment transfer, menu and input boundary against Clover."""
from itertools import groupby
import json
from . import poppy_run as t
from .fennel_preview import STYLE,pic
from .remaster import check

p=t.p
q=p.prior.q
ROOT,PARENT,SHA=t.ROOT,p.PARENT,t.SHA
BED_STATE='fa6b4ace30888a9ef1b75f31807541d063d1b9e3b572535e49ddd1ea2141db64'
SLOTS={0x403:0x10,0x405:0x20,0x406:0x30,0x407:0x40,0x408:0x50}
EXITS={'right':(312,136),'left':(288,144),'shelf':(72,144),'pickle':(104,160),'seen':(112,344)}
TAKE=('retrieve','up','repeat',*t.BED)
SECOND=(*TAKE,'leave','back')


def read(d,sha,tape,shots,samples,lo,cold=False,bed=False,*,name=None):
    meta=json.loads((d/'core.json').read_text())
    check((d/'sha256.txt').read_text().strip()==sha and d.with_suffix('.keys').read_bytes()==tape and
          meta['core']=='Snes9x' and meta['frames']==len(tape)-lo and
          meta['captures']=={str(n-lo):f't{n}'for n in (*shots,len(tape))} and
          set(d.glob('*.png'))=={d/f't{n}.png'for n in (*shots,len(tape))},'Wrong Poppy recording')
    if cold:
        state=d/('s7700.bin'if bed else 's8270.bin')
        check(p.r.sha(state.read_bytes())==(BED_STATE if bed else t.t.STATE),'Wrong initial state')
    rows=[v.split()for v in (d/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-lo and all(len(v)==15 and int(v[0])==i and int(v[14])==tape[i]
          for i,v in enumerate(rows,lo)),'Wrong input')
    needed={*samples,len(tape)-1}
    if cold:
        needed.add(7700 if bed else t.LO)
    check(set(d.glob('w*.bin'))=={d/f'w{n}.bin' for n in needed},'Wrong gear snapshots')
    ram={}
    for tick in needed:
        a=(d/f'w{tick}.bin').read_bytes()
        row=rows[tick-lo]
        check(len(a)==131072 and p.r.sha(a)==row[13] and p.r.sha(a[0xf000:0xf500])==row[12] and
              a[0xf000]==7 and a[0xf300:0xf308]==(p.h('8791a99650505050') if name is None else name),'Wrong gear state')
        ram[tick]=a
    return rows,ram


def equal(old,new):
    for u,v in zip(old,new):
        check(u[:5]+u[7:13]+u[14:]==v[:5]+v[7:13]+v[14:],'Different gameplay at '+u[0])


def gear(ram,phase,flag):
    # The native retrieve command puts items back into inventory in a new order.
    equipped=p.h('34140005a9ffffff')if phase=='worn'else bytes([255])*8
    changes={'worn':('9001c001f1000000',[]),'hidden':('ff00ff00f1000000',[0,5,20,52,144,169,192]),
             'taken':('05011401f1000001',[52,144,169,192])}
    slots,counts=changes[phase]
    check(ram[0xf047:0xf04f]==equipped and ram[0xf32a:0xf36a]==p.h(slots).ljust(64,bytes(1)) and
          ram[0xf36a:0xf46a]==bytes(i in counts for i in range(256)) and
          ram[0xf4c3]==flag,'Incorrect gear or hiding location')


def transfer(ram,path,key,actions):
    initial=7700 if path in t.BED else t.CHANGE
    gear(ram[initial],'worn',0)
    if path in t.BED:
        check([ram[initial][i:i+3]for i in (0xda52,0xda92,0xdad2)]==[bytes([4,i,255])for i in (5,6,7)],
              'Wrong bedroom targets')
    else:
        check(ram[initial][0xda92:0xda95]==bytes([4,8 if key==0x408 else 3,254])and
              ram[initial][0xdad2:0xdad5]==p.h('0404fe')and ram[initial][0xda52:0xda55]==p.h('0409ff'),
              'Wrong jar or shelf')
    if path in SECOND:
        # The last interaction before the retrieval menu must find the cache intact.
        reopen=actions[-3] if path=='leave' else actions[-4] if path=='up' else actions[-2]
        gear(ram[reopen],'hidden',SLOTS[key])
    if path in TAKE:
        status,flag='taken',0xf0
    elif path in ('hide','back','leave'):
        status,flag='hidden',SLOTS[key]
    else:
        status,flag='worn',0xf0
    for n in (actions[-1]+24,max(ram)):
        gear(ram[n],status,flag)
    return status


def timing(rows,path,start,gap,trial):
    entry=int(rows[0][0])
    menu='53AFA5' if trial else 'FB09FB'
    take='53B01E' if trial else 'FB0A27'
    def frames(pc):
        return [int(v[0])for v in rows[start-entry:]if v[5]==pc and v[7]=='1']
    finish=start+gap*(3 if path=='pickle'else 4)
    first=finish+(6 if path in ('pickle','seen')else 7 if path in ('keep','cancel','repeat')else 10)
    spans=[(start+2,first)]
    choices=[]
    if path not in ('pickle','seen'):
        choices.extend(range(finish-gap+23,finish+2))
    if path=='repeat':
        again=finish+110
        finish=again+2*gap
        choices.extend(range(finish-gap+21,finish+2))
        spans.append((again+2,finish+10))
    returning=[]
    if path in SECOND:
        again=finish+110
        finish=again+gap
        returning=list(range(again+34,finish+2))
        spans.append((again+2,finish+(10 if path in TAKE else 7)))
    check(frames(menu)==choices and frames(take)==returning,'Changed equipment menu wait')
    check([int(v[0])for v in rows[start-entry:]if v[7]=='1']==[n for a,b in spans for n in range(a,b)],
          'Changed return to play')
    return spans[-1][1]


def plan(path):
    def lines(n):
        return p.PAGES[n][2][0]
    first,second=p.PAGES[62500][2]
    screens=[(first,None),(first+second,None)]
    if path=='pickle':
        return screens+[(lines(62436),None)]
    if path=='seen':
        a,b=p.PAGES[62479][2]
        return screens+[(a,None),(a+b,None)]
    prompt=lines(62520)
    hide=prompt+lines(62527)+lines(62529)
    take=lines(62545)+lines(62548)+lines(62550)
    screens.append((prompt,None))
    if path in ('keep','repeat','up'):
        screens.append((hide,2))
    if path!='keep':
        screens.append((hide,1))
    if path in SECOND:
        if path in ('leave','up'):
            screens.append((take,2))
        if path!='leave':
            screens.append((take,1))
    return screens


def ink(im,path,lines,selected):
    take=lines[0]==p.PAGES[62545][2][0][0]
    x,y=16,{'shelf':15,'seen':23,'pickle':23}.get(path,119)
    width,height=224,64
    if take:
        x,y={'right':(88,119),'left':(64,119),'shelf':(16,31)}.get(path,(32,119))
        width,height=144,48
    red=set()
    seen={}
    for i,v in enumerate(im.crop((x,y,x+width,y+height)).getdata()):
        if v[0]==255 and abs(v[1]-v[2])<4:
            mark=v!=(255,255,255)
            if mark:
                red.add(v)
            seen[i%width,i//width]=mark
    expected={(u,v+16*k):k==selected for k,line in enumerate(lines)
              for u,v in q.k.previous.latin.compose(line,p.s.a.batch.FONT)[0]}
    check(seen==expected and len(red)<=1,'Wrong lettering or selection '+path+' '+lines[0]+' '+
          str(list(seen.items()^expected.items())[:2]))
    return next(iter(red),None)


def visit(path,delay,key,cold):
    name=t.name(path,delay,key,cold)
    a,z=[ROOT/tag/name for tag in ('control','trial')]
    tape,shots,actions=t.schedule(path,delay)
    bed=path in t.BED
    samples=[7700 if bed else t.CHANGE,*shots,*actions,*(n+24 for n in actions)]
    slot=key or t.BED.get(path,(None,0x403))[1]
    pair=[]
    for trial,(d,sha)in enumerate(((a,PARENT),(z,SHA))):
        rows,ram=read(d,sha,tape,shots,samples,0 if cold else t.LO,cold,bed)
        result=transfer(ram,path,slot,actions)
        returned=timing(rows,path,actions[0],130+delay,trial)
        pair.append(rows)
    old,new=pair
    equal(old,new)
    events=['B3A'if bed else '400']
    if path in ('seen','pickle'):
        events+=['409'if path=='seen'else '404','40A']
    else:
        events+=[f'{slot:X}','40B','40A']*(2 if path=='repeat'else 1)
        if path in SECOND:
            events.append('40C')
    check([k for k,g in groupby(v[1]for v in new if int(v[0])>=actions[0])]==events and
          new[-1][2]==('25F'if bed else '25B') and tuple(map(int,new[-1][3:5]))==EXITS.get(path,(104,144)),
          'Different storage route')
    screens=plan(path)
    check(len(shots)==len(screens),'Missing gear pages')
    for tick,(lines,selected)in zip(shots,screens):
        before,after=[q.k.v.pixels(d/f't{tick}.png')for d in (a,z)]
        shade=ink(after,path,lines,selected)
        if shade:
            check(shade in set(before.getdata()),'Different menu blink')
        diff=q.k.ImageChops.difference(before,after)
        if lines[0]==p.PAGES[62545][2][0][0]:
            x,y={'right':(88,119),'left':(64,119),'shelf':(16,31)}.get(path,(32,119))
            diff.paste((0,0,0),(x,y,x+144,y+48))
        else:
            y=8 if path=='shelf'else 16 if path in ('seen','pickle')else 104
            diff.paste((0,0,0),(4,y,252,y+88))
        check(not diff.getbbox(),'Changed scenery '+name+' '+str(tick)+' '+str(diff.getbbox()))
    check((a/f't{len(tape)}.png').read_bytes()==(z/f't{len(tape)}.png').read_bytes(),'Changed exit screen')
    return dict(name=name,frames=len(new),shots=shots,events=events,returned=returned,result=result)


def edge(menu,offset):
    tape=t.edge(menu,offset)
    tick=t.OPEN[menu]
    accepted=offset>=(2 if menu=='first'else 3)
    pair=[]
    for side,sha in [('control',PARENT),('trial',SHA)]:
        d=ROOT/'edges'/side/f'{menu}{offset:+d}'
        rows,ram=read(d,sha,tape,[],[tick-1,tick+20],t.LO)
        check([int(v[0])for v in rows if int(v[0])>=tick and v[7]=='0']==
              (list(range(tick+offset+10,len(tape)))if accepted else []),'Different menu acceptance')
        states=[('hidden',16),('taken',240)]if menu=='take'else [('worn',240),('hidden',16)]
        gear(ram[tick-1],*states[0])
        gear(ram[len(tape)-1],*states[accepted])
        pair.append(rows)
    equal(*pair)
    return dict(menu=menu,offset=offset,accepted=accepted,frames=len(pair[0]))


def rescue(path,base,trial):
    tape,shots,samples,off=t.carry(path)
    flag=SLOTS[t.BED[path][1]]
    pair=[]
    for tag,sha,image in [('control',PARENT,base),('trial',SHA,trial)]:
        d=ROOT/'long'/tag/path
        rows,ram=read(d,sha,tape,shots,samples,0,True,True)
        pair.append(rows)
        gear(ram[7700],'worn',0)
        gear(ram[samples[0]],'hidden',flag)
        for tick in t.LONG_SAMPLES[:-1]:
            gear(ram[tick+off],'hidden'if tick<11822 else 'taken',flag if tick<11824 else 240)
        check(rows[11821+off][1:6]==['412','257','440','136','53D38F']and
              image[0x53d38f:0x53d391]==p.h('4f27')and rows[11822+off][5]=='53D391'and
              rows[11824+off][1:6]==['B59','257','440','136','555200'],'Wrong rescue')
        for n in shots[:4]:
            check((d/f't{n}.png').read_bytes()==(ROOT/tag/path/f't{n}.png').read_bytes(),'Different hide menu')
        check(rows[-1][1:5]==['B3B','05F','328','256']and rows[-1][7]=='0','Wrong Myules exit')
    old,new=pair
    # For the right cabinet only, the moving town encounter arrives later.
    end=len(tape)if path=='left'else 19603+off
    equal(old[:end],new[:end])
    equal(old[-1:],new[-1:])
    if path=='right':
        def events(rows):
            return [k for k,g in groupby(v[1] for v in rows[end-1:])]
        a,b=events(old),events(new)
        check(a[:2]==['43D','8BE']and b==['43D','4D4']+a[1:]and '8E8'in a,'Unexpected town encounter')
    for n in [*shots[4:],len(tape)]:
        if n<=end:
            a,b=[ROOT/'long'/tag/path/f't{n}.png'for tag in ('control','trial')]
            check(a.read_bytes()==b.read_bytes(),'Different rescue screen')
    return dict(path=path,frames=len(tape),matchedThrough=end-1,restored=11822+off,
                cleared=11824+off,finalParty=new[-1][12])


def verify():
    base=p.parent()
    trial=p.build(base)
    check(p.r.sha(trial)==SHA==p.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Poppy')
    q.k.selectors(p.event(base),p.prior.ROOT,PARENT,ROOT,SHA,p.NATIVE,126)
    check(p.r.sha((p.prior.ROOT/'trial/loop/s8270.bin').read_bytes())==t.t.STATE,'Wrong corridor')
    tests=[visit(*args)for args in t.cases()]
    edges=[edge(menu,n)for menu in t.OPEN for n in t.OFFSETS]
    same=p.p.prior.unchanged
    earlier=sum(same(p.prior.ROOT/'trial'/path,ROOT/'earlier'/path,PARENT,SHA)for path in ('loop',*t.t.FLOORS))
    return dict(parent=PARENT,sha256=SHA,records=p.RECORDS,rescues=[rescue(path,base,trial)for path in ("left","right")],cases=tests,edges=edges,earlier=earlier,
                cold=sum(x['frames']for x,args in zip(tests,t.cases())if args[-1]),
                frames=sum(x['frames']for x in tests+edges),screens=sum(len(x['shots'])for x in tests))


def gallery(data):
    check(data['sha256']==SHA and len(data['cases'])==26 and len(data['edges'])==36,'Incomplete Poppy evidence')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Hiding Katarina’s gear</title>
<style>{STYLE}nav{{margin:1em 0}}details{{padding:1em 0}}table{{border-collapse:collapse}}
td,th{{padding:.5em;text-align:left;border-bottom:1px solid #45636c}}article{{overflow:auto}}</style>
<main><small>ROMANCING SAGA 3 / POPPY / PRIVATE EMULATOR TRIAL</small>
<h1>Where can Katarina hide her gear?</h1>
<nav><a href="#jar">The jar</a><a href="#decision">Both menus</a><a href="#room">Bedroom</a>
<a href="#refusal">Two dead ends</a><a href="#gear">What changes</a>
<a href="#rescue">The rescue</a><a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Before the arrest, Katarina can leave her equipment behind and come back for it. These Snes9x captures show Clover first and Poppy second. All nine Steam records here appear in the six walks from power-on.</p>
<aside>{data['screens']} English screens checked pixel by pixel · 26 paired visits · 36 timing comparisons</aside>
<h2 id="jar">An empty jar</h2>
<p>The first visit explains why Katarina wants to hide her things. The full question and both choices need more space than the original three lines. A wider window keeps the prompt visible. The retrieval menu still fits the smaller window.</p>''']
    tests={row['name']:row for row in data['cases']}
    def pair(name,index,label):
        n=tests[name]['shots'][index]
        out.append('<section>')
        for side,title in [('control','Before'),('trial','After')]:
            out.append(pic(ROOT,ROOT/side/name/f't{n}.png',title+' · '+label))
        out.append('</section>')
    for i,label in enumerate(('Why hide the gear?','Katarina’s plan','A possible hiding spot')):
        pair('retrieve',i,label)
    out.append('<h2 id="decision">Hide, keep, retrieve or leave</h2>')
    for name,index,label in [('retrieve',3,'Hide items'),('keep',3,'Keep items'),
                             ('retrieve',4,'Retrieve items'),('leave',4,'Leave items')]:
        pair(name,index,label)
    out.append('''<p>Pressing B keeps the equipment at the first menu and leaves it stored at the second. Moving down and back up still selects the first row. On a repeat visit the game skips the explanation.</p>
<h2 id="room">Three spots in the bedroom</h2><p>All three use the same question. The game remembers the hiding place separately for each one. Expand a visit to see the return trip.</p>''')
    for path,label in [('right','Right cabinet'),('left','Left cabinet'),('shelf','Across the room')]:
        pair(path,3,label)
        out.append('<details><summary>Return to this spot</summary>')
        pair(path,4,'Retrieval')
        out.append('</details>')
    out.append('''<h2 id="refusal">Two places that won’t work</h2>
<p>One jar is full of pickles. At another location a guard can see Katarina. Neither interaction removes any gear.</p>''')
    pair('pickle',2,'A full jar')
    pair('seen',2,'In view of the guard')
    pair('seen',3,'Katarina thinks twice')
    out.append(f'''<h2 id="gear">What changes after the choice?</h2>
<article><table><thead><tr><th>Action</th><th>Equipped</th><th>Storage</th></tr></thead><tbody>
<tr><td>Keep or cancel</td><td>Five original slots unchanged</td><td>No location selected</td></tr>
<tr><td>Hide, then leave or cancel</td><td>Slots cleared</td><td>Original hiding place retained</td></tr>
<tr><td>Retrieve</td><td>Slots stay empty</td><td>Gear returned to inventory</td></tr>
</tbody></table></article>
<p>These are the original game’s results on this route. The inventory order, quantities, party state and storage flags agree on every sampled frame. The four locations above were reached using only controller input. Three additional comparisons use a temporary change to the jar’s dialogue number to check a fifth location. Its normal route remains unknown.</p>
<p>The tests compare {data['frames']:,} frames per build, including {data['cold']:,} from power-on. Both versions accepted the same 25 of 36 single-frame button presses. The other eleven were too early. Four earlier Clover walks also matched over {data['earlier']:,} frames.</p>
<h2 id="rescue">What if Katarina leaves the equipment behind?</h2>
<p>Two more pairs of walks from power-on follow both bedroom cabinets through the arrest and rescue. The game restores the items to the same inventory slots in both builds and clears the hiding place two frames later.</p>
<section>{pic(ROOT,ROOT/'long/trial/right/t11563.png','Right cabinet · still hidden')}{pic(ROOT,ROOT/'long/trial/right/t12631.png','After rescue · equipment returned')}</section>
<p>The victory speech above exposes an earlier issue. On this route the five names still appear in Japanese in both versions. The next pass will check the name lookup when the rescue calls the speech.</p>
<p>The left cabinet walk matches through Myules. On the right cabinet walk, Katarina meets Tatyana later and speaks to a local first. Both versions finish with the same party, inventory, flags and position. The last two walks add {sum(x['frames']for x in data['rescues']):,} frames per build.</p>
<section>{pic(ROOT,ROOT/'long/control/right/t20214.png','Clover · Tatyana makes contact')}{pic(ROOT,ROOT/'long/trial/right/t20214.png','Poppy · still walking')}</section>
<p><a href="../../../docs/poppy.md">Test notes</a> · <a href="../../clover-palace/paired/index.html">The palace and throne</a></p></main></html>''')
    return ''.join(out)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
