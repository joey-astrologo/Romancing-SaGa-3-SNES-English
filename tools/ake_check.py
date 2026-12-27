"""Check Ake inventory changes and Tatyana's alias, roster and exits."""
from . import ake as u,field_samples,residents_check
from .trade_actions_check import trace
from .myules_third import ALIASES
from .remaster import check

DRAWS={'natural':0,**{f'roll{i}':i for i in range(8)}}
LEADERS=dict(trade=0,refuse=1,lord=2,sword=3,full=4)
EXITS={'road':(33,'1193'),'dock':(40,'1192')}


def dispatch(cart,lines):
    a,z=residents_check.bounds(cart,0x8d1)
    pc=cart.index(u.h('24412000ef'),a,z)+5
    check(cart.count(u.DRAW,a,pc)==1,'Alias draw')
    for slot,name in enumerate(ALIASES,33):
        row=lines[17966,slot]
        size=u.betrothal.size([dict(row,pre=b'',post=b'')])
        check(row['pages']==((name+'.',),) and
              cart[pc:pc+7]==bytes((0x45,0x20,slot,0x4e,2,0x4e,size)),'Alias skip')
        pc+=7+size
    check(cart[pc:z]==u.h('2c2a0b39480003ff3c011720'),'Alias handoff')
    entries,_=u.town.archive()
    pc=entries[0xb3a]['start']
    check(cart[pc:pc+8]==u.h('411019f3412022f3'),'Alias scratch lifetime')


def account(log,key):
    start,end=[bytes.fromhex(v) for _,t,v in log if t=='account']
    check(len(start)==len(end)==336 and int.from_bytes(start[:2],'little')==175,'Trade state')
    if key!='empty':
        check(start[16:18]==u.h('fe01'),'Root of Life')
    if key=='full':
        check(255 not in start[14:78:2],'Full inventory')
    changes=[(0xf31a+i,a,b)for i,(a,b)in enumerate(zip(start,end))if a!=b]
    success=[(0xf32a,254,232),(0xf32c,255,241),(0xf32e,241,0),(0xf368,0,255)]
    check(changes==(success if key in ('trade','lord') else []),'Trade inventory '+key)
    return start,end


def roster(log,key):
    def values(tag):
        return [v for _,t,v in log if t==tag]
    check(values('beat')==(['16'] if key in ('crowd','remark') else []),'Timing '+key)
    if key in DRAWS:
        draw,=map(int,values('draw'))
        slot,=map(int,values('slot'))
        check(slot==33+draw//32==33+DRAWS[key] and
              (key=='natural' or draw==28+32*DRAWS[key]),'Alias roll')
        check(values('members')==[f'2 0001 {slot:02X}12 0205 0303 0406 0600'],'Recruited alias')
        return draw,slot
    if key in EXITS:
        slot,place=EXITS[key]
        check(values('fixture')==[place] and values('members')==[
              f'2 0000 {slot:02X}12 0205 0303 0406 0600','1 0000 0205 0303 0406 0600 0000'],'Ryblov exit')
    check(not values('draw') and not values('slot'),'Unexpected recruitment')


def verify(cart):
    before=u.base.read()
    lines,data=u.voices.directory(u,cart,u.groups(before))
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}==numbers and data['gates']==1,'Ake voices')
    data['records']=len(numbers)
    dispatch(cart,lines)
    shots={('empty','end'):[(41920,16,15)],('full','page1'):[(41984,16,15)],
           ('full','end'):[(41984,16,15,2)],('crowd','page1'):[(17980,16,31)],
           ('remark','page1'):[(18210,16,15)],('road','page1'):[(46847,96,119)],
           ('dock','page1'):[(46883,16,143)]}
    for key,role in LEADERS.items():
        y=135+16*len(lines[41932,role]['pages'][0])
        shots[key,'menu']=[(41920,16,15),((41932,role),16,135),(41957,16,y),(41959,16,y+16)]
        if key in ('trade','lord'):
            shots[key,'end']=[(41974,16,31)]
    for key,index in DRAWS.items():
        shots[key,'page1']=[(17955,16,15)]
        shots[key,'page2']=[(17955,16,15,2)]
        shots[key,'page3']=[(17966,16,15),((17966,33+index),16,31)]
    check({n for parts in shots.values()for n,*_ in parts}==set(lines),'Unpictured text')
    calls={'crowd':'8D1 8D2 8D0','remark':'8D0','full':'6B4',**{k:'B36 B3A'for k in EXITS},
           **{k:'8D1 B39 B3A B3B'for k in DRAWS}}
    original={k:'BB4 6B4' if k=='full' else 'BB4'for k in LEADERS}
    changes={'crowd':[(0xf4c0,0,48)],**{k:[(0xf48b,160,0),(0xf560,2,3)]for k in EXITS},
             **{k:[(0xf48b,0,160)]for k in DRAWS}}
    data=field_samples.verify(u,cart,lines,data,shots,calls,changes,original=original,stops=u.STOPS)
    for key in u.CASES:
        logs=[trace(c,u.folder(c,key))for c in (before,cart)]
        old,new=[roster(log,key)for log in logs]
        check(old==new,'Changed roll '+key)
        if new:
            draw,slot=new
            data['samples'][key].update(draw=draw,slot=slot,alias=ALIASES[slot-33])
        if key in LEADERS or key=='empty':
            old,new=[account(log,key)for log in logs]
            check(old==new,'Changed account '+key)
    return data
