"""Lunaria cartridge, branch and scene checks."""
from . import recruits as u, town_choices_check as town, field_samples, residents_check
from .remaster import check

NAMES={'katarina':'Katarina','wide':'WWWWWWWW','leave':'Luna','ellen':'Ellen','luna':'Luna'}
REQUESTS={'katarina':'41D','wide':'41D','leave':'41D','ellen':'42B','luna':'42B',
          'again':'08B B39 B3A B3B','blade':'094','first':'0BC','second':'0BC',
          'lance':'97B','accept':'97B 97A','door':'97B','sultan':'06D','elevator':'05A',
          'strategy':'A0F','full':'A05','minstrel':'B39 B3A B3B','return':'0CE','link':'0CE',
          'nefte':'0CD B39 B3A B3B','east':'0CD','boy':'091','mikhail':'41F'}
DELTAS={'nefte':[(0xf48c,1,10),(0xf4bb,0,1),(0xf4d4,0,32)],
        'artifacts':[(0xf4ac,0,32)],'accept':[(0xf4d6,0,1)],'again':[(0xf488,16,160)],'door':[(0xf4e3,1,5)],
        'gates':[(0xf4b5,0,1),(0xf4c8,0,64)],'minstrel':[(0xf48a,0,10)],
        'strategy':[(0xf4bc,0,80)],'sultan':[(0xf4d7,0,1)]}


def pictures():
    shots={}
    def add(key,name,*parts):
        shots[key,name]=list(parts)
    def series(key,n,x,y,count,first=1,end=False):
        for j in range(count):
            add(key,'end' if end and j==count-1 else 'page'+str(first+j),(n,x,y,j+1))
    def menu(key,x,y,options,*parts,number=1):
        add(key,'menu'+(str(number) if number>1 else ''),*parts,
            *((n,x,y+16*j) for j,n in enumerate(options)))
    for key in ('katarina','wide','leave'):
        menu(key,16,135,[51084,51086],(51072,16,15))
    for key in ('ellen','luna'):
        series(key,51725,16,15,2)
        menu(key,96,135,[51738,51740],(51725,16,15,2))
    menu('paul',16,135,[53296,53298],(53279,16,15))
    menu('again',96,135,[53330,53332],(53316,16,31))
    menu('flurry',96,135,[70900,70902],(70891,16,15))
    add('flurry','end',(70909,16,31))
    add('blade','end',(70933,16,15))
    menu('ice',16,135,[70963,70965],(70943,16,15))
    menu('boston',96,135,[41274,41276],(41268,16,31))
    add('first','end',(41302,16,31))
    add('second','end',(41304,16,31))
    for key in ('lance','accept'):
        add(key,'page1',(68553,16,15))
        menu(key,96,135,[68572,68574,68576],(68561,16,15))
    series('lance',68585,16,15,6,3,True)
    series('accept',68628,16,31,3,3,True)
    series('door',68648,16,15,2,2)
    series('door',68660,16,15,3,4,True)
    series('sultan',75975,16,23,3)
    add('sultan','page4',(76005,56,15))
    menu('sultan',48,39,[76014,76016])
    series('elevator',75190,16,15,3)
    menu('elevator',96,135,[75232,75234],(75214,16,31))
    for key in ('guard','strategy','full','yan'):
        add(key,'page1',(31172,16,15))
        menu(key,16,135,[31180,31240] if key=='full' else [31180,31191,31193],(31172,16,15,2))
    add('strategy','end',(31376,16,15))
    menu('yan',96,135,[31214,31216],(31203,16,15),number=2)
    add('history','page1',(30807,16,135))
    for j in (1,2):
        add('history','page'+str(j+1),(30807,16,135),(30818,16,31,j))
    series('history',30836,16,15,2,4)
    add('history','page6',(30836,16,15,3),(30862,96,135))
    add('history','page7',(30869,16,15),(30862,96,135))
    for j in (1,2,3):
        add('letter','page'+str(j),*[(31157,16,y,k+1) for k,y in enumerate((15,31,63)[:j])])
    series('gates',68870,16,31,3)
    menu('gates',96,135,[68879,68881],(68870,16,31,3))
    series('gates',68890,96,15,3,4)
    series('gates',68916,16,23,13,7)
    for j,n in enumerate((70084,70091,70096)):
        add('royalty','page'+str(j+1),(n,16,31))
    series('royalty',70101,16,31,2,4)
    menu('trial',96,135,[70123,70125],(70117,16,31))
    series('minstrel',17389,16,15,3)
    for key,n in [('link',28903),('return',28908)]:
        menu(key,48,39,[28810,28812])
        add(key,'end',(n,72,135))
    series('east',28858,16,15,2,end=True)
    menu('khalid',96,135,[53260,53262],(53251,32,55))
    menu('grail',48,39,[46268,46270])
    menu('boy',16,135,[53510,53512])
    add('boy','end',(53531,48,39))
    menu('mikhail',48,39,[50991,50993])
    series('artifacts',82080,16,15,3,end=True)
    add('hunter','page1',(69976,16,31))
    add('hunter','page2',(69980,16,31))
    add('proof','page1',(76005,56,15))
    add('proof','page2',(76028,56,15))
    menu('proof',96,135,[76014,76016])
    menu('proof',96,135,[76036,76038],number=2)
    series('nefte',28858,16,15,2)
    series('nefte',28869,16,15,2,3)
    return shots


def branches(cart,a,b):
    raw=cart[a:b]
    check(raw[:5] in (u.h('4d34f5014e'),u.h('4d34d6024e')),'Unexpected branch')
    target=6+raw[5]
    check(6<target<len(raw) and raw[target-1]==46 and 80<=raw[target]<=95,'Branch landing')


def verify(cart,groups):
    lines,data=town.directory(cart,groups,bank='4F',relocated={0xce:branches})
    branches(cart,*residents_check.bounds(cart,0xbc))
    before=u.base.read()
    for key in NAMES:
        for c in (before,cart):
            trace=u.r.read_trace(u.folder(c,key))
            check([v for _,k,v in trace if k=='name']==[u.name(key).hex()],'Name input')
            check([v for _,k,v in trace if k=='leader']==['7' if key in ('wide','leave','katarina') else '1'],'Hero')
    return field_samples.verify(u,cart,lines,data,pictures(),REQUESTS,DELTAS,
        original={'first':'0BC 0BD','second':'0BC 0BD'},waits={'sultan':1,'history':2,'gates':4},
        stops={'door':'43','history':'32'},names=NAMES)
