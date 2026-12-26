"""Check Vanguard against Cassava."""
from . import foxglove_vanguard_run as u, foxglove_ryblov_check as prior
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
    check(r.sha(cart)==u.SHA and (here/'selector/sha256.txt').read_text()==u.SHA,'Different Vanguard ROM')
    check((prior_root/'selector/sha256.txt').read_text()==t.parent.SHA,'Changed control')
    slots=(prior_root/'selector/lookups.tsv').read_text().splitlines()
    lines=(here/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        slots[n]=f'{n:03X}\t73\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(slots==lines,'Changed selector')
    lotan_check.selector(lines)
    old,phase=cpu.trace(prior_root/'cpu',t.parent.SHA)
    data,timing=cpu.trace(here/'cpu',u.SHA)
    previous=[t.bank.FIRST+i for i,value in enumerate(old[-65536:])if value==49]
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


# Top left of the live Latin raster, then first frame of each stopped cursor.
REPORTS={'608':(16,23,29036),'609':(16,143,29331,29567),'60A':(16,143,29166),
         '606':(48,135,29966),'60B':(96,71,29947,30157,30380),'60C':(32,31,29727),
         '5EC':(16,15,30385,30622),'617':(80,95,30322,30535),
         '603':(48,39,29041),'604':(64,143,29329),'605':(96,143,29148),
         'other':(32,31,29725),'60D':(80,135,29239),'60E':(48,31,29931,30162),
         '60F':(72,127,27862,28082)}
UNLOCK={'60A':(0xf46d,0,64,29166),'60C':(0xf46c,16,144,29727)}


def options(folder,key,tick,info):
    from PIL import Image
    selected={'part':77369,'banter':77371,'dolphin':77371}.get(key,77367)
    want=set()
    for n,y in ((77364,15),(77367,135),(77369,151),(77371,167)):
        for j,row in enumerate(info['pages'][n][0]):
            want.update((96+a,y+16*j+b,n==selected)for a,b in q.c.latin.compose(row,t.f.batch.FONT)[0])
    with Image.open(folder/f't{tick}.png')as frame:
        check(frame.size==(256,224),'Wrong dialogue mode')
        got={(i%256,i//256,g!=255)for i,(red,g,b)in enumerate(frame.convert('RGB').getdata())
             if red==255 and abs(g-b)<=2}
    check(want==got,'Wrong options or selection '+key)


def panels(root,key,rows,info):
    folder=root/'trial'/key
    lo,_,shots=u.inputs(key,True)
    seen=set()
    def stop(start,shot,pc):
        check(start+80<=shot and int(rows[start-lo-1][5],16)!=pc
              and all(int(x[5],16)==pc and x[7]=='1'for x in rows[start-lo:shot-lo+26]),
              'Wrong reading time '+key)
    if key in REPORTS:
        n=int(key,16)if key!='other'else 0x604
        line=t.LINES[n][0][0]
        x,y,*waits=REPORTS[key]
        pages=info['pages'][line]
        check(len(waits)==len(pages)==len(shots),'Wrong page count')
        for i,(at,shot,words)in enumerate(zip(waits,shots,pages)):
            prior.ink(folder,shot,[(x,y,words,False)])
            stop(at,shot,info['waits'][line,i]+(3 if key in UNLOCK else 0))
            seen.update(info['paths'][line,i])
    elif key in (*u.BAR,'murder','dolphin'):
        stop(30265,shots[0],info['waits'][77371,0])
        options(folder,key,shots[0],info)
        for line,_,_ in t.LINES[0x5ed]:
            seen.update(info['paths'][line,0])
        if key=='murder':
            prior.ink(folder,shots[1],[(96,15,info['pages'][78225][0],False)])
            stop(30487,shots[1],info['waits'][78225,0])
            seen.update(info['paths'][78225,0])
    return seen


OUTCOMES={'news':('8B9',30671),'part':('B2E',None),'banter':('B34',30675),'back':('B34',30675),
          'other':('604',29929),'dolphin':('5F1',None),'murder':('603',30671),'firm':('AE2',None),
          **{n:(n,28518)for n in ('610','611','612')}}


def pair(root,key,control,image,info):
    traces=[]
    for side,digest in (('base',control),('trial',image)):
        folder=root/side/key
        lo,tape,shots=u.inputs(key,side=='trial')
        rows=q.c.wc.kc.read(folder,digest,tape,shots,lo)
        traces.append(rows)
        if key=='walk':
            check([rows[n][2]for n in shots]==['05F','004','319','0EF','0EF','0EB']
                  and rows[-1][3:5]==['392','272'],'Lost landing')
            continue
        start=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
        if key in u.ASSIST:
            for off,(old,new)in u.fixture(key).items():
                check(start[off]==old,'Unexpected initial flags')
                start[off]=new
        check((folder/f'w{lo}.bin').read_bytes()==start and r.sha(start)==rows[0][13],'Different start')
        last=(folder/f'w{len(tape)-1}.bin').read_bytes()
        expected,exit_tick=OUTCOMES.get(key,(key,len(tape)-139))
        check(rows[-1][1]==expected and rows[-1][11]=='1600','Unexpected outcome '+key)
        last_active=max(int(row[0])for row in rows if row[7]=='1')
        check(last_active+1==(exit_tick or len(tape)),'Unexpected return '+key)
        diffs=[(i,start[i],last[i])for i in range(0xf460,0xf500)if start[i]!=last[i]]
        changes={'news':[(0xf4c2,16,0)],'part':[(0xf4c2,16,96)],'dolphin':[(0xf4c2,16,32)]}
        if key in UNLOCK:
            addr,old,new,tick=UNLOCK[key]
            changes[key]=[(addr,old,new)]
            pc=int(rows[tick-lo-1][5],16)
            check(pc==(info['waits'][t.LINES[int(key,16)][0][0],0]if side=='trial'
                       else 0xfbaa2b if key=='60A'else 0xfbaa7a)
                  and int(rows[tick-lo][5],16)==pc+3,'Different map-unlock frame')
        check(diffs==changes.get(key,[]),'Different flags '+key)
    old,new=traces
    check(len(old)==len(new),'Wrong duration')
    for x,y in zip(old,new):
        check(x[:5]==y[:5]and x[7:13]==y[7:13],'Changed gameplay in '+key+' at '+x[0])
    check(all((root/'base'/key/f't{tick}.png').read_bytes()==(root/'trial'/key/f't{tick}.png').read_bytes()
              for tick in ([*shots,len(tape)]if key=='walk'or key in ('610','611','612')else [len(tape)])),
          'Different result pixels '+key)
    if key=='walk':
        check(old==new,'Different power-on walk')
        return len(new),0,set()
    seen=panels(root,key,new,info)
    check({int(x[5],16)for x in new}&set(info['marks'])==seen,'Marker visits '+key)
    return len(new),len([x for x in shots if int(new[x-lo][5],16)>>16==0x73]),seen


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Different Vanguard trial')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Different layer')
    ticks=stops=0
    seen=set()
    old,new=map(r.sha,(control,image))
    for key in u.ALL:
        frames,shots,marks=pair(root,key,old,new,info)
        ticks+=frames
        stops+=shots
        seen.update(marks)
    check(seen==set(info['marks']),'Unvisited dialogue')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=stops,marks=len(seen),scripts=len(t.LINES),records=len(info['pages']))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vanguard</title><style>{STYLE}</style><main>
<small>VANGUARD / Snes9x</small><h1>Vanguard</h1>
<nav><a href="#street">Street</a><a href="#pub">Tavern</a>
<a href="#reports">Murders</a><a href="#sea">Launch</a></nav>
<p>Katarina arrives by ferry from Pidona. The street and tavern conversations follow
controller input from power-on. The later story conditions use flagged saves in memory.
Where English adds a page, the earlier recording repeats the corresponding view.</p><section>''']
    for tick,label in ((u.DOCK,'Harbor'),(u.EXIT,'Through the warehouse'),(u.SQUARE,'Town square')):
        out.append(pic(root,root/'trial/walk'/f't{tick}.png',label+f' · {tick:,}'))
    out.append('</section><h2 id="street">Around town</h2>')

    def pair(key,i,caption):
        out.append(f'<h3>{caption}</h3><section>')
        for side,label,en in (('base','Before',False),('trial','English',True)):
            _,tape,shots=u.inputs(key,en)
            if i is None:
                frame=len(tape)
            else:
                ref=u.inputs(key,True)[2][i]
                frame=ref if ref in shots else min(shots,key=lambda x:abs(x-ref))
            out.append(pic(root,root/side/key/f't{frame}.png',f'{label} · {frame:,}'))
        out.append('</section>')

    def talk(key,title):
        shots=u.inputs(key,True)[2]
        for i in range(len(shots)):
            pair(key,i,title+(f' · {i+1} of {len(shots)}'if len(shots)>1 else ''))
    for key,title in zip(u.MOVES,('The mayor','The edge of the world','Mahzoz','The couple',
                                  'Folktales','Mount Louv')):
        talk(key,title)
    out.append('<h2 id="pub">The Vintage Vanguard</h2>')
    for key,title in (('5EC','The barkeep’s past'),('617','Dolphins')):
        talk(key,title)
    pair('news',0,'The bartender’s options')
    pair('part',0,'Second choice')
    pair('part',None,'The existing party picker')
    pair('banter',0,'Third choice')
    pair('back',1,'B also leads to banter')
    out.append('<h2 id="reports">After the murders</h2><p>Assisted visits change the incident flag '
               'after arrival. Two different people share the warning about nighttime.</p>')
    for key,title in zip(u.CRIME,('The latest murder','The killer','A monster?','The same warning in the north')):
        talk(key,title)
    pair('murder',1,'The same report through the bartender')
    out.append('<h2 id="sea">Vanguard in motion</h2><p>Assisted visits set the city or harbor flag '
               'at the previous checkpoint. They test each reaction independently.</p>')
    for key,title in (('60D','Disbelief'),('60E','A dream'),('60F','No passage')):
        talk(key,title)
    return ''.join(out)+'</main></html>'
