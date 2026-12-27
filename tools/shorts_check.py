"""Check both sides of town choices and the bandit's original wallet writes."""
from . import shorts as u,field_samples,town_choices_check as town
from .trade_actions_check import trace
from .remaster import check

PAID={'first':1100,'second':2100,'third':2845}
WALLET={**PAID,'fight':100}
WAIT={'pub':1,'step':1,'watch':1,'robin':2,'decline':2,'fake':5,'none':2,
      'life':2,'death':5,'leave':2,'sea':1,'fairy':1,'show':4,'empty':1,'cold':2,'give':2}
REQUESTS={'pub':'BF4','step':'BC3 BC4','robin':'B39 B3A','decline':'63B',
          **{k:'046' for k in PAID},'life':'033 034','death':'033 035','leave':'033',
          'show':'8F4','empty':'B35 B3A','cold':'B35 B3A','give':'0A5'}
ORIGINAL={'pub':'','robin':'B74 B39 B3A','decline':'B74 63B'}
MUSIC=(0xf546,41,19)
DELTAS={'give':[(0xf4e8,0,8)],'step':[(0xf4c0,0,1),(0xf4d1,0,1),MUSIC],'watch':[(0xf4d1,0,1),MUSIC],
        'robin':[MUSIC],'decline':[MUSIC],'show':[MUSIC],'fight':[(0xf4a2,0,16)],
        **{k:[(0xf4c6,112,144)] for k in PAID}}
STOPS={**{k:'16' for k in PAID},'fight':'19'}


def pictures():
    shots={}
    def add(key,shot,*parts):
        shots[key,f'page{shot}' if isinstance(shot,int) else shot]=list(parts)
    for j,n in enumerate(u.LINES[0x634][:15],1):
        add('pub',j,(n,16,135 if j==14 else 15))
    add('pub',16,(79645,16,15,2))
    add('pub','end',(79653,16,15))
    for key in ('step','watch'):
        add(key,'menu',(79673,16,135),(79677,16,151),(79679,16,167))
    for j,n in enumerate((79666,79669,79673,79689,79701,79704,79707),1):
        add('step',j,(n,16,135 if j==3 else 15))
    add('watch','end',(79707,16,15))
    add('exit',1,(79030,72,135))
    for key in ('robin','decline'):
        add(key,'menu',(80460,56,31),(80474,56,159),(80476,56,175))
    add('decline',2,(80446,96,143))
    for key in WALLET:
        for j,(n,yes,no) in enumerate(((73934,73940,73942),(73950,73954,73956),(73964,73970,73972)),1):
            if j<=len(u.CASES[key][1].split()):
                add(key,'menu' if j==1 else f'menu{j}',(n,16,31),(yes,96,135),(no,96,151))
    add('fight',4,(73980,16,31))
    for key in ('fake','none'):
        add(key,'menu',(73361,48,39),(73363,48,55))
    for key in ('life','death','leave'):
        add(key,'menu',(73382,48,39),(73384,48,55),(73386,48,71))
    add('fake','beat1',(73345,16,31))
    add('fake','beat2',(73350,16,31))
    add('fake','beat4',(73372,48,39))
    for j in range(3):
        add('death',f'beat{j+3}',*[(n,16,15+16*k) for k,n in enumerate((73404,73407,73410)) if k<=j])
        add('sea',('beat1','beat2','end')[j],*[(n,16,15+16*k) for k,n in enumerate((38247,38249,38252)) if k<=j])
    add('fairy','beat1',(18717,16,31))
    add('fairy','end',(18717,16,31),(18720,16,47))
    add('rest',2,(63382,16,31),(63387,96,135))
    add('rest','end',(63390,16,31),(63387,96,135))
    for j in (1,2):
        add('show',j,(18400,96,151,j))
        add('show',4+j,(18428,96,151,j))
    add('show',3,(18409,40,55),(18412,88,111))
    add('show',4,(18423,40,55))
    add('empty',1,(71299,16,15))
    for key in ('cold','give'):
        add(key,1,(71299,16,15))
        add(key,2,(71312,16,15))
        add(key,'menu',(71319,48,39),(71321,48,55))
    add('cold',3,(71329,96,15))
    return shots


def money(log,key):
    offers=[int(v) for _,k,v in log if k=='offer']
    wallet,=[int(v.split()[1]) for _,k,v in log if k=='funds']
    check(offers==[1000,2000,2745][:len(u.CASES[key][1].split())] and wallet==WALLET[key],'Bandit offer '+key)
    return dict(offers=offers,wallet=wallet)


def verify(cart,groups):
    lines,proof=town.directory(cart,groups,bank='75')
    check({n for parts in pictures().values() for n,*_ in parts}==set(lines),'Unseen text')
    proof=field_samples.verify(u,cart,lines,proof,pictures(),REQUESTS,DELTAS,original=ORIGINAL,
                               waits=WAIT,stops=STOPS)
    jp=u.r.rom_bytes()
    proof['stock']=money(trace(jp,u.folder(jp,'third')),'third')
    before=u.base.read()
    for key in u.CASES:
        pair=[]
        for c in (before,cart):
            log=u.r.read_trace(u.folder(c,key))
            def values(tag):
                return [v for _,k,v in log if k==tag]
            if key in WALLET:
                proof['samples'][key].update(money(log,key))
                pc,=[int(x,16) for x in values('handoff')]
                pos=pc if pc<0xc00000 else pc-0xc00000
                check(c[pos:pos+2]==u.h('192c' if key=='fight' else '1621'),'Bandit transfer')
            if key in ('pub','step','watch'):
                check(values('table')==['f8b916'] and values('door')==['4E7A'] and values('town')==['00E3'],
                      'Seahawk location')
            if key in ('cold','give'):
                check(values('item')==['263','255' if key=='give' else '263'],'Crystal')
            pair.append((values('beat'),int(values('done')[0])))
        check(pair[0][0]==pair[1][0] and pair[1][1]-pair[0][1]==int(key in ('pub','show')),
              'Pause count '+key)
    return proof
