"""Butterfly directions, the eastern campaign and the party's last stand."""
from . import lunaria as base, recruits, town_choices as town, residents, batch, checkpoint, field_blocks
from .remaster import check

r=base.r
ROOT=r.WORK/'fairies'
h=bytes.fromhex
CASES={
    'refuse':(0x6a3,'1','12=0',None),
    'trick':(0x6a3,'0','12=0',None),
    'random':(0x6a4,'','12=0',None),
    'scarlet':(0x6a4,'','12=0',None),
    'path-yellow':(0x6ab,'','12=0 90=1 8a=6',1),
    'path-blue':(0x6ab,'','12=0 90=1 8a=1',1),
    'path-green':(0x6ab,'','12=0 90=1 8a=3',1),
    'path-purple':(0x6ab,'','12=0 90=1 8a=2',1),
    'path-white':(0x6ab,'','12=0 90=1 8a=5',1),
    'thanks':(0x6ab,'','12=0 90=1 8a=4',1),
    'invite':(0x6ab,'1','12=4 d6=0',1),
    'mission':(0x9fd,'','',None),
    'huang':(0x9fe,'','',None),
    'zelnam':(0x9f3,'','a3=5',6),
    'pair':(0x9f3,'','a3=5 d7=0 d5=0',1),
    'ally':(0x9f3,'','a3=5',4),
    'plan':(0xa02,'','',1),
    'east':(0xa00,'','a4=0',1),
    'ready':(0xa23,'1','',1),
    'julian':(0xa28,'','30=a 32=0',1),
    'sarah':(0xa28,'','30=a 32=c',1),
    'ellen':(0xa62,'','30=0 31=c',1),
    'monika':(0xa62,'','30=0 36=c',1),
    'flurry':(0xa60,'','4f=a',1),
    'bune':(0xa6a,'','',None),
    'summit':(0x6c7,'1','de=2',1),
    'camp':(0x6c7,'1','de=1',1),
    'return':(0x6cb,'0','',1),
    'siege':(0xa00,'','48=a 8c=5 a4=2',1),
    'fortress':(0x69f,'','',None),
    'foothills':(0x6c5,'','',None),
    'robin':(0xa40,'','3e=a',1),
    'chaos':(0xa44,'','40=a',1),
    'fear':(0xa48,'','42=a',1),
    'magic':(0xa4c,'','44=a',1),
    'boston':(0xa5c,'','4d=a',1),
    'elephant':(0xa5e,'','4e=a',1),
    'sister':(0xa2b,'','',1),
    'wide':(0xa2d,'','',1),
    'luna':(0xa33,'','',1),
    'vanguard':(0x61c,'','',None),
}
LAST={'return':'163f','trick':'2a48','ready':'0b49','bune':'174e','zelnam':'115f','siege':'115f','ally':'115f','pair':'115f'}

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
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_LIMIT='5700')
    if key=='scarlet':
        extra['RS_TOWN_RED']='1'
    if key in LAST:
        extra['RS_TOWN_LAST']=LAST[key][:2]
        extra['RS_TOWN_NEXT']=LAST[key][2:]
    if party:
        extra['RS_TOWN_PARTY']=str(party)
    if key in ('wide','luna','sister'):
        from .chicory_assist import encoded
        extra['RS_TOWN_NAME']=encoded(2,{'luna':'Luna','wide':'WWWWWWWW','sister':'stock'}[key]).hex()
        extra['RS_TOWN_LEADER']='2'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)

INDEX="""
61C w34632
69F s41580
6A3 s41627 m41630 m41632 s41641 s41649
6A4 w41670
6A5 w41679
6A6 w41696
6A7 w41713
6A8 w41730
6A9 w41747
6AB w41773 w41805
6C5 w74315
6C7 m74351 m74355
6C8 m74373 m74375
6CB m74443 m74445
9F3 s30432 w30469 w30494 w30512 w30525 w30538 w30566 s30577 w30610 s30623
9F5 w30648 s30663
9FE w30878
9FF w30886 s30900 w30912 w30931 w30950 s30970
A00 s30996
A01 s31027 s31035 s31049 s31058 w31064 w31076
A02 w31087
A1F s44106
A23 m44537 m44539
A28 w44685
A29 w44692
A2A w44710
A2B w44719
A2C w44737
A2D w44745
A2E w44763
A2F w44770
A30 w44788
A31 w44797
A32 w44815
A33 w44824
A34 w44842
A35 w44851
A36 w44864
A38 w44879
A3A w44894
A3C w44909
A3E w44922
A40 w44939
A42 w44956
A44 w44973
A46 w44989
A48 w45006 w45009
A4A w45022
A4C w45037 w45041
A4E w45055
A50 w45072
A52 w45087
A54 w45102
A56 w45119
A58 w45136
A5A w45151
A5C w45166 w45171
A5E w45184
A60 w45202
A62 w45228
A63 w45235
A64 w45241 w45243
A66 w45249
A67 w45254
A68 w45264
A69 w45276
A6A s45291
A6B s45318
A6C s45343
A6D s45370
"""
SPECS={int(key,16):tuple((v[0],int(v[1:])) for v in parts)
       for key,*parts in map(str.split,INDEX.strip().splitlines())}
LINES={i:tuple(n for _,n in specs) for i,specs in SPECS.items()}
GLYPHS={**recruits.GLYPHS,0x23b5:'青',0x238a:'陰',0x23bb:'謀',0x2336:'旗',0x22a0:'叩',
        0x2332:'側',0x2372:'討',0x2387:'兆',0x23ff:'汗',0x23fe:'根'}
LIVE={LINES[i][0] for i in range(0xa29,0xa36,2)}


def prepare(i,code,runs):
    entries,forms=town.archive()
    if i in (0x6ab,0x9f3,0xa01):
        code,runs=recruits.prepare(i,code,runs)
    if 0x6a4<=i<=0x6a9 or i==0x6ab:
        parts,ending=town.split(entries[0x6aa],forms)
        check(parts==[b'',b''] and code[-1]==h('06aa'),'Butterfly ending')
        runs[-1].extend(ending[0])
        code[-1]=b''
    if i==0xa02:
        # The second Steam row holds only Japanese. The optional plural is
        # just 達 and English uses "you" for either case.
        check(code==[b'',h('0b74'),h('36a404352882')] and
              town.event_rebuild.encode(entries[0xb74],forms)==h('41f019f34500012e2e20b7'),'Plural')
        code.pop(1)
    if i==0xa44:
        check(code[1]==h('2b20'),'Pause before the verb')
        code.pop(1)
    if i in (0xa44,0xa02):
        runs[0].extend(runs.pop(1))
    if i in range(0xa29,0xa36,2):
        check(code[0]==h('3900'),'Last stand leader')
        code[0]=b''
        runs[0].insert(0,town.windows.Op(0,0x39,(0,)))
    return code,runs


def source(db,glyphs,line,ops):
    if line in (31087,44973):
        suffix=31099 if line==31087 else 44976
        rows=db.execute('select label,ja,en from messages where line in (?,?) order by line',(line,suffix)).fetchall()
        (label,ja,en),(label2,last,empty)=rows
        native=''.join(glyphs[x.code] for x in ops if x.glyph)
        check(label==label2 and not empty.strip('⏸ ') and
              residents.japanese(ja+last)==residents.japanese(native),'Joined text '+str(line))
        return dict(line=line,label=label,ja=ja+last,en=en)
    if line==30469:
        # Steam adds a full stop after the second clause.
        ja,=db.execute('select ja from messages where line=?',(line,)).fetchone()
        check('思ったのじゃ。' in ja,'Eastern punctuation')
        ops=list(ops)
        split=next(j for j,x in enumerate(ops) if x.glyph and glyphs[x.code]=='草')
        ops.insert(split,next(x for x in ops if x.glyph and glyphs[x.code]=='。'))
    if line==74351:
        place,=db.execute("select unity_en from slots where category='places' and slot=59").fetchone()
        check(place=="Buné's Lair",'Lair')
        return town.source_row(db,glyphs,line,ops,bindings={'*place $3B':(h('3b3b'),place)})
    bindings={'*member $00':(h('3900'),'@')} if line in LIVE else None
    return town.source_row(db,glyphs,line,ops,bindings=bindings)


def layout(row,mode,ops):
    n=row['line']
    if n==74355:
        row=dict(row,en=row['en'].rstrip('⏸'))
    if n in LIVE:
        return (b'',tuple(tuple(s.replace('WWWWWWWW','@') for s in page)
            for page in residents.pages(row['en'].replace('@','WWWWWWWW'),14,4)),b'\x2c')
    if n==44973:
        row['joins']=(h('2b2024'),)
        return b'',(('Chaos and sorrow',),('be gone!',)),b'\x2c'
    if n==31076:
        return b'',residents.pages(row['en'],14,4),residents.NEXT
    if n==31035:
        row=dict(row,en=row['en'].replace('Yuchun!?','Yuchun!?⏸'))
    if n==30538:
        row=dict(row,en=row['en'].replace('cause. But','cause.⏸But'))
    pre,pages,post=town.format_row(row,mode,ops)
    if n in (45009,45243,45041,45171):
        pre=b'\x24'
    if n==30878:
        post=b'\x24'
    return pre,pages,post


def groups(cart):
    result=town.read_groups(cart,base.SHA,SPECS,GLYPHS,layout,prepare=prepare,source=source)
    rows,_=result[0x6a3]
    pre=rows[3]['pre']
    check(pre.endswith(h('4e064f1b')) and rows[4]['pre'].startswith(h('2e1e52')),'Tea skip')
    span=len(town.compile_group(([rows[3]],b'.')).data)-len(pre)+2
    rows[3]['pre']=pre[:-3]+bytes([span])+pre[-2:]
    # The two consecutive speeches won't fit in 9F3's largest free span.
    # Call a helper for those speeches and resume before the next animation.
    entries,_=town.archive()
    check(entries[0xbf9].get('empty') and not any(
        0xbf9 in args for entry in entries for op,args,_ in entry.get('ops',[])
        if op in (-1,-2,0x30,0x32)),'Eastern helper in use')
    rows,_=result[0x9f3]
    middle=rows[5:7]
    check([row['line'] for row in middle]==[30538,30566],'Eastern split')
    rows[7]['pre']=middle[0]['pre']+h('0bf9')+rows[7]['pre']
    middle[0]['pre']=b''
    result[0xbf9]=middle,b''
    del rows[5:7]
    return result


def changes(cart):
    scripts={i:town.compile_group(g) for i,g in groups(cart).items()}
    check(r.sha(cart[0x436ff1:0x437217])=='bc5c26f3e94c6fd39b4d6a9f75d706c85f4fa3304922c6a491748a42aaf99646',
          'Huang predecessor')
    return field_blocks.edits(cart,scripts,bank='4F',replaces={0x9ff:h('f16f431772')})


def trial():
    return checkpoint.compose(base.read(),base.SHA,changes(base.read()))
