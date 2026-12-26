"""Verify Loanne pub selectors, inputs, party state, map grant and exact Snes9x text."""
import json
from PIL import Image,ImageChops
from . import larkspur_pub_run as u, hibiscus_military_check as ink
from .remaster import check

s,b,r,ROOT=u.s,u.b,u.r,u.s.FINAL


def probes(root=ROOT,*,record=False,overlay=s):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    base=b.read()
    info=overlay.event(base)
    cart=overlay.build(base)
    if record:
        root.mkdir(parents=True,exist_ok=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    marks=[m for layer in b.layers()for m in layer['marks']if m>>16==0x75]+info['marks']
    report=cc.probes(root/'bank',overlay.SHA,marks)
    for address,raw in overlay.p.edits(b.n.read(),marks):
        check(cart[address:address+len(raw)]==raw,'Wrong Cosmos bitmap or hook')
    check(r.sha(cart)==overlay.SHA and(root/'selector/sha256.txt').read_text()==overlay.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(b.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Different selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


EXITS={'palace':224841,'lance':224819,'advice':224893,'Julian':225723,'Sarah':197377,
       'discover':234849,'news':234849,'dismiss':235111,'keep':234973,'banter':234937,'cancel':234854}
LAMP={'advice':(120,0,246,23),'Sarah':(56,44,182,71),'Julian':(56,12,182,39)}
SELECT={'banter':2,'keep':1,'dismiss':1,'news':0,'discover':0,'cancel':0}


def trace(folder,digest,plan):
    name,state,tape,shots=plan
    lo=int(state.stem[1:])
    check((folder/'sha256.txt').read_text().strip()==digest and folder.with_suffix('.keys').read_bytes()==tape,
          'Wrong pub controller or build')
    core=json.loads((folder/'core.json').read_text())
    check(core['core']=='Snes9x' and core['frames']==len(tape)-lo and
          core['captures']=={str(i-lo):f't{i}'for i in [*shots,len(tape)]},'Wrong pub capture list')
    rows=[v.split()for v in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-lo and all(len(v)==15 and int(v[0])==t and int(v[14])==tape[t] and v[2]=='05A'
        for t,v in enumerate(rows,lo)),'Wrong pub trace')
    ram={}
    for t in [lo,*shots,len(tape)-1,*([234722,234723]if name=='discover'else [])]:
        data=(folder/f'w{t}.bin').read_bytes()
        check(len(data)==0x20000 and rows[t-lo][12:14]==[r.sha(data[0xf000:0xf500]),r.sha(data)],
              'Changed pub memory')
        ram[t]=data
    start=bytearray((state.parent/f'w{lo}.bin').read_bytes())
    if name=='Julian':
        start[0xf482]=0xc1
    if name=='discover':
        start[0xf475]=0x10
        check((ram[234722][0xf475],ram[234723][0xf475])==(16,48),'Myules discovery timing')
    check(r.sha(state.read_bytes())==u.HASH[state] and start==ram[lo],'Changed pub origin')
    if name in SELECT:
        check(ram[shots[0]][0xd3bf:0xd3c2]==bytes([SELECT[name],0,3]),'Wrong pub cursor')
        check(start[0xf080]==4 and ram[len(tape)-1][0xf080]==(0 if name=='dismiss'else 4),'Wrong Khalid membership')
    exits=[int(y[0])for x,y in zip(rows,rows[1:])if x[7]=='1'and y[7]=='0']
    check(exits==[EXITS[name]],'Pub exit timing')
    return rows,ram


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong joined pub image')
    for where,raw in s.event(b.read())['edits']:
        check(cart[where:where+len(raw)]==raw,'Changed pub bytes')
    pairs=frames=screens=0
    for plan in u.plans(True):
        name,state,tape,shots=plan
        a=reference/'trial'/name
        path=folder/name
        old=trace(a,s.SHA,plan)[0]
        current=trace(path,digest,plan)[0]
        check(current==old,'Different joined pub route '+name)
        for filename in ['core.json',*[f't{t}.png'for t in [*shots,len(tape)]]]:
            check((a/filename).read_bytes()==(path/filename).read_bytes(),'Different joined screen '+name)
        pairs+=1
        frames+=len(old)
        screens+=len(shots)+1
    return dict(routes=pairs,frames=frames,screens=screens)


def image(folder,tick):
    with Image.open(folder/f't{tick}.png')as shot:
        check(shot.size==(256,224)and shot.format=='PNG','Wrong pub picture')
        return shot.convert('RGB')


def artwork(im,name,t):
    # Each window starts with an unshifted 16 px baseline grid.
    want=set()
    boxes=[]
    def window(x,y,width,labels):
        boxes.append((x,y,x+width,y+(64 if width==224 else 48)))
        for line,page in labels:
            for row in s.PAGES[line][page]:
                color=(255,255,255)
                if line in (50854,50856,50858)and SELECT[name]==(50854,50856,50858).index(line):
                    color=(255,8,8)if t==234676 else(255,16,16)
                want.update((a,b,color)for a,b in ink.ink(row,x,y))
                y+=16
    if name=='palace':
        window(16,135,224,[(50781,0)])
    elif name in ('lance','Julian'):
        if t>=224964:
            window(96,39,144,[(50807,0)]+([(50817,0)]if t>=225504 else []))
        if t<225324:
            window(96,135,144,[(50794,0)]+([(50810,0)]if t==225144 else []))
        elif t<225684:
            window(96,135,144,[(50810,1)])
        else:
            window(96,135,144,[(50820,0),(50822,0)])
    elif name=='advice':
        window(16,31,224,[(50829,0)])
    elif name=='Sarah':
        window(16,143,224,[(50829 if t==197162 else 50842,0)])
    elif t in (234676,234743):
        window(48,31,144,[(50851,0)])
        window(96,127,144,[(50854,0),(50856,0),(50858,0)])
    elif name in ('news','discover'):
        window(48,31,144,[(50873,0)])
    if boxes:
        got={(i%256,i//256,color)for i,color in enumerate(im.getdata())if color in ((255,255,255),(255,8,8),(255,16,16))}
        check(got==want,f'Incorrect pub ink {name} {t} {len(got)} vs {len(want)}')
    return boxes


def pictures(root,control,trial,a):
    name,_,tape,shots=trial
    left,right=root/'control'/name,root/'trial'/name
    if name in LAMP:
        phase=root/'phase-3'/name
        check(trace(phase,b.SHA,u.phase(control,-3))[0]==a[:-3],'Wrong animation reference')
    if name=='Julian':
        extra=root/'overlap'/name
        check(trace(extra,b.SHA,(*control[:-1],[225144]))[0]==a,'Wrong overlap reference')
    compared=0
    for t in [*shots,len(tape)]:
        old=image(extra if t==225144 else left,t)
        new=image(right,t)
        delta=ImageChops.difference(old,new)
        if t in shots:
            for area in artwork(new,name,t):
                delta.paste((0,0,0),area)
        if name in LAMP and (name!='Julian'or t>=225324):
            check(delta.getbbox()==LAMP[name],'Unexpected lamp extent')
            check(image(phase,t-3).crop(LAMP[name]).tobytes()==new.crop(LAMP[name]).tobytes(),'Unknown lamp phase')
            delta.paste((0,0,0),LAMP[name])
            compared+=1
        check(not delta.getbbox(),f'Different pub surroundings {name} {t}')
    return compared


def timing(rows,event,offset,cursor,times):
    start=times[0]
    active=[i for i,x in enumerate(rows)if x[1]==event and int(x[5],16)==cursor]
    check(active and int(rows[active[0]][0])==start and active==list(range(active[0],active[-1]+1))and
          (len(times)==1 or len(active)==times[1]),f'Wrong pub wait {event} {offset} {cursor:X}')


def visit(root,control,trial,info):
    name,state,tape,shots=trial
    old,source=trace(root/'control'/name,b.SHA,control)
    rows,ram=trace(root/'trial'/name,s.SHA,trial)
    check(len(old)==len(rows)and all(source[t][0xf000:0xfb00]==ram[t][0xf000:0xfb00]for t in source),
          'Wrong party or inventory '+name)
    changed=[]
    depth=0
    for x,y in zip(old,rows):
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Changed gameplay '+name+' '+x[0])
        if x[14]!=y[14]:
            check((x[14],y[14])==('255','8'),'Wrong extra press')
            changed.append(int(x[0]))
        if x[8]!=y[8]:
            check((x[8],y[8])==('1','0')and 0x7ed56d<=int(x[5],16)<=0x7ed572,'Unexpected call depth')
            depth+=1
        if x[5:7]!=y[5:7]:
            n=int(y[1],16)
            if n in (0xbe0,0xb34):
                check(name in ('banter','cancel')and
                      (x[5],y[5]) in (('FB35B2','75B300'),('FB35B3','75B301'),('5335B5','53B303')) and
                      (x[6],y[6])==('35B5','B303'),'Unexpected return cursor')
            else:
                start,stop=info['events'][n]
                check(start<=int(y[5],16)<=stop and int(y[6],16)==stop&65535,'Different pub dispatch')
    check(depth==(10 if name in ('Julian','lance','palace')else 0),'Wrong number of place-name calls')
    check(changed==([225173,225174,225175]if name=='Julian'else []),'Changed page button')
    if name=='Julian':
        timing(old,'498',name,0xfb351a,(225544,18))
        timing(rows,'498',name,0x75b12e,(225553,18))
        timing(rows,'498',name,0x75b08a,(225004,171))
    if name in SELECT:
        timing(old,'49A',name,0xfb35a6,(234610,))
        timing(rows,'49A',name,0x75b2f4,(234610,))
    if name in ('discover','news'):
        timing(old,'49B',name,0xfb35c8,(234723,))
        timing(rows,'49B',name,0x75b352,(234726,))
    lamps=pictures(root,control,trial,old)
    hits={int(x[5],16)for x in rows}&set(info['marks'])
    events={int(x[1],16)for x in rows}&set(s.LINES)
    lines={k for n in events for k in s.LINES[n]}
    if name=='advice':
        lines.remove(50842)
    if name=='lance':
        lines={50794}
    check(hits=={m for k in lines for m in info['paths'][k]},'Unexpected pub continuation')
    return hits,lamps,len(rows),len(shots)+1


def verify(root=ROOT):
    base=b.read()
    info=s.event(base)
    report=probes(root)
    for checkpoint,tape in ((u.BOTH,u.TEAM),(u.PUB,u.PATRON)):
        paths=[root/'approach'/side/checkpoint.parent.name for side in ('control','trial')]
        for folder,sha in zip(paths,(b.SHA,s.SHA)):
            check((folder/'sha256.txt').read_text().strip()==sha and
                  folder.with_suffix('.keys').read_bytes()==tape+bytes([255])*10 and
                  r.sha((folder/checkpoint.name).read_bytes())==u.HASH[checkpoint],'Wrong pub approach')
        for fname in ('field.tsv','core.json',f't{len(tape)+10}.png'):
            check((paths[0]/fname).read_bytes()==(paths[1]/fname).read_bytes(),'Changed recruitment')
    results=[visit(root,x,y,info)for x,y in zip(u.plans(False),u.plans(True))]
    hits=set().union(*(result[0]for result in results))
    check(hits==set(info['marks']),'Missing pub commands')
    return dict(report,pairs=len(results),marks=len(hits),frames=sum(row[2]for row in results),
                screens=sum(row[3]for row in results),phases=sum(row[1]for row in results))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · At the pub</title><style>{STYLE}</style><main>
<small>LOANNE / FLAX / SNES9X</small><h1>At the Brewing Loanne</h1>
<p>Three patrons and the bartender. The controller walks resume from saved emulator states on the same route. Each image opens at its original size.</p>''']
    def panel(name,t):
        out.append('<section>')
        for tag,title in (('overlap'if t==225144 else'control','Before'),('trial','After')):
            out.append(pic(root,root/tag/name/f't{t}.png',f'{title} · {t:,}'))
        out.append('</section>')
    for title,name,ticks in [
            ('497 · Outside Pidona','palace',[224806]),('498 · Lance','lance',[224784]),
            ('499 · Advice for Ellen','advice',[224858]),('499 · Sarah gets a warning','Sarah',[197162,197342]),
            ('49A–49B · News and the Myules map flag','news',[234676,234820]),
            ('Part with ally · Khalid leaves','dismiss',[234743,234910,235218]),
            ('On second thought · Khalid stays','keep',[235128]),('Banter','banter',[234743,234910]),
            ('498 · Julian’s branch · assisted','Julian',[224964,225144,225324,225504,225684])]:
        out.append(f'<h2>{title}</h2>')
        if name=='Julian':
            out.append('<p>Only the story flag changes. Ellen remains on screen. The remaster splits the explanation at “You know!” The extra A press reveals its second line. Both versions return control at 225,723.</p>')
        if name=='news':
            out.append('<p>The map already includes Myules on this route. A separate check clears its flag and verifies it returns on exactly the original tick, 234,723. Steam describes the town. The Japanese line mentions the ship.</p>')
        for t in ticks:
            panel(name,t)
    return ''.join(out)+'<p>Nine pairs differ in the animated lamps outside the text windows. The same lamp pixels occur three frames earlier on the Japanese control. All recorded exits and party results match.</p></main></html>'
