"""Check all four residents and Fullbright against Gentian."""
from . import foxglove_wilmington_run as u, foxglove_ryblov_check as prior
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
    check(r.sha(cart)==u.SHA and (here/'selector/sha256.txt').read_text()==u.SHA,'Different Wilmington ROM')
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

LOCATIONS={'72C':(78763,143,30458),'72D':(78772,39,30843),
           '72E':(78779,23,30591),'72F':(78786,23,32634)}
SHORT=('trading','closed','ineligible')
EXITS={'72C':30894,'72D':31063,'72E':30811,'72F':32854,'locked':33016,
       'hire':33491,'busy':33640,'goodbye':33428,'back':33428,'closed':33428,
       'trading':33428,'ineligible':33428,'league':34511,'refuse':34720,'dophore':35159,'reject':35368}


def panels(key,info):
    if key in ('walk','locked'):
        return []
    if key in u.STREET or key=='agent':
        line,y,_=LOCATIONS['72F'if key=='agent'else key]
        return [[(line,i,16,y,False)]for i,_ in enumerate(info['pages'][line])]
    hello=(78567,0,16,15,False)
    opts=(78578,78718)if key in SHORT else(78578,78590,78592)
    selected=0 if key in ('busy','back','hire')else len(opts)-1 if key in (*SHORT,'goodbye')else 1
    result=[[hello],[hello,*[(n,0,64,135+i*16,i==selected)for i,n in enumerate(opts)]]]
    if key=='busy':
        result.append([(78653,0,16,15,False)])
    if key in ('league','refuse','dophore','reject'):
        line,yes,no,decline=(78605,78630,78632,78640) if key in ('league','refuse')else (78661,78705,78707,78715)
        yes_flag=key in ('league','dophore')
        result.extend([(line,i,16,15,False)]for i,_ in enumerate(info['pages'][line]))
        result.append([*result[-1],(yes,0,64,135,yes_flag),(no,0,64,151,not yes_flag)])
        if not yes_flag:
            result.append([(decline,0,16,15,False)if decline==78640 else(decline,0,48,31,False)])
    return result


def ink(folder,key,shots,rows,info,lo):
    from PIL import Image
    seen=set()
    pages=panels(key,info)
    check(len(pages)==len(shots),'Wrong shot count')
    for shot,items in zip(shots,pages):
        target=set()
        for line,i,x,y,selected in items:
            seen.update(info['paths'][line,i])
            for j,row in enumerate(info['pages'][line][i]):
                target.update((x+a,y+j*16+b,selected)for a,b in q.c.latin.compose(row,t.f.batch.FONT)[0])
        with Image.open(folder/f't{shot}.png')as frame:
            check(frame.size==(256,224),'Wrong dialogue mode')
            # The active choice pulses through shades from deep red to pink.
            got={(i%256,i//256,g!=255)for i,(red,g,b)in enumerate(frame.convert('RGB').getdata())
                 if red==255 and abs(g-b)<=2}
        check(got==target,f'Wrong ink {key} {shot} missing {len(target-got)} excess {len(got-target)}')
        line,i=items[-1][:2]
        pc=info['waits'][line,i]+({78786:5 if key=='agent'else 3,78640:3}.get(line,0))
        check(all(int(x[5],16)==pc and x[7]=='1'for x in rows[shot-lo-80:shot-lo+20]),
              'Lost wait '+key+' '+str(line))
    return seen


def pair(root,key,control,image,info):
    tapes=[]
    traces=[]
    poses=[]
    for side,cart in (('base',control),('trial',image)):
        folder=root/side/key
        lo,tape,shots=u.inputs(key,side=='trial')
        rows=q.c.wc.kc.read(folder,cart,tape,shots,lo)
        traces.append(rows)
        tapes.append(tape)
        poses.append(shots)
        if key=='walk':
            check([rows[tick][2]for tick in shots]==['05F','004','216','20E','20E','20E','20E','20E']
                  and rows[-1][3:5]==['160','136'],'Wrong Wilmington approach')
            continue
        start=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
        if key in (*u.TRADES,'agent'):
            for off,(old,new)in u.fixture(key).items():
                check(start[off]==old,'Unexpected fixture')
                start[off]=new
        check((folder/f'w{lo}.bin').read_bytes()==start and r.sha(start)==rows[0][13],'Changed start')
        final=(folder/f'w{len(tape)-1}.bin').read_bytes()
        check(rows[-1][11]=='1900','Unexpected balance')
        if key in EXITS:
            end=EXITS[key]-lo
            check(rows[end-1][7]=='1'and all(x[7]=='0'for x in rows[end:]),'Return tick changed '+key)
        if key in u.TRADES:
            expected={'dophore':0x30,'reject':0xe0,'league':0x50,'refuse':0xd0}
            check(final[0xf4d8]==expected.get(key,start[0xf4d8]) and
                  final[0xf4d6]==(2 if key in ('trading','dophore','league')else 0),'Changed business state')
            check(final[0xf319]==(3 if key=='hire'else start[0xf319])and
                  final[0xf100]==(0x17 if key=='hire'else 0),'Changed party')
            event={'dophore':'729','league':'72A','busy':'726','hire':'B3C',
                   'reject':'727',**dict.fromkeys(SHORT,'728')}.get(key,'725')
            check(rows[-1][1]==event and rows[u.MEET-lo+2][1]=='725','Wrong branch '+key)
        if key=='agent':
            check(rows[32851-lo][1]=='ACD'and rows[32852-lo][1]=='AE2'and rows[-1][1]=='AE2',
                  'Trading company prompt unreachable')
    old,new=traces
    if key in ('walk','locked'):
        check(old==new and (key!='locked'or new[-1][1]=='BB4'),'Original route changed')
        seen=set()
    else:
        entry=u.MEET+2 if key in u.TRADES else LOCATIONS['72F'if key=='agent'else key][2]
        check(old[:entry-lo]==new[:entry-lo],'Different approach')
        if key in u.STREET:
            check(new[entry-lo][1]==key,'Wrong resident')
        for x,y in zip(old,new):
            check(x[:5]==y[:5]and x[7]==y[7]and x[9:13]==y[9:13],'Different gameplay tick '+x[0])
        nested=[x for x,y in zip(old,new)if x[8]!=y[8]]
        # The original 3B 18 expands this static town name through WRAM.
        check([(int(x[0]),int(x[5],16),x[8])for x in nested]==(
            [(32999+i,0x7ed56d+i,'1') for i in range(8)]if key in u.TRADES else[]),'Unexpected stack use')
        seen=ink(root/'trial'/key,key,poses[1],new,info,lo)
        check({int(x[5],16)for x in new}&set(info['marks'])==seen,'Different branch markers '+key)
    check(len(old)==len(new),'Duration')
    check(len({(root/side/key/f't{len(tape)}.png').read_bytes()for side in ('trial','base')})==1,
          'Return image changed '+key)
    return len(old),len(poses[1])if seen else 0,seen


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Different Wilmington trial')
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
<title>Wilmington and Fullbright</title><style>{STYLE}</style><main>
<small>WILMINGTON / Snes9x</small><h1>Wilmington and Fullbright</h1>
<nav><a href="#residents">Residents</a><a href="#office">Office</a>
<a href="#dophore">Dophore Group</a><a href="#league">Abyss League</a></nav>
<p>The Pidona ferry brings Katarina to Wilmington. The party meets four locals and finds
Fullbright’s door locked. These visits use controller input from power-on.</p><section>''']
    for tick,label in ((27780,'Arrival'),(29580,'The bridge'),(u.DOOR,'Fullbright’s building')):
        out.append(pic(root,root/'trial/walk'/f't{tick}.png',label+f' · {tick:,}'))
    out.append('</section><h2 id="residents">Street and inn</h2>')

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
    for key,title in zip(u.STREET,('Fullbright’s reputation','Group funds','The Dophore Group','Spotting an agent')):
        pair(key,0,title)
        if key=='72C':
            pair(key,1,'Reputation, continued')
    pair('locked',0,'The locked office')
    out.append('''<h2 id="office">Inside the office</h2><p>These recordings set the business flags
at the building entrance. They cover the available choices, recruitment and the original refusal
when the party count is six. The full game save leading to each business state is outside this check.</p>''')
    pair('hire',0,'Wilmington by name')
    pair('hire',1,'A place in the party')
    pair('busy',2,'No room for another member')
    pair('closed',1,'When the offer is unavailable')
    for group,name,negative,pages in (('dophore','Dophore Group','reject',7),('league','Abyss League','refuse',4)):
        out.append(f'<h2 id="{group}">{name}</h2><p>The English proposal uses one extra manual pause. '
                   'The adjacent Japanese frame appears again for the additional page.</p>')
        pair(group,1,'Talk shop')
        for j in range(pages):
            pair(group,j+2,f'The offer · {j+1} of {pages}')
        pair(group,pages+2,'Accept')
        pair(negative,pages+2,'Decline')
        pair(negative,pages+3,'Fullbright’s answer')
    out.append('<h2>The agent’s other job</h2><p>With trading active, the same conversation leads '
               'to the original company screen. The Japanese prompt needs a separate menu pass.</p>')
    pair('agent',None,'The company prompt')
    return ''.join(out)+'</main></html>'
