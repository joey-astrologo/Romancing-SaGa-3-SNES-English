"""Verify the tower's title branches, party changes and item grants."""
from . import maximus as u,field_samples,residents_check,latin
from .trade_actions_check import trace
from .remaster import check

bounds=residents_check.bounds
h=u.h


def expected(role,slot):
    if role==4:
        return (75683,1) if slot==1 else (75645,slot)
    if slot==5:
        return (75688,'brother' if role==7 else 5)
    if slot==6 and role not in (2,3):
        return (75651,6)
    return (75645,slot)


def walk(cart,starts,role,slot):
    """Walk only the name call, including all forward skips, and decode the ink."""
    first,end=starts[0x5f]
    pc=cart.index(h('4b004d'),first,end)+3
    target=cart.index(h('4000010b36'),pc,end)
    stack=[]
    ink=bytearray()
    opened=False
    for _ in range(128):
        if pc==target:
            check(not stack and opened and ink,'Missing tower name')
            return u.batch.decode(bytes(ink))[0]
        if pc==end or cart[pc]==0x2e:
            check(stack,'Unexpected name return')
            pc,end=stack.pop()
            continue
        check(pc<end,'Name jump past event')
        op=cart[pc]
        if op==0x28:
            check(not opened and 0x50<=cart[pc+1]<=0x5f,'Window before name lookup')
            opened=True
            pc+=1
        elif op==0x33:
            key,value=cart[pc+1:pc+3]
            flag=min(15,slot) if key==0xb0 else 12 if key==0x30+u.voices.ACTORS[role] else 0
            pc+=3 if value>>4<=flag<=value&15 else 5
        elif op==0x45:
            check(cart[pc+1]==0,'Wrong member address')
            pc+=3 if slot==cart[pc+2] else 5
        elif op==0x4e:
            pc+=2+cart[pc+1]
        elif op in (0,9,0x32):
            if op==0x32:
                pc+=1
            elif pc==target-2:
                stack.append((pc+2,end))
            dest=int.from_bytes(cart[pc:pc+2],'big')
            check(dest in starts and dest!=0x5f,'Unknown name helper')
            pc,end=starts[dest]
        else:
            check(0x50<=op<=0x5f,'Name branch offset')
            start=pc
            pc+=1
            while pc<end and cart[pc]>=128:
                pc+=1
            ink.extend(cart[start:pc])
    raise ValueError('Name branch loop')


def titles(cart):
    starts={i:bounds(cart,i)for i in (0x5f,0x60,0x61,0x62,*u.LOOKUP)}
    with u.closing(u.sqlite3.connect((u.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        names=dict(db.execute("select slot,unity_en from slots where category='characters' and slot<42"))
    for role in range(8):
        for slot,name in names.items():
            n,key=expected(role,slot)
            text={75645:name,75651:'Lady Monika',75683:'Sis',75688:'Brother'if key=='brother'else 'Lord Mikhail'}[n]
            check(walk(cart,starts,role,slot)==latin.compose(text+'!',u.batch.FONT)[0],f'Name {role} {slot}')
    return 8*len(names)


def sibling(cart,a,z):
    check(cart[a:a+4]==h('3336cc4e') and cart[a+4]+a+5<z and
          cart[a+4+cart[a+4]]==0x2e,'Brother skip')


def directory(cart):
    groups=u.packed(u.base.read())
    lines,data=u.voices.directory(u,cart,groups,shared=u.SHARED,relocated={0x62:sibling})
    numbers=set(sum(u.LINES.values(),()))
    # The standalone punctuation record is rendered with each name.
    check({row['number']for row in lines.values()}==numbers-{75617} and data['gates']==8,'Tower voices')
    data.update(records=len(numbers),titles=titles(cart))
    _,z=bounds(cart,0x6a)
    grants=b''.join(h('4100')+bytes([i])+h('0142004e024f50')for i in u.RELICS)
    tail=h('2a174e')+grants+h('480003ff17134f4500011651')
    check(cart[z-len(tail):z]==tail,'Changed relic grants')
    return lines,data


def screens(lines):
    shots={('alone','end'):[((75344,2),16,135)],('second','page1'):[((75436,4),16,135)],
           ('leave','page1'):[((75804,0),16,135)],('stay','page1'):[((75804,4),16,135)]}
    for key,role in [('hold',0),('decline',1)]:
        y=135+16*len(lines[75344,role]['pages'][0])
        question=((75344,role),16,135)
        shots[key,'page1']=[question]
        shots[key,'menu']=[question,(75388,16,y),(75390,16,y+16)]
    for key,pair in u.ROSTER.items():
        shots[key,'end']=[(expected(*pair),64,135)]
    for role in range(8):
        k=role if role>=4 else 0
        first=(74865,16,15)
        question=((74875,k),16,135)
        reply=(74902,16,15)
        reveal=((38181,k),16,135)
        response=(74923,16,15,2)
        charge=((74940,role),16,135)
        oath=(75077,72,135)
        for j,parts in enumerate([[first],[first,question],[question,reply],[reply,reveal],
                [(74923,16,15)],[response],[response,charge],[charge,(74999,16,15)],
                [(75040,16,15)],[(75050,16,135)],[(75050,16,135,2)],[(75061,16,15)],
                [(75061,16,15,2)],[oath],[oath,((75081,role),48,39)],[((75135,k),16,23)]],1):
            shots[f'hero{role}',f'page{j}']=parts
    for key in ('relics','bag'):
        for j in (1,2):
            shots[key,f'page{j}']=[(75843,16,15,j)]
        for j in range(6):
            shots[key,f'page{3+j}']=[(75888 if k else 75883,16,15+16*i,k or 1)
                                      for i,k in enumerate(range(max(0,j-3),j+1))]
    return shots


def grants(key,log):
    first,last=[bytes.fromhex(v)for _,t,v in log if t=='account']
    check(len(first)==len(last)==336,'Account length')
    want=bytearray(first)
    if key=='relics':
        want[16:26]=bytes(x for item in u.RELICS for x in (item,1))
    else:
        # The full test bag contains IDs 1 through 32, including Triones Blade.
        check(first[16:80:2]==bytes(range(1,33)),'Full relic fixture')
        for item in u.RELICS:
            want[17+2*(item-1) if item<=32 else 80+item]+=1
    check(want==last,'Relic outcome '+key)


def verify(cart):
    lines,data=directory(cart)
    before=u.base.read()
    shots=screens(lines)
    calls=dict(hold='B36 B3A B3B',second='B36 B3A',relics='968',bag='968')
    original={k:('BB4 '+calls.get(k,'')).strip() for k in ('hold','decline','alone','second')}
    original.update(leave='BB6',stay='BB6',relics='',bag='')
    relics=[(0xf4d1,176,240),(0xf546,41,47)]
    deltas=dict(hold=[(0xf483,170,160),(0xf4a5,255,3),(0xf4d1,96,112),(0xf560,2,3)],
                second=[(0xf483,170,10),(0xf4a6,255,2),(0xf4d1,112,128),(0xf560,2,3)],
                relics=relics,bag=relics)
    waits=dict(relics=1,bag=1)
    for role in range(8):
        key=f'hero{role}'
        calls[key]='966 963 964 965 967'
        phrase='B83 B8B'+(' B8C' if role>=4 else '')
        original[key]=f'BE0 B83 BC1 {phrase} B7A B83 BB6 {phrase} BB0 BE1'+(' BE2'if role==7 else '')
        deltas[key]=[(0xf4d1,64,80)]
        waits[key]=2
    for key,(role,slot) in u.ROSTER.items():
        original[key]='060'+(' 061'if role==4 else ' 062'if slot==5 else '')
        calls[key]=original[key] if slot else ''
        if slot and expected(role,slot)[0]==75645:
            calls[key]+=' 969'+(' 96A'if slot>=15 else '')+(' 96B'if slot>=28 else '')
        deltas[key]=[(0xf4c2,0,min(15,slot)*16)]if slot else []
    data=field_samples.verify(u,cart,lines,data,shots,calls,deltas,original=original,waits=waits,
                              stops={k:s[:2]for k,s in u.STOPS.items()})
    for key,(i,_,_,count)in u.CASES.items():
        logs=[trace(c,u.folder(c,key))for c in (before,cart)]
        def same(tag):
            a,b=([v for _,t,v in log if t==tag]for log in logs)
            check(a==b,tag+' '+key)
            return a
        check(len(same('fixture'))==int(i in (0x57,0x5f,0x6a)),'Fixture '+key)
        check(same('beat')=={0x57:['32','64'],0x5c:['16','16'],0x5d:['16','16']}.get(i,[]),'Delays')
        same('account')
        check(logs[0][-1][2]==logs[1][-1][2],'Manual pages '+key)
        if i==0x6a:
            for log in logs:
                grants(key,log)
        if i in (0x5c,0x5d,0x5f):
            start,end=same('members')
            check(int(start[0])==count and int(end[0])==count-int(key not in ('alone','decline')),'Roster '+key)
    return data
