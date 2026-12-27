"""Read back the end cards and verify the two conversations and random exits."""
from . import citron_scene as u,field_samples,hoard_probe,residents_check,cartridge_audit,story_space,latin
from .trade_actions_check import trace,image
from .remaster import check


def cases(cart,names):
    yield from hoard_probe.cases(cart)
    for i in (*u.STATS,*u.MEMBERS):
        a,b=residents_check.bounds(cart,i)
        bank,limit=a>>16,b&65535
        first=(cart.index(253,a,b)+1)&65535
        last=(cart.rindex(253,a,b)+1)&65535
        for x,pos,end in [(bank,first-1,limit),(bank,last+1,limit),(bank,first,limit+1),
                          (bank,last,limit-1),(bank^1,first,limit)]:
            yield (x,pos,end,0,8,0),f'67A2A2 {pos:04X} 8 125'
        for pc in (first,last):
            if i in u.MEMBERS:
                for j,name in enumerate(names):
                    for k,ch in enumerate(name):
                        yield (bank,pc,limit,j,k+8,u.MEMBERS[i]),f'67A2A2 {pc-1:04X} {9+k} {u.batch.CODES[ch]}'
                    yield (bank,pc,limit,j,len(name)+8,u.MEMBERS[i]),f'67A282 {pc:04X} {len(name)+8} 255'
            else:
                for v in (0,1,9,10,50,99,100,250,255,256,999,9999,10000,65535):
                    value=v if i==0xb1e else v|0x300
                    digits=str(value if i==0xb1e else value&255)
                    for k,c in enumerate(digits):
                        y=13-len(digits)+k
                        yield (bank,pc,limit,value,y if k else 8,0),f'67A2A2 {pc-int(y!=12):04X} {y+1 if y!=12 else 8} {u.batch.CODES[c]}'


def probe(cart,capture=False):
    from . import rosemary_pub_party
    names=[name for _,_,name in rosemary_pub_party.source()]
    return hoard_probe.replay(cart,u.folder(cart,'probes'),cases(cart,names),capture=capture)


def check_directory(before,cart):
    scripts,_=u.compile_scripts(before)
    region=story_space.regions(cart)['62']
    marks=cartridge_audit.marker_set(region.FIRST,cart[region.TABLE:region.TABLE+region.SIZE])
    cartridge_audit.survey(cart)
    for i,s in scripts.items():
        a,b=residents_check.bounds(cart,i)
        check(a>>16==0x62 and cart[a:b+1]==s.data+b'\0','Citron script '+hex(i))
        check({a+p for p in s.marks}=={p for p in marks if a<=p<b},'Citron marker')
        if i in u.PANELS:
            check(cart[a:b].count(u.h('240b1e2bff'))==1+(i==0xaf0),'Stat hold')
        if i in u.STATS[1:]:
            check(cart[a:a+9]==u.h('4510002e2e4f3b1000') and cart[b-1]==36,'Zero stat skip')
    a,b=residents_check.bounds(cart,0xaf1)
    check(cart[b-2:b]==u.h('171b'),'Credits command')
    check(cart[0x733:0x778]==before[0x733:0x778] and cart[0x2eed:0x2f14]==before[0x2eed:0x2f14],'Random choice')
    return sum(len(s.marks) for s in scripts.values())


def compare(before,cart,key):
    old,new=[trace(c,u.folder(c,key))for c in (before,cart)]
    i,slot,identity=u.CASES[key]
    def vals(log,t):
        return [v for _,k,v in log if k==t]
    for t in ('start','state','place','draw','request','fixture','name','choice','done'):
        check(vals(old,t)==vals(new,t),'Different '+key+' '+t)
    check(all(len(vals(new,t))==1 and len(vals(new,t)[0])==512 for t in ('start','state')),'Flags')
    requests=vals(new,'request')
    if i<0x100:
        check(vals(new,'place')==[str(19 if i==1 else 60)] and len(vals(new,'exit'))==1,'Greeting exit')
        check(requests==(['004','002'] if key=='resolved' else [f'{identity+1:03X}'] if identity else []),'Random outcome')
        check(vals(new,'done')==[str(int(key in ('ferry','resolved')))],'Greeting waits')
    else:
        times=2 if key=='both' else 1
        check(requests==[f'{x:03X}'for x in u.STATS]*times,'Missing status call')
        check(vals(new,'done')==['0'],'Unexpected ending pause')
        for c,log in ((before,old),(cart,new)):
            a,b=residents_check.bounds(c,i)
            where,=vals(log,'handoff')
            p=int(where,16)
            check(a<=p<b and c[p%0xc00000:p%0xc00000+2]==u.h('171b' if key=='credits' else '2bff'),'Handoff')
        def readings(log):
            samples=[]
            for j,(_,t,v)in enumerate(log):
                if t=='request' and int(v,16) in u.STATS:
                    check(log[j+2][1]=='stats','Missing stat address')
                    samples.append(log[j+2][2].split()[1:5])
            return samples
        check(readings(old)==readings(new),'Changed stat lookups '+key)
        # Compare the native holding period after the final line.
        if key in ('both','credits'):
            def delays(log):
                return [next(m for m,k,_ in log[j+1:]if k=='op')-n for j,(n,t,v)in enumerate(log)
                        if t=='hold' and v=='1']
            check(delays(old)==delays(new) and delays(new)==[513],'Ending hold')
    return new[-1][0]-old[-1][0]


def panel(name,x,values):
    rows=[(name,'')]+[(t,str(v))for t,v in zip(u.LABELS,values)if v]
    want=set()
    for j,(label,val) in enumerate(rows[-11:]):
        y=15+j*16
        want.update((x+p,y+q) for p,q in latin.compose(label,u.batch.FONT)[0])
        if val:
            left=x+118-7*len(val)
            check(left-x>=u.batch.width(label)+2,'Number clearance')
            want.update((left+p,y+q)for p,q in latin.compose(val,u.batch.FONT)[0])
    return want


def cards(key,names):
    i,slot,identity=u.CASES[key]
    values=(999,80,71,50,40,33,18,3,29,0,0,0,25,0)
    if key=='sparse':
        values=(90,)+(0,)*12+(1,)
    if key=='wide':
        values=(7,1,2,3,4,5,6,7,0,9,0,0,0,15)
    if key=='maximum':
        values=(999,250,250)+(50,)*11
    who='WWWWWWWW' if key=='wide' else names[identity]
    def render(name,x):
        return panel(name,x,values)
    if key=='both':
        return {'card1':render(names[9],8),'end':render(names[2],128)}
    return {'card1' if key=='credits' else 'end':render(who,128 if key=='sarah' or i in (0xae6,0xaee) else 8)}


def verify(cart):
    before=u.base.read()
    blocks=check_directory(before,cart)
    old,new=[u.folder(c,'staff') for c in (before,cart)]
    check(trace(before,old)==trace(cart,new) and trace(cart,new)[-1]==(1113,'done','1'),'Credits handoff')
    check(image(old/'page1.png').tobytes()==image(new/'page1.png').tobytes(),'Credits lettering')
    delays={k:compare(before,cart,k)for k in u.CASES}
    from . import rosemary_pub_party
    names=[name for _,_,name in rosemary_pub_party.source()]
    towns=u.town.groups(u.town.base.read())
    lines={i:towns[i][0][0]for i in (2,7)}
    source=u.residents.source(u.residents.base.read())
    lines.update({i:source[i] for i in range(3,7)})
    lines[1]=dict(pages=(('This is Kyrdlund.',),))
    lines[0xae]=dict(pages=(('Welcome, challengers.',),))
    shots={}
    count=other=0
    for key,(i,slot,seed) in u.CASES.items():
        if i<0x100:
            event=2 if key=='resolved' else i+seed
            for j in range(1,len(lines[event]['pages'])+1):
                frame='end' if j==len(lines[event]['pages']) else 'page'+str(j)
                shots[key,frame]=[(event,16,31 if i==0xae else 15,j)]
        else:
            for frame,want in cards(key,names).items():
                im=image(u.folder(cart,key)/(frame+'.png'))
                seen={(idx%256,idx//256)for idx,p in enumerate(im.getdata())if p==(255,255,255)}
                check(im.size==(256,224) and seen==want,f'{key}/{frame} missing {len(want-seen)} extra {len(seen-want)}')
                count+=1
                other+=len(want)
    pixels,seen,_=field_samples.lettering(u,cart,lines,shots)
    check(seen==set(lines),'Rumor coverage')
    return dict(blocks=blocks,records=len(u.LINES),scripts=len(u.LINES)+len(u.PANELS),frames=delays,
                probes=probe(cart),screens=len(shots)+count,pixels=pixels+other,panels=count)
