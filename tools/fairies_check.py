"""Validate the Vervain readback, assisted party paths and rendered pages."""
from . import fairies as u, town_choices_check as town, field_samples, residents_check
from .remaster import check

PATHS={'path-white':'6A5','path-yellow':'6A6','path-blue':'6A7','path-green':'6A8','path-purple':'6A9',
       'random':'6A5','scarlet':'','thanks':''}
SPEAKERS=('flurry','robin','chaos','fear','magic','boston','elephant')
REQUESTS={**PATHS,'invite':'6AC B4D','huang':'9FF A03 A02','mission':'9FF A03 A02',
          'zelnam':'BF9 9F4','ally':'BF9 B4D 9F5 B39 B3A B3E',
          'pair':'BF9 B4D B4D B39 B3A B3B B39 B3A B3C B49',
          'east':'A01','siege':'A01 A03 A02','ready':'000 B4B','julian':'A27',
          'sarah':'A27 A29','ellen':'A64','monika':'A69','camp':'6C8',
          **dict.fromkeys(SPEAKERS,'A27')}
ORIGINAL={**{k:(v+' 6AA').strip() for k,v in PATHS.items()},
          **{k:REQUESTS[k][4:] for k in ('ally','pair','zelnam')},
          **{k:REQUESTS[k]+' B74' for k in ('huang','mission','siege')},'plan':'B74'}
STOPS={k:v[:2].upper() for k,v in u.LAST.items()}
WAITS={'trick':2,'mission':7,'huang':5,'zelnam':5,'ally':5,'pair':5,'ready':2,'ellen':1,'camp':1,
       'summit':1,'siege':2,'fortress':2,'foothills':3,'vanguard':1,'chaos':1,'fear':1,'magic':1,'boston':1}
DELTAS={**dict.fromkeys((*PATHS,'trick','refuse'),[(0xf473,0,32)]),'invite':[(0xf473,64,96)],
        **dict.fromkeys(('mission','huang'),[(0xf47e,0,32),(0xf48e,16,32),(0xf4bc,0,64)]),
        'plan':[(0xf47e,0,32),(0xf4bc,0,64)],'siege':[(0xf47e,0,32),(0xf4bc,32,64)],
        'zelnam':[(0xf48e,16,0),(0xf492,0,3),(0xf4bb,5,6),(0xf4c2,0,96)],
        'ally':[(0xf48e,16,160),(0xf492,0,3),(0xf4bb,5,6),(0xf4d5,0,1)],
        'pair':[(0xf48b,0,10),(0xf48e,16,160),(0xf492,0,3),(0xf4bb,5,6),(0xf4d4,0,8),(0xf4d5,0,1)],
        'ready':[(0xf546,41,19)],**dict.fromkeys(SPEAKERS,[(0xf4c2,0,240)]),
        **dict.fromkeys(('summit','camp','foothills'),[(0xf546,41,33)])}
NAMES={'sarah':'Julian','sister':'Sarah','wide':'WWWWWWWW','luna':'Luna'}


def pictures():
    shots={}
    def add(key,shot,*parts):
        shots[key,shot]=list(parts)
    def series(key,line,x,y,first=1,count=1,end=False):
        for j in range(count):
            add(key,'end' if end and j==count-1 else 'page'+str(first+j),(line,x,y,j+1))
    for key in ('refuse','trick'):
        add(key,'menu',(41627,16,31),(41630,96,135),(41632,96,151))
    add('refuse','end',(41641,32,55))
    add('trick','wait',(41649,16,31))
    for key,route in PATHS.items():
        event=int(route,16) if route else (0x6a4 if key=='scarlet' else 0x6ab)
        add(key,'end',(u.LINES[event][-1],16,15))
    series('thanks',41773,16,15,count=2)
    add('invite','menu',(41773,16,15,2),(41832,16,135),(41834,16,151))
    add('summit','menu',(74351,48,119),(74355,48,135))
    add('camp','menu',(74373,48,119),(74375,48,135))
    add('return','menu',(74443,16,15),(74445,16,31))
    add('ready','menu',(44537,48,127),(44539,48,143))
    series('zelnam',30432,96,79)
    series('zelnam',30469,16,63,2,3)
    series('zelnam',30494,16,71,5,2)
    series('zelnam',30512,16,15,7,2)
    series('zelnam',30525,16,15,9)
    series('zelnam',30538,16,71,10,4)
    series('zelnam',30566,16,15,14)
    series('zelnam',30577,64,71,15)
    for key,n,m in [('ally',30648,30663),('pair',30610,30623)]:
        series(key,n,16,15,16,2)
        series(key,m,64,71,18)
    def letter(key,start,y):
        for j in range(3):
            add(key,'page'+str(start+j),*((31157,16,y+dy,k+1) for k,dy in enumerate((0,16,48)[:j+1])))
    add('mission','page8',(30886,16,15),(30862,96,135))
    add('huang','page1',(30878,16,15),(30886,16,31))
    series('huang',30900,64,95,2)
    series('huang',30912,16,95,3,2)
    series('huang',30931,16,95,5)
    series('huang',30950,16,87,6,2)
    series('huang',30970,80,95,8)
    letter('huang',9,95)
    series('huang',31087,16,95,12,4,True)
    series('plan',31087,16,15,1,4,True)
    add('east','end',(30996,16,31))
    series('siege',31027,72,119)
    series('siege',31035,80,111,2,2)
    series('siege',31049,72,119,4)
    letter('siege',5,119)
    series('siege',31058,64,135,8)
    series('siege',31064,16,111,9)
    series('siege',31076,16,119,10)
    series('siege',31087,16,119,11,4)
    series('vanguard',34632,16,135,1,3,True)
    series('fortress',41580,120,71,1,2,True)
    series('foothills',74315,16,103,1,2,True)
    series('bune',45291,72,135)
    series('julian',44685,16,31)
    series('sarah',44692,16,31)
    series('sister',44719,16,15)
    series('wide',44745,16,15,count=2)
    series('luna',44824,16,15)
    series('robin',44939,16,15,count=2)
    series('flurry',45202,16,15)
    series('elephant',45184,16,15,count=3)
    series('monika',45276,16,15,count=2,end=True)
    add('boston','page1',(45166,16,15))
    for key,n,m,y in [('chaos',44973,44973,31),('fear',45006,45009,31),('magic',45037,45041,47),
                      ('boston',45166,45171,31),('ellen',45241,45243,31)]:
        beat=(n,16,15,2 if key=='boston' else 1)
        add(key,'wait',beat)
        add(key,'page2' if key=='boston' else 'page1',beat,(m,16,y,2 if n==m else 1))
    return shots


def tea(cart,a,b):
    data=cart[a:b]
    p=data.index(u.h('272a2a4f1d2f4e'))+7
    end=p+1+data[p]
    check(data[p+1:p+3]==u.h('4f1b') and data[end-1:end+3]==u.h('2e1e522b'),'Tea jump')


def verify(cart,groups):
    lines,data=town.directory(cart,groups,bank='4F',relocated={0x6a3:tea})
    before=u.base.read()
    inherited=u.recruits.groups(u.recruits.base.read())
    for i in (0xa03,0x9fd,0x6ac):
        a,b=residents_check.bounds(before,i)
        check((a,b)==residents_check.bounds(cart,i) and cart[a:b]==before[a:b],'Preceding scene')
        lines.update((row['line'],row) for row in inherited[i][0])
    for c in (before,cart):
        trace=u.r.read_trace(u.folder(c,'scarlet'))
        check([v for _,k,v in trace if k=='seed']==['0000'],'Butterfly draw')
    a,b=residents_check.bounds(cart,0xbf9)
    for key in ('zelnam','ally','pair'):
        log=u.r.read_trace(u.folder(cart,key))
        check(sum(k=='op' and v.startswith(f'{a:06X} ') for _,k,v in log)==1,'Eastern helper')
    proof=field_samples.verify(u,cart,lines,data,pictures(),REQUESTS,DELTAS,original=ORIGINAL,
                               stops=STOPS,waits=WAITS,names=NAMES)
    proof['captured_records']=len({n for parts in pictures().values() for n,*_ in parts}
                                  & {n for rows in u.LINES.values() for n in rows})
    return proof
