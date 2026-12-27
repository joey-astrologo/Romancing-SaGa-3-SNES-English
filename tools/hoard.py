"""Shared item receipts, money chests and locked doors."""
from functools import lru_cache
from .story_images import PLUM as base
from . import checkpoint,field_blocks,field_voices as voices,batch,residents,town_choices as town
from .remaster import check

r=checkpoint.r
h=bytes.fromhex
ROOT=r.WORK/'hoard'
CASES={**{f'item{j}':(0x801,j,n,'') for j,n in enumerate((0xbf,0x56,0x10,0xc5,0x34,0x23,0xf5,0x4a))},
       'stack':(0x801,0,0x56,'1'),'full':(0x801,2,0x56,'full'),'plural':(0x801,7,0xc2,'full'),
       'cap':(0x801,3,0x56,'99'),'cap2':(0x801,6,0x23,'99'),
       'guard':(0xf8,2,0x5e,''),'guardfull':(0xf8,6,0x5e,'full'),
       'door':(0x451,1,0,''),'office':(0x451,5,0,''),
       'cave':(0x695,7,0,''),
       **{f'gold{n}':(0x802,j,n,'')for j,n in [(0,1),(3,25),(7,99),(6,100),(1,255),
            (2,256),(5,9999),(1,10000),(7,10239),(0,10240),(6,65535),(5,65536)]}}
STOPS={0xf8:'2a48',0x695:'2a47'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,role,reward,bag=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    flags=f'81=f 34=0 36=0 a9={role} {0x30+voices.ACTORS[role]:x}=c'
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK='0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY='1',RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0',
               RS_TOWN_HOARD=str(reward),RS_TOWN_LIMIT='3200')
    if bag=='full':
        extra['RS_TOWN_FULL']='1'
    elif bag:
        extra['RS_TOWN_COUNT']=bag
    if i in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[i][:2],RS_TOWN_NEXT=STOPS[i][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={0x801:15550,0x802:15612,0xb4e:16504,0xb4f:16548,0xb50:16602,0xb51:16660,
       0xb52:16718,0xb53:16725,0xb54:16731,0xb55:16739,0xb56:16811}
LINES={i:(n,16854) if i==0xb56 else (n,) for i,n in INDEX.items()}
START={0x801:h('4b0042010b560b554d28'),0x802:h('4b004f19474d28411003ef4510000b4f'),0xb4e:h('4b004f244d28'),
       0xb4f:h('411002ef4510000b514012274f28021213411013ef4510000b50'),0xb50:b'',
       0xb51:h('4012634f28011213411013ef4510000b52'),0xb52:h('3334cc0b533336cc0b54'),
       0xb53:b'',0xb54:b'',0xb55:h('4d28'),0xb56:h('4d28')}
TAIL={0xb55:h('177f'),0xb56:h('47')}
ITEMS=(0x801,0xb55,0xb56)
MONEY=tuple(range(0xb4f,0xb55))
BANKS={'56':ITEMS,'48':MONEY,'4A':(0x802,0xb4e)}
BIND={h('3a01'):'@',h('3eef01'):'^',h('3def01'):'^'}
MARKS={'@':h('fd80'),'#':h('fd81'),'%':h('fd82'),'^':h('fd')}


def source(cart):
    import sqlite3
    from contextlib import closing
    from . import fairies
    check(r.sha(cart)==base.SHA,'Treasure parent')
    entries,forms=town.archive()
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        def message(n):
            return db.execute('select ja,en from messages where line=?',(n,)).fetchone()
        for i,n in INDEX.items():
            e=entries[i]
            raw=town.event_rebuild.encode(e,forms)
            pre,tail=START[i],TAIL.get(i,b'')
            check(cart[e['start']:e['start']+len(raw)]==raw and raw.startswith(pre) and raw.endswith(tail),'Chest source')
            ops=[op for op in voices.decode(e['ops'],forms) if len(pre)<=op.pc<len(raw)-len(tail)]
            check(ops[0].pc==len(pre) and ops[-1].end==len(raw)-len(tail),'Chest boundaries')
            ja,en=message(n)
            if n==16811:
                pause,extra=message(16854)
                check(pause=='⏸','Split receipt')
                en+=extra
            if n==16548:
                en='[*julian]'+en
            if n==15612:
                en=en.replace("!There","! There").replace("!That","! That")
            def bind(t):
                key='[*longNumber #EF01]' if i in MONEY[:2] else '[*shortNumber #EF01]'
                return (t.replace('[*ART $01][*item $01]','#').replace('[*upperART $01][*item $01]','%')
                        .replace('[*item $01]','@').replace(key,'^'))
            ja,en=map(bind,(ja,en))
            if i in MONEY[-3:]:
                native=''.join(glyphs[x.code] if x.glyph else BIND[x.encode()] for x in ops if x.code!=36)
                check(residents.japanese(native)==residents.japanese(ja),'Small reward source')
                rows=[(range(8),ja,en)]
            else:
                rows=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,{},bindings=BIND)
            result[i]=[(roles,' '.join(text.replace('⏸',' ').split()))for roles,jp,text in rows]
    return result


def titles():
    from . import inventory_english
    names=inventory_english.reviewed_names(r.rom_bytes())
    check(set(names)==set(range(255)),'Inventory coverage')
    for i in range(255):
        name=names[i]
        article='an ' if name[0] in 'AEIOU' else 'a '
        if name.endswith((' Armor',' Mail',' Leather',' Salts',' Liquor')) or i in (
                6,0xac,0xb8,0xb9,0xba,0xbb,0xbd,0xbe,*range(0xc0,0xc8),0xe4):
            article=''
        yield name,article+name


@lru_cache(None)
def pairs():
    return tuple(titles())


def substitute(text,value):
    if '^' in text:
        return text.replace('^',str(value))
    if any(c in text for c in '@#%'):
        bare,lower=pairs()[value]
        return text.replace('@',bare).replace('#',lower).replace('%',lower[0].upper()+lower[1:])
    return text


def wrap(text):
    if any(c in text for c in '@#%'):
        # Keep the reward and its punctuation together, with room for the longest name.
        import re
        first,rest=re.fullmatch(r'(.*[@#%][!.,]+) *(.*)',text).groups()
        if rest=='Great!' and batch.width(substitute(text,0x56))<=208:
            return (text,)
        return (first,)+(residents.pages(rest,14,3)[0] if rest else ())
    if '^' in text:
        wide=max('0123456789',key=batch.width)*5
        before,after=text.split('^')
        unit,*rest=after.split()
        # A variable row repeats its template per block. Keep the amount
        # with its unit and put longer clauses in ordinary fixed blocks.
        middle='^ '+unit
        if len(before)<=13 and len(before+'^ '+unit)<=20:
            middle=before+middle
            before=''
        return ((residents.pages(before,14,2)[0] if before else ())+(middle,)+
                (residents.pages(' '.join(rest),14,2)[0] if rest else ()))
    return residents.pages(text,14,4)[0]


def build(i,rows):
    s=field_blocks.Script()
    pre=START[i]
    if i in ITEMS or i==0x802:
        pre=pre.replace(h('4d28'),h('4f1d28'))
    s.raw(pre)
    for roles,text in rows:
        lines=wrap(text)
        check(len(lines)<=4 and ' '.join(lines)==text,'Treasure overflow')
        gate=len(s.data)
        if len(rows)>1:
            s.raw(bytes([0x33,0xa9,roles[0]*16+roles[-1],0x4e,2,0x4e,0]))
        for j,line in enumerate(lines):
            if j:
                s.raw(b'\x24')
            if not set(line)&MARKS.keys():
                s.row(line,9 if i==0xb4e else 14)
                continue
            if i in ITEMS:
                width=max(batch.width(substitute(line,k))for k in range(255))
            else:
                width=batch.width(line.replace('^',max('0123456789',key=batch.width)*5))
            check(width<=208,f'Too wide {width} {line}')
            template=b''.join(MARKS[c] if c in MARKS else bytes([128+batch.CODES[c]])for c in line)
            for part in range((width+15)//16):
                s.marks.append(len(s.data))
                s.raw(bytes([0x50+part,255])+template)
        if len(rows)>1:
            size=len(s.data)-gate-7
            check(0<size<256,f'{i:03X} {text} {size}')
            s.data[gate+6]=size
    s.raw(TAIL.get(i,b''))
    return s


def assemble():
    import subprocess,tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        (p/'link').write_text('[objects]\nhoard.o\n')
        subprocess.run(['wla-65816','-o','hoard.o',r.ROOT/'asm/hoard.asm'],cwd=p,check=True)
        subprocess.run(['wlalink','-b','link','reader.bin'],cwd=p,check=True)
        code=(p/'reader.bin').read_bytes()
        check(code.startswith(h('a57a')) and code.endswith(h('5c82a267')) and len(code)<0x2a0,'Title reader')
        return code


def reader(cart,fields):
    import re,struct
    from . import event_direct
    check(cart[0x75f61e:0x75f628]==h('a97d005ca2a267c00800'),'Zweig price extension')
    selectors={a:data for a,_,data in fields}
    bounds=bytearray()
    for i in ITEMS+MONEY:
        lo,bank,end=event_direct.SLOT.unpack(selectors[0x410000+5*i])
        check(bank==(0x56 if i in ITEMS else 0x48),'Treasure bank')
        bounds.extend(struct.pack('<HH',end,lo+1))
    table=bytearray()
    data={0x499400:bounds,0x499500:assemble()}
    for a,half,limit in [(0x49a500,pairs()[:128],0x49ac80),(0x49c500,pairs()[128:]+(('', ''),),0x49cf40)]:
        buf=bytearray()
        for bare,lower in half:
            pointer=(a&65535)+len(buf)-8
            table.extend(struct.pack('<HH',pointer+len(lower)-len(bare),pointer))
            buf.extend(batch.CODES[c]for c in lower)
            buf.append(255)
        check(a+len(buf)<=limit,'Treasure title bounds')
        data[a]=buf
    check(len(table)==1024,'Item index size')
    data[0x499000]=table
    stock=r.rom_bytes()
    for a,d in data.items():
        check(cart[a:a+len(d)]==stock[a-0x400000:a-0x400000+len(d)],'Occupied title storage')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x49))',cart,re.S):
        addr=int.from_bytes(m[1],'little')
        check(all(not a-8<=addr<a+len(d)+8 for a,d in data.items()),'Bank 49 reference')
    check(0x49 not in cart[0x410002:0x413c00:5],'Bank 49 selector')
    data[0x75f61e]=h('5c009549')
    return [(a,cart[a:a+len(d)],bytes(d))for a,d in data.items()]


def changes(cart):
    groups=source(cart)
    survey=field_blocks.cartridge_audit.survey(cart)
    changes=[]
    for bank,ids in BANKS.items():
        scripts={i:build(i,groups.pop(i)) for i in ids}
        changes.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not groups,'Missing treasure event')
    return changes+reader(cart,changes)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
