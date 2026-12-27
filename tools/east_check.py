"""Read back every voice, then compare representative eastern party and quest states."""
from . import east as u,field_samples,town_choices_check as town,residents_check,cartridge_audit
from .trade_actions_check import trace
from .remaster import check

CALLS={'west':'0D1 0D0','gates':'0D2 0D1 0D0','research':'0D1 0D4 0D5 0D6 B36 B3A B3B 0D0',
       'zelnam':'0DA 0DB','replace':'0DA 0DB','return':'0DC B39 B3A 0DD',
       'xuan':'0DC B39 B3A B3B 0DD 0DE','capital':'0E7','boy':'0F1'}
ORIGINAL={'arrival':'B74','west':'B8B B74 0D1 BAE 0D0','gates':'0D2 B8B B8C 0D1 BAE BAF 0D0',
          'research':'B8B B8C B74 0D1 BAE BAF 0D4 0D5 0D6 B36 B3A B3B 0D0','xuan':CALLS['xuan']+' B74'}
WAITS=dict(arrival=2,west=1,gates=7,research=1,friend=6,boy=6,sarah=6)
VISIT=[(0xf492,0,1),(0xf4d0,0,32)]
DELTAS={'arrival':[(0xf48c,1,0)],'west':[(0xf47e,0,16),*VISIT],'gates':VISIT,
        'research':[(0xf47e,0,16),(0xf482,202,192),(0xf492,0,1),(0xf4a5,255,1),
                    (0xf4c2,0,16),(0xf4d0,0,32),(0xf560,2,3)],
        'return':[(0xf4bb,4,5)],'xuan':[(0xf47e,0,16),(0xf482,192,202),(0xf48e,16,0),
                                        (0xf4a5,1,255),(0xf4bb,4,5)],
        'capital':[(0xf47e,0,32),(0xf4bc,0,16),(0xf546,41,19)],'victory':[(0xf546,41,47)],
        **{k:[(0xf491,17,1)] for k in ('sarah','friend','boy')}}


def screens():
    shots={}
    def add(k,p,*parts):
        shots[k,'page'+str(p) if isinstance(p,int) else p]=list(parts)
    add('arrival','beat1',(28830,16,31))
    add('arrival','beat2',(28840,32,55))
    add('nefte','end',(29778,32,55))
    for k,role,steps in [('west',0,4),('research',7,3)]:
        for j in (1,2):
            add(k,j,(28927,16,15,j))
        for j in range(1,steps+1):
            add(k,2+j,(28927,16,15,2),((28944,role),96,135,j))
        for j in range(1,5):
            add(k,2+steps+j,(29021,16,15,j))
        add(k,7+steps,(29021,16,15,4),((29108,role),96,135))
        add(k,8+steps,(29157,16,15))
    add('research',12,(29163,16,15))
    add('research',13,(29163,16,15,2))
    add('research',14,(29199,16,15))
    add('gates','beat3',(28927,16,15,2),(29205,96,135))
    for j in (1,2):
        add('gates',2+j,((29291,4),96,135,j))
    for j in range(3):
        add('gates','beat'+str(12+j),((29291,4),96,135,2),*((29340+2*z,16,15+16*z) for z in range(j+1)))
    add('gates',5,(29351,16,23))
    add('gates','beat15',(29351,16,23),(29363,16,135))
    add('gates',6,(29351,16,23),(29363,16,135),(29366,16,167))
    add('gates',7,((29108,4),24,39))
    add('gates',8,(29157,16,135))
    for k,p,x,y in [('west',13,16,15),('research',15,16,15),('gates',9,96,135)]:
        for j in (1,2):
            add(k,p+j-1,(29059,16,y,j))
            add(k,p+2+j,(29087,96,151,j))
        add(k,p+2,(29075,x,y+16),(29080,x,y+32))
    for k,n in [('zelnam',29492),('replace',29514)]:
        for j in range(1,4):
            add(k,j if j<3 else 'end',(n,16,15,j))
    for k,n in [('return',29591),('xuan',29628)]:
        for j in (1,2):
            add(k,j,(29536,16,31,j))
            add(k,j+2,(n,16,15,j))
    add('victory',1,(29842,64,39))
    add('victory',2,(29851,16,135))
    add('victory','end',(29861,16,23))
    for j in (1,2):
        add('capital',j,(29874,72,135,j))
        add('capital',j+3,(29888,64,39,j))
    add('capital',3,(29874,72,135,2),(29879,48,39))
    add('capital',6,(29888,64,39,2),(29895,64,135))
    for j in (1,2,3):
        add('capital',6+j,(29904,72,135,j))
    for k,y in [('sarah',23),('friend',39),('boy',39)]:
        ids=u.LINES[0xf1 if k=='boy' else 0xf0]
        for j in (2,3,4):
            add(k,'beat'+str(2+j),*((n,16,y+16*z)for z,n in enumerate(ids[:j])))
        last=3 if k=='boy' else 2
        for j in range(1,last+1):
            add(k,j,(ids[4],16,y,j))
        add(k,last+1,(ids[5],16,135 if k=='sarah' else 47))
        add(k,last+2,(ids[6],16,y))
    return shots


def directory(cart):
    groups=u.groups(u.base.read())
    survey=cartridge_audit.survey(cart)
    data=dict(regions={})
    lines={}
    gates=0
    for bank,ids in u.BANKS.items():
        subset={i:groups[i] for i in ids}
        rows,stats=town.directory(cart,subset,bank=bank,survey=survey)
        check(not (lines.keys()&rows.keys()),'Duplicate eastern lines')
        lines.update(rows)
        data['regions'][bank]=stats
        for i,group in subset.items():
            start,_=residents_check.bounds(cart,i)
            gates+=u.voices.check_gates(cart,start,group)
    check(gates==3 and {row['number'] for row in lines.values()}==set(sum(u.LINES.values(),())),'East voices')
    data.update(records=len(set(sum(u.LINES.values(),()))),versions=len(lines),events=len(groups),voices=gates*8)
    for key in ('size','blocks','pages'):
        data[key]=sum(stats[key] for stats in data['regions'].values())
    return lines,data


def verify(cart):
    before=u.base.read()
    lines,data=directory(cart)
    shots=screens()
    check({lines[n]['number'] for parts in shots.values() for n,*_ in parts}==set(sum(u.LINES.values(),())),
          'Missing eastern line')
    data=field_samples.verify(u,cart,lines,data,shots,CALLS,DELTAS,original=ORIGINAL,waits=WAITS,
                              stops={k:v[:2]for k,v in u.STOPS.items()})
    for key in u.CASES:
        logs=[trace(c,u.folder(c,key)) for c in (before,cart)]
        def values(t):
            a,b=([v for _,kind,v in log if kind==t]for log in logs)
            check(a==b,t+' changed '+key)
            return a
        data['samples'][key]['beats']=values('beat')
        check(values('resume')==(['84'] if key in ('victory','capital') else []),'Postwar fixture')
        if key in ('research','xuan','replace'):
            a,b=map(bytes.fromhex,values('account'))
            check(len(a)==len(b)==0x150,'Party and bag bytes')
            if key=='replace':
                check(a[16:18]==u.h('ff00') and b[16:18]==u.h('b201'),'Helmet')
    return data
