"""Compare the real field windows, input dispatch, announcement clocks and first drill."""
from . import training as t, latin
from .trade_actions_check import image
from .remaster import check
r=t.r


def lettering(im,lines,x0,y0,selected=None):
    check(im.size==(256,224),'Training screen size')
    # The cursor pulses at a different brightness for each input tick.
    tint=(115,222,41,99)[selected] if selected is not None else 41
    white,red=(255,255,255),(255,tint,tint)
    expect={}
    for i,text in enumerate(lines):
        pixels=latin.compose(text,t.batch.FONT)[0]
        expect.update({(x0+x,y0+16*i+y):red if i==selected else white for x,y in pixels})
    actual={(x,y):im.getpixel((x,y)) for x in range(x0,240)
            for y in range(y0,y0+(32 if x0==24 else 64)) if im.getpixel((x,y))in (white,red)}
    check(actual==expect,'Training ink or highlight')
    return len(actual)


def log(cart,pick):
    folder=t.folder(cart,pick)
    check((folder/'sha256.txt').read_text()==r.sha(cart),'Training capture image')
    return r.read_trace(folder)


def events(data,kind):
    return [(n,v)for n,k,v in data if k==kind]


def dispatch(data,pick):
    at=1372+24*pick
    check(events(data,'choice')==[(at,f'{pick} 4')],'Training input')
    expected=[(771,'800'),(832,'846'),(1288,'AAE')]
    expected+=[[(at,'AAF'),(2170,'960')],[(at,'AB0')],[],[]][pick]
    check(events(data,'request')==expected,'Training route')
    ops=events(data,'op')
    if pick==1:
        check(ops[-1]==(at+3,'FCA7E8 1C'),'Training prep')
    if pick==3:
        check(ops[-1][0]==at+1 and ops[-1][1].endswith(' 2E'),'Standby')
    return at


def verify(cart):
    before=t.base.read()
    t.source(cart)
    for pos,_,data in t.changes(before):
        check(cart[pos:pos+len(data)]==data,'Training patch')
    allocation=t.cartridge_audit.survey(cart)['73']['occupied']
    for n,start,data,marks in t.scripts(before):
        check(all(cart[t.pool.TABLES[x%65536//16384]+x%16384//8]&(1<<(x%8)) for x in marks)
              and allocation[f'{n:X}']==[start,start+len(data)],'Training directory or markers')
    ticks=[]
    ink=0
    for pick in range(4):
        old,new=(log(c,pick) for c in (before,cart))
        check(dispatch(old,pick)==dispatch(new,pick),'Training choice')
        ticks.append(events(new,'choice')[0][0])
        folder=t.folder(cart,pick)
        ink+=lettering(image(folder/'menu.png'),[' '*16+x for x in t.MENU],16,135,pick)
        if pick==0:
            battles=[(1678,'2'),(1920,'3'),(2175,'4')]
            check(events(old,'battle')==events(new,'battle')==battles,'Changed army dispatch')
            check(events(old,'hold')==[(1543,'64'),(1785,'64'),(2039,'64')] and
                  events(new,'hold')==[(1543,'64'),(1787,'63'),(2027,'70')],'Training timing')
            for i,card in enumerate(t.CARDS,1):
                ink+=lettering(image(folder/f'card{i}.png'),list(map(t.centered,card)),24,31)
        if pick==2:
            waits=[n for n,v in events(new,'op')if v.endswith(' 2C')]
            check(waits==[1456,1534,1595,1651] and events(new,'done')==[(1741,'0AAE 00 00')],
                  'Training pages or guide exit')
            for i,page in enumerate(t.GUIDE,1):
                ink+=lettering(image(folder/f'page{i}.png'),page,16,15)
    for c in (before,cart):
        data=log(c,'battle')
        check(events(data,'battle')==battles[:1] and events(data,'done')==[(1988,'0AAF 01 00')],
              'First drill launch')
        check(r.sha((t.folder(c,'battle')/'formation.png').read_bytes())==
              '47285c4d146d0f655ebbac27942f0ea2fbf0d2562916bc728cdc809ce10bfb01','First drill formation')
    return dict(selection=ticks,guide=waits,battle=battles,foreground=ink,steam=list(t.SPANS),
                scripts={f'{n:X}':allocation[f'{n:X}']for n in t.FIRST})
