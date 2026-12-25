"""Use the existing party-list number tiles on the creation portrait."""
import struct
from . import sycamore_age as age, party_digits as party
from .remaster import check
r=age.r
ROOT=r.WORK/'sycamore-portrait'


def cart():
    return age.apply(age.cart())


def packet(address,tiles):
    return struct.pack('<HB',address,len(tiles))+b''.join(struct.pack('<2H',n+0x2000,
            n+0x2002 if n else 0x2000) for n in tiles)


def prompt(image):
    labels=bytearray(1088)
    for i in range(17):
        x=struct.unpack_from('<H',image,0x16bf20+2*i)[0]
        if x:
            labels[i*64:(i+1)*64:2]=image[0x160000+x:0x160020+x]
    check(not any(labels[576:704]),'Occupied portrait graphics')
    return bytes(labels)


def edits(image):
    check(r.sha(image)==age.SHA,'Expected compact ages')
    check(image[0x5c3100:0x5c3840]==image[0x1c3100:0x1c3840],'Occupied portrait mirror')
    check(image[0x5f0000:0x5ffa00]==b''.join(party.tiles(image,n) for n in range(1000))
          and image[0x5e8000:0x5ea000]==image[0x5f0000:0x5f2000],'Unexpected party masks')
    code=age.grove.name_entry.assemble('sycamore_portrait')
    check(len(code)<512,'Portrait code overflow')
    return [(0x52a12,bytes.fromhex('2280315c60')),
            (0x596fb,bytes.fromhex('2200315c8013')),
            (0x59754,bytes.fromhex('2200325c8006')),
            (0x5c3100,code),
            (0x5c3300,packet(0x4847,range(0x3de,0x3fe,4))),
            (0x5c3340,packet(0x49c4,(*range(0x258,0x27c,4),0,0,0))+b'\xff\x00'),
            (0x5c3400,prompt(image))]


def apply(image):
    candidate=age.funds.sycamore.h.join(image,image,edits(image))
    check(r.sha(candidate)==SHA,"Changed portrait trial")
    return candidate


def replay(root,base,image):
    age.replay(root,base,image,driver='sycamore_portrait.lua')


SHA='8409b957033b5966bf3060596891372cd81014f731df4c5047b584e2d33c67c0'


def _pixels(pair,name,actor,hp,lp,*,active):
    from PIL import Image,ImageChops
    a,b=[Image.open(p/(name+'.png')).convert('RGB') for p in pair]
    check(a.size==b.size==(512,448),'Unexpected profile dimensions')
    diff=ImageChops.difference(a,b)
    black=(8,8,8)
    if active:
        check(party.foreground(a,192,64,16,black)==party.foreground(b,176,64,16,black),
              'LP label shifted incorrectly')
        for value,right,left in ((hp,176,128),(lp,240,192)):
            width=len(str(value))
            original=party.foreground(a,right-16*width,64,16*width,black)
            expect={(x-4-6*(x//16),y) for x,y in original}
            check(expect and expect==party.foreground(b,left,64,48,black),'Changed portrait digit')
        diff.paste(0,(128,64,240,78))
    if diff.getbbox():
        age.grove.check_pose(a,b,diff,actor,name)
    check(not diff.getbbox(),f'Unexpected portrait change at {name} {diff.getbbox()}')


def verify(root,base,image):
    check(image==apply(base),'Wrong portrait trial')
    values=[]
    snapshots=shots=0
    for i,key in enumerate(age.ROUTES):
        pair=tuple(root/d/key for d in ('control','trial'))
        old,new=[(p/'prompt.tsv').read_text().splitlines() for p in pair]
        dt=[]
        check(len(old)==len(new)==6,'Truncated confirmation trace')
        for a,b in zip(old,new):
            x,y=a.split(),b.split()
            check(x[:2]+x[3:]==y[:2]+y[3:],'Changed prompt packet')
            dt.append(int(y[2])-int(x[2]))
        check(dt[:3]==[0,0,0] and dt[3] in (-30,-24,-18) and dt[4]==dt[5] and dt[4] in (-20,26),
              'Changed prompt timing')
        pair,slot,actor,frames=age.check_route(root,base,image,i,prompt_clocks=dt)
        age.funds._same(pair,'reader.tsv')
        p=(pair[0]/f'{frames[-1]}.party').read_bytes()
        hp,lp=struct.unpack_from('<HxxB',p,20)
        check(0<hp<1000 and hp==struct.unpack_from('<H',p,22)[0] and lp==p[25]==10,'Unexpected points')
        glyphs=party.tiles(base,hp)+party.tiles(base,lp)
        for f in frames:
            v,w=[(q/f'{f}.vram').read_bytes() for q in pair]
            check(len(v)==65536,'Missing VRAM')
            expected=bytearray(v)
            if f==frames[-1]:
                check(v[0x2580:0x29c0]==prompt(base),'Wrong prompt atlas')
                expected[0x27c0:0x2840]=glyphs
                struct.pack_into('<8H',expected,0x910e,0x21a6,0x227c,0x227e,0x2000,0x21a8,0x2280,0x2282,0x2000)
                for pos in (0x939a,0x93da):
                    struct.pack_into('<3H',expected,pos,0x2000,0x2000,0x2000)
            check(expected==w,f'Changed {key} video memory at {f}')
            snapshots+=1
        names=['stars','weapons','profile']
        if i<9:
            names+=['keyboard']
        if i==8:
            names+=['no','roster']
        if i==10:
            names=[v for _,v,_ in r.read_trace(pair[0]) if v not in ('sram','done')]
        for name in names:
            _pixels(pair,name,actor,hp,lp,active=name in ('profile','no'))
            shots+=1
        if i==0:
            for f in range(720,746):
                _pixels(pair,f'step{f}',actor,hp,lp,active=f>=731)
        values.append((hp,lp))
    age.verify_abc(root,base,image,ages_changed=False)
    return dict(hp_lp=values,shots=shots,snapshots=snapshots,transition=26)


def gallery(root):
    age.gallery(root,portrait=True)
