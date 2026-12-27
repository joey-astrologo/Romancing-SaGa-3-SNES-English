"""Check the native award branches, text windows and inventory outcomes."""
from . import hoard as u,hoard_probe,field_samples,residents_check,cartridge_audit,story_space
from .trade_actions_check import trace
from .remaster import check


def inventory(cart):
    from struct import iter_unpack
    rows=iter_unpack('<HH',cart[0x499000:0x499400])
    for (plain,article),names in zip(rows,u.pairs()+(('',''),)):
        for pointer,name in zip((plain,article),names):
            a=0x490008+pointer
            encoded=bytes(u.batch.CODES[c] for c in name)+b'\xff'
            check(cart[a:a+len(encoded)]==encoded,'Title pointer')


def directory(cart,groups):
    regions=story_space.regions(cart)
    cartridge_audit.survey(cart)
    blocks=0
    for bank,events in u.BANKS.items():
        pool=regions[bank]
        marks=cartridge_audit.marker_set(pool.FIRST,cart[pool.TABLE:pool.TABLE+pool.SIZE])
        for i in events:
            a,b=residents_check.bounds(cart,i)
            script=u.build(i,groups[i])
            check(a>>16==int(bank,16) and cart[a:b+1]==script.data+b'\0','Treasure event bytes')
            check({a+p for p in script.marks}=={p for p in marks if a<=p<b},'Treasure bitmap')
            blocks+=len(script.marks)
            pos=a+len(u.START[i])+int(i in u.ITEMS or i==0x802)
            if len(groups[i])>1:
                actors=[]
                for roles,text in groups[i]:
                    cmd,flag,pair,skip,two,action,size=cart[pos:pos+7]
                    check((cmd,flag,skip,two,action)==(0x33,0xa9,0x4e,2,0x4e),'Voice branch')
                    span=range(pair>>4,(pair&15)+1)
                    check(span==roles and size and pos+7 in marks,'Voice start')
                    actors.extend(span)
                    pos+=7+size
                check(actors==list(range(8)) and pos==b-len(u.TAIL.get(i,b'')),'Voice end')
    return blocks


def compare(before,cart,key):
    old,new=[trace(c,u.folder(c,key))for c in (before,cart)]
    def values(log,t):
        return [v for _,name,v in log if name==t]
    for t in ('start','state','account','reward','award','handoff','choice','done'):
        check(values(old,t)==values(new,t),'Outcome '+key+' '+t)
    req=values(new,'request')
    check(req==[v for v in values(old,'request') if int(v,16)<0xb70],'Changed calls '+key)
    i,role,value,bag=u.CASES[key]
    check(len(values(new,'handoff' if key in ('guard','cave') else 'exit'))==1,'Missing exit')
    initial,final=[bytes.fromhex(v)for v in values(new,'account')]
    check(len(initial)==len(final)==336,'Party state')
    for t in ('start','state'):
        check(len(bytes.fromhex(values(new,t)[0]))==256,'Flag coverage')
    if i in (0x802,0x695):
        if i==0x695:
            value=50
        def funds(d):
            return int.from_bytes(d[:2],'little')+int.from_bytes(d[2:6],'little')
        check(funds(initial)==175 and funds(final)==175+value,'Purse and savings')
        event=(0x802 if value>=65536 else 0xb4f if value>=10240 else 0xb50 if value>=256
               else 0xb51 if value>=100 else {3:0xb53,7:0xb54}.get(role,0xb52))
    elif i==0x451:
        event=0xb4e
        check(initial==final,'Door inventory')
    elif bag in ('full','99'):
        event=0xb55 if bag=='full' else 0x801
        check(initial==final,'Bag refusal')
    else:
        event=0xb56
        check(final[16:18]==bytes((value,2 if bag=='1' else 1)),'Reward missing')
    check(int(req[-1],16)==event if req else i==event,'Receipt branch '+key)
    return event,role,value,new[-1][0]-old[-1][0]


def verify(cart):
    before=u.base.read()
    groups=u.source(before)
    inventory(cart)
    blocks=directory(cart,groups)
    shots,lines,delay={},{},{}
    events=set()
    for key in u.CASES:
        i,role,value,delay[key]=compare(before,cart,key)
        events.add(i)
        text,=[text for roles,text in groups[i] if role in roles]
        rows=tuple(u.substitute(line,value)for line in u.wrap(text))
        lines[key]=dict(pages=(rows,))
        frame='page1' if key in ('guard','cave')else 'end'
        shots[key,frame]=[(key,64 if i==0xb4e else 16,135)]
    check(events==set(groups),'Missing treasure branch')
    pixels,_,_=field_samples.lettering(u,cart,lines,shots)
    return dict(blocks=blocks,scripts=len(groups),versions=sum(map(len,groups.values())),pixels=pixels,
                probes=hoard_probe.proof(cart),screens=len(shots),frames=delay)
