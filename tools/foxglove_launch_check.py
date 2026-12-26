"""Check Vanguard harbor prompts, traveling by launch."""
from . import foxglove_launch_run as u, foxglove_ryblov_check as prior
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT,q=u.t,u.r,u.ROOT,prior.q


def probes(root=ROOT,*,record=False):
    from . import larkspur_pool_check as cpu,lotan_check
    before=t.parent()
    info=t.event(before)
    cart=t.build(before)
    prior_root=t.previous.ROOT/'bank'
    here=root/'bank'
    if record:
        here.mkdir(parents=True,exist_ok=True)
        cpu.run.probe(here,cart)
    check(r.sha(cart)==u.SHA and (here/'selector/sha256.txt').read_text()==u.SHA,'Different Vanguard ROM')
    check((prior_root/'selector/sha256.txt').read_text()==t.previous.SHA,'Changed control')
    slots=(prior_root/'selector/lookups.tsv').read_text().splitlines()
    lines=(here/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        slots[n]=f'{n:03X}\t73\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(slots==lines,'Changed selector')
    lotan_check.selector(lines)
    old,phase=cpu.trace(prior_root/'cpu',t.previous.SHA)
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


def ink(folder,tick,text,menu,leave):
    from PIL import Image
    need=set()
    for i,row in enumerate(text):
        if bool(i)!=menu:
            continue
        x,y=(64,119+16*(i-1))if menu else(72,127)
        need.update((x+a,y+b,i==1+int(leave))for a,b in q.c.latin.compose(row,t.f.batch.FONT)[0])
    with Image.open(folder/f't{tick}.png')as frame:
        got={(j%256,j//256,g!=255)for j,(red,g,b)in enumerate(frame.convert('RGB').getdata())
             if red==255 and abs(g-b)<=3}
        check(got==need and frame.size==(256,224),f'Wrong lettering or selection {folder.name} {tick}')


def outcome(key,rows,folder):
    changes=[(int(y[0]),y[2],y[7])for x,y in zip(rows,rows[1:])if (x[2],x[7])!=(y[2],y[7])]
    expect=[(27846,'319','1')]
    pos=['168','112']
    if key.endswith(('leave','back')):
        expect.append((28518,'319','0'))
    elif key=='612-known':
        expect.extend([(28541,'167','1'),(30334,'319','1'),(30394,'319','0')])
        pos=['176','112']
    elif key!='611-board':
        delay=2 if key=='612-both'else 0
        expect.extend([(28538+delay,'166','1'),(28713+delay,'166','0')])
        pos=['536','264']
    check(changes==expect and rows[-1][3:5]==pos,'Wrong transfer '+key)
    w=(folder/f'w{rows[-1][0]}.bin').read_bytes()
    check(rows[-1][11]=='1600'and w[0xf319]==2 and w[0xf080:0xf082]==t.h('2512'),'Changed fare or party')


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Changed launch build')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Changed launch edits')
    seen=set()
    ticks=panels=0
    for key in u.ALL:
        lo,tape,shots=u.inputs(key)
        traces=[]
        extra=key not in ('walk','regular')
        for side,cart in (('base',control),('trial',image)):
            folder=root/side/key
            rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            traces.append(rows)
            if not lo:
                check(rows[-1][2:5]==['319','168','104'],'Changed approach')
                continue
            start=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
            if extra:
                for at,(old,new)in u.fixture(key).items():
                    check(start[at]==old,'Wrong encounter')
                    start[at]=new
            check(r.sha(start)==rows[0][13]and (folder/f'w{lo}.bin').read_bytes()==start,'Changed start')
            if extra:
                n=int(key[:3],16)
                ask,menu=info['waits'][n]if side=='trial'else(
                    (0xfbab52,0xfbab60)if n==0x611 else (0xfbab73,0xfbab81))
                for pc,a,b in ((ask,27855 if n==0x611 else 27856,28068),(ask+1,28068,28294),
                               (menu,28304 if n==0x611 else 28310,28512)):
                    check([int(x[0])for x in rows if int(x[5],16)==pc]==list(range(a,b)),'Changed wait '+key)
                outcome(key,rows,folder)
                if side=='trial':
                    for i,tick in enumerate(shots[:3]):
                        ink(folder,tick,t.TEXT[n],i==2,key.endswith('leave'))
                        panels+=1
                    marks={int(x[5],16)for x in rows}&set(info['marks'])
                    check(marks==set(info['paths'][n]),'Lost prompt')
                    seen.update(marks)
        old,new=traces
        ticks+=len(new)
        if not extra:
            check(old==new,'Different ordinary ferry route')
        else:
            check(all(x[:5]==y[:5]and x[7]==y[7]and x[9:13]==y[9:13]for x,y in zip(old,new)),
                  'Changed gameplay '+key)
            calls=[(int(x[0]),int(x[5],16),x[8],y[8])for x,y in zip(old,new)if x[8]!=y[8]]
            check(calls==([(28297+i,0x7ed56d+delta,'1','0')for i,delta in enumerate((0,2,4,5,6,8))]
                  if n==0x612 else[]),'Changed destination lookup')
        for tick in [*(shots[3:]if extra else shots),len(tape)]:
            check((root/'base'/key/f't{tick}.png').read_bytes()==(root/'trial'/key/f't{tick}.png').read_bytes(),
                  'Changed post-menu picture '+key)
    check(seen==set(info['marks']),'Missed marker')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(seen),records=6,scripts=2)


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vanguard harbor</title><style>{STYLE}</style><main>
<small>VANGUARD / Snes9x</small><h1>Two more ways to leave the harbor</h1>
<p>The power-on trip follows the regular Pidona ferry. The next pairs change the harbor
and island flags at arrival to exercise the alternate offers.</p>''']
    def show(key,tick,caption):
        out.append(f'<h3>{caption}</h3><section>')
        for side,label in (('base','Before'),('trial','English')):
            out.append(pic(root,root/side/key/f't{tick}.png',label+f' · {tick:,}'))
        out.append('</section>')
    for key,label in (('611','Board the ship'),('612','To World’s End')):
        out.append(f'<h2>{label}</h2>')
        show(key+'-back',28036,'The invitation')
        show(key+'-back',28480,'First choice')
        show(key+'-leave',28480,'Leave')
    for key,label in (('611-board','Ship on the world map'),('612-first','Island arrival'),
                      ('612-known','Steering back to the harbor')):
        if key=='612-known':
            show(key,29333,'Out on the water')
        show(key,len(u.inputs(key)[1]),label)
    return ''.join(out)+'</main></html>'
