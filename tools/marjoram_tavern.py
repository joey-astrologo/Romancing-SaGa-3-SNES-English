"""Cold Khalid opening and Japanese source alignment for event 847."""
from contextlib import closing
from itertools import groupby
from pathlib import Path
import ctypes
import json
import sqlite3
import sys
from unittest.mock import patch
from . import fennel as f, juniper_forest, yew_loanne, throne_hair, windows
from .remaster import check

r=f.r
ROOT=r.WORK/'marjoram-tavern'
STOCK,END=0x3c1564,0x3c1836
OLD,LIMIT=0x4269a2,0x426cee


def capture(folder,image,points=(3700,),keys=()):
    throne_hair._capture(folder,image,r.sha(image),json.dumps(points),json.dumps(keys),module='tools.marjoram_tavern')


def worker(digest,points,keys):
    core=juniper_forest.field.core
    lib=yew_loanne.library()
    frames={t:f't{t}'for t in json.loads(points)}
    tape={t:k for a,b,k in json.loads(keys)for t in range(a,b)}
    path=Path.cwd()/'test.sfc'
    check(r.sha(path.read_bytes())==digest,'Wrong 847 image')
    def press(frame,_):
        t=frame-1
        button=tape.get(t,juniper_forest.inputs(frame,'khalid','wait'))
        if t>=900:
            ram=ctypes.string_at(lib.retro_get_memory_data(2),131072)
            def num(p,n=2):
                return int.from_bytes(ram[p:p+n],'little')
            print(t,f'{num(0xd51b):03X}',f'{num(0x78,3):06X}',f'{num(0x7b):04X}',num(0x77,1),
                  f'{num(0xd51d,3):06X}',ram[0xd56d:0xd575].hex(),num(0xf000,1),num(0x914),button,
                  ram[0xf300:0xf308].hex(),r.sha(ram[0xf000:0xf500]),f'{num(0xd0a7):03X}',num(0xd9aa),
                  num(0xd9ac),ram[0x76],num(0xf30a,4),num(0xf31a),
                  r.sha(ram[0xf000:0xf30a]+ram[0xf30e:0xf500]),r.sha(ram),file=log)
        return button
    with open('field.tsv','w')as log,patch.object(core,'button',press),patch.dict(core.NATURAL,{'khalid':frames}):
        core.run(r.CORES/'snes9x_libretro.dylib',path,r.fills()['FF'],'khalid')


if __name__=='__main__':
    worker(*sys.argv[1:])


LINES=(59306,59313,59332,59339,59352,59384,59386,59392,59399,59405,59412,
       59418,59420,59425,59430,59437,59445,59454,59460,59470,59476,59488,59502,
       59512,59526,59534,59541,59545)
OLD_LINES=(59399,59412,59425,59430,59437,59526)
PICS=((1019,),(1049,1109,1169),(1199,1229),(1259,1289),(1349,),
      (1750,),(1820,),(1900,),(1980,),(2090,),(2140,),(2200,),(2250,),(2320,),
      (2390,),(2530,),(2695,),(2729,),(2759,2789),(2819,),(2849,2879,),(2939,),
      (2969,3029),(3059,3089),(3119,),(3230,),(3315,),(3352,))
TICKS=tuple(t for v in PICS for t in v)+(3530,3700)

CROSS={'へ':(14738,0x3bfd7e),'暮':(65624,0x3b68bb),'越':(29059,0x3a3b35),
       '誉':(61746,0x3c2ecb),'優':(57745,0x3bcb3f)}
PLACES={0x24:('ナジュ砂漠','Naj Desert'),0x4e:('アクバー峠','Akbar Pass'),3:('リブロフ','Ryblov')}
LOCAL={'へ':'9e','暮':'23ab','越':'2296','誉':'23c5','優':'22e6'}


def source(image):
    """Pair *every* speech op, including short fragments and control-only names."""
    stock=r.rom_bytes()
    check(image[STOCK:END]==stock[STOCK:END] and r.sha(image[STOCK:END])==
          '7612c0fdd8e9aad49c55474c17d88b41b9ee6180a44a6fd2e3fc057fbf7bf33c','Unexpected stock 847')
    check(r.sha(image[OLD:LIMIT])=='38dcee216ae606cc0413aeb459d2edb9d054036fc61bbd29d9154333fa7ad2f5',
          'Unexpected prior English 847')
    ops=windows.decode(stock,STOCK,END)
    spans=[]
    for speech,group in groupby(ops.values(),key=lambda op:op.speech):
        if speech:
            items=list(group)
            start=items[0].pc
            # Two adjacent Steam records share a text run after 59502.
            if start==0x3c1798:
                spans.append((start,0x3c17c1))
                start=0x3c17c1
            spans.append((start,items[-1].end))
    sfc=f.t.k.tav.sfc
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
        glyphs.update({k:bytes.fromhex(v)for k,v in LOCAL.items()})
        for symbol,(line,at)in CROSS.items():
            ja=db.execute('select ja_cells from messages where line=?',(line,)).fetchone()[0]
            tokens=sfc.symbols(json.loads(ja))
            i=tokens.index(symbol)
            proof=b''.join(sfc.control(c)or glyphs[c]for c in tokens[max(0,i-5):i+6])
            check(len(proof)>=7 and stock.count(proof)==1 and stock.startswith(proof,at),
                  'Missing independent kanji context '+str(line))
        rows=db.execute('select * from messages where line between 59306 and 59545 order by line').fetchall()
        check(tuple(v[0]for v in rows)==LINES and len(rows)==len(spans),'Missing 847 text')
        strings=set(db.execute('select * from strings'))
        for key in PLACES:
            glyphs[f'*place ${key:02X}']=bytes((0x3b,key))
        check(all(('places',k+1,*pair)in strings for k,pair in PLACES.items()),
              'Changed place name')
    records={}
    for row,(lo,hi)in zip(rows,spans):
        n=row[0]
        ja=sfc.symbols(json.loads(row[7]))
        raw=b''.join(sfc.control(token)or glyphs[token] for token in ja)
        if n in (59476,59488,59502):
            check(raw.startswith(b'\x24'),'Missing Steam break')
            raw=raw[1:]
        if n==59476:
            raw=raw.replace(b'\xe8\x24\x85',b'\xe8\x85')
        if n==59512:
            raw=b'\x24'+raw.replace(b'\x2c\x24',b'\x24\x2c')
        check(stock[lo:hi]==raw,f'Mismatch at {n}, {lo:06X}')
        text=''.join(c.split(';')[0]for c in json.loads(row[8])).strip()
        for place,(_,name)in PLACES.items():
            text=text.replace(f'*place ${place:02X}',name)
        text=text.replace('*NPCname $04','Khalid')
        records[n]=dict(start=lo,end=hi,english=text,ja=''.join(ja),status=row[9])
    return records

PAGES={
    59306:(('This is quite the','hearty brew.'),),
    59313:(('Thanks.','I make it myself.'),("You ain't from around",'these parts, are ya?'),
           ("Don't look much like a",'settler, neither.')),
    59332:(('Settler? Hardly.',"I'm just passing through."),),
    59339:(('Ah, the open road...','Sounds mighty fine.'),('Did you come here from','the Naj Desert?')),
    59352:(("It's been a lifetime since",'I last saw those sands.'),),
    59384:(('Milady!',),),59386:(('Princess!',),),59392:(('Where are you?',),),
    59399:(('Princess!',),),59405:(('Yoo-hoo.',),),59412:(('Milady!',),),
    59418:(('Seriously.',),),59420:(('Unless...',),),59425:(('PRINCESS!',),),
    59430:(('MILADY!',),),59437:(('Did something...','Did something happen to','her?'),),
    59445:(('Khalid!',),),59454:(("Princess, you're all right!",),),
    59460:(('Of course I am.',),('And how many times do I','have to tell you?'),
           ('Stop calling me princess,','El Noor.')),
    59470:(('But you ARE a princess...',),),
    59476:(('I knew you would','say that.'),('Do you really have to','leave tomorrow?')),
    59488:(('Yes, Milady.',),('I shall travel to','Akbar Pass and then','on to Ryblov.')),
    59502:(('Off to fight another','battle?'),('Many sing your praises.',),
           ('They tell of a warrior','who fights like a','turbulent wind.')),
    59512:(("But I've no use for",'such a man.'),('I prefer the one who','greets me with kindness','each day.')),
    59526:(('Princess...',),),
    59534:(('El Noor!',"I'm tired of saying it."),('Stop calling me princess!',)),
    59541:(('I know you know my name!',),),59545:(('Call me Fatima!',),),
}
RAW={'the Naj Desert?':(0x3b,0x24,'96d1b521ff222a',1),'Khalid!':(0x4a,4,'9ba9e5d9',0),
     'Akbar Pass and then':(0x3b,0x4e,'8289dae523c2',0),'on to Ryblov.':(0x3b,3,'a9dcac9d',1)}
SLOT=0x410000+5*0x847
START,STOP=0x53d700,0x53de80
a=f.palace.a
encode=f.palace.encode


def wording(records):
    check(list(records)==list(PAGES),'Incomplete 847 pages')
    check(r.sha(json.dumps(records,sort_keys=True).encode())==
          '4ed13e953282700f348901c88af7881c68f6b3f18e11199215a4475a95a0fc72','Changed Steam source')
    for n,pages in PAGES.items():
        text=records[n]['english'].replace('*newline',' ').strip().removesuffix('*pause')
        check([' '.join(s.split())for s in text.split('*pause')]==[' '.join(v)for v in pages],f'Changed wording {n}')
        for rows in pages:
            check(len(rows)<=3 and all(a.batch.width(v)<=(112 if n in (59384,59386,59399,59405,59412,59418,59420,
                  59425,59430)else 144) for v in rows),f'847 line overflow at {n}')


def event(base,*,manual=True,holds=None):
    import struct
    guard(base)
    if holds is None:
        holds=44 if manual else 12
    check(holds==(44 if manual else 12),'Wrong opening hold')
    records=source(base)
    wording(records)
    data=bytearray()
    marks,stops,timers=[],[],[]
    calls,starts={},{}
    table,masks=bytearray(),bytearray()
    def pc():
        return START+len(data)
    def block(v):
        marks.append(pc())
        data.extend(v)
    def line(text):
        blocks=encode(text)
        if text not in RAW:
            for v in blocks:
                block(v)
            return
        op,choice,h,first=RAW[text]
        raw=bytes.fromhex(h)
        tokens=list(f.t.k.tav.sfc.tokenize(raw))
        k=first+len(tokens)
        shape=a.name_window.default_masks(text,a.batch.FONT,max(k,len(blocks)))
        for v in blocks[:first]:
            block(v)
        data.extend([op,choice])
        calls[pc()]=text
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0xd600+len(masks),0xd56d+len(raw),raw[:2],raw[-2:]))
        for i,tok in enumerate(tokens,first):
            masks.extend(bytes((len(tok)-1)*64)+shape[i*64:(i+1)*64])
        for v in blocks[k:]:
            block(v)
    def name():
        i=len(data)
        data.extend([0x4f,0x5c,4,0,0])
        line('Khalid!')
        data.extend([0x4e,0])
        branch=len(data)
        data[i+3:i+5]=bytes([branch-i-5])*2
        for k in range((a.batch.width('WWWWWWWW!')+15)//16):
            block(bytes((0x50+k,0xff,0xfe,128+tuple(a.batch.FONT).index('!'))))
        data[branch-1]=len(data)-branch
    cursor=STOCK
    for n,parts in PAGES.items():
        entry=records[n]
        head=base[cursor:entry['start']]
        if n==59384:
            head=head.replace(bytes.fromhex('4f1b'),bytes.fromhex('4f1a'))
        if n==59418:
            head+=bytes.fromhex('4f1a')
        if n==59425:
            head+=bytes.fromhex('4f1b')
        if n==59534:
            head=head.replace(bytes.fromhex('2b10'),bytes((0x2b,holds)))
        if not manual and n in (59541,59545):
            head=bytes.fromhex('2b18')
        if manual and n in (59541,59545):
            check(head==bytes.fromhex('2b20'),'Unexpected closing hold')
            head=b''
        if n==59445:
            check(head.startswith(bytes.fromhex('2b20')),'Unexpected thought hold')
            head=b'\x2b\x1d'+head[2:]
        data.extend(head)
        starts[n]=pc()
        cursor=entry['end']
        for j,rows in enumerate(parts):
            for k,v in enumerate(rows):
                if j or k or n in (59386,59392,59420,59512):
                    prev=rows[k-1] if k else parts[j-1][-1]
                    if (not k and not j) or a.batch.width(prev)<=128:
                        data.append(0x24)
                if n==59445:
                    name()
                else:
                    line(v)
            if manual and n>=59534 or n<=59352 or 59454<=n<=59526:
                stops.append((n,j,pc()))
                data.append(0x2c)
            else:
                timers.append((n,j,pc()))
                if n==59534 and j==0:
                    data.extend(bytes.fromhex('2b10'))
    if manual:
        data.extend(bytes.fromhex('4e01502b0a'))
        cursor+=2
    data.extend(base[cursor:END])
    limit=pc()
    check(limit<STOP and len(table)==40 and len(masks)==21*64,'847 storage overflow')
    code=base[0x67a380:0x67a3fc]
    check(r.sha(code)=='80222766ccf13ca6d53dd60d0fd34f0758e877cc18ee5f7bf9387b25f4043cbc','Wrong name hook')
    code=code.replace(b'\xc9\x42\x08',b'\xc9\x47\x08')
    for v in (0,2,16,18,20,22,24):
        code=code.replace(bytes((v,0xa5,0x67)),bytes((v+0x80,0xd5,0x67)))
    bitmap=bytearray(0x420)
    for pos in marks:
        i,j=divmod(pos-0x53c300,8)
        bitmap[i]|=1<<j
    edits=[(SLOT,a.event_direct.SLOT.pack(START&65535,0x53,limit&65535)),(START,bytes(data)+bytes(1)),
           (0x67a206,b'\x08'),(0x67a508,struct.pack('<H',limit&65535)),(0x67a740,bytes(bitmap)),
           (0x67a3a9,bytes.fromhex('5c00d567')),(0x67d500,code),(0x67d580,struct.pack('<HH',limit&65535,40)),
           (0x67d590,bytes(table)),(0x67d600,bytes(masks))]
    return dict(events={0x847:(START,limit)},marks=marks,waits=stops,calls=calls,starts=starts,timers=timers,edits=edits)


def apply(image,**options):
    return f.d.t.b.q.a.join(image,image,event(image,**options)['edits'])


def rename(text):
    from . import juniper_names
    with patch.dict(juniper_names.HEROES,{'khalid':(3,4,4)}):
        keys,confirm=juniper_names.keys('khalid',text,creation_delete=True)
    delay=confirm-600
    actions=[(569,confirm-1,None),*((t-1,t+3,k)for t,k in keys.items() if 570<=t<confirm)]
    actions.extend((t-1,t+3,juniper_forest.field.core.START)for t in range(confirm,confirm+90,30))
    return actions,delay

MANUAL='17554fe1a3daef94574d9e57d795d44343619cb30fc25db9fa747c77cdf059c7'
TIMED='4aabc040fb301b98f77e6f0958b1bdea50c8ac2311fdd16ac840458e1a55af0c'
FOREST=(3700,4410,7000,9600,10600,12490,22300,25000,28600)
MANUAL_TAPS=(3240,3270,3300,3330)
SLOW_KEYS=tuple((t+120*j-1,t+120*j+119,None)for j,t in enumerate(MANUAL_TAPS))
SLOW_TICKS=tuple(t+120*(j+1)-1 for j,t in enumerate(MANUAL_TAPS))+(4180,)

PHASE_TAPS=(2732,2752,2778,2808,2830,2851,2876,2892,2930,2951,2974,3014,3038,3078,3120)
PHASE=((1228,1348,None),(2580,3126,None),*((t-1,t+3,8)for t in PHASE_TAPS))
ALIGNED=((1019,),(1049,1079,1109),(1139,),(1169,1199),(1349,),(1750,),(1820,),(1900,),(1980,),
         (2090,),(2140,),(2200,),(2250,),(2320,),(2390,),(2530,),(2695,),
         (2731,),(2751,2777,2807),(2829,),(2850,2875),(2891,2929),
         (2950,2973,3013),(3037,3077),(3119,),(3239,3269),(3299,),(3329,))
POINTS=tuple(t for v in ALIGNED for t in v)+(3530,3700)


def presses(image,offset=0):
    """Zero-based overrides, including silent releases, for the cold campaign."""
    if image[SLOT:SLOT+3]!=bytes.fromhex('00d753'):
        return {}
    return {t+offset:key for lo,hi,key in PHASE for t in range(lo,hi)}

AREAS={START:(STOP,'16f30078d87af0a489dc713e025c96358b43b9f9826436f76df4fa471d24506d'),
       0x67a740:(0x67ab60,'39349d366ccfeeea630ec629adbaf21e064065e22f1a132d8aeb3794a26e9606'),
       0x67d500:(0x67dc00,'3f12e56f71461864337a70b457217b35494f28c183eeeec7dc5da47f60b53740')}
REFS={0x2a745a:'fb187bde8fda0d65da7d28a4d9c5b63db7c68e10a46170fe9860543f5ed952f3',
      0x3c5221:'d22664c1bc874b2af2c3e814529126e867aa4408b1c88e29be8bd905e909631b',
      0x5abec2:'6cc97147d3fefb9a35a93760e4e4d386c025b28812ef08008113e9af2b56645e'}


def guard(base):
    import re
    stock=r.rom_bytes()
    check(base[SLOT:SLOT+5]==bytes.fromhex('a26942ee6c') and
          base[0x67a205:0x67a209]==bytes.fromhex('cf00a567') and
          base[0x67a508:0x67a50a]==bytes.fromhex('f2b9') and
          base[0x67a3a9:0x67a3ad]==bytes.fromhex('5c2a2154'),'Wrong 847 reader')
    for lo,(hi,digest)in AREAS.items():
        check(r.sha(base[lo:hi])==digest and base[lo:hi]==stock[lo-0x400000:hi-0x400000],
              'Occupied 847 allocation')
    for k in range(3072):
        start,bank,end=a.event_direct.SLOT.unpack_from(base,0x410000+5*k)
        check(all(bank<<16|start>=hi or bank<<16|end<lo for lo,(hi,_)in AREAS.items()),'Overlapping 847 event')
    for op,choice,h,_ in RAW.values():
        addr=0x3d1dc0+10*choice if op==0x3b else 0x3d1480+8*choice
        size=10 if op==0x3b else 8
        check(base[addr:addr+size]==bytes.fromhex(h).ljust(size,b'P'),'Different 847 name')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',base,re.S):
        pc=int.from_bytes(match[1],'little')
        if not any(lo<=pc<hi for lo,(hi,_)in AREAS.items()):
            continue
        # Pinned false positives inside two data runs, their mirrors, and a
        # 2bpp tile. Never accept a new operation or a changed surrounding run.
        point=match.start()
        record=point-0x400000 if point in (0x6a745a,0x7c5221) else point
        check(record in REFS and r.sha(base[point-14:point+18])==REFS[record],'Unexpected 847 reference')

PIXELS={'manual':'1e1c6ea09974ec97015e1ad8cfad67d08b63dd48a95199b5c0fe33834193ee6e',
        'slow':'ed03b6938559ae1dd6c9a1b5ab5b3ee9bd2e1ab29436c65b53a938b81bbba27e',
        'timed':'06ac847cce0dc5a0d2f13e5c8598e37bffa0974c971533fabdfc326c4677fd90',
        'WWWWWWWW':'feab1f46796d102c69579c79f25b47c69260978533cdd56228e874df24b19710',
        'Luna':'d532edceda32f1d6f6466c68fbcc92996782811520e2d79fd1f67913405b31fa',
        'I':'9fe12b22af3c5d791aebfbceb1c19c2dff6bd3a4dc9e48a6f54c96e380606fb7'}
ORIGINS=((16,15),(16,119),(16,135),(16,135),(16,15),(16,135),(16,135),(16,31),
         (40,71),(61,87),(32,87),(56,117),(16,79),(64,159),(112,47),(112,63),(16,135),
         (88,63),(80,135),(96,135),(48,39),(88,135),(88,151),(88,151),(48,55),(88,151),
         (88,151),(48,71),(48,39),(88,151),(88,167),(88,135),(88,151),(88,135),(48,39),
         (72,135),(72,151),(72,151),(72,167))
NAMES=('I','Luna','WWWWWWWW')
TIMES=(3189,3251,3313,3350,3700)


def mask(folder,tick,origin,text):
    from PIL import Image
    expected,w=a.name_window.latin.compose(text,a.batch.FONT)
    x,y=origin
    with Image.open(folder/f't{tick}.png')as im:
        check(im.size==(256,224),'Incorrect opening dimensions')
        tile=im.crop((x,y,x+w,y+16)).convert('RGB')
    actual={(i,j)for i in range(w)for j in range(16)if tile.getpixel((i,j))==(255,255,255)}
    check(actual==expected,'Different 847 ink at '+str(tick)+' / '+text)


def ink(path,*,timed=True,main='manual'):
    count=0
    pages=[v for row in PAGES.values()for v in row]
    check(len(pages)==len(ORIGINS)==len(POINTS)-2,'Uncovered 847 page')
    for t,rows,(x,y)in zip(POINTS if main=='manual' else AUTO_POINTS,pages,ORIGINS):
        for j,s in enumerate(rows):
            mask(path/main,t,(x,y+16*j),s)
            count+=1
    for name in NAMES:
        mask(path/name,2695+rename(name)[1],(96,135),name+'!')
    if main!='manual':
        return count
    for key,points in [('slow',SLOW_TICKS),('timed',TIMES)]:
        if key=="timed" and not timed:
            continue
        for t,rows,(x,y)in zip(points,pages[-4:],ORIGINS[-4:]):
            for j,s in enumerate(rows):
                mask(path/key,t,(x,y+16*j),s)
    return count


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    from html import escape
    path=root/'aligned'
    check(r.sha(b''.join((root/f'control/t{t}.png').read_bytes()for t in TICKS))==
          '82b9afd76c401a1ed6d3fb91239be5256dc78e3da6627708041311355befff40','Unexpected baseline')
    for key,digest in PIXELS.items():
        check(r.sha(b''.join(x.read_bytes()for x in sorted((path/key).glob('t*.png'))))==digest,'Changed '+key+' screens')
    count=ink(path)
    visible=fade(root)
    records=source(f.read())
    def shot(key,t,label):
        folder=root/key if key=='control' else path/key
        return pic(root,folder/f't{t}.png',f'{label} · {t:,}')
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Khalid’s memory · Steam and Super Famicom</title><style>{STYLE}</style>
<main><small>MARJORAM / EVENT 847 / PRIVATE TEST</small><h1>Khalid’s memory</h1>
<p>The innkeeper’s question brings back a memory of Fatima. The controller replay covers all 28 matching Steam entries. Fennel had six in English. The new trial adds the other 22 and checks {count} lines against the Bold font.</p>
<nav><a href="#pace">Closing scene</a><a href="#names">Player names</a><a href="#start">Full comparison</a></nav>
<h2 id="pace">Time to read Fatima’s last words</h2>
<p>Both versions use the same words. In A the closing lines advance automatically. The last line is complete for just {visible} frames (about 0.37 seconds) before the screen goes black. In B the native arrow waits for A on each of four pages. The test below holds each page for two extra seconds, including the last one.</p>
<p><strong>Recommendation — B.</strong> The pause makes “Call me Fatima!” readable. After Khalid says “Princess...” the silent beat before Fatima answers lasts about 1½ seconds in B, up from just over half a second in the Japanese scene. On the fast test both trials return to the tavern on tick 3,518.</p>
<p>B also matches the original party, field position, clock and random cursor through the forest battle and camp. A still shows a later timing difference in this test.</p>''']
    for old,slow in zip(TIMES[:4],SLOW_TICKS):
        html.append('<section>'+shot('timed',old,'A · Automatic')+shot('slow',slow,'B · Press the A button')+'</section>')
    html.append('<details><summary>See exactly when the final line appears and disappears in A</summary>')
    for t,u,title,caption in ((3335,3336,'Last incomplete frame','First complete frame'),
                              (3357,3358,'Last complete frame','First black frame')):
        html.append('<section>'+pic(root,root/f'fade/{t}/t{t}.png',f'{title} · {t}')+
                    pic(root,root/f'fade/{u}/t{u}.png',f'{caption} · {u}')+'</section>')
    html.append('</details>')
    html.append('<h2 id="names">Fatima calls the name entered on the keyboard</h2>')
    for name in NAMES:
        d=rename(name)[1]
        html.append('<section>'+shot(name,580+d,'Controller entry')+shot(name,2695+d,'Steam 59445')+'</section>')
    html.append('<h2 id="start">From the tavern to the memory and back</h2><p>Fennel appears on the left. The new trial with manual closing pages appears on the right. Some lines share a window or split across a different number of pauses. The pictures show the active speaker at the corresponding words.</p>')
    for n,left,right in zip(LINES,PICS,ALIGNED):
        text=' '.join(records[n]['english'].replace('*pause',' ').replace('*newline',' ').split())
        label='already English' if n in OLD_LINES else 'new'
        html.append(f'<h2>Steam {n} · {label}</h2><p>{escape(text)}</p>')
        if n in (59386,59420):
            html.append('<p>The second call takes its own row so the first stays visible.</p>')
        for i in range(max(len(left),len(right))):
            j=min(i,len(left)-1)
            html.append('<section>'+shot('control',left[j],'Fennel')+shot('manual',right[min(i,len(right)-1)],'Manual trial')+'</section>')
    html.append('<h2>Back to the tavern</h2><section>'+shot('control',3700,'Fennel')+shot('manual',3700,'Manual trial')+'</section></main></html>')
    out=root/'index.html'
    out.write_text(''.join(html))
    return out

ENDINGS={'manual':3518,'timed':3518,'slow':3997,'I':3788,'Luna':4447,'WWWWWWWW':4059}
TRACES={'manual':'9a45f45957053746878f765ee1bc0ab585be8ce6f2833ba0d56def6263253a97',
        'timed':'7fdd9d4f570e7c0c654e6745d6d4262ee3b913eb257240da1e6073986df94942',
        'slow':'88095a9f3704f12fa270b9f07b56e0775205ff6a7c7a9f696cbbc8fc1d45cde5',
        'I':'3384c424fbc165f0b9d2965307a8e8fabe7f56c556914bf6b3c4e9bdd54fd5c8',
        'Luna':'998f1ab0be6b9dd041c4b572b4369a6014340a8144216c9d5c1f0846108bd6ae',
        'WWWWWWWW':'8fc78d787db30daa0a48b77108ab7caf17fd1c9fd6dabeaf0f1221baa8892b16'}


def route(key):
    if key=='manual':
        return POINTS,PHASE
    if key=='timed':
        return TIMES,PHASE
    if key=='slow':
        return SLOW_TICKS,(*PHASE,*SLOW_KEYS)
    check(key in NAMES,'Unknown 847 route')
    intro,shift=rename(key)
    return (tuple(t+shift for t in (580,2695,2731,3329,3700)),
            (*intro,*((l+shift,h+shift,k)for l,h,k in PHASE)))


def replay(root,base,image,*,manual=True):
    """Serial fresh boots. A separate timed cartridge is only recorded in isolation."""
    capture(root/'control',base,TICKS)
    capture(root/'forest/control',base,FOREST)
    capture(root/'long',image,FOREST,PHASE)
    if not manual:
        for key in AUTO_KEYS:
            capture(root/'aligned'/key,image,*automatic_route(key))
        return
    if r.sha(image)==MANUAL:
        timed=apply(base,manual=False)
        for t in BOUNDARY:
            capture(root/'fade'/str(t),timed,(t,),PHASE)
    for key in TRACES:
        if key=='timed' and r.sha(image)!=MANUAL:
            continue
        capture(root/'aligned'/key,image if key!='timed' else apply(base,manual=False),*route(key))


def read(folder,digest,points,keys,pin=None):
    check((folder/'sha256.txt').read_text().strip()==digest,'Wrong 847 cartridge')
    meta=json.loads((folder/'core.json').read_text())
    check(meta['core']=='Snes9x' and meta['route']=='khalid' and meta['frames']==points[-1] and
          meta['captures']=={str(k):f't{k}'for k in points},'Incorrect 847 samples')
    check({x.name for x in folder.glob('*.png')}=={f't{t}.png'for t in points},'Missing 847 screens')
    data=(folder/'field.tsv').read_bytes()
    if pin:
        check(r.sha(data)==pin,'Unexpected 847 trace')
    tape={t:k for a,b,k in keys for t in range(a,b)}
    rows=[]
    for t,line in enumerate(data.decode().splitlines(),900):
        row=line.split()
        button=tape.get(t,juniper_forest.inputs(t+1,'khalid','wait'))
        check(len(row)==20 and int(row[0])==t and row[7]=='4' and row[9]==str(button),'Wrong 847 input or actor')
        rows.append(row)
    check(len(rows)==points[-1]-900,'Missing 847 frame')
    return rows


def live(rows,info,key,*,manual=True):
    from . import name_entry
    custom=key in NAMES
    name=name_entry.encode(key.ljust(8)).hex() if custom else '9ba9e5d950505050'
    text=[v for v in rows if v[1]=='847']
    check(all(v[10]==name for v in text),'847 name was changed')
    calls={p:s for p,s in info['calls'].items()if not custom or s!='Khalid!'}
    check([int(v[5],16)for v in text if v[2]=='7ED56D']==list(calls),'Unexpected name calls')
    for p,s in calls.items():
        raw=RAW[s][2]
        cursor=0x7ed56d
        start=next(k for k,v in enumerate(text)if v[2]=='7ED56D'and int(v[5],16)==p)
        for token in f.t.k.tav.sfc.tokenize(bytes.fromhex(raw)):
            v=text[start]
            check(int(v[2],16)==cursor and v[6].startswith(raw) and int(v[3],16)==0xd56d+len(raw)//2
                  and int(v[5],16)==p and v[4]=='1',
                  'Changed 847 substitution')
            cursor+=len(token)
            start+=1
        check(int(text[start][2],16)==cursor,'Unexpected last name glyph')
    wait=[(n,j,int(v[-1][0]))for n,j,pc in info['waits']
          for v in [[row for row in text if int(row[2],16)==pc]] if v]
    check(len(wait)==len(info['waits']),'Skipped 847 pause')
    if manual and key!='timed':
        shift=rename(key)[1] if custom else 0
        for j,(_,_,release)in enumerate(wait[-4:]):
            check(release==MANUAL_TAPS[j]+shift+((j+1)*120 if key=='slow' else 0),'Wrong closing input')
    end=4448 if key=='Luna' and not manual else ENDINGS[key]
    check(int(text[-1][0])+1==end and rows[end-900][1:3]==['84A','FCE400'],
          'Missing tavern transfer')
    return dict(reads=len(calls),pauses=len(wait),transfer=end)


def campaign(old,new):
    check(len(old)==len(new)==FOREST[-1]-900,'Short 847 forest proof')
    for t,(u,v)in enumerate(zip(old,new),900):
        # Compare the complete party area, event, map, position, RNG and timer.
        check(u[:2]+u[7:9]+u[10:19]==v[:2]+v[7:9]+v[10:19],'847 field changed at '+str(t))
        if t>=3518:
            check(u[2:5]+u[6:10]==v[2:5]+v[6:10],'847 exit changed at '+str(t))
            if t<3781:
                check((u[5],v[5])==('426C3E','53DC60'),'Wrong last Ryblov return address')
            else:
                check(u[5]==v[5],'Wrong downstream name caller')
    return len(old)


def verify(root,base,image,*,manual=True):
    """Require the manual 847 event. The caller verifies any other cartridge layers."""
    if not manual:
        return automatic(root,base,image)
    ref=f.read()
    check(base==ref,'Expected an unmodified Fennel reference')
    info=event(ref)
    standalone=r.sha(image)==MANUAL
    for k,v in info['edits']:
        if k==0x67a740:
            # A joined trial also uses the preceding region for 40D.
            k,v=0x67a8e0,v[0x1a0:]
        if k in (0x67a3a9,0x67a206,0x67d500) and not standalone:
            continue  # dispatch composition is guarded by the combined builder
        check(image[k:k+len(v)]==v,'Different 847 data')
    source_rows=read(root/'control',f.SHA,TICKS,(),
                     'aba0a877d362f8a2e42b064672517bd0e64a1a89a86a85b6abd090d967d61c93')
    old=read(root/'forest/control',f.SHA,FOREST,(),
             '55b0f35f5426277840338fa1e4a33f8ac736179e5993addb7a5a553320de4831')
    new=read(root/'long',r.sha(image),FOREST,PHASE,
             'f65a065fce6e2843625bf3182b302d5109d04c5d7e980345bb9d517f7bc6b0f9'if standalone else None)
    check(old[:len(source_rows)]==source_rows,'Control trace mismatch')
    total=campaign(old,new)
    for t in FOREST:
        check((root/f'forest/control/t{t}.png').read_bytes()==(root/f'long/t{t}.png').read_bytes(),
              'Later screen changed at '+str(t))
    cases={}
    for key in TRACES:
        if key=='timed' and not standalone:
            continue
        folder=root/'aligned'/key
        rows=read(folder,TIMED if key=='timed'else r.sha(image),*route(key),TRACES[key]if standalone else None)
        check(r.sha(b''.join(x.read_bytes()for x in sorted(folder.glob('t*.png'))))==PIXELS[key],
              'Changed 847 pictures '+key)
        if key=='manual':
            check(new[:len(rows)]==rows,'Manual campaign mismatch')
        cases[key]=live(rows,event(ref,manual=False)if key=='timed'else info,key)
    return dict(cases=cases,frames=total,ink=ink(root/'aligned',timed=standalone),later=len(FOREST))

AUTO_POINTS=POINTS[:-6]+TIMES
AUTO_KEYS=('automatic','idle',*NAMES)


def automatic_route(key):
    if key=='automatic':
        return AUTO_POINTS,PHASE
    if key=='idle':
        return TIMES,(*PHASE,(3130,3360,None))
    points,keys=route(key)
    d=rename(key)[1]
    return (*points[:3],3350+d,3700+d),keys


def automatic(root,base,image):
    """The SFC-timed alternative has no button waits at the farewell."""
    ref=f.read()
    info=event(ref,manual=False)
    check(base==ref,'Expected Fennel reference')
    for k,v in info['edits']:
        if k in (0x67a3a9,0x67a206,0x67d500) and r.sha(image)!=TIMED:
            continue
        if k==0x67a740:
            k,v=0x67a8e0,v[0x1a0:]
        check(image[k:k+len(v)]==v,'Unexpected automatic 847 data')
    old=read(root/'forest/control',f.SHA,FOREST,(),
             '55b0f35f5426277840338fa1e4a33f8ac736179e5993addb7a5a553320de4831')
    control=read(root/'control',f.SHA,TICKS,(),
                 'aba0a877d362f8a2e42b064672517bd0e64a1a89a86a85b6abd090d967d61c93')
    check(old[:len(control)]==control,'Unexpected control')
    new=read(root/'long',r.sha(image),FOREST,PHASE)
    frames=campaign(old,new)
    for t in FOREST:
        check((root/f'forest/control/t{t}.png').read_bytes()==(root/f'long/t{t}.png').read_bytes(),
              'Unexpected later image '+str(t))
    cases={}
    for key in AUTO_KEYS:
        folder=root/'aligned'/key
        rows=read(folder,r.sha(image),*automatic_route(key))
        if key=='automatic':
            check(new[:len(rows)]==rows,'Automatic campaign mismatch')
        cases[key]=live(rows,info,key if key in NAMES else 'timed',manual=False)
    check(all((root/f'aligned/automatic/t{t}.png').read_bytes()==
              (root/f'aligned/idle/t{t}.png').read_bytes()for t in TIMES),'A affected timed farewell')
    return dict(cases=cases,frames=frames,ink=ink(root/'aligned',timed=False,main='automatic'),later=len(FOREST))

BOUNDARY={3335:'38674d3669ca3526bd6ac24c8f08f15ef0656beb4efda07bda71eef0f08383b2',
          3336:'854e1bfbff15e867a62312816703f4c26da98d14530e7a7ec478933365b1527e',
          3357:'5288c93a5859d8116fca7062ee12f08b6d0c41f14e2fd0a116bbdb5aa97046b3',
          3358:'028dbb5f914c5785e3fcda302aad0d9f9591a5c943656b3ba3d8c3da8d0702b5'}


def fade(root):
    """Independently cold boot each edge so repeated frames are retained."""
    for t,h in BOUNDARY.items():
        folder=root/'fade'/str(t)
        check((folder/'sha256.txt').read_text().strip()==TIMED and
              r.sha((folder/f't{t}.png').read_bytes())==h,'Unexpected automatic fade boundary')
        if t in (3336,3357):
            mask(folder,t,(72,167),'Call me Fatima!')
    return 3357-3336+1
