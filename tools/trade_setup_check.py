"""Reconcile the full business directory and compare assisted setup and defense."""
from struct import unpack_from
from . import trade_setup as t,trade_panels,trade_panels_check,teak_names
from .trade_actions_check import trace,image,banner
from .remaster import check
r,f,ink=t.r,t.f,t.base.tests.ink
CYCLE=(*range(1,14),0,1,0,13,0,1)


def inventory(cart):
    parent=t.base.read()
    for pos,_,data in t.changes(parent):
        check(cart[pos:pos+len(data)]==data,'Setup data or code')
    labels=t.labels()
    rows=[]
    pointers=0
    for kind,i,jp,en,src in t.base.tests.inventory(parent):
        if kind=='Message':
            a=0x6c6240+2*i
            p=unpack_from('<H',cart,a)[0]
            if i in labels:
                en=labels[i].strip()
                src=('system 1051' if i==354 else 'SFC draft' if i in t.DRAFT else
                     'SFC placeholder' if i in t.PLACEHOLDERS else 'Company suffix')
                if i==321:
                    en=t.PREFIX+'{TOWN}?'
                if i==354:
                    en='{ART_NAME} '+en
            else:
                check(cart[a:a+2]==parent[a:a+2],'Prior pointer')
                if p:
                    start=0x6c0000+p
                    end=parent.index(b'\xff',start+1)+1
                    check(cart[start:end]==parent[start:end],'Prior business label')
            pointers+=bool(p)
            if i in t.RETIRED:
                en,src=t.RETIRED[i],'Superseded'
            elif i==0:
                en,src='Aurum','Native icon'
            elif i==173:
                en,src='Name alone','Blank suffix'
            check(not src.startswith('Review'),'Unresolved slot '+str(i))
        rows.append((kind,i,jp,en,src))
    check(pointers==467 and len(rows)==817,'Directory size')
    return rows


def limits(cart):
    for _,town,_ in f.towns(cart).values():
        check(f.batch.width(t.PREFIX+town+'?')<=256,'Setup town')
    for name in (*teak_names.t.actors.NAMES,'W'*8):
        for i in range(14):
            check(f.batch.width(t.teak_suffix.title(name,i))<=160,'Setup name')
    for i,label in t.labels().items():
        check(f.batch.width(label)<=(116 if i in (101,102,103,106,233,234) else 256),'Width '+label)
    check(cart[0x47352:0x47357]==bytes.fromhex('a000008019'),'Bid template selector')
    for address,first in [(0x2d56c1,0x2300),(0x2d5761,0x2320)]:
        words=unpack_from('<12H',cart,address)
        check(words==(0x2000,)*3+tuple(range(first,first+16,2))+(0x3fe0,),'Bid units')
    check(cart[0x3d4c32:0x3d4c40]==b'P'*14,'Blank property')


def compare(left,right,mode):
    def values(data):
        return [(i,s.split()[:8 if mode=='raid' else 7])for i,k,s in data if k=='state']
    def events(data):
        return [(k,s)for _,k,s in data if k in ('asked','suffix','assistant','board','cancelled','defense','warning')]
    states=values(right)
    check(states==values(left) and len(states)==len(t.ROUTES[mode].lstrip('+')),'Business state '+mode)
    log=events(right)
    check(log==events(left) and log,'Changed setup or defense')
    if mode=='raid':
        check(log==[('defense','0 2 2 10 72 1 89 1'),('warning','0 2 2 10 72 1 89 1')]
              and states[-1][1]=='439942 255 89 143000 00014200 00071000 00117872 00750000'.split(),'Defensive bid')
    else:
        choices=tuple(int(s.split()[0]) for k,s in log if k=='suffix')
        check(choices==dict(cycle=CYCLE,name=(1,2,3,4),wide=(1,2,3,4,5,1),cancel=())[mode],'Company choices')
        check(log[-1][0]==dict(name='board',wide='suffix',cycle='cancelled',cancel='cancelled')[mode],'Exit')
        if mode=='name':
            check(log[-1][1]=='0 1 4 10 49 0 0 0','Saved suffix')
    return len(states)


def black(im,x,y,right,bottom):
    return {(u,v)for u in range(x,right)for v in range(y,bottom)if im.getpixel((u,v))==(0,0,0)}


def title(im,name,i):
    text=t.teak_suffix.title(name,i)
    ink(im,t.DRAFT[324],128,94,256)
    fg=f.latin.compose(text,f.batch.FONT)[0]
    expected={(159+u,126+2*v+j)for u,v in fg for j in (0,1)}
    if i:
        expected.update((159+x,y)for x in range(f.batch.width(name+' '),f.batch.width(text))for y in (156,157))
    check(black(im,160,126,344,158)==expected,'Name and underline '+text)


def visuals(cart):
    def shot(mode,n):
        return image(t.folder(cart,mode)/f'{n}.png')
    for mode,n,selected in [('name',0,'Yes'),('cancel',1,'No')]:
        im=shot(mode,n)
        ink(im,'Start a company in Pidona?',128,94,256)
        for x,s in [(224,'Yes'),(272,'No')]:
            ink(im,s,x,126,44,trade_panels_check.RED if s==selected else (0,0,0))
    for n,i in enumerate(CYCLE,1):
        title(shot('cycle',n),'Julian',i)
    title(shot('wide',5),'W'*8,5)
    title(shot('wide',8),'W'*8,1)
    im=shot('name',11)
    for center,y,x0,x1 in [(80,30,12,160),(0,222,40,200)]:
        check(black(im,x0,y,x1,y+32)==teak_names.points('Julian Group',center,y)[0],'Board title')
    ink(im,'First, go out and see the world.',128,94,256)
    im=shot('raid',21)
    for args in [('Pidona Fisheries',128,94,256),('accepted a shady deal!',128,126,256),
                 ('Other Party: Messana Caravan',80,208,188),('Co.: Pidona',404,208,72),('Assets/Rank -',224,238,100),
                 ("Pidona's land transport to the north.",96,268,280),('Pidona Fisheries',80,334,128),
                 ('Julian Company Owned',343,334,126),('Item: Fish',96,398,f.batch.width('Item: Fish')-1)]:
        ink(im,*args)
    ink(shot('raid',23),'Julian Company',343,350,161)


def audit(cart):
    rows=trade_panels.messages(cart)
    checks=0
    for mode in t.AUDIT:
        path=t.folder(cart,'audit-'+mode)
        data=trace(cart,path)
        for _,key,s in data:
            if key=='native':
                check(s.split()[:2] in [[p,'2']for p in ('FD7D00','FD7D02','FD7D04','FD7D06')]+[['FD4C32','14']],'Native fallback '+s)
        if mode=='raid':
            check({s for _,k,s in data if k=='template'}=={'C4738A 0','C473AC 0'},'Both bid templates')
        elif mode=='capital':
            banner(path/'5.png','The president talked to everyone in the company.',False)
            banner(path/'8.png','The representatives are calming down.',False)
            checks+=2
        else:
            checks+=trade_panels_check.visuals(mode,path,rows)
    return checks


def verify(cart):
    before=t.base.read()
    for a,b in [(0x45000,0x47745),(0x2f0000,0x300000),(0x3d7800,0x3d9800)]:
        check(cart[a:b]==before[a:b],'Changed auction rules or source')
    limits(cart)
    samples={mode:compare(trace(before,t.folder(before,mode)),trace(cart,t.folder(cart,mode)),mode)for mode in t.ROUTES}
    visuals(cart)
    return dict(samples=samples,suffixes=14,panels=audit(cart),pointers=467,slots=536,unclassified=0)
