"""Huang City, the palace rooftop and the party at the eastern gate."""
from . import peach as base,field_blocks,town_choices as town,residents,fairies,batch,checkpoint
from .remaster import check

r=base.r
ROOT=r.WORK/'huang'
h=bytes.fromhex
PARTIES={'default':(0,1,3,4,6,7),'other':(0,8,17,24,34,41),'room':(0,1,3,4,6)}
CASES={k:(0xa1a,'0' if len(p)==6 else '','39=0',len(p)) for k,p in PARTIES.items()}
for j in range(1,5):
    key=f'pick{j}'
    PARTIES[key]=PARTIES['default']
    CASES[key]=(0xa1a,str(j),'39=0',6)
PARTIES['entry']=PARTIES['pub']=PARTIES['other']
CASES.update(entry=(0xa17,'1','39=0 32=0',6),pub=(0xb2d,'5','39=0',6),diversion=(0xa10,'','',1),stop=(0xa12,'','39=0',1),tch=(0xa12,'','39=7',1),
             rooftop=(0xa14,'','39=0',1),rival=(0xa14,'','39=7',2),move=(0xa18,'','',1))
STOPS={'entry':'4101','diversion':'4800','move':'4101'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3100')
    extra['RS_TOWN_HUANG']='1'
    if key in PARTIES:
        extra['RS_TOWN_ROSTER']=''.join(f'{x:02x}{18 if 33<=x<=40 else 16 if x==41 else x:02x}'for x in PARTIES[key])
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


BANK='67'

LINES={0xa10:(31398,),0xa12:(31466,),0xa13:(31482,),0xa14:(31515,31527,31532),
       0xa15:(31555,),0xa16:(31568,31616),0xa1a:(31697,),0xa1c:(31777,)}


def prepare(i,code,runs):
    if i==0xa1a:
        prefix=h('2a36b0063c000d2525')
        check(len(runs)==6 and code[1].startswith(prefix),'Eastern gate menu')
        for j in range(1,6):
            check(code[j]==(prefix if j==1 else b'')+bytes([38,57,j])
                  and [x.code for x in runs[j]]==[36],'Gate slot')
        # B2E draws the same five slots at F319=6. It sets B0=6 and
        # EF00=F319 again. Leave the original choice and removal in A1A.
        check(code[0].startswith(h('410019f3')) and code[-1].startswith(h('312a2f')),'Gate pointer')
        return [code[0],prefix[:-1]+h('0b2e')+code[-1]],runs[:1]
    return code,runs


def source(db,glyphs,n,ops):
    if n==31697:
        import json
        for j in range(1,6):
            cells=db.execute('select ja_cells,en_cells from messages where line=?',(31709+2*j,)).fetchone()
            check(cells and all(json.loads(c)==[f'*member ${j:02}','*newline'] for c in cells),'Steam roster')
    return town.source_row(db,glyphs,n,ops)


def layout(row,mode,ops):
    n=row['line']
    if n==31398:
        text=('The soldiers of Xuan have','begun diversionary tactics!')
        return h('24'),(tuple(' '*round((208-batch.width(x))/8)+x for x in text),),b''
    if n==31616:
        return b'',((row['en'],),),h('4e01504e0150')
    if n==31777:
        return b'',((row['en'].strip('⏸'),),),h('2c')
    if mode=='b':
        return town.format_row(row,mode,ops)
    pages=residents.pages(row['en'],9,3)
    return b'',pages,residents.NEXT if n in (31515,31555) else h('2c')


def groups(cart):
    specs={i:[('w' if n==31398 else 'b' if n in (31466,31482,31777) else 's',n)for n in ids]
           for i,ids in LINES.items()}
    groups=town.read_groups(cart,base.SHA,specs,fairies.GLYPHS,layout,prepare=prepare,source=source)
    check(cart[0x447e8a:0x447f2f].endswith(town.compile_group(([groups[0xa16][0][-1]],groups[0xa16][1])).data),
          'Changed rooftop battle or timed reply')
    return groups


def reader(cart,edits):
    # Extend the shared member reader at depths three and four. The original
    # branch still handles the pub. Require both the caller's return site
    # and limit before joining the same B2E name renderer at 69:1054.
    from . import rosemary_pub_party
    for pc,data in rosemary_pub_party.masks():
        check(cart[pc:pc+len(data)]==data,'Changed name artwork or reader')
    check(cart[0x3cc636:0x3cc666]==h('36b006410019f325263901244500022e2e263902244500032e2e'
          '263903244500042e2e263904244500052e2e26390524') and
          not any(cart[0x410000+5*0xb2e:0x410005+5*0xb2e]),'Shared roster')
    pos,bank,end=field_blocks.event_direct.SLOT.unpack(dict((a,v)for a,_,v in edits)[0x410000+0xa1a*5])
    body,=[v for a,_,v in edits if a==bank*65536+pos]
    at=pos+body.index(h('0b2e312a2f'))+2
    check((bank,at,end)==(0x67,0x0884,0x08a4),'Update the caller bounds in huang_names.asm')
    code=rosemary_pub_party.name_entry.assemble('huang_names')
    start=0x691194
    check(code[0x1d:0x24]==h('c953d0034c1c10') and start+len(code)<=0x691200 and
          cart[start:0x691200]==r.rom_bytes()[0x291194:0x291200],'Occupied pub reader padding')
    return [(0x537a05,h('5c905bfa'),h('5c941169')),(0x691018,h('c953d034'),h('5cb11169')),
            (start,cart[start:start+len(code)],code)]


def changes(cart):
    edits=field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()},
                             bank=BANK,replaces={0xa16:h('8a7e442f7f')})
    return edits+reader(cart,edits)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
