"""Translate complete text runs while retaining the SFC event command stream."""
from contextlib import closing
from functools import lru_cache
import json
import re
import sqlite3

from . import (bellflower as base, residents, checkpoint, event_alignment, event_rebuild,
               field_blocks, sfc, windows, batch)
from .remaster import check

r = base.r
ROOT = r.WORK/'town-choices'
# Each row binds SFC runs in order, including alternate menus in child events.
# w = 14x4, s = 9x3, m = choice, b = baby, g = pier sign.
INDEX = """
002 s42322
007 w42362
009 b42380
00A g42386
00B w42404
00C w42418 m42435 m42437
00F s42483 w42497
013 s42592 s42598
014 s42611 w42616
015 s42631 m42637 m42639
03C s73582 m73588 m73590 m73592
03E s73623
04C w74677 w74684
04F w74720 w74731 m74743 m74745
051 s74775
052 s74784
054 m74811 m74813
055 s74839
056 s74849
06F s76100
070 s76116
076 s68240
077 s68250
078 s68261
07B w68296
07C s68313 m68318 m68320 m68322
07D m68334 m68336
07E s68349
09B s71191
09C s71198
09E w71212
09F w71228
0A8 s71435 m71438 m71440
0B7 s41186 m41192 m41194
0BE w41308
0C0 w41321
0E2 w29722
0E3 w29732
0F4 s30216 m30219 m30221 m30223
41B s51023 m51027 m51029
41C w51046
420 s51122 m51130 m51132 s51140
425 s51376 m51380 m51382 s51388
42D m51773 m51775
58C s80553 m80567 m80569 s80576
59C s80954 m80957 m80959 m80961
611 s78390 m78394 m78396
640 w56274
646 s56366 m56372 m56374 m56376
650 w56870
656 s56960 m56966 m56968
664 s57594 m57597 m57599 m57601 s57611
668 s57708
66B w57745
673 s57920
6AD s41855
6AE w41867
6AF w41877
6F6 s39839 m39842 m39844 m39846 w39855
97F s68701
996 w69243 m69256 m69258 s69267
998 w69293 m69306 m69308 s69315
99A w69345
99B w69354
99C w69362
9F6 s30680 m30695 m30697 m30699
9F7 m30712 m30714
9F8 s30724
9F9 m30740 m30742
9FA m30772 m30774 m30776
9FB s30789
A08 s31270 m31273 m31277 m31279
A0C m31349
"""
SPECS = {int(key,16):tuple((v[0],int(v[1:])) for v in parts)
         for key,*parts in map(str.split,INDEX.strip().splitlines())}
LINES = {i:tuple(n for _,n in specs) for i,specs in SPECS.items()}
GLYPHS = {0x230e:'←',0x2190:'徒',0x2347:'注',0x23e1:'丘',0x232f:'倉',0x2330:'庫',
          0x2313:'遅',0x225b:'侵',0x22e6:'優',0x22bb:'奥',0x239f:'敢',0x22d6:'頃'}
# These places and non-player characters have fixed names. Never substitute
# a protagonist, a party member slot or a character the player can rename.
NAMES = {'characters':{0x82:'Nina',0xfe:'Count',0x14:'Undine',0x84:'Volcano'},
         'places':{0:'Pidona',1:'Faros',8:'Loanne',13:'Mount Taftan',15:'Justerm',20:'Zweig',25:'Yarmouth',34:'Jungle',35:"World's End",55:'Archfiend Palace',60:'Matriarch Mausoleum',
                   26:'Vanguard',65:'Fire Fortress',76:'Ice Galaxy'}}
VAR = re.compile(r'\[\*(NPCname|place) \$([0-9a-fA-F]{2})\]')


def resolve(text):
    def name(m):
        return NAMES['characters' if m[1]=='NPCname' else 'places'][int(m[2],16)]
    result = VAR.sub(name,text)
    check('[' not in result and ']' not in result,'Variable field text')
    return result


@lru_cache(maxsize=1)
def archive():
    rom = r.rom_bytes()
    return event_rebuild.extract(rom,extended=True),event_rebuild.supplemental(rom)


def split(entry,forms):
    """Return exact intervening code, split only at instruction boundaries."""
    commands = [bytearray()]
    runs = []
    current = []
    for code,args,count in entry['ops']:
        op = windows.Op(0,code,tuple(args),count,extra_format=forms.get(code))
        if op.glyph or code in (0x24,0x2c,0x3b,0x4a):
            current.append(op)
        else:
            if current:
                runs.append(current)
                current = []
                commands.append(bytearray())
            commands[-1].extend(op.encode())
    if current:
        runs.append(current)
        commands.append(bytearray())
    return list(map(bytes,commands)),runs


def source_row(db,glyphs,line,ops,*,bindings=None):
    label,ja,en,cells = db.execute('select label,ja,en,ja_cells from messages where line=?',(line,)).fetchone()
    def token(s):
        if s.startswith('*'):
            if bindings and s in bindings:
                return '{'+bindings[s][0].hex()+'}'
            raw = event_alignment.literal(s)
            check(raw is not None,'Unsupported Steam directive')
            return '{'+raw.hex()+'}'
        return s
    steam = ''.join(token(c) for c in sfc.symbols(json.loads(cells)) if c not in sfc.CONTROL)
    native = ''.join(glyphs[op.code] if op.glyph else '{'+op.encode().hex()+'}'
                     for op in ops if op.code not in (0x24,0x2c))
    if line==42497:
        check(steam.endswith('‥‥') and native.endswith('・'),'Nina ending')
        steam = steam[:-2]+'・'
    if line==39045:
        # The SFC mentions a hidden room and the Steam English retains it.
        check(residents.japanese(steam)=='このあたりにもお宝があったかもしれないがよく覚えてない。'
              and 'hidden room' in en,'Treasure hint')
        steam='ここには隠し部屋があったと思うがよく覚えてない。'
    check(residents.japanese(native)==residents.japanese(steam)!='',f'Source {line} {native} / {steam}')
    check(all(m in VAR.findall(ja) for m in VAR.findall(en)),'Unexpected name '+str(line))
    if bindings:
        for key,(_,value) in bindings.items():
            check('['+key+']' in en and '['+key+']' in ja,'Missing binding')
            en=en.replace('['+key+']',value)
    return dict(line=line,label=label,ja=ja,en=resolve(en))


def format_row(row,mode,ops):
    n,en = row['line'],row['en']
    text = ' '.join(en.split())
    if mode=='m':
        check('⏸' not in text and batch.width(text)<=128,'Menu '+str(n))
        return b'',((text,),),b'\x24' if ops[-1].code==0x24 else b''
    if mode in 'bg':
        # The one-line balloon has six visible columns between its borders.
        width = 6 if mode=='b' else 9
        pad = round((16*width-batch.width(text))/(2*batch.width(' ')-2))
        return (b'' if mode=='b' else b'\x24'),((' '*pad+text,),),b''
    prefix = b''
    if ops[0].code==0x2c:
        prefix = residents.NEXT
    elif n==42598:
        # Nina’s second sentence only appears on one branch.
        prefix = residents.NEXT
    elif n==74684:
        prefix = b'\x4f\x40'
    suffix = b'\x2c' if ops[-1].code==0x2c else b''
    minimum = 1+sum(op.code==0x2c for op in ops)-(ops[0].code==0x2c)-bool(suffix)
    if n==68701:
        en = en.replace('of town lies','of town⏸lies')
    # Steam merges a Japanese beat in each of these replies. Restore it
    # at a clause or sentence boundary to keep the original input count.
    for line,cut in ((42497,'his eyes,'),(29732,'an ill portent.')):
        if n==line:
            check(en.count(cut)==1,'Missing phrase')
            en = en.replace(cut,cut+'⏸')
    pages = residents.pages(en,14 if mode=='w' else 9,4 if mode=='w' else 3,min_pages=minimum)
    return prefix,pages,suffix


def groups(cart):
    return read_groups(cart,base.SHA,SPECS,GLYPHS,format_row)


def read_groups(cart,parent,specs_by_event,readings,layout,*,prepare=None,source=source_row):
    check(r.sha(cart)==parent,'Town choices parent')
    rom = r.rom_bytes()
    entries,forms = archive()
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs = {int(k,16):c for k,c in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**readings}.items():
            check(glyphs.setdefault(k,c)==c,'Conflicting glyph')
        for category,names in NAMES.items():
            for slot,name in names.items():
                stored, = db.execute('select unity_en from slots where category=? and slot=?',(category,slot)).fetchone()
                check(stored==name,'Changed fixed name')
        result = {}
        for i,specs in specs_by_event.items():
            entry = entries[i]
            a = entry['start']
            native = event_rebuild.encode(entry,forms)
            check(cart[a:a+len(native)]==native==rom[a:a+len(native)],'Native event '+entry['id'])
            code,runs = split(entry,forms)
            if prepare:
                code,runs=prepare(i,code,runs)
            check(len(specs)==len(runs)==len(code)-1,'Run count '+entry['id'])
            rows = []
            for j,((mode,n),ops) in enumerate(zip(specs,runs)):
                row = source(db,glyphs,n,ops)
                check(mode!='m' or code[j].endswith(b'\x26'),'Menu context '+str(n))
                pre,pages,post = layout(row,mode,ops)
                rows.append(dict(row,mode=mode,pages=pages,pre=code[j]+pre,post=post,
                                 width={'w':14,'b':7}.get(mode,9),height={'w':4,'b':1,'m':1}.get(mode,3)))
            result[i] = rows,code[-1]
    return result


def compile_group(group):
    rows,tail = group
    script = field_blocks.Script()
    for row in rows:
        script.raw(row['pre'])
        for j,page in enumerate(row['pages']):
            if j:
                script.raw(row['joins'][j-1] if 'joins' in row else residents.NEXT)
            if 'cues' in row:
                check(len(row['pages'])==1 and 1<=len(page)<=row['height'],'Timed text must use one page')
                check(script.row(page[0],row['width'],cues=row['cues'])<row['width'],'Timed line overflow')
                if len(page)>1:
                    script.raw(b'\x24')
                    script.rows(page[1:],row['width'],row['height']-1)
            else:
                script.rows(page,row['width'],row['height'])
        script.raw(row['post'])
    script.raw(tail)
    return script


def changes(cart):
    return field_blocks.edits(cart,{i:compile_group(g) for i,g in groups(cart).items()})


def trial():
    return checkpoint.compose(base.read(),base.SHA,changes(base.read()))


# Initial event, zero-based choice, event flags set on entry (hexadecimal).
CASES = {
    'small':(0x008,0,'86=e'), 'large':(0x003,0,'86=e'),
    'pub':(0x07c,0,'80=8'), 'early':(0x07c,0,'80=1'),
    'snow':(0x0a8,1,''), 'escort':(0x41b,1,'a7=0'),
    'mayor':(0x00b,1,'86=0 d9=0'), 'offer':(0x420,0,''),
    'moses':(0x664,2,''), 'east':(0xa08,0,'00=4'), 'restricted':(0xa08,0,'00=0'),
    'nina':(0x00f,0,'ae=0 3c=1'), 'nefte':(0x0e3,0,'a3=1'),
    'deal':(0x995,1,'d9=0 bc=1 94=0'), 'entry':(0x04c,0,'34=b'),
    'cargo':(0x995,1,'d9=0 bc=2 94=0'), 'robes':(0x04f,1,'ce=8 34=1'),
    'paul':(0x00f,0,'ae=1 3c=a'), 'hill':(0x97f,0,''), 'mini':(0x6f6,2,''),
    'baby':(0x009,0,''), 'pier':(0x00a,0,''),
}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path = folder(cart,key)
    if path.exists():
        return
    i,pick,flags = CASES[key]
    _,_,lo,hi = list(sfc.event_ranges(r.rom_bytes()))[i]
    teak_trade.capture(path,cart,script='residents.lua',
        extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
                   RS_TOWN_PICK=str(pick),RS_TOWN_FLAGS=flags))
