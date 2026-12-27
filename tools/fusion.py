"""Anna's spell tutorials. Keep the SFC's checks, skill grants and caster positions."""
from contextlib import closing
import sqlite3
from . import meadowsweet as base,field_blocks,checkpoint,sfc,teak_trade,windows
from .remaster import check
r=base.r
ROOT=r.WORK/'fusion'/'entry'
CASES=('0','1','2','3','none','unknown','power','short')
GREETING=('Good day!','My brother is currently resting.','Is there anything I can help you','with in his stead?')
SHORT=('More about you.','The Abyss Gates.','Nothing right now.')
TOPICS=('Tell me about yourself.','Tell me about the Abyss Gates.','Tell me about powerful spells.',
        'Tell me about fusion spells.','Tell me about the Aurora.','Leave.')
SPELLS=('Galaxy.','Crimson Flare.','Light Wall.','Tempest.')
LESSONS={
 69031:(('I have heard of fusion spells that','require the combined efforts of','three casters, but that is the','extent of my knowledge.'),),
 69060:(("I'm sorry.","I've never heard of","that fusion spell."),),
 69081:(('This fusion spell deals damage','to all enemies and places casters','in the Genbu formation.'),),
 69117:(('This fusion spell scorches a','single enemy and places casters','in the Power Raise formation.'),),
 69155:(('This fusion spell halves incoming','damage, damages your foes\' front row,'),
        ('and places casters in the','Tri-Anchor formation.')),
 69193:(('This fusion spell sends enemies to','the great unknown and places casters','in the Power Raise formation.'),),
 69403:(('There are four magic spells whose','potency surpasses that of any','lesser incantation.'),
        ('They were passed down to us','by the Matriarch herself.'),
        ('Unfortunately, these spells cannot','be used while the power of the','Sinistrals disrupts our own realm','through the Abyss Gates.'))}
ANY='   Any'
SUN='                         Sun'
CHARTS={
 69092:('                Moon',ANY,SUN,ANY,'                 Soryu'),
 69130:(ANY,'             Moon',SUN,'             Shucho',ANY),
 69171:(ANY,'','   Sun    Moon   Byakko',ANY),
 69206:(ANY,'             Moon',SUN,'              Genbu',ANY)}
LINES={0x984:(68752,68763,68765,68767),0x985:tuple(range(68787,68799,2)),0x98c:(69031,),0x98d:(69041,69043,69045,69047),
       0x98e:(69060,),0x990:(69081,69092),0x991:(69117,69130),0x992:(69155,69171),
       0x993:(69193,69206),0x99e:(69403,)}
HASHES={(0x3c73c3,0x3c7414):'c2c31961d56fed15d6c2193609a541c51a3d30345afd5c3bbda6ff87061ec40f',
        (0x3c7414,0x3c745b):'09c29e07cacce83321d1d4c0a9092cd2a3e78c154f094fcced6e1567ab246c26',
        (0x3c772a,0x3c79d2):'02d9314c23be8f26666508b76516d0be90f220ba6e01412f87f34c55a9297e0e',
        (0x3c7b99,0x3c7be5):'986493f5f1a001b78d5ea7dbb31e15d92ca4e848abf081ab7c5d9943a38effb9'}
PANEL=bytes.fromhex('2c2a174d3c000d25')
CLOSE=bytes.fromhex('2c2a174e')


def scripts(cart):
    for (a,z),sha in HASHES.items():
        check(r.sha(cart[a:z])==sha,'Fusion original')
    check([windows.dimensions(cart,n) for n in (0,8,0x25,0x27)]==[(14,4),(9,3),(8,6),(11,10)],'Fusion windows')
    native={n:cart[a:z]for n,_,a,z in sfc.event_ranges(cart) if n in LINES}
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyph={bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')}
        glyph.update({bytes.fromhex(k):v for k,v in [('220a','与'),('2246','熱'),('21a3','列'),('24','\n'),('2c','⏸')]})
        def match(line,original,lines):
            ja,en=db.execute('select ja,en from messages where line=?',(line,)).fetchone()
            def normalize(text):
                return ''.join(text.replace(';*newline','').replace('⏸','').split())
            text=''
            while original:
                size=2 if original[0]<0x24 else 1
                text+=glyph[original[:size]]
                original=original[size:]
            # The SFC's Light Wall reads 50%, which agrees with Steam English.
            # The remaster's Japanese text was changed to 60%.
            if line==69155:
                check('６０％' in ja and '５０％' in text,'Light Wall percentage')
                ja=ja.replace('６０％','５０％')
            check(normalize(text)==normalize(ja).translate(str.maketrans('一べへ','ーベヘ')),
                  f'Fusion Japanese {line} {text!r}')
            check(' '.join(' '.join(lines).split())==' '.join(en.replace('⏸',' ').replace(';*newline','').split()),
                  f'Fusion English {line} {en!r}')
        for n,ids in LINES.items():
            data=native[n]
            s=result[n]=field_blocks.Script()
            if n==0x984:
                match(ids[0],data[:38],GREETING)
                s.rows(GREETING,*windows.dimensions(cart,0))
                s.raw(data[38:47])
                labels=data[48:71].split(bytes.fromhex('2426'))
                check(len(labels)==3 and data[47]==0x26 and data[71]==0x27,'Anna entry')
                for line,raw,item in zip(ids[1:],labels,SHORT):
                    match(line,raw,[item])
                s.rows(SHORT,*windows.dimensions(cart,8),menu=True)
                s.raw(data[71:])
                continue
            if n in (0x985,0x98d):
                items,offset,width=(TOPICS,6,11) if n==0x985 else (SPELLS,2,14)
                stop=data.index(0x27 if n==0x985 else 0x31,offset)
                labels=data[offset+1:stop].split(bytes.fromhex('2426'))
                check(len(items)==len(ids)==len(labels) and data[offset]==0x26,'Fusion choices')
                for line,raw,item in zip(ids,labels,items):
                    match(line,raw,[item])
                s.raw(data[:offset])
                s.rows(items,width,len(items),menu=True)
                s.raw(data[stop:])
                continue
            prefix={0x98c:7,0x98e:1,0x99e:2}.get(n,33)
            s.raw(data[:prefix])
            text=data[prefix:]
            if len(ids)==2:
                check(text.endswith(CLOSE) and data[31:33]==b'\x4f\x1d','Fusion controls')
                text,chart=text[:-len(CLOSE)].split(PANEL)
            pages=LESSONS[ids[0]]
            match(ids[0],text,[row for page in pages for row in page])
            for i,rows in enumerate(pages):
                if i:s.raw(bytes.fromhex('2c4f40'))
                s.rows(rows,*windows.dimensions(cart,8 if n==0x98e else 0))
            if len(ids)==2:
                rows=CHARTS[ids[1]]
                match(ids[1],chart,rows)
                s.raw(PANEL)
                s.rows(rows,*windows.dimensions(cart,0x25))
                s.raw(CLOSE)
    return result


def changes(cart):
    check(r.sha(cart)==base.SHA,'Fusion parent')
    return field_blocks.edits(cart,scripts(cart))


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,keys=CASES):
    for key in keys:
        teak_trade.capture(folder(cart,key),cart,script='fusion.lua',extra={'RS_FUSION':key})
