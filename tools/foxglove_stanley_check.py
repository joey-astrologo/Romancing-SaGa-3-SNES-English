"""Replay the walk from Faros and compare all branches with Purslane."""
import json
from . import foxglove_stanley_run as u, foxglove_ryblov_check as prior
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT,q=u.t,u.r,u.ROOT,prior.q


def probes(root=ROOT,*,record=False):
    from . import larkspur_pool_check as cpu,lotan_check
    before=t.parent.read()
    info=t.event(before)
    cart=t.build(before)
    prior_root=t.parent.FINAL/'pool'
    here=root/'bank'
    if record:
        here.mkdir(parents=True,exist_ok=True)
        cpu.run.probe(here,cart)
    check(r.sha(cart)==u.SHA and (here/'selector/sha256.txt').read_text()==u.SHA,'Different Stanley ROM')
    check((prior_root/'selector/sha256.txt').read_text()==t.parent.SHA,'Changed control')
    slots=(prior_root/'selector/lookups.tsv').read_text().splitlines()
    lines=(here/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        slots[n]=f'{n:03X}\t73\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(slots==lines,'Changed selector')
    lotan_check.selector(lines)
    old,phase=cpu.trace(prior_root/'cpu',t.parent.SHA)
    data,timing=cpu.trace(here/'cpu',u.SHA)
    previous=[m for part in t.parent.parent.layers()for m in part['marks']if m>>16==0x73]
    live=previous+info['marks']
    t.bank.validate(before,previous)
    t.bank.validate(cart,live)
    check(len(live)==len(set(live)),'Duplicated marks')
    expected=set(live)
    for i,(bank,at,depth)in enumerate(cpu.CASES):
        target=48+int(depth<16 and t.bank.FIRST+at in expected)if bank==0x73 else old[i]
        check(data[i]==target,'Changed depth, edge or bank')
    check(data[-131072:-65536]==old[-131072:-65536],'Changed bank 75')
    check(data[-65536:]==bytes(48+int(t.bank.FIRST+i in expected)for i in range(65536)),'Bank 73 bitmap')
    check(all(timing[i]-phase[i]in(-40,0,40)for i in range(len(data))if data[i]==old[i]),'CPU timing')
    return dict(selectors=len(lines),probes=len(data),hits=len(live),prior=old[-131072:-65536].count(b'1'))


START={'024':35362,'025':34619,'026':35357,'027':34655,'028':36745,'029':36713,
       '02F':35500,'037':35013}
LOCATIONS={'024':(16,143),'025':(16,55),'026':(40,39),'027':(64,143),
           '028':(40,111),'029':(16,31),'temple':(16,15),'hideout':(16,15),
           'unmapped':(40,111)}
REPORTS={'024':(64,143),'025':(56,71),'026':(40,39),'027':(64,143),'02F':(96,135)}
STOPS={'024':(35398,),'025':(34655,),'026':(35371,),'027':(34684,),'028':(36772,),
       '029':(36739,36949),'temple':(36744,),'hideout':(36764,),'unmapped':(36772,)}
UNLOCK={'unmapped':(0x20,0x30,36764),'temple':(0x30,0xb0,36743),'hideout':(0x30,0x70,36764)}


def actor(key):
    if key in u.STATES:
        return u.STATES[key][0]
    return key if key in u.MOVES else '037'


def lines(key):
    if key=='walk' or key=='firm':
        return []
    if key in u.OPTIONS:
        extra={'news':[73472],'part':[],'banter':[73462],'back':[73462]}
        return [73446,73449,73451,73453,*extra[key]]
    return t.LINES[u.STATES[key][3] if key in u.STATES else int(key,16)]


def check_panels(root,key,rows,info):
    if key=='firm':
        return 0
    folder=root/'trial'/key
    lo,_,shots=u.inputs(key,True)
    def stop(tick,pc,shot):
        check(tick<shot and int(rows[tick-lo-1][5],16)!=pc
              and all(int(x[5],16)==pc for x in rows[tick-lo:shot-lo+36]),
              f'Wrong wait or lost reading time {key} on {tick}')
    if key in u.OPTIONS:
        selected={'part':73451,'banter':73453}.get(key,73449)
        prior.ink(folder,shots[0],[(96,15,t.PAGES[73446][0],False)]+
                        [(96,135+16*i,t.PAGES[n][0],selected==n) for i,n in enumerate((73449,73451,73453))])
        stop(35054,info['waits'][73453][0],shots[0])
        if key=='part':
            return 1
        text=shots[1:]
        x,y=96,15
        waits=(35255 if key=='news' else 35265,)
    elif key in LOCATIONS:
        text=shots
        x,y=LOCATIONS[key]
        waits=STOPS[key]
    else:
        text=shots
        x,y=REPORTS[actor(key)]
        waits=(START[actor(key)]+(21 if key.endswith('-2') else 23),)
    line=lines(key)[-1]
    pcs=[info['events'][0x2b][1]] if line==73116 else info['waits'][line]
    check(len(text)==len(waits)==len(t.PAGES[line])==len(pcs),'Wrong page count '+key)
    for shot,tick,page,pc in zip(text,waits,t.PAGES[line],pcs):
        stop(tick,pc,shot)
        prior.ink(folder,shot,[(x,y,page,False)])
    return len(shots)


def trace(root,key,cart,en):
    folder=root/('trial' if en else 'base')/key
    lo,tape,shots=u.inputs(key,en)
    rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
    if key=='walk':
        check([rows[i][2]for i in shots]==['05F','004','219','217','21D','217','217','029','029','029','02D']
              and rows[30946][1]=='71A'and rows[-1][3:5]==['88','240'] and rows[-1][11]=='1800',
              'Missed Stanley')
        return rows

    state=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
    if key in u.STATES:
        _,at,flag,_=u.STATES[key]
        check(state[at]==(0x30 if at==0xf471 else 0),'Unexpected initial Stanley flags')
        state[at]=flag
    check((folder/f'w{lo}.bin').read_bytes()==state and r.sha(state)==rows[0][13],'Incorrect checkpoint')
    def row(tick):
        return rows[tick-lo]
    speaker=actor(key)
    start=START[speaker]
    if key in u.OPTIONS:
        check(row(start)[1]=='037' and row(35053)[5]!=row(35054)[5]
              and len({row(i)[5]for i in range(35054,35231)})==1,'Changed option timing')
        end=len(tape) if key=='part' else 35453
        if key=='part':
            check([row(i)[1]for i in (35238,35239,35247,35248)]==['039','B30','B2D','B2E']
                  and rows[-1][5]=='5354FC' and state[0xf4c2]==0x30,'Changed member prompt')
            state[0xf4c2]=0x60
        else:
            check(row(35238)[1]==rows[-1][1]==('038' if key=='news' else '037'),'Wrong Stanley response')
    elif key=='firm':
        end=len(tape)
        check(row(start)[1]=='AD1' and row(start+1)[1]=='AE2' and rows[-1][5]=='FCAD6F'
              and state[0xf30f:0xf311]==bytes.fromhex('1702'),'Changed business gate')
        state[0xf30f:0xf311]=bytes.fromhex('2d00')
    else:
        number=u.STATES[key][3] if key in u.STATES else int(key,16)
        end=start+4+u.READ*(2 if key=='029'else 1)
        event=f'{number:03X}'
        check(row(start)[1]==(speaker if number in (0x2b,0x2d) else event)
              and all(x[1]==event for x in rows[start+1-lo:end-lo]),'Wrong Stanley event '+key)
        if key in UNLOCK:
            old,new,tick=UNLOCK[key]
            check(state[0xf471]==old and row(tick-1)[5]!=row(tick)[5],'Unexpected map write')
            state[0xf471]=new
    check(all(int(a[7])==int(start<=i<end)for i,a in enumerate(rows,lo)),'Wrong handoff '+key)
    after=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check(state[0xf000:0xf30a]==after[0xf000:0xf30a]and state[0xf30e:0xf500]==after[0xf30e:0xf500],
          'Unexpected party or quest state '+key)
    return rows


def compare_frames(root,key):
    from PIL import Image,ImageChops
    lo,tape,shots=u.inputs(key,True)
    left,right=(root/side/key for side in ('base','trial'))
    if lo:
        w,v=[(d/f'w{len(tape)-1}.bin').read_bytes()for d in (left,right)]
        check(w[0xd9aa:0xdb2a]==v[0xd9aa:0xdb2a],'Different actors '+key)
    for tick in ([] if lo else shots)+[len(tape)]:
        paths=[d/f't{tick}.png'for d in (left,right)]
        first,last=[path.read_bytes()for path in paths]
        if key!='029':
            check(first==last,'Unexpected return picture '+key)
            continue
        check(r.sha(first).startswith('3739d63260fb9ff1')and r.sha(last).startswith('a7b0b7b619bb4a30'),
              'Different fireplace')
        with Image.open(paths[0])as a,Image.open(paths[1])as b:
            x,y=a.convert('RGB'),b.convert('RGB')
            check(ImageChops.difference(x,y).getbbox()==(160,76,168,83)and
                  sum(v!=w for v,w in zip(x.getdata(),y.getdata()))==14,'Unexpected flame')


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Different Stanley trial')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Different Stanley layer')
    ticks=panels=0
    seen=set()
    for key in u.ALL:
        old=trace(root,key,control,False)
        new=trace(root,key,image,True)
        q.c.wc.gameplay(old,new)
        if key=='walk':
            check(old==new,'Different ferry or overland journey')
        else:
            cutoff=START[actor(key)]-u.inputs(key,True)[0]
            check(old[:cutoff]==new[:cutoff],'Different approach '+key)
            panels+=check_panels(root,key,new,info)
        hit={int(x[5],16)for x in new}&set(info['marks'])
        check(hit=={pc for line in lines(key)for pc in info['paths'][line]},'Wrong markers '+key)
        seen.update(hit)
        ticks+=len(new)
        compare_frames(root,key)
    check(seen==set(info['marks']),'Unvisited Stanley text')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(seen),
                scripts=len(t.LINES),records=len(t.PAGES))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>From Faros to Stanley</title><style>{STYLE}</style><main>
<small>FAROS → STANLEY / Snes9x</small><h1>From Faros to Stanley</h1>
<p>In Faros, a woman mentions her brother in Stanley and marks his town on the map.
Katarina can now meet him. Both controller runs agree across 36,386 frames from power-on.
The conversations below start from checkpoints in those recordings.</p><section>''']
    for tick,label in ((30946,'His sister in Faros'),(33788,'Stanley appears on the map'),
                       (34056,'Arrival'),(36362,'Inside the house')):
        out.append(pic(root,root/'trial/walk'/f't{tick}.png',f'{label} · {tick:,}'))
    out.append('</section>')

    def pair(key,a,b):
        out.append('<section>')
        for side,label,tick in (('base','Before',a),('trial','English',b)):
            out.append(pic(root,root/side/key/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')

    def visit(key,label):
        out.append(f'<h3>{label}</h3>')
        before=u.inputs(key,False)[2]
        after=u.inputs(key,True)[2]
        for j,tick in enumerate(after):
            pair(key,before[min(j,len(before)-1)],tick)

    out.append('<h2>Four residents and two people at home</h2>')
    for key,label in zip(u.MOVES,('The accusation','The Faros Army','Retaliation','Mercenaries',
                                  'A brother in Stanley','Fiends near town')):
        if key=='029':
            out.append('<p>The last speaker has an extra manual pause in Steam. Both English pages '
                       'appear beside the same Japanese panel.</p>')
        visit(key,f'{key} · {label} · Steam {lines(key)[0]}')
    out.append('<h2>At the Stanley Ovation</h2><p>The choices are ready at frame 35,054. The party '
               'branch stops at the member menu. The B shortcut still reaches banter.</p>')
    for key,label in zip(u.OPTIONS,('News','Part with ally','Banter','B shortcut')):
        visit(key,label)
    out.append('<h2>Assisted checks</h2><p>Each visit here changes a single byte at the checkpoint. '
               'These tests cover the same ten postwar conversations across four residents and the '
               'recruiter, with one of each outcome shown below. Separate story states reveal the '
               'Temple Ruins and the hideout. Another test clears Faros from the map before the '
               'brother restores it. The final business branch stops at the company prompt.</p>')
    for key,title in (('024-2','A victory for Stanley'),('02F-1','After defeat'),
                      ('temple','The Temple Ruins'),('hideout','The bandits’ hideout'),
                      ('unmapped','Rediscovering Faros')):
        visit(key,title)
    tick=len(u.inputs('firm',True)[1])
    pair('firm',tick,tick)
    out.append('<h2>After the extra pause</h2><p>Fourteen pixels in the fireplace differ. The '
               'player, other actors, control, funds and quest state all match.</p>')
    pair('029',37299,37299)
    return ''.join(out)+'</main></html>'


def report(root=ROOT):
    results=dict(proof=verify(root),reader=probes(root))
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    return results
