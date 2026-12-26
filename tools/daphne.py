"""Red target names in the Archfiend Palace on the controller journey to Gon."""
import re
import sqlite3
from contextlib import closing
from . import daphne_run as u
from .remaster import check

d,r=u.d,u.r
word,h,wait,transfer=d.word,d.h,d.wait,d.transfer
SPANS=(
 (0x6d5800,0x6d5b80,'2139745586e6759c881220d31211ca12ad8c466b10379bae241c4d0cbd1396e5'),
 (0x6d8100,0x6d8600,'8b8f944b47fa22e5cca44784aa5b1573d3504b6f561888b1ebfe8a7019418754'),
 (0x6d8700,0x6d8f00,'f0e2e369a8afbac77de5f90d04735fb394bad65bf92a1fd2cf167d7f3f5d762d'),
 (0x6dbe10,0x6dc200,'24c965164e41f397879dcd5a509c1ee44893c0f1bde9ec8cb040aa37a5f0fabf'))
PRIOR=(
 (0x618270,0x6182d0,'6993ec4df433aed2a73cc81953d4c1598621f54022443da1c8299ea444877c99'),
 (0x618d50,0x618dd0,'df1a06b1f6fe30507d1961ff5f57af7869596a3e4fe6ac5ddb8ce9bf7d8d1f73'),
 (0x6da000,0x6da100,'0e07959d73c291134d15e569e2c48a08d833cb6ceac74b09d8f02ca7e38eaef6'),
 (0x6da600,0x6da6f0,'4a02f89aa27ae3dd490d58f50e0bff683cd816afc8658af539832bd13814b11c'),
 (0x6d5000,0x6d5100,'6469a005833a37015ead5b2fc1f8f3278e0367a56a5f6c486d816123e7392e20'),
 (0x1890c0,0x1891a7,'29cf41ec9759e5e8251173a54b804fbf019ca90fd69d92dd8dcd55b30bc16d1a'))
SOURCES=((0xe00,'enemies',112,'かまいたち','Kamaitachi'),(0x1180,'enemies',224,'鬼火','Firespit'),
         (0x1500,'characters',16,'シャール','Charl'),(0x2c2a,'skills',113,'エイミング','Aim'))
EVENTS=((0xb3b,0xb44),(0xb44,0x57d))
TARGETS=tuple((2,ptr,0xfd,actor,0x105,width,event,8)
              for ptr,width,events in ((0xe00,5,EVENTS[0]),(0x1180,2,EVENTS[1]))
              for event in events for actor in (0x153d,0x154c))


def guard(b):
    for start,end,digest in (*SPANS,*PRIOR,*AIM_PRIOR,*RESTORE):
        check(r.sha(b[start:end])==digest,'Changed storage or caller '+hex(start))
    for pc in (0x6d507a,0x6d5a00,0x6d8a00,0x6d5900,0x6d5800,0x6d8880,0x6d8710,0x6d8114,
               0x6d8212,0x6871f8,0x6d8b40):
        check(pc.to_bytes(3,'little')not in b,'Existing pointer to '+hex(pc))
    stock=r.rom_bytes()
    for a,z,_ in SPANS:
        check(b[a:z]==b[a-4194304:z-4194304]==stock[a-4194304:z-4194304],'Changed mirror')
    spans=[(a,z)for a,z,_ in SPANS]+[(0x618dc3,0x618dcb)]
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x61\x6d]))',b,re.S):
        check(not any(a<=int.from_bytes(m[1],'little')<z for a,z in spans),'Existing direct access')
    for lo,bank,hi in d.a.f.event_direct.SLOT.iter_unpack(b[0x410000:0x413c00]):
        check(not any((bank<<16|lo)<z and a<(bank<<16)+(hi or 65536)for a,z in spans),'Existing event')
    check([m.start()for m in re.finditer(h('818d61'),b)]==[0x6da02a,0x6da634],'Other users of original fallback')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for offset,group,slot,ja,en in SOURCES:
            pc=0x3d0000+offset
            row=db.execute('select category,slot,decoded,archive_ja,archive_en,raw from slots where offset=?',(pc,)).fetchall()
            check(row==[(group,slot,ja,ja,en,b[pc:pc+(10 if group=='skills'else 8)])],'Different source '+en)


def firespit(compact=False):
    # The first trial added two tiles. The compact strip leaves the last tile blank.
    ink,edge=d.p.oc.c.points('Firespit')
    out=bytearray(256)
    width,anchor=(56,7)if compact else (64,8)
    for y in range(16):
        for x in range(width):
            px=(x-anchor,y)
            v=1 if px in ink else 3 if px in edge else 2*((x+y)&1)
            if x<6 or x>=width-6:
                v=3 if x in (0,5,width-6,width-1)else 1
            for bit in (0,1):
                out[128*(y//8)+16*(x//8)+2*(y%8)+bit]|=(v>>bit&1)<<(7-x%8)
    cap=d.p.d.upper(False)[256:]
    if compact:
        cap=cap[16:48]+bytes(16)+cap[64:]+bytes(16)
    return bytes(out)+cap


def two(a,b):
    # Four NOPs offset the second compare, two untaken branches and BRA.
    return h('c9')+word(a)+h('f007c9')+word(b)+h('d0008004eaeaeaea')


def red(index,lead,delay):
    code=bytearray(h('c9')+word((5,2)[index])+h('d000a54b29ff00c90800d000af1bd57e')+
                   two(*EVENTS[index])+h('a59e')+two(0x153d,0x154c))
    code+=h('80045c698d61')
    for i in (3,13,27,45):
        check(code[i]==0xd0,'Guard offset')
        code[i+1]=len(code)-4-i-2
    start=0x5800+256*index
    code+=h('a9')+word(start+127)+h('8304e220a96d8306')+h('e6aa')*(1+index)+h('e672e672a0')+word(lead)
    code+=h('88d0fd c220 a95084 8566 8574 aa e220 5cf5aafe')
    code=code.ljust(128,b'\x00')+h('08e664c23048da5a8b')
    pos=(0x8710,0x8880)[index]
    mask=firespit()if index else d.p.s.cedar.tiles('Kamaitachi',5)
    i=0
    parts=((0x8430,128),(0x8630,128),(0x8280,48),(0x8880,48))if index else((0x8430,176),(0x8630,176))
    for dest,n in parts:
        code+=transfer(pos+i,dest,n,0x6d)
        i+=n
    code+=wait(delay)+h('cad0fdab7afa68285c544bea')
    check(len(mask)==i and len(code)<=256,'Red title length')
    return [(0x6d0000+start,bytes(code)),(0x6d0000+pos,mask)]



HEADERS=tuple((1,0x1500,0xfd,0x154c,0x105,4,event,8)for event in (0xb3b,0xb44,0x57d))


def charl(image,delay):
    # The original common code has verified FD, a party slot outside
    # the original eight, length eight, and the origin at 0105.
    code=bytearray(h('c98000 d000 a59e c94c15 d000 a580 c90400 d000 af1bd57e '
                     'c93b0b f00c c9440b f009 c97d05 d000 8006 ebeb eaeaeaea e220'))
    # Match the native Y for a four-cell header on the remaining three glyphs.
    code+=image[0x6d5032:0x6d5054].replace(h('a90100'),h('a90f00'))
    code+=transfer(0x8a00,0x8430,144,0x6d)+transfer(0x8a90,0x8630,144,0x6d)
    code+=wait(delay)+h('cad0fd ab7afa68286b')
    for i in (3,10,17,36):
        check(code[i]==0xd0,'Header offset')
        distance=len(code)-i-2
        # The diagnostic aligned layer retains a known bad branch to
        # reproduce the missed recruit. corrected_edits redirects it.
        check(distance<=127 or (i==3 and distance==131 and delay==25254),'Charl exit out of reach')
        code[i+1]=distance
    code+=h('5c3f91d8')
    return [(0x6d5009,h('70')),(0x6d507a,h('4c005a')),(0x6d5a00,bytes(code)),
            (0x6d8a00,d.p.s.cedar.tiles('Charl',4))]

AIM_PRIOR=((0x19e503,0x19e51c,'69b4c350617f5f3cb8a56ba777a8647b659e220240966c0e56ab5d5534debe69'),
           (0x2a0f66,0x2a0f80,'9b74c88d2a92a830b1c4bbfc8a836c97abb42cc656312a21b4e2cdd63dce37bf'),
           (0x688600,0x688614,'d346412cac3b94710ee3de10a1c3740ae618b4797326c44a9b6614d04b0c985d'),
           (0x3fe140,0x3fe178,'fc0f350e912084462258a6e8562b683cb6309d23f1cd8ec8965d764145e1041e'))


def aim(image,delay):
    from . import fennel_rows as f
    # The two D9 paths keep their old times. Knee now takes the BEQ.
    # Every other miss executes one NOP before going to FF:E146.
    gate=h('c92a2c f00e c96028 f005 ea 5c46e1ff 5c3b906a 5c14816d')
    for p in range(0xd9e515,0xd9e51c):
        check(p.to_bytes(3,'little')not in image,'Existing Aim padding reference')
    code=bytearray()
    for dp,value in ((0xac,0xfd),(0x4b,10),(0x2a,1),(0x9e,0x154c),(0x7e,0x0604),(0x80,6)):
        code+=bytes([0xa5,dp])+(h('29ff00')if dp in (0xac,0x4b,0x2a) else b'')+h('c9')+word(value)+h('d000')
    code+=h('af1bd57e c93b0b f00c c9440b f009 c97d05 d000 8006 ebeb eaeaeaea')
    end=len(code)
    code+=h('8006a5aa5c46e1ff')
    for i in range(end):
        if code[i:i+2]==h('d000'):
            code[i+1]=end-i
    # Reuse the last four native glyphs, then replace only their strip.
    code+=wait(delay)+h('cad0fd e220 e6aa e67e e67e 22daaafe c67e c67e e664 c6aa c230 48 5a 8b')
    code+=transfer(0x8b40,0x8e30,160,0x6d)+transfer(0x8be0,0x9030,160,0x6d)
    code+=h('ab7a6883016828a6aa6b')
    return [(0x19e503,gate),(0x6d8114,bytes(code)),(0x6d8b40,f.mask('Aim',6,160))]


RESTORE=((0x686b00,0x686d00,'0365012a53b121cd811cd73d24ff74e7ea5593a5bfb73f2158d9819037af7103'),
         (0x6871f8,0x6872be,'edd56fc9c33c27f76f55e8f971a31d566fa9880a4727d13fbf4d983530edff97'))


def restore(image,delay):
    # The previous reader masked off bit 15 of every entry. Store those
    # same offsets directly and use the sign bit only for low byte 2A.
    check([m.start()for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x68))',image,re.S)
           if 0x686b00<=int.from_bytes(m[1],'little')<0x686d00]==[0x687208]and
          image.count(h('006b68'))==1 and image[0x6871f8:0x6871fc]==bytes(4),'Other index reader')
    table=image[0x686b00:0x686d00]
    check(table[0x54:0x56]==bytes(2),'Aim already mapped')
    edits=[(0x686b00+i,bytes([table[i]&127]))for i in range(1,512,2)if table[i]&128]
    code=aim(image,delay)[1][1]
    native=h('68285cdaaafe')
    gate=h('faa5aac92a2cf006')+native
    code=gate+code.replace(h('a5aa5c46e1ff'),native)
    return [*edits,(0x686b54,h('0080')),(0x6871f8,h('5c12826d')),
            (0x68720e,h('30e8 aa 30e5 ad1bd5')),(0x6d8212,code)]

PARAMS=(300,46018,400,42558,25030,58786,58260)


def targets(params):
    return [(0x618d5a,h('e08011f068')+d.p.s.padding(128)),(0x618d7c,h('e0000ef0428900004c698d')),
            (0x618dc3,h('5c00586d5c00596d')),(0x6da02a,h('69')),(0x6da634,h('69')),
            *red(0,*params[:2]),*red(1,*params[2:4])]


def edits(image,params=PARAMS):
    guard(image)
    rows=sorted(targets(params)+(charl(image,params[4])if len(params)>4 else [])+(aim(image,params[5])if len(params)>5 else [])+(restore(image,params[6])if len(params)>6 else []))
    end=0
    for pc,data in rows:
        check(pc>=end and any(a<=pc and pc+len(data)<=z for a,z,_ in (*SPANS,*PRIOR,*AIM_PRIOR,*RESTORE)),'Panel collision')
        end=pc+len(data)
    return rows


def apply(image,params=PARAMS):
    return d.p.d.yew.join(image,image,edits(image,params))

# Move 224 clocks between the two successive command transfers. Their
# combined budget is unchanged. Keep the first Dogrose trial reproducible.
ALIGNED=(*PARAMS[:4],PARAMS[4]+224,PARAMS[5]-224,PARAMS[6])


def aligned(image):
    """Rejected timing study. Use compact for the guarded overlay."""
    return apply(image,ALIGNED)


def corrected_edits(image):
    """Keep all ports except the overlong relative branch unchanged."""
    result=dict(edits(image,ALIGNED))
    start=0x6d5a00
    code=bytearray(result[start])
    check(code[:5]==h('c98000d083')and code[-4:]==h('5c3f91d8'),'Different branch or fallback')
    # The first BNE needs its own copy of the original JML in padding,
    # since the adjusted loop now puts the trailing JML 131 bytes away.
    landing=0x6d59f0
    check(landing.to_bytes(3,'little')not in image,'Existing charl exit')
    result[landing]=bytes(code[-4:])
    for i in (3,10,17,36):
        target=landing if i==3 else start+len(code)-4
        delta=target-start-i-2
        check(-128<=delta<128 and code[i]==0xd0,'Charl branch out of reach')
        code[i+1]=delta&255
    result[start]=bytes(code)
    ordered=sorted(result.items())
    check(all(off+len(buf)<=end for (off,buf),(end,_)in zip(ordered,ordered[1:])),'Reader overlap')
    return ordered


def corrected(image):
    return d.p.d.yew.join(image,image,corrected_edits(image))

def compact_edits(image):
    data=dict(corrected_edits(image))
    check(data[0x6d8880]==firespit(),'Unexpected target')
    data[0x6d8880]=firespit(True)
    return sorted(data.items())


def compact(image):
    return d.p.d.yew.join(image,image,compact_edits(image))
