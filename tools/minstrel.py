"""The Minstrel's old and new tales, with the active party leader."""
import sqlite3
from contextlib import closing
from . import elder as base,story_space as space,field_blocks,town_choices as town,checkpoint,residents,batch,fairies
from .remaster import check

r=base.r
h=bytes.fromhex
ROOT=r.WORK/'minstrel'
LINES=dict(enumerate([
    (17427,), (17436,17446,17458,17469), (17484,), (17538,17576,17584,17586,17596), (17646,),
    (17653,17655,17657,17659), (17666,17668,17671,17674,17677), (17686,17690,17694,17697),
    (17708,17710,17713,17717),(17727,17729,17732,17737,17742),(17753,)],0x8c1))
CASES={'ferdinand':(0x8c2,'','',1),'sea':(0x8c3,'','',1),'dora':(0x8c4,'','bc=0 88=0',1),'more':(0x8c4,'0','bc=6 88=0',1),
       'stop':(0x8c4,'1','bc=6 88=0',1),'relics':(0x8cb,'','',1),
       'recent':(0x8bd,'0','cd=1 d5=2',1),'old':(0x8bd,'1','d5=2',1),
       'classic':(0x8c1,'','',1),'new':(0x8c5,'','cd=f',1)}
for j,k in enumerate(('loanne','vanguard','aunus','bune','alloces')):
    CASES[k]=(0x8c5,'',f'cd={j}',1)
NAMES={'recent':'Julian','vanguard':'Julian','aunus':'Luna','bune':'WWWWWWWW','alloces':'Julian'}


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
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4800')
    if key in NAMES:
        from .chicory_assist import encoded
        name=NAMES[key]
        extra.update(RS_TOWN_LEADER='0',RS_TOWN_NAME=encoded(0,'stock' if name=='Julian' else name).hex())
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def prepare(i,code,runs):
    if i in (0x8c7,0x8c8,0x8c9,0x8ca):
        check(code[-2:]==[h('3900'),b''],'Leader insertion')
        # Some Steam records start at the name, others include its lead-in.
        name=town.windows.Op(0,0x39,(0,))
        runs[-1].insert(0,name)
        code[-2]=b''
        if i in (0x8c8,0x8c9):
            runs[-2].extend(runs.pop())
            code.pop()
        else:
            check(runs[-2][-1].code==0x24,'Break before leader')
            runs[-2].pop()
            if len(runs[-2])==0:
                runs.pop(-2)
                code.pop(-2)
                code[-2]=h('2b10' if i==0x8c7 else '2b20')
        # Like the Loanne refrain, finish before 8C0 can append the
        # recruitment prompt to the live name's reserved glyph blocks.
        code[-1]=h('2c2a')
    return code,runs


def centered(page):
    return tuple(' '*max(0,round((240-batch.width(line))/8))+line if line else '' for line in page)


def classic(n,text):
    # Match pauses to the original book's divisions. Paragraphs stay
    # together, with blank rows separating stanzas on the longer pages.
    parts=[s.strip() for s in text.split('⏸') if s.strip()]
    counts={17484:[1,2,2,2,2],17538:[1,1,1,1,2],17596:[1,1,2,1,2],17753:[1,3,2]}.get(n,[len(parts)])
    check(sum(counts)==len(parts),'Minstrel sections')
    pages=[]
    for count in counts:
        page=[]
        for part in parts[:count]:
            if page:
                page.append('')
            if n==17753 and '\n' in part:
                page.extend(part.splitlines())
            else:
                lines,=residents.pages(part,14,12)
                page.extend(lines)
        parts=parts[count:]
        check(len(page)<=12,'Verse height')
        pages.append(centered(page))
    return tuple(pages)


def layout(n,row,pre,ops):
    text=row['en']
    post=h('2c') if ops[-1].code==44 else b''
    w,ht=9,3
    mode='s'
    if 17436<=n<=17538 or n in (17596,17753):
        w,ht,mode=15,12,'book'
        pages=classic(n,text)
        if n in (17446,17458,17469):
            check(pre==h('2b20'),'Ferdinand beat')
            pre+=residents.NEXT
    elif 17653<=n<=17742:
        w,ht,mode=14,4,'w'
        if n==17653:
            check(pre==h('4d'),'Loanne window')
            pre=h('4f1d')
        elif pre!=h('4f1d'):
            check(len(pre)==2 and pre[0]==0x2b,'Verse delay '+str(n))
            pre+=h('24')
        page,=residents.pages(text.replace('⏸',' ').replace('@','WWWWWWWW'),14,4)
        if n==17697:
            page=tuple(part.strip().replace('@','WWWWWWWW') for part in text.split('⏸') if part.strip())
        pages=(tuple(s.replace('WWWWWWWW','@') for s in page),)
    elif n in (17584,17586):
        mode,ht='m',1
        pages=((text.strip(),),)
        post=b'\x24' if n==17584 else b''
    else:
        pages=residents.pages(text,w,ht)
    return dict(row,mode=mode,width=w,height=ht,pages=pages,pre=pre,post=post)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Minstrel parent')
    stock=r.rom_bytes()
    entries,forms=town.archive()
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):c for k,c in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**fairies.GLYPHS,0x2327:'渡',0x2334:'満',0x22d8:'港',
                    0x2350:'沈',0x231d:'背'}.items():
            check(glyphs.setdefault(k,c)==c,'Minstrel glyph')
        for i,ids in LINES.items():
            a=entries[i]['start']
            raw=town.event_rebuild.encode(entries[i],forms)
            check(stock[a:a+len(raw)]==raw==cart[a:a+len(raw)],'Native Minstrel script')
            code,runs=prepare(i,*town.split(entries[i],forms))
            check(len(runs)==len(ids)==len(code)-1,'Stanza count '+hex(i))
            rows=[]
            for n,pre,ops in zip(ids,code,runs):
                binding={'*member $00':(h('3900'),'@')} if any(x.code==0x39 for x in ops) else None
                row=town.source_row(db,glyphs,n,ops,bindings=binding)
                rows.append(layout(n,row,pre,ops))
            result[i]=rows,code[-1]
    return result


# Put complete scenes in each region, including one live name in the
# high part of 71, so the new reader is exercised in both address ranges.
BANKS={'7D':(0x8c4,0x8c5),'61':(0x8c3,0x8ca),'67':(0x8c2,0x8c8),'6D':(0x8cb,0x8c6,0x8c1),'71':(0x8c7,0x8c9)}


def changes(cart):
    data=groups(cart)
    check(sorted(k for ids in BANKS.values()for k in ids)==sorted(data),'Minstrel bank assignment')
    initial=space.install(cart)
    installed=checkpoint.compose(cart,base.SHA,initial)
    survey=field_blocks.cartridge_audit.survey(installed)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(data[i])for i in ids}
        edits.extend(field_blocks.edits(installed,scripts,bank=bank,survey=survey))
    return space.merge(cart,initial,edits)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
