"""Verify the four title cards, including the transferred BG3 tiles and the skip."""
from struct import unpack_from
from . import prologue as p
from .trade_actions_check import trace,image
from .remaster import check
r=p.r


def overlay(data):
    check(len(data)==0x3800,'Incomplete prologue capture')
    fill=set()
    mask=set()
    for row in range(14):
        for col in range(16):
            entry=unpack_from('<H',data,64*row+2*col)[0]
            check(not entry or entry&0xfc00==0x2000,'Unexpected BG3 attributes')
            for y in range(16):
                for half in (0,1):
                    pos=0x1000+(entry&1023)*16+256*(y//8)+16*half+2*(y%8)
                    check(pos+2<=len(data),'Out of bounds prologue tile')
                    a,b=data[pos:pos+2]
                    check(not b&~a,'Invalid outline')
                    if not a:
                        continue
                    for x in range(8):
                        v=(col*16+half*8+x,row*16+y)
                        if a&(128>>x):mask.add(v)
                        if b&(128>>x):fill.add(v)
    return fill,mask


def screen(page,path):
    fg,mask=overlay(path.with_suffix('.bin').read_bytes())
    expected=p.points(page)
    check(fg==expected and mask=={(x+i,y+j)for x,y in expected for i in (-1,0,1) for j in (-1,0,1)},
          'Changed prologue tiles '+path.stem)
    im=image(path)
    check(im.size==(256,224) and all(im.getpixel((x,y-1))==(255,255,255)for x,y in fg),'Prologue foreground')
    for y,s in enumerate(page.splitlines(),1):
        xs=[x for x,v in fg if v//16==y]
        if s:
            check(min(xs)>=12 and abs(255-min(xs)-max(xs))<=1,'Uncentered prologue')
    return len(fg)


def directory(cart):
    p.sources(cart)
    parent=p.base.read()
    for pc,expected in p.layout(parent).items():
        check(cart[pc:pc+len(expected)]==expected,'Changed prologue data')
    for event,page in zip(p.IDS,p.PAGES):
        lo,bank,end=p.event_direct.SLOT.unpack_from(cart,0x410000+5*event)
        script=cart[bank*65536+lo:bank*65536+end]
        a=0
        for row in p.blocks(page):
            check(script[a]==36 and len(row)<=16,'Bad prologue row')
            a+=1
            for tile in row:
                code=unpack_from('>H',script,a)[0]
                check(0x2000<=code<0x2200,'Bad prologue code')
                ptr=unpack_from('<H',cart,0x590000+p.TABLE+2*(code-0x2000))[0]
                check(cart[0x590000+ptr:0x590040+ptr]==tile,'Prologue cell')
                a+=2
        check(a==len(script),'Extra prologue data')


def verify(cart):
    directory(cart)
    paths=[]
    for rom,frames in [(p.base.read(),[799,2548,4272,5367]),(cart,[799,2548,4270,5366])]:
        path=p.folder(rom)
        paths.append(path)
        data=trace(rom,path)
        check([(n,s)for n,k,s in data if k=='request']==list(zip(frames,['805','806','807','808']))+
              [(6827,'809')]+[(n,'B4C')for n in range(8362,8391,4)],'Prologue transitions')
        check([(n,s)for n,k,s in data if k=='panel']==[(n+480,f'{i:X}')for i,n in zip(p.IDS,frames)],'Panel samples')
        starts=[s for _,k,s in data if k=='draw']
        ends=[s for _,k,s in data if k=='return']
        check(len(starts)==4 and [s.split()[1] for s in starts]==ends,'Prologue read boundary')
        if rom==cart:
            for i,draw in zip(p.IDS,starts):
                lo,bank,end=p.event_direct.SLOT.unpack_from(rom,0x410000+5*i)
                check(draw==f'{bank:02X}{lo:04X} {end:04X}','Wrong prologue reader')
        short=trace(rom,p.folder(rom,1460))
        check([s for _,k,s in short if k=='request']==['805'] and short[-1][0]==2000,'Skip during eclipse')
    for key in ('coast','next','../1460/skip'):
        a,b=[(path/(key+'.png')).read_bytes() for path in paths]
        check(a==b and a,'Changed '+key)
    fg=[screen(page,paths[-1]/f'{i:X}.png')for i,page in zip(p.IDS,p.PAGES)]
    return dict(white_pixels=fg,steam=p.LINES,requests=[799,2548,4270,5366],following=6827,skip=1460)
