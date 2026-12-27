"""Check the audience bubbles, payment, item grant, exits and mountain camp."""
from . import wonders as u,field_samples,residents_check,shorts,fairies
from .trade_actions_check import trace
from .remaster import check


def grant(cart,a,b):
    prefix=u.h('339d0306834000d73c00012242004e')
    check(cart[a:a+len(prefix)]==prefix,'Figurine item or grant')
    pc=a+len(prefix)
    success=pc+1+cart[pc]
    check(pc+2<success<b and cart[success-1:success+2]==u.h('2e1e04') and
          cart[pc+1]==cart[success+2]==0x50,'Figurine branch')


def directory(cart):
    before=u.base.read()
    groups=u.groups(before)
    lines,data=u.voices.directory(u,cart,groups,relocated={0x686:grant})
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}==numbers and data['gates']==2,'Wonders voices')
    data['records']=len(numbers)
    # The other occurrence ends the event explicitly. Preserve that instruction.
    a,b=residents_check.bounds(cart,0x884)
    x,y=residents_check.bounds(cart,0x8f5)
    check(cart[a:b]==before[a:b]==cart[x:y]+b'\x43','Shared refusal')
    for i in u.LINES:
        _,_,tail,_=list(u.captain.passages(i,before,u.INDEX))[-1]
        _,end=residents_check.bounds(cart,i)
        check(cart[end-len(tail):end]==tail,'Changed handoff '+hex(i))
    return lines,data


def screens():
    price=(18296,72,135)
    shots={('sign','end'):[(18247,16,15)],('first','end'):[(18286,72,135)],
           ('paid','end'):[price],('short','end'):[price,(18441,48,39)],
           ('refuse','page1'):[(18450,16,15)],('bystander','end'):[(18698,32,55)],
           ('fairy','page1'):[(18331,16,15)],('fairy','page2'):[(18339,96,103)],
           ('fairy','beat3'):[(18352,80,23)],('fairy','beat4'):[(18357,80,23)],
           ('fairy','beat5'):[(18363,16,31)],
           ('fairy','page3'):[(18363,16,31),(18368,96,135)],
           ('crowd','page1'):[(18378,72,135)],('crowd','page2'):[(18385,40,55),(18388,88,111)],
           ('figurine','end'):[(38876,16,15)],('full','end'):[(38907,16,15)],
           ('again','menu'):[(74443,16,135),(74445,16,151)]}
    for j in (1,2,3):
        shots['pitch',f'page{j}']=[(18263,16,135,j)]
    for k in ('buy','exact','decline'):
        shots[k,'menu']=[price,(18308,48,39),(18310,48,55)]
    for k,j in (('fairy',4),('crowd',3)):
        shots[k,f'page{j}']=[(18423,64,135)]
        for p in (1,2):
            shots[k,f'page{j+p}']=[(18428,72,135,p)]
    for k,role in (('basecamp',2),('spot',3),('climb',4)):
        say=((74407,role),16,135)
        shots[k,'page1']=[say]
        shots[k,'menu']=[say,(74443,16,151),(74445,16,167)]
    for k,role,y in (('exit',0,167),('stay',4,151)):
        say=((38816,role),16,135)
        shots[k,'page1']=[say]
        shots[k,'menu']=[say,(38848,16,y),(38850,16,y+16)]
    return shots


def account(log,key):
    start,end=[bytes.fromhex(v)for _,t,v in log if t=='account']
    check(len(start)==len(end)==336 and int.from_bytes(start[:2],'little')==u.WALLETS[key],'Initial wallet')
    expected=bytearray(start)
    if key in ('buy','exact'):
        expected[:2]=(u.WALLETS[key]-10).to_bytes(2,'little')
    if key=='figurine':
        check(start[16:18]==b'\xff\0','Expected spare slot')
        expected[16:18]=b'\xd7\1'
    if key=='full':
        check(255 not in start[14:78:2],'Expected full inventory')
    check(end==expected,'Wallet or inventory '+key)
    return start,end


def verify(cart):
    lines,data=directory(cart)
    before=u.base.read()
    shots=screens()
    check({lines[n]['number']for parts in shots.values()for n,*_ in parts if n in lines}==
          set(sum(u.LINES.values(),())),'Unpictured text')
    for scene,i in ((shorts,0x8f4),(fairies,0x6cb)):
        for row in scene.groups(scene.base.read())[i][0]:
            lines[row['line']]=row
    calls={'fairy':'8F4','crowd':'8F4','short':'8F5',**{k:'6CB'for k in ('basecamp','climb','spot','again')}}
    original=dict(basecamp='BCC BCD 6CB',climb='BCC 6CB',spot='BCC 6CB',exit='BB4',stay='BB4')
    music=(0xf546,41,19)
    changes={'pitch':[(0xf4c0,15,0)],'first':[(0xf4c0,1,0)],'fairy':[(0xf4b8,0,16),music],
             'crowd':[music],'figurine':[(0xf4b8,4,5)],**{k:[(0xf4c0,0,15)]for k in ('buy','exact')},
             **{k:[(0xf4d9,0,16)]for k in ('basecamp','spot','climb')}}
    stops={k:v[:2].upper()for k,v in u.STOPS.items()}
    data=field_samples.verify(u,cart,lines,data,shots,calls,changes,original=original,
                              waits=dict(fairy=7,crowd=2),stops=stops)
    for key in u.CASES:
        logs=[trace(c,u.folder(c,key))for c in (before,cart)]
        for log in logs:
            fixture={'pitch':['11d3'],'fairy':['1000'],'crowd':['1001']}.get(key,[])
            check([v for _,t,v in log if t=='fixture']==fixture,'Show map')
            beats=[int(v)for _,t,v in log if t=='beat']
            check(beats=={'fairy':[32]*5,'figurine':[16,16]}.get(key,[]),'Automatic timing')
        if key in u.WALLETS:
            old,new=[account(log,key)for log in logs]
            check(old==new,'Changed inventory '+key)
            data['samples'][key]['wallet']=[int.from_bytes(v[:2],'little')for v in new]
    return data
