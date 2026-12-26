"""Controller routes, assisted war outcomes and pixel-level Faros evidence."""
import json
from . import foxglove_faros_run as u, foxglove_ryblov_check as prior, foxglove_pool as pool
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT,q=u.t,u.r,u.ROOT,prior.q


def probes(root=ROOT,*,record=False):
    return pool.probes(root,t,t.parent,t.parent.fields,u.SHA,record=record)


START={'715':30139,'716':28961,'717':29677,'718':29593,'719':28895,'71A':30766,'721':29946,'71D':30660}
STOPS={'715':(30157,), '716':(29000,), '717':(29700,29917),'718':(29609,29826,30041),
       '719':(28917,29124), '71A':(30803,), '721':(29962,)}
LOC={'715':(16,103),'716':(16,15),'717':(16,143),'718':(32,39),'719':(40,39),
     '71A':(16,55),'721':(88,119)}
WAR_LOC={'716':(48,31),'717':(24,143),'718':(32,39),'719':(32,39),'71D':(32,39)}
LOSS_LOC={'716':(16,15),'717':(16,143),'718':(16,23),'719':(16,23),'71D':(16,23)}
LIGHT={
 'banter':('ebb33b0054560752','c455e8165b8d5685',(116,68,124,75),14),
 'back':('2e90b346ec6ee9e6','ebb33b0054560752',(114,68,215,119),58),
 '71D-1':('4ffc87cedb6a2d31','84ff6ef75b3fa9d8',(130,76,231,127),58)}


def panel_info(key):
    if key in u.STATES:
        actor,flag=u.STATES[key]
        event=0x71a+flag
        location=(WAR_LOC if flag==1 else LOSS_LOC)[actor]
        waits=tuple(START[actor]+i for i in ((17,235,455) if flag==1 else (33,)))
        return actor,event,location,waits
    if key in u.MOVES:
        return key,int(key,16),LOC[key],STOPS[key]
    return '711',0x711,(96,135),(30690,)


def expected(key):
    if key=='walk':
        return []
    if key in u.MOVES or key in u.STATES:
        return t.LINES[panel_info(key)[1]]
    return [63110,63113,63115,63117]+({'news':[63136],'banter':[63125],'back':[63125]}.get(key,[]))


def check_menu(folder,tick,key):
    from PIL import Image
    selected={'part':63115,'banter':63117}.get(key,63113)
    color={63113:(255,105,106),63115:(255,80,82),63117:(255,56,57)}
    white=(255,255,255)
    want=set()
    for line,x,y in ((63110,96,135),(63113,80,39),(63115,80,55),(63117,80,71)):
        ink=color[line] if line==selected else white
        for j,text in enumerate(t.PAGES[line][0]):
            want.update((x+dx,y+j*16+dy,ink) for dx,dy in q.c.latin.compose(text,t.f.batch.FONT)[0])
    with Image.open(folder/f't{tick}.png') as im:
        check(im.size==(256,224),'Unexpected Faros resolution')
        got={(n%256,n//256,px)for n,px in enumerate(im.convert('RGB').getdata())if px==white or px in color.values()}
    check(got==want,'Faros greeting or response ink '+key)


def probe_panels(root,key,rows,info):
    folder=root/'trial'/key
    _,shots=u.inputs(key,True)
    actor,event,(x,y),waits=panel_info(key)
    def paused(tick,pc,shot):
        check(tick<=shot and int(rows[tick-u.ARRIVE-1][5],16)!=pc
              and all(int(row[5],16)==pc for row in rows[tick-u.ARRIVE:shot-u.ARRIVE+36]),
              f'Wrong manual stop in {key} at {tick}')
    if event==0x711:
        check_menu(folder,shots[0],key)
        paused(30690,info['waits'][63117][0],shots[0])
        if key in ('part','firm'):
            return 1
        line,waits=(63136,(30884,)) if key=='news' else (63125,(30897,31104))
        text_shots=shots[1:]
    else:
        line=t.LINES[event][0]
        text_shots=shots
    pcs=info['waits'][line]
    if event==0x71a:
        pcs=[info['events'][event][1]]
    pages=t.PAGES[line]
    check(len(waits)==len(pages)==len(text_shots)==len(pcs),'Missing panel '+key)
    for tick,pc,shot,words in zip(waits,pcs,text_shots,pages):
        paused(tick,pc,shot)
        prior.ink(folder,shot,[(x,y,words,False)])
    return len(shots)


def trace(root,key,cart,en):
    folder=root/('trial' if en else 'base')/key
    tape,shots=u.inputs(key,en)
    lo=0 if key=='walk' else u.ARRIVE
    rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
    if key=='walk':
        check([rows[i][2]for i in shots]==['05F','004','004','219','219','219','217']and
              rows[-1][3:5]==['480','336']and rows[-1][11]=='1800','Unexpected arrival')
        return rows
    initial=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
    if key in u.STATES:
        check(initial[0xf4d9]==0,'Faros war resolved before fixture')
        initial[0xf4d9]=u.STATES[key][1]
    elif key=='firm':
        check(initial[0xf4d6]==0,'Business already active')
        initial[0xf4d6]=2
    check((folder/f'w{lo}.bin').read_bytes()==initial and rows[0][13]==r.sha(initial),'Wrong checkpoint')
    def row(tick):
        return rows[tick-lo]
    actor,event,_,_=panel_info(key)
    if event==0x711:
        start=30651
        check(row(start)[1]=='711' and row(30689)[5]!=row(30690)[5] and
              len({row(i)[5]for i in range(30690,30869)})==1,'Different menu wait '+key)
        end={'news':31091,'back':31309,'banter':31309}.get(key,len(tape))
        if key=='part':
            check([row(i)[1]for i in (30876,30877,30885,30886)]==['713','B30','B2D','B2E']
                  and rows[-1][5]=='5354FC','Party handoff')
            check(initial[0xf4c2]==0x30,'Unexpected menu state')
            initial[0xf4c2]=0x60
        elif key=='firm':
            check([row(i)[1]for i in (30876,30877,30878)]==['712','AD0','AE2']and
                  rows[-1][5]=='FCAD69','Company visit')
            check(initial[0xf30f:0xf311]==bytes.fromhex('4b00'),'Unexpected business state')
            initial[0xf30f:0xf311]=bytes.fromhex('1802')
        else:
            check(rows[-1][1]==('712' if key=='news' else '711'),'Wrong pub response')
    else:
        start=START[actor]
        end=start+4+len(t.PAGES[t.LINES[event][0]])*u.READ
        event_key=f'{event:03X}'
        check(row(start)[1]==(actor if event==0x71c else event_key) and
              all(x[1]==event_key for x in rows[start+1-lo:end-lo]),'Different Faros voice '+key)
        if event==0x71a:
            check(initial[0xf471]==0x10 and row(30802)[5]!=row(30803)[5]
                  and row(30803)[5]==row(end)[5],'Different map assignment')
            initial[0xf471]=0x30
    check(all(int(a[7])==int(start<=i<end)for i,a in enumerate(rows,lo)),'Different control timing '+key)
    after=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check(initial[0xf000:0xf30a]==after[0xf000:0xf30a]and initial[0xf30e:0xf500]==after[0xf30e:0xf500],
          'Different quest, inventory or party '+key)
    return rows


def compare_frames(root,key):
    from PIL import Image,ImageChops
    _,shots=u.inputs(key,True)
    tape=u.inputs(key,True)[0]
    left,right=(root/side/key for side in ('base','trial'))
    if key!='walk':
        w,v=[(d/f'w{len(tape)-1}.bin').read_bytes()for d in (left,right)]
        changed=[i for i in range(0xd9aa,0xdb2a)if w[i]!=v[i]]
        check(changed==([0xd9b8] if key=='back' else []),'Different actor state '+key)
    for tick in (shots if key=='walk' else shots[1:]if key=='part' else [])+[len(tape)]:
        paths=[d/f't{tick}.png'for d in (left,right)]
        first,last=[path.read_bytes() for path in paths]
        if key not in LIGHT:
            check(first==last,'Unexpected background '+key)
            continue
        a,b,box,count=LIGHT[key]
        check(r.sha(first).startswith(a) and r.sha(last).startswith(b),'Different return '+key)
        with Image.open(paths[0]) as old,Image.open(paths[1]) as new:
            x,y=old.convert('RGB'),new.convert('RGB')
            check(ImageChops.difference(x,y).getbbox()==box and
                  sum(v!=w for v,w in zip(x.getdata(),y.getdata()))==count,'Unexpected animation '+key)


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Different Faros image')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Faros edit mismatch')
    seen=set()
    ticks=panels=0
    for key in u.ALL:
        old=trace(root,key,control,False)
        new=trace(root,key,image,True)
        q.c.wc.gameplay(old,new)
        if key=='walk':
            check(old==new,'Changed cold start')
        else:
            cutoff=START.get(panel_info(key)[0],30651)-u.ARRIVE
            check(old[:cutoff]==new[:cutoff],'Changed approach '+key)
            panels+=probe_panels(root,key,new,info)
        hit={int(a[5],16)for a in new}&set(info['marks'])
        check(hit=={pc for line in expected(key)for pc in info['paths'][line]},'Wrong text path '+key)
        seen.update(hit)
        ticks+=len(new)
        compare_frames(root,key)
    check(seen==set(info['marks']),'Unvisited Faros text')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(seen),scripts=len(t.LINES),records=len(t.PAGES))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Faros · Reports of the war</title><style>{STYLE}h3{{margin-bottom:0}}</style><main>
<small>PIDONA → FAROS / Snes9x</small><h1>Reports of the war</h1>
<p>Katarina sails to Faros. Both sides agree from power-on through the first 28,775 frames.
The street, upstairs rooms and pub visits branch from each recording’s own arrival checkpoint.
Only the last group uses assisted flags.</p><section>''']
    for tick,title in ((25200,'Pidona'),(27780,'Faros quay'),(28139,'North bridge'),(28740,'Town')):
        out.append(pic(root,root/'trial/walk'/f't{tick}.png',f'{title} · {tick:,}'))
    out.append('</section>')

    def pair(key,before,after):
        out.append('<section>')
        for side,label,tick in (('base','Before',before),('trial','English',after)):
            out.append(pic(root,root/side/key/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')

    def scene(key,title):
        out.append(f'<h3>{title}</h3>')
        before=u.inputs(key,False)[1]
        after=u.inputs(key,True)[1]
        for i,tick in enumerate(after):
            pair(key,before[min(i,len(before)-1)],tick)

    out.append('<h2>Five voices in the street</h2><p>Extra Steam pauses are manual. When a '
               'speaker has more English pages, the Japanese comparison repeats the final page. '
               'The last press restores control on the same frame.</p>')
    for key,label in zip(u.MOVES,('Ludwig','Bandits on the road','The war continues','Holding Ludwig back',
                                  'Mercenaries','A brother in Stanley','A sudden fortune')):
        if key=='71A':
            out.append('<h2>Two homes</h2><p>The upstairs visit reveals Stanley at the original '
                       'time. In the second house the original visitor check leads to the short reply.</p>')
        scene(key,f'{key} · {label} · Steam {expected(key)[0]}')

    out.append('<h2>At the Fiery Faros</h2><p>The first menu wait starts at frame 30,690 in both '
               'recordings. The second response reaches the party menu and stops before any dismissal.</p>')
    for key,label in zip(u.OPTIONS,('News','Part with ally','Banter','B shortcut')):
        scene(key,label)
    out.append('<h2>Assisted branches</h2><p>A single progress flag set at arrival activates each '
               'war outcome. Four pedestrians and the pub recruiter all take the same two branches. '
               'The examples below show the street and pub. A separate business flag test stops '
               'at the company prompt.</p>')
    for actor in ('716','71D'):
        scene(actor+'-1',actor+' → 71B · After the war')
        scene(actor+'-2',actor+' → 71C · After defeat')
    pair('firm',31019,31019)
    out.append('<h2>Animation differences on return</h2><p>These three extra page turns leave '
               'slightly different fireplace or character animation frames. Coordinates, control, '
               'funds and party match. All other return pictures are identical.</p>')
    for key,(_,_,_,count) in LIGHT.items():
        out.append(f'<h3>{key} · {count} pixels</h3>')
        tick=len(u.inputs(key,True)[0])
        pair(key,tick,tick)
    return ''.join(out)+'</main></html>'


def report(root=ROOT):
    results=dict(proof=verify(root),reader=probes(root))
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    return results
