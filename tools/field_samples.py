"""Check paired conversation captures, choices, script transfers and quest state."""
from . import residents_check,latin
from .trade_actions_check import trace,image
from .remaster import check


def compare(u,before,cart,key,sizes,requests_by_case,deltas,original,waits,stops):
    event,picks,_,_=u.CASES[key]
    states=[]
    finishes=[]
    calls=requests_by_case.get(key,'').split()
    choices=[f'{pick} {size}' for pick,size in zip(picks.split(),sizes)]
    check(len(choices)==len(sizes)==len(picks.split()),'Menu sample '+key)
    for c in (before,cart):
        log=trace(c,u.folder(c,key))
        def values(name):
            return [v for _,k,v in log if k==name]
        requests=original[key].split() if c is before and key in original else calls
        check(values('request')==requests,'Path '+key)
        check(values('menu')==list(map(str,sizes)) and values('choice')==choices,'Cursor '+key)
        expected=waits.get(key,0)
        if isinstance(expected,tuple):
            expected=expected[int(c is cart)]
        check(len(values('wait'))==expected,'Delay '+key)
        if key in stops:
            pc,=values('handoff')
            check(values('op')[-1]==pc+' '+stops[key] and not values('exit'),'Stop '+key)
        else:
            check(values('return')[-1]=='1' and len(values('exit'))==1,'Return '+key)
        pcs=[int(v[:6],16) for v in values('op')]
        start,end=residents_check.bounds(c,event)
        resume=getattr(u,'RESUME_PC',{}).get(key,start)+getattr(u,'RESUME_OFFSET',{}).get(key,0)
        check(start<=resume<end and pcs[0]==resume,'Entry '+key)
        for k in calls:
            n=int(k,16)
            if n in u.LINES:
                check(residents_check.bounds(c,n)[0] in pcs,'Missing branch '+k)
        pair=[]
        for k in ('start','state'):
            data,=values(k)
            check(len(data)==512,'State length')
            pair.append(bytes.fromhex(data))
        states.append(pair)
        finishes.append(log[-1][0])
    check(states[0]==states[1],'Quest bytes '+key)
    changes=[(0xf46a+j,a,b) for j,(a,b) in enumerate(zip(*states[1])) if a!=b]
    check(changes==deltas.get(key,[]),'Flag changes '+key)
    return dict(requests=calls,choices=choices,changes=changes,finish=finishes)


def lettering(u,cart,lines,shots,*,names=None,sprites=None):
    """Validate the rendered panels for either controller routes or assisted scenes."""
    names=names or {}
    seen=set()
    pixels=0
    menus={k:[] for k,_ in shots}
    for (key,name),parts in shots.items():
        im=image(u.folder(cart,key)/(name+'.png'))
        want=set()
        for n,x,y,*page in parts:
            seen.add(n)
            for j,line in enumerate(lines[n]['pages'][(page or [1])[0]-1]):
                if '@' in line:
                    line=line.replace('@',names[key])
                want.update((x+a,y+b+16*j) for a,b in latin.compose(line,u.batch.FONT)[0])
        actual={(p%256,p//256) for p,color in enumerate(im.getdata())
                if color[0]==255 and color[1]==color[2] and (name.startswith('menu') or color[1]==255)}
        if sprites and (key,name) in sprites:
            sprite=sprites[key,name]
            check(not want.intersection(sprite),'Sprite overlaps expected text')
            actual-=sprite
        check(im.size==(256,224) and actual==want,f'{key} {name} pixels {len(want-actual)} missing {len(actual-want)} extra')
        if name.startswith('menu'):
            menus[key].append(sum(lines[n]['mode']=='m' for n,*_ in parts))
        pixels+=len(actual)
    return pixels,seen,menus


def verify(u,cart,lines,data,shots,requests,deltas,*,original=None,waits=None,stops=None,names=None,sprites=None,before=None):
    check(set(k for k,_ in shots)==set(u.CASES),'Unpictured scene')
    pixels,seen,menus=lettering(u,cart,lines,shots,names=names,sprites=sprites)
    if before is None:
        before=u.base.read()
    data['samples']={k:compare(u,before,cart,k,menus[k],requests,deltas,original or {},
                               waits or {},stops or {}) for k in u.CASES}
    data.update(pixels=pixels,captured_records=len(seen),screens=len(shots),
                menus=sum(map(len,menus.values())))
    return data
