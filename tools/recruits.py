"""Companions, palace invitations, trials and the approach to Huang."""
from . import feverfew as base, voyages, town_choices as town, field_blocks, checkpoint, residents, batch
from .remaster import check

r=base.r
ROOT=r.WORK/'recruits'
INDEX="""
058 s75184
059 w75190
05A s75214 m75232 m75234
06C w75975
06D s76005 m76014 m76016 s76028 m76036 m76038
089 s53251 m53260 m53262
08A w53279 m53296 m53298
08B s53316 m53330 m53332
090 m53510 m53512
091 s53531
092 w70891 m70900 m70902 s70909
093 w70914
094 w70933
095 w70943 m70963 m70965
0AD s69976 s69980
0B3 s70084 s70091 s70096 s70101
0B4 s70117 m70123 m70125 s70147 m70158 m70160
0BB s41268 m41274 m41276
0BC s41302 s41304
0CB m28810 m28812
0CD w28858 w28869
0CE s28903 s28908
0E8 s29925
0F3 s30174 m30193 m30195
41A m50991 m50993
41D w51072 m51084 m51086
41E s51104
42A w51725 m51738 m51740
4E5 w46192
4E7 m46268 m46270 s46277
5BB w82080
6AC m41832 m41834 s41842
76D m14989 m14991
8C0 w17389
979 w68553 w68561 m68572 m68574 m68576 w68585
97A s68628
97B w68648 w68660
97C w68678
98A s68870 m68879 m68881 s68890 w68916
9F1 s30351 w30376 w30391
9FD w30807 s30818 w30825 w30836 s30862 w30869
A03 w31157
A04 w31172 m31180 m31191 m31193 w31203 m31214 m31216 s31224
A05 m31240
A0E s31368
A0F s31376
"""
SPECS={int(key,16):tuple((v[0],int(v[1:])) for v in parts)
       for key,*parts in map(str.split,INDEX.strip().splitlines())}
LINES={i:tuple(n for _,n in specs) for i,specs in SPECS.items()}
GLYPHS={**voyages.GLYPHS,0x22c4:'試',0x2243:'選',0x2381:'築',0x22e3:'印',0x2359:'扉',
        0x23b3:'測',0x2269:'望',0x2384:'志',0x21de:'告',0x2371:'牢',0x23a5:'墓',0x21c7:'弱',
        0x2225:'混',0x235b:'洋',0x22eb:'研',0x22ec:'究'}
BLADE=(70891,70933,70943)
LIVE=(51072,51725)
h=bytes.fromhex


def prepare(i,code,runs):
    if i==0xce:
        check(code==[h('4d34f501'),b''] and [o.code for o in runs[0][:2]]==[0x6e,0x60],
              'Westward condition')
        return [code[0]+h('4e00'),b'.',b''],[runs[0][2:],runs[0]]
    if i==0xbc:
        # The two English lines already include the common Japanese ending.
        # Inline the pure two-way prefix so no other caller of BD is disturbed.
        entries,forms=town.archive()
        helper=entries[0xbd]
        parts,heads=town.split(helper,forms)
        check(parts==[h('34d6024e05'),b'.',b''] and code==[h('4d00bd'),b''],'Boston prefix')
        check(b''.join(op.encode() for op in runs[0])==h('daaecbe5d96620c28163246f60527269c2e7')
              and town.event_rebuild.encode(helper,forms)==h('34d6024e057b605c722e7253e520fb'),
              'Boston ending')
        return [b'\x4d'+parts[0],parts[1],b''],heads
    for j in reversed(range(len(runs))):
        run=runs[j]
        if all(op.code in (36,44) for op in run):
            raw=b''.join(op.encode() for op in run)
            check(raw in (b'\x2c',b'\x2c\x24'),'Unexpected isolated break')
            code[j]+= (residents.NEXT if raw.endswith(b'\x24') else raw)+code.pop(j+1)
            runs.pop(j)
    if i in (0x41d,0x42a,0x92,0x94,0x95):
        actor=i in (0x41d,0x42a)
        tag=h('3900') if actor else h('3a00')
        check(code[0].endswith(tag if actor else h('40001b3a00')),'Wrong substitution')
        code[0]=code[0][:-2]
        runs[0].insert(0,town.windows.Op(0,tag[0],(0,)))
    return code,runs


def source(db,glyphs,line,ops):
    bindings={}
    if line in LIVE:
        bindings={'*member $00':(h('3900'),'@')}
    if line in BLADE:
        at,data,name=db.execute("select offset,raw,unity_en from slots where category='items' and slot=27").fetchone()
        check(r.rom_bytes()[at:at+8]==data and name=='Everfrost Blade','Flurry item')
        bindings={'*item $00':(h('3a00'),name)}
    return town.source_row(db,glyphs,line,ops,bindings=bindings)


def layout(row,mode,ops):
    n=row['line']
    if n==51072:
        return b'',(("@, why don't you let","your hair grow out again?",
                      "Your current style is fine, of course,","but longer hair best suits you."),),b'\x2c'
    if n==31157:
        # Keep the original three beats visible together, including the signature.
        row['joins']=(b'\x2c\x24',b'\x2c\x24')
        return b'',(('To Yang Fan,',),('An Abyss Gate has opened in the','castle. Tsao Gao must be stopped.'),
                    ('-Yang Yuchun, Chief Commander',)),b'\x2c'
    if n in LIVE:
        text=row['en'].replace('@','WWWWWWWW')
        pages=residents.pages(text,14,4)
        return b'',tuple(tuple(s.replace('WWWWWWWW','@') for s in p) for p in pages),b'\x2c'
    if n in (70091,70096):
        check([x.code for x in ops[-2:]]==[44,36],'Unexpected trial pause')
        return b'',residents.pages(row['en'],9,3),residents.NEXT
    if n==68916:
        check('in Loanne.\nAunus' in row['en'],'Missing gate boundary')
        row=dict(row,en=row['en'].replace('in Loanne.','in Loanne.⏸'))
    pre,pages,post=town.format_row(row,mode,ops)
    if n in (69980,68660):
        pre=residents.NEXT
    if n==30825:
        pre=h('4f40')
    if n==30869:
        post=residents.NEXT
    return pre,pages,post


def read(cart,specs):
    return town.read_groups(cart,base.SHA,specs,GLYPHS,layout,prepare=prepare,source=source)


def groups(cart):
    result=read(cart,SPECS)
    for i in (0xbc,0xce):
        rows,_=result[i]
        span=len(town.compile_group(([rows[0]],b'.')).data)-len(rows[0]['pre'])
        rows[0]['pre']=rows[0]['pre'][:-1]+bytes([span])
    return result


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()},bank='4F')


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


CASES={
    'katarina':(0x41b,'1','a7=0',6),
    'wide':(0x41b,'1','a7=0',6),
    'ellen':(0x42a,'1','35=0 36=0 37=0',1),
    'luna':(0x42a,'1','35=0 36=0 37=0',1),
    'paul':(0x08a,'1','ae=0 d2=1',1),
    'again':(0x08a,'0','ae=2 d2=1',1),
    'flurry':(0x92,'1','4f=0 d6=8',1),
    'blade':(0x92,'','4f=0 d6=8',6),
    'ice':(0x95,'1','d6=8',1),
    'boston':(0xbb,'1','d6=2',1),
    'first':(0xbb,'','d6=0',6),
    'second':(0xbb,'','d6=2',6),
    'lance':(0x979,'1','8c=1 f3=0',None),
    'accept':(0x979,'0','8c=1 f3=0',None),
    'door':(0x979,'','8c=0 f3=1',None),
    'sultan':(0x6c,'1','db=0',None),
    'elevator':(0x059,'1','3a=0 ce=0 d3=4',1),
    'guard':(0xa04,'2','d5=8',1),
    'strategy':(0xa04,'0','d5=8',1),
    'history':(0x9fd,'','',None),
    'full':(0xa04,'1','d5=8',6),
    'yan':(0xa04,'1 1','d5=8',1),
    'letter':(0xa03,'','',None),
    'gates':(0x98a,'0','',None),
    'royalty':(0xb3,'','d9=1',None),
    'trial':(0xb4,'1','',None),
    'minstrel':(0x8c0,'','d5=2',1),
    'return':(0x0cb,'1','a3=1 48=0 f5=1',1),
    'link':(0x0cb,'1','a3=1 48=0 f5=0',1),
    'nefte':(0x0cb,'','a3=0 cc=2',1),
    'leave':(0x41b,'0','a7=0',6),
    'hunter':(0xad,'','d9=1',None),
    'proof':(0x06d,'0 1','',None),
    'artifacts':(0x5bb,'','84=0',None),
    'east':(0x0cb,'','a3=0 cc=0',1),
    'khalid':(0x089,'1','',1),
    'grail':(0x4e7,'1','d3=1',1),
    'boy':(0x90,'0','',6),
    'mikhail':(0x41a,'0','d0=2',6),
}


def name(key):
    from .chicory_assist import encoded
    actor,spelling={'katarina':(7,'stock'),'wide':(7,'WWWWWWWW'),'leave':(7,'Luna'),
                    'ellen':(1,'stock'),'luna':(1,'Luna')}[key]
    return encoded(actor,spelling)


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,party=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_LIMIT='5200')
    if key in ('door','history'):
        extra['RS_TOWN_LAST']='43' if key=='door' else '32'
    if party:
        extra['RS_TOWN_PARTY']=str(party)
    if key in ('katarina','wide','ellen','luna','leave'):
        extra['RS_TOWN_NAME']=name(key).hex()
        extra['RS_TOWN_LEADER']='7' if i==0x41b else '1'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)
