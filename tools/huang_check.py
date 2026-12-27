"""Check the original gate roster, selected companion, and the rooftop continuation."""
from . import huang as u,field_samples as samples,town_choices_check as town,rosemary_pub_party as pub,latin
from .remaster import check

FULL=('default','pick1','pick2','pick3','pick4','other','entry')
JOIN='B39 B3A B3F'
CALLS=dict(tch='A13',rooftop='A16',rival='A15 A16',move='B4B A1C',pub='B2E',room=JOIN)
OLD={}
DELTAS=dict(diversion=[(0xf546,41,0)],rooftop=[(0xf4a2,0,17)],rival=[(0xf4a2,0,17)],
            room=[(0xf486,0,10),(0xf4d3,0,2)],pub=[(0xf4c2,0,96)])
for k,depart in zip(FULL,[(0xf482,202,192),(0xf483,170,160),(0xf484,160,0),(0xf485,170,10),
                         (0xf485,170,160),None,(0xf48a,170,160)]):
    pick=int(u.CASES[k][1])
    middle='B36 B3A B3E '+JOIN
    prefix,tail=('B4B A1A ',' A1C') if k=='entry' else ('','')
    CALLS[k]=prefix+'B2E '+middle+tail
    OLD[k]=prefix+middle+tail
    change=[] if k=='other' else [depart]
    change.append((0xf486,160,170 if k=='entry' else 10) if k in ('entry','other') else (0xf486,0,10))
    change.extend([(0xf4c2,0,16*(pick+1)),(0xf4d3,0,2),(0xf560,2,3)])
    if k=='entry':
        change.append((0xf546,41,8))
    DELTAS[k]=sorted(change)

WAITS=dict(diversion=2,stop=1,tch=1,rooftop=4,rival=3,entry=2)


def screens():
    shots={}
    for k,n,x,y in [('diversion',31398,24,31),('stop',31466,144,31),('tch',31482,144,31)]:
        shots[k,'beat1']=[(n,x,y)]
    for k in ('rooftop','rival'):
        numbers=[(31515,1),(31515,2)] if k=='rooftop' else [(31555,1)]
        for i,(n,page) in enumerate(numbers+[(31568,1),(31568,2)],1):
            shots[k,'page'+str(i)]=[(n,96,23,page)]
        shots[k,'beat4']=[(31616,72,79) if k=='rooftop' else (31616,64,87)]
    shots['rooftop','page5']=[(31527,96,15)]
    shots['rooftop','page6']=[(31527,96,15),(31532,96,151)]
    shots['move','page1']=[(31777,72,63)]
    shots['entry','page3']=[(31777,72,119)]
    for k in FULL:
        x,y=(48,95) if k=='entry' else (64,39)
        for i in (1,2):
            shots[k,'page'+str(i)]=[(31697,x,y,i)]
        shots[k,'menu']=[(('name',v),16,111+16*j) for j,v in enumerate(u.PARTIES[k][1:])]
    return shots


def roster(logs,key):
    def values(name):
        a,b=([v for _,kind,v in log if kind==name]for log in logs)
        check(a==b,'Changed '+name+' '+key)
        return a
    result=dict(beats=values('beat'))
    check(len(values('fixture'))==int(key in ('rooftop','rival')),'Battle bypass')
    if key not in u.PARTIES:
        return result
    start,end=values('members')
    count,*names=start.split()
    check(int(count)==len(u.PARTIES[key]) and tuple(int(x[:2],16) for x in names[:int(count)])==u.PARTIES[key],
          'Party setup')
    a,b=map(bytes.fromhex,values('account'))
    check(len(a)==len(b)==0x150,'Bag and formation')
    if key=='pub':
        check(start==end and a==b,'Cancel')
    else:
        names=names[:int(count)]
        if key in FULL:
            pick=int(u.CASES[key][1])
            result['removed']=names.pop(pick+1)
            menu=[next(t for t,kind,_ in log if kind=='menu') for log in logs]
            check(abs(menu[1]-menu[0])<=10,'Late gate menu')
            result['menu_frames']=menu
        check(end.split()==['6',*names,'0908'],'Wrong party after '+key)
    result.update(before=start,after=end)
    return result


def verify(cart):
    before=u.base.read()
    lines,data=town.directory(cart,u.groups(before),bank=u.BANK)
    for pc,_,body in u.changes(before):
        check(cart[pc:pc+len(body)]==body,'Member reader')
    for pc,body in pub.masks()[1:]:
        check(cart[pc:pc+len(body)]==body,'Name artwork')
    shots=screens()
    check({n for parts in shots.values() for n,*_ in parts if isinstance(n,int)}==set(lines),'Missing line')
    for i,_,name in pub.source():
        lines['name',i]=dict(pages=((name,),))
    data.update(screens=len(shots),samples={},pixels=0)
    for k in u.CASES:
        sizes=[5] if k in FULL else [6] if k=='pub' else []
        info=samples.compare(u,before,cart,k,sizes,CALLS,DELTAS,OLD,WAITS,{k:v[:2]for k,v in u.STOPS.items()})
        info.update(roster([samples.trace(c,u.folder(c,k))for c in (before,cart)],k))
        data['samples'][k]=info
    check(len({data['samples'][k]['removed'] for k in FULL[:5]})==5,'Dismissal sweep')
    check((u.folder(before,'pub')/'menu.png').read_bytes()==(u.folder(cart,'pub')/'menu.png').read_bytes(),
          'Pub display changed')
    for (k,shot),parts in shots.items():
        im=samples.image(u.folder(cart,k)/(shot+'.png'))
        want=set()
        for n,x,y,*page in parts:
            for j,line in enumerate(lines[n]['pages'][(page or [1])[0]-1]):
                ink={(x+a,y+b+16*j)for a,b in latin.compose(line,u.batch.FONT)[0]}
                if shot=='menu':
                    # The pulse is white on the pick1 frame in both builds.
                    selected=k!='pick1' and int(u.CASES[k][1])==(y-111)//16
                    check(all((im.getpixel(pos)[1]<255)==selected for pos in ink),'Wrong highlight '+k)
                want.update(ink)
        actual={(pos%256,pos//256)for pos,(r,g,b) in enumerate(im.getdata())
                if r==255 and g==b and (shot=='menu' or g==255)}
        # The moving portal has white highlights behind the transparent panel.
        check(im.size==(256,224) and (want<=actual if k=='entry' else want==actual),k+' '+shot)
        data['pixels']+=len(want)
    return data
