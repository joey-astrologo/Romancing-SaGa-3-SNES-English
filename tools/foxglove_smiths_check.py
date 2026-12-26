"""Check the four smiths and all eight speakers against Tamarind."""
from . import foxglove_smiths_run as u, foxglove_ryblov_check as prior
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
    check(r.sha(cart)==u.SHA and (here/'selector/sha256.txt').read_text()==u.SHA,'Different artisan ROM')
    check((prior_root/'selector/sha256.txt').read_text()==t.parent.SHA,'Changed control')
    slots=(prior_root/'selector/lookups.tsv').read_text().splitlines()
    lines=(here/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        slots[n]=f'{n:03X}\t73\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(slots==lines,'Changed selector')
    lotan_check.selector(lines)
    old,phase=cpu.trace(prior_root/'cpu',t.parent.SHA)
    data,timing=cpu.trace(here/'cpu',u.SHA)
    previous=[m for part in (*t.parent.layers(),*t.parent.parent.parent.layers())for m in part['marks']if m>>16==0x73]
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

ANCHORS={0x2e:(135,23),0x710:(15,127),0x723:(15,135),0x730:(63,71)}
SCENES={0x2e:('02A',88,152,1800),0x710:('0DB',88,120,2000),
        0x723:('218',104,224,1800),0x730:('210',280,264,1900)}
FLAGS={0x2e:(0xf4e3,8),0x710:(0xf4e4,8),0x723:(0xf4e4,128),0x730:(0xf4e5,128)}
HEROES=('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')


def check_ink(folder,n,role,shots,info):
    a,b=ANCHORS[n]
    intro,_,answer=t.LINES[n]
    rolekey=('voice',role)
    top,second=(intro,0),(intro,1)
    positions=[[(a,top)],[(a,second)]]
    if role is not None:
        other=[] if n==0x730 else [(a,second)]
        held=[] if n==0x730 else [(b,rolekey)]
        positions.append([*other,(b,rolekey)])
        positions.extend([*held,(a,(answer,i))]for i in range(3))
    marks=set()
    for shot,panels in zip(shots,positions):
        rows=[]
        for y,key in panels:
            words,pcs=info['pieces'][key]
            rows.append((16,y,words,False))
            marks.update(pcs)
        prior.ink(folder,shot,rows)
    return marks


def check_call(folder,n,rows,info,role):
    entry,limit=info['events'][t.SHARED]
    start=len(u.WALKS[n])
    push=652 if n==0x730 else 435
    pop=push+(50,58,48,45,41,46,44,62)[role]
    nested=[idx for idx,row in enumerate(rows)if row[8]!='0']
    check(nested==list(range(push,pop)),'Changed stack timing')
    check(all(x[1]=='76E'and entry<=int(x[5],16)<=limit and int(x[6],16)==limit&65535
              and x[7:9]==['1','1']for x in rows[push:pop]),'Bad shared call')
    ret,end=info['calls'][n],info['events'][n][1]
    check(int(rows[push-1][5],16)==ret-2 and int(rows[push][5],16)==entry and
          int(rows[pop-1][5],16)==(limit if role==6 else info['pieces']['voice',6][1][0]-2) and int(rows[pop][5],16)==ret and
          int(rows[pop][6],16)==end&65535,'Return address or limit changed')
    saved=start+(690 if n==0x730 else 475)
    ram=(folder/f'w{saved}.bin').read_bytes()
    check(rows[saved-start][13]==r.sha(ram)and ram[0x77]==1 and
          ram[0xd51b:0xd522]==t.SHARED.to_bytes(2,'little')+ret.to_bytes(3,'little')+
          (end&65535).to_bytes(2,'little'),'Active return frame damaged')


def restore(folder,rows,n,digest):
    tape,shots=u.inputs(n,6)
    start=len(u.WALKS[n])
    offset=690 if n==0x730 else 475
    resumed=q.c.wc.kc.read(folder/'resume',digest,tape,shots[2:],start+offset)
    check(resumed==rows[offset:],'Different state after restore')
    for shot in (*shots[2:],len(tape)):
        name=f't{shot}.png'
        check((folder/'resume'/name).read_bytes()==(folder/'hire6'/name).read_bytes(),'Restore changed image')
    return len(resumed)


def paths(root,n,role,control,trial,info):
    key='walk' if role is None else f'hire{role}'
    start=len(u.WALKS[n])
    tape,shots=u.inputs(n,role)
    lo=0 if role is None else start
    folders=[root/side/f'{n:03X}'/key for side in ('base','trial')]
    old,new=[q.c.wc.kc.read(folder,digest,tape,shots,lo)for folder,digest in zip(folders,(control,trial))]
    scene,x,y,funds=SCENES[n]
    check(old[:start-lo+2]==new[:start-lo+2],'Changed journey')
    total=len(old)
    old,new=old[start-lo:],new[start-lo:]
    for a,b in zip(old,new):
        check(a[2:5]==b[2:5]and a[7]==b[7]and a[9:13]==b[9:13],'Changed map, party, clock, funds or RNG '+a[0])
    check(all(trace[2][1:3]==[f'{n:03X}',scene]and trace[180][3:5]==[str(x),str(y)]
              and trace[-1][7:9]==['0','0']and int(trace[-1][11])==funds for trace in (old,new)),
          'Missed artisan or exit')
    first,end=info['events'][n]
    check(int(new[2][5],16)==first and int(new[2][6],16)==end&65535,'Wrong replacement entry')
    observed=check_ink(folders[1],n,role,shots,info)
    check({int(z[5],16)for z in new}&set(info['marks'])==observed,'Unexpected dialogue branch')
    for i,shot in enumerate(shots[:6]):
        pc=info['waits'][n][i]-(2 if role is None and i==1 else 0)
        check(all(int(row[5],16)==pc and row[7]=='1' for row in new[shot-start-88:shot-start+19]),
              'Missing manual stop')
    checkpoint=0
    if role is None:
        check(all(x[1]==f'{n:03X}'and x[8]=='0'for x in new[2:])and
              next(i for i,x in enumerate(new[2:],2)if x[7]=='0')==436,'Changed early return')
    else:
        check_call(folders[1],n,new,info,role)
        transfer=1724 if n==0x730 else 1294
        for folder,trace,digest in zip(folders,(old,new),(control,trial)):
            w=bytearray((folder.parent/'walk'/f'w{start}.bin').read_bytes())
            check(w[0xf4be]==6 and w[0xf4ca]==1,'Changed fixture input')
            w[0xf4be],w[0xf4ca]=role,0x11
            check(trace[0][13]==r.sha(w)and (folder/f'w{start}.bin').read_bytes()==w,'Wrong fixture')
            check(trace[transfer][1]=='A71'and trace[-1][1:5]==['A73','307','128','144'],'Handoff')
            addr,flag=FLAGS[n]
            final=(folder/f'w{len(tape)-1}.bin').read_bytes()
            check(final[addr]==w[addr]|flag and not w[addr]&flag and final[0xf4ca]==0x22,'Wrong allocation')
            if role==6:
                checkpoint+=restore(folder.parent,trace,n,digest)
        check(all(x[:13]==y[:13]for x,y in zip(old[transfer:],new[transfer:])),'Assignment diverged')
        for shot in shots[6:]:
            check(len({(z/f't{shot}.png').read_bytes()for z in folders})==1,'Different allocation menu')
    check(len({(z/f't{len(tape)}.png').read_bytes()for z in folders})==1,'Changed final screen')
    return total,len(shots),observed,checkpoint


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Different artisan trial')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Different layer')
    ticks=panels=checkpoint=pairs=0
    seen=set()
    old,new=map(r.sha,(control,image))
    for n in t.LINES:
        for role in (None,*range(8)):
            frames,shots,marks,extra=paths(root,n,role,old,new,info)
            ticks+=frames
            panels+=shots
            seen.update(marks)
            checkpoint+=extra
            pairs+=1
    check(seen==set(info['marks']),'Unvisited text')
    return dict(pairs=pairs,ticks=ticks,panels=panels,marks=len(seen),restored=checkpoint,
                scripts=len(t.LINES),records=sum(map(len,t.LINES.values())))

def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Returning to the workshop</title><style>{STYLE}</style><main>
<small>FOUR SMITHS / Snes9x</small><h1>Returning to the workshop</h1>
<p>These former colleagues tell four versions of the theft of the Matriarch’s Spear.
Katarina reaches each smith from power-on by controller. The dialogue ends after two pages until
the workshop is ready to recruit.</p><nav>''']
    out.extend(f'<a href="#s{n}">{town}</a>'for n,town in t.TOWNS.items())
    out.append('<a href="#roles">Eight voices</a></nav>')
    def pair(n,role,idx,caption):
        key='walk'if role is None else f'hire{role}'
        tape,shots=u.inputs(n,role)
        frame=shots[idx] if idx is not None else len(tape)
        out.append(f'<h3>{caption}</h3><section>')
        for side,label in (('base','Before'),('trial','English')):
            img=root/side/f'{n:03X}'/key/f't{frame}.png'
            out.append(pic(root,img,f'{label} · {frame:,}'))
        out.append('</section>')
    for n,town in t.TOWNS.items():
        a,b,c=t.LINES[n]
        out.append(f'<h2 id="s{n}">{town}</h2><p>Controller only · {n:03X} · Steam {a}</p>')
        pair(n,None,0,'The workshop')
        pair(n,None,1,'What happened to the smith')
        out.append('<p>Assisted continuation. The checkpoint sets the workshop recruitment flag. '
                   'The game handles the conversation, return and assignment.</p>')
        pair(n,6,2,f'Katarina’s appeal · {b}')
        for i in range(3):
            pair(n,6,3+i,f'The answer · {c} · {i+1} of 3')
        pair(n,6,6,'Assignment in Pidona')
        pair(n,6,None,'After choosing weapons')
    out.append('<h2 id="roles">Eight voices</h2><p>Assisted checks set the speaker flag in Stanley. '
               'The same eight choices were also replayed in the other three towns.</p>')
    for i,name in enumerate(HEROES):
        pair(0x2e,i,2,name)
    if (root/'trial/02E/load/reopened.png').exists():
        out.append('<h2>Back at the workshop</h2><p>After the assisted Stanley hire, each image '
                   'writes the same game save. A fresh Snes9x process opens it.</p>')
        for path,caption in (('save/saved','Game saved'),('load/restored','Restart from SRAM')):
            out.append('<section>')
            for folder,word in (('base','Before'),('trial','English')):
                out.append(pic(root,root/folder/'02E'/f'{path}.png',word+' · '+caption))
            out.append('</section>')
    return ''.join(out)+'</main></html>'
