"""Measure choice timing, funding, event flags and lettering for each Loanne threat."""
from itertools import groupby
import json
from PIL import ImageChops
from . import hibiscus_threats as m,hibiscus_policy_check as policy,lotan_check
from .remaster import check

r,run,ROOT=m.r,m.run,m.ROOT/'paired'
ENTRY={'bune':0x959,'mercenaries':0x95b,'edwin':0x95c,'bandits':0x95d,'abyss':0x95e,
       'industry':0x915,'social':0x915}
WAITS={
    'industry':((136873,),(136883,)),'social':((136872,),(136882,)),
    'bune':((136506,136996,137250),(136496,136994,137257)),
    'mercenaries':((136507,136767,137010,137274,137538),(136508,136775,137009,137263,137537)),
    'edwin':((136531,136778,136991,137279),(136519,136771,137002,137273)),
    'bandits':((136536,),(136510,136599)),'abyss':((136508,),(136506,)),
}
DECISIONS={'mercenaries':137786,'edwin':137523,'bandits':137007,'abyss':137004}
BUFFER={'mercenaries':(136489,m.h('dfb7e2ae9b83a2')),'edwin':(136490,m.h('85d98483ae'))}
UPPER=(16,15,240,79)
LOWER=(16,95,240,159)
SMALL=(48,31,192,79)
TAX=(152,55,248,103)


def view(case,tick):
    name=case.name
    if case.funds<100000 or not case.force:
        return
    def text(box,number,page=0):
        return box,m.PAGES[number][page],(number,),-1
    if name in ('social','industry'):
        if tick==137150:
            return text(TAX,53910)
        return
    if name=='bune':
        if tick<=136890:
            return text(LOWER,55721)
        if tick<=137410:
            title,reply=m.PAGES[55729]
            return SMALL,title+(reply if tick==137410 else ()),(55729,),-1
        return
    answer=run.ANSWER[name]
    if tick>answer+165:
        return
    if tick<136720:
        return text(LOWER,m.AT[ENTRY[name]][0][0],int(name=='bandits'and tick>136550))
    if tick==136890 and name in ('bandits','abyss'):
        return text(LOWER,55900,1)if name=='bandits'else text(LOWER,55946)
    labels=[i for i,_ in m.AT[ENTRY[name]]]
    words,shown=(),()
    if name in ('edwin','mercenaries'):
        if tick<answer-400:
            return text(UPPER,labels[1],(tick-136890)//260)
        words,shown=m.PAGES[labels[2]][0],(labels[2],)
        if tick==answer-350:
            return UPPER,words,shown,-1
    return (SMALL if name=='abyss'else UPPER,words+tuple(m.BUTTONS[i]for i in labels[-2:]),
            shown+tuple(labels[-2:]),len(words)+int(tick==answer-8 and case.key==5))


def panel(left,right,box,rows,selected):
    x,y,xx,yy=box
    for i in range((yy-y)//16):
        rect=(x,y+16*i,xx,y+16*i+16)
        def colors(image):
            return {(j%(xx-x),j//(xx-x)):c for j,c in enumerate(image.crop(rect).getdata())
                    if c[0]==255 and abs(c[1]-c[2])<=3}
        actual=colors(right)
        want=m.batch.latin.compose(rows[i],m.batch.FONT)[0]if i<len(rows)else set()
        check(actual.keys()==want,'Incorrect ink in row '+str(i))
        if actual:
            seen=set(actual.values())
            check(len(seen)==1,'Mixed text colors')
            if i==selected:
                check(seen==set(colors(left).values()),'Changed selected color')
            else:
                check(seen=={(255,255,255)},'Wrong highlight')


def visuals(root,case,paths,shots):
    seen=set()
    for tick in shots:
        a,b=[policy.pixel(d/f't{tick}.png')for d in paths]
        info=view(case,tick)
        if info:
            box,rows,lines,selected=info
            try:
                panel(a,b,box,rows,selected)
            except ValueError as exc:
                raise ValueError(f'{paths[1].name} {tick} {exc}')from exc
            seen.update(lines)
            if case.name=='bandits' and tick in (136630,136890):
                prev=policy.pixel(root/'lights/control'/str(tick-1)/f't{tick-1}.png')
                for light in ((56,75,65,87),(192,75,201,87)):
                    a.paste(prev.crop(light),light)
            a.paste(b.crop(box),box)
        diff=ImageChops.difference(a,b).getbbox()
        check(diff is None,f'Outside message {paths[1].name} {tick} {diff}')
    return sorted(seen)


def lights(root):
    case=run.Case('bandits')
    paths=[]
    for side,digest in [('control',m.PARENT),('trial',m.SHA)]:
        for tick in run.PHASE if side=='control'else [136550]:
            d=root/'lights'/side/str(tick)
            policy.panel.trace(d,digest,run.plan(case,side=='trial')[0],[tick])
            check((d/'field.tsv').read_bytes()==(root/side/'bandits-8/field.tsv').read_bytes(),'Changed phase replay')
            if tick==136550:
                paths.append(d)
    check(visuals(root,case,paths,[136550])==[55900],'Missing initial report')


def compare(case,info,a,b,old,new):
    name=case.name
    disabled=case.funds<100000 or not case.force
    check(len(a)==len(b),'Different duration')
    check(all(new[136325][addr]==val for addr,val in run.FLAGS[name].items()),'Incorrect threat state')
    if name in run.NAMES:
        at=136341-run.t.SEAT
        check(a[at][5]==b[at][5]=='FC6D4E','Changed offer gate')
        check((new[136565][0xf4c2]>>4==15)==(not case.force),'Wrong assisted offer')
    depth=[]
    for x,y in zip(a,b):
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Wrong party, activity, position, RNG or clock')
        if x[14]!=y[14]:
            check(not disabled and name=='bandits'and 136570<=int(x[0])<136573 and x[14]=='255'and y[14]=='8',
                  'Unexpected controller difference')
        if x[8]!=y[8]:
            depth.append(int(x[0]))
            check(name in BUFFER and x[8]=='3'and y[8]=='2'and x[5].startswith('7ED5')and
                  y[5].startswith('4D'),'Wrong NPC substitution')
        if x[5:7]!=y[5:7]:
            def redirected(code):
                lo,hi=info['events'][code]
                u,v=m.NATIVE[code]
                return (lo<=int(y[5],16)<=hi and (hi&65535)==int(y[6],16)and
                        (u<=int(x[5],16)-0xfc0000<=v and int(x[6],16)==v or x[8]!=y[8]))
            check(any(redirected(n)for n in m.NATIVE),'Wrong event cursors '+str((x[:9],y[:9])))
    if name in BUFFER and not disabled:
        first,raw=BUFFER[name]
        check(depth==list(range(first,first+len(raw)+1))and old[136630][0xd56d:0xd56d+len(raw)+1]==raw+b'\0',
              'Wrong native named NPC')
    else:
        check(not depth,'Wrong stack depth')
    for tick,mem in new.items():
        check(mem[0xf000:0xfb00]==old[tick][0xf000:0xfb00],'Changed outcome memory')
    if disabled:
        check(b[-1][5]=='55F60F','Wrong existing fallback')
        return []
    starts=[]
    for rows,side in ((a,0),(b,1)):
        values={int(g[0][0]):pc for pc,s in groupby(rows,key=lambda y:y[5])if len(g:=list(s))>5}
        pcs=[values[t]for t in WAITS[name][side]]
        cart=r.rom_bytes()if side==0 else dict(info['edits'])
        def read(pc):
            offset=int(pc,16)
            if side==0:
                return cart[offset-0xc00000]
            return next(buf[offset-at]for at,buf in cart.items()if at<=offset<at+len(buf))
        check(all(read(pc)==0x2c for pc in pcs),'Wrong manual wait')
        if name in DECISIONS:
            start=DECISIONS[name]
            cmd=values[start]
            check(read(cmd)==(0x27 if name=='abyss'else 0x31),'Different cancel gate')
            last=max(int(v[0])for v in rows if v[5]==cmd)
            check(last==run.ANSWER[name]+1+240*(case.key==0 and name!='abyss'),'Different decision time')
        starts.append(WAITS[name][side])
    return starts


def pair(root,name,case,info):
    paths=[root/s/name for s in ('control','trial')]
    tape,shots=run.plan(case,False)
    a,old=policy.panel.trace(paths[0],m.PARENT,tape,shots)
    b,new=policy.panel.trace(paths[1],m.SHA,*run.plan(case,True))
    waits=compare(case,info,a,b,old,new)
    labels=visuals(root,case,paths,[*shots,len(tape)])
    final=new[len(tape)-1]
    tax=case.name in ('industry','social')
    live=not tax and bool(waits)
    pay=live and case.name in run.NAMES and case.key!=5
    fight=live and (case.name=='bune'or case.name in run.NAMES and not pay or case.name=='abyss'and case.key==8)
    initial=0 if tax else case.funds
    check(policy.funds(new[136325])==initial and policy.funds(final)==initial-100000*pay,'Wrong outcome expense')
    if not tax:
        check((b[-1][2]=='262')==fight and final[0xf4e2]==100+fight,'Wrong exit or prestige')
        if fight:
            check(final[0xf4ae]==(0x10 if case.name=='bune'else 0)and
                  final[0xf4bc]=={'mercenaries':1,'edwin':3,'bandits':5,'abyss':15,'bune':0}[case.name],
                  'Different battle state')
    else:
        check(b[-1][5]=='539290','Wrong Taxes return')
    return dict(name=name,records=labels,waits=waits,decision=DECISIONS.get(case.name)if live else None,
                spent=100000*int(pay),scene=b[-1][2],frames=len(a),screens=len(shots)+1)


def boundary(root):
    out={}
    for name,case,at,n in run.taps():
        tape,shots=run.tap_plan(case,at,n)
        results=[]
        for side,digest in enumerate((m.PARENT,m.SHA)):
            path=root/'boundary'/('trial'if side else 'control')/name
            rows,mem=policy.panel.trace(path,digest,tape,shots)
            if n:
                # The manual reader takes a new press. Holding through the
                # actual opening does not count as a second press.
                gate=WAITS[case.name][side][0]+2
                accepted=rows[-1][5]=='539290'
                check(accepted==(at>=gate)and policy.funds(mem[len(tape)-1])==0,'Changed tax input boundary')
                results.append(accepted)
            else:
                check(rows[-1][5]==('4DE0FE'if side else'FC6F88'),'Unprompted bandit advance')
                results.append(False)
        out[name]=results
    return out


def verify(root=ROOT):
    base=m.v.read()
    info=m.event(base)
    cart=(root/'test.sfc').read_bytes()
    check(m.build(base)==cart and r.sha(cart)==m.SHA,'Different crisis image')
    reference=m.v.FINAL/'safety/routing/selector'
    check((reference/'sha256.txt').read_text().strip()==m.PARENT and
          (root/'selector/sha256.txt').read_text().strip()==m.SHA,'Different selector cartridges')
    want=(reference/'lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        want[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    got=(root/'selector/lookups.tsv').read_text().splitlines()
    check(want==got,'Wrong selector response')
    lotan_check.selector(got)
    marks=m.v.prev.verify_markers(cart,[*m.v.fields(),info])
    probes=policy.routing.probes(root/'bank',m.SHA,marks,kitchen=True)
    lights(root)
    visits=[pair(root,name,case,info)for name,case in run.cases()]
    check({i for case in visits for i in case['records']}==set(m.RECORDS),'Missing crisis source')
    return dict(parent=m.PARENT,trial=m.SHA,records=m.RECORDS,events=info['events'],markers=len(info['marks']),
                probes=probes,visits=visits,boundary=boundary(root),
                **{key:sum(v[key]for v in visits)for key in ('frames','screens')})


def capture(root,cart):
    run.batch(root,{'trial':cart},run.cases())
    run.boundaries(root,{'trial':cart})


def joined(root,cart,digest,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong combined crisis image')
    for pc,raw in m.event(m.v.read())['edits']:
        check(cart[pc:pc+len(raw)]==raw,'Changed crisis script')
    data=verify(reference)
    jobs=[('trial/'+name,*run.plan(case,True))for name,case in run.cases()]
    jobs.extend(('boundary/trial/'+name,*run.tap_plan(case,at,n))for name,case,at,n in run.taps())
    for name,tape,shots in jobs:
        policy.panel.trace(root/name,digest,tape,shots)
        for f in ('core.json','field.tsv',*[f't{t}.png'for t in [*shots,len(tape)]]):
            check((root/name/f).read_bytes()==(reference/name/f).read_bytes(),'Changed joined crisis '+name+' '+f)
    return dict(data,parent=m.SHA,trial=digest)


def gallery(data,root=ROOT):
    from .fennel_preview import STYLE,pic
    check(data['trial']==m.SHA and len(data['records'])==19,'Wrong crisis data')
    items=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Crisis decisions</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / LOANNE / ASSISTED SNES9X VISITS</small>
<h1>Letters, warnings and decisions</h1>
<p>Five reports and a tax refusal use 19 local Steam messages. Each pair shows the same scene on the Verbena control and on this English trial. Select a screenshot to see its original size.</p>
<aside>These are assisted visits from Julian’s throne checkpoint. The tests set government conditions and treasury amounts. For three threats the harness also enables the offer after the usual random draw. The lottery runs in both cartridges. The study stops at the next scene and does not cover the ensuing battles.</aside>
<nav><a href="#letters">Letters</a><a href="#bandits">Bandits</a><a href="#monsters">Monsters</a><a href="#tax">Taxes</a></nav>''']
    def pair(name,tick,title):
        def image(side):
            if tick==136550:
                return root/'lights'/side/'136550/t136550.png'
            return root/side/name/f't{tick}.png'
        items.append(f'<p>{title}</p><section>'+''.join(pic(root,image(side),label)
                     for side,label in [('control','Before'),('trial','English')])+'</section>')
    items.append('<h2 id="letters">Letters demanding 100,000 aurums</h2>')
    for name,person,pages in [('mercenaries','Pappenheim',3),('edwin','Edwin',2)]:
        items.append(f'<h3>{person}</h3>')
        pair(name+'-8',136630,'The advisor delivers the news.')
        for i in range(pages):
            pair(name+'-8',136890+260*i,f'Letter · {i+1} of {pages}')
        pair(name+'-8',run.ANSWER[name]-350,'The ruler responds.')
        pair(name+'-8',run.ANSWER[name]-8,'Pay the demand · exactly 100,000 available')
        pair(name+'-5',run.ANSWER[name]-8,'Refuse and fight · keep the treasury')
    items.append('''<h2 id="bandits">Bandits</h2>
<p>The Steam version divides the warning into two pages. A single additional advance reveals the second half in English. Both versions open the decision at frame 137,007. B alone cannot dismiss this decision.</p>''')
    pair('bandits-8',136550,'First page')
    pair('bandits-8',136630,'The second page still waits for the player.')
    pair('bandits-5',137232,'Choosing to fight')
    items.append('<h2 id="monsters">Buné and the Abyss</h2>')
    pair('bune',136630,'Mt. Taftan')
    pair('bune',137150,'First part of the reply')
    pair('bune',137410,'Full reply')
    pair('abyss-8',136630,'The final army')
    pair('abyss-5',137232,'Hold on · this choice allows B')
    items.append('''<h2 id="tax">Taxes</h2><p>The full Steam sentence fits in the original window. It takes ten more frames to draw. A press made before the message finishes does not dismiss it. The normal advance returns to the same menu on the same frame in both versions.</p>''')
    pair('social',137150,'No more taxes when the populace is angry')
    pair('industry',137150,'The same warning when industry is depleted')
    items.append('<p><a href="results.json">Sources, waits and payments</a></p></main></html>')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(items))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
