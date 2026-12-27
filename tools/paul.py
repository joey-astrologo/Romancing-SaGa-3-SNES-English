"""Paul in the bandit hideout, from capture to the departure."""
from contextlib import closing
import sqlite3
from .story_images import MULBERRY as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,nina
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'paul'
h=bytes.fromhex
# Supply party flags independently from the leader and party size. The
# interpreter makes the same inventory and recruitment decisions as usual.
CLEAR='31=0 32=0 36=0 37=0 3f=0 42=0 ae=0 d2=0'
ROUTES={
    'solo':(0x41,0,1,''),'group':(0x41,3,3,''),'sarah':(0x41,4,1,''),
    'rescue':(0x41,1,3,'31=a'),'full':(0x41,7,6,''),
    'stranger':(0x47,1,1,''),'secret':(0x47,0,3,'ae=1'),
    'ellen':(0x47,5,3,'ae=1'),'katarina':(0x47,6,1,'ae=1'),
    'monika':(0x47,7,4,'ae=1'),'alarm':(0x49,0,2,'3c=1'),
    'quiet':(0x49,0,2,'3c=f'),'parting':(0x4a,0,3,'3c=a'),'alone':(0x4a,0,2,'3c=f'),
}
CASES={k:(i,'',f'{CLEAR} {flags} a9={role}',count)for k,(i,role,count,flags)in ROUTES.items()}
STOPS={'sarah':'0b39','rescue':'0b39','parting':'4000','alone':'1621'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,_,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    actor=voices.ACTORS[ROUTES[key][1]]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK='0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_PAUL='1',
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3300',RS_TOWN_LEADER=str(actor),
               RS_TOWN_NAME=encoded(actor,'stock').hex())
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x41:'73700s:2 73754w 73757w:2 73779w',
    0x42:'73796w 73802w:2 73844w',
    0x47:'74048w 74056w 37625s:1:0bda',
    0x48:'37940s:3:0b79 74093w 37625s:1:0bda',
    0x49:'74124s',0x4a:'74158s',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in s.split())for i,s in INDEX.items()}
LINES[0x41]+=(73706,)
HELPER=0xa4b
PARTY=h('410019f3450001')
VOICED=(73706,73757,73802,37625,37940)


def variants(cart,db,n,ops,glyphs):
    def fetch(number):
        return db.execute('select ja,en from messages where line=?',(number,)).fetchone()
    ja,en=fetch(n)
    if n==73757:
        # The original branches on six party flags before this version.
        # Steam only tags the four male leaders here. The Japanese question
        # is identical in both branches, so match the remaining tags to 73802.
        def complete(part,whole):
            check(part.endswith('[*endkhalid]')and '[*sarah]' in whole,'Rescue speakers')
            return part+whole[whole.index('[*sarah]'):]
        ja,en=(complete(a.rstrip('⏸'),b) for a,b in zip((ja,en),fetch(73802)))
    rows=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,{})
    if n==37940:
        check(len(set((residents.japanese(jp),text)for _,jp,text in rows[:4]))==1,'Male Paul reply')
        rows=[(range(4),*rows[0][1:])]+rows[4:]
    return rows


def size(rows):
    return len(town.compile_group((rows,b'')).data)


def prisoners(cart,db,glyphs,ops):
    # The SFC skips a single plural suffix. Run the same test before
    # the line so each English alternative is a complete sentence.
    check(b''.join(op.encode()for op in ops[3:6])==PARTY+h('4e01'),'Party decision')
    group=ops[:3]+ops[6:]
    check(glyphs[group[3].code]=='ら','Plural suffix')
    row=town.source_row(db,glyphs,73700,group)
    many=nina.render(73700,'s',[(None,row['ja'],row['en'])])
    solo=voices.decode([(x.code,x.args,x.options)for x in group[:3]+group[4:]],town.archive()[1])
    one=nina.render(73706,'s',variants(cart,db,73706,solo,glyphs))
    many[0]['pre']=PARTY+bytes([0x4e,size(many)+2])
    many[0]['post']=bytes([0x4e,size(one)])
    return many+one


def groups(cart):
    check(r.sha(cart)==base.SHA,'Paul parent')
    entries,_=town.archive()
    check(entries[HELPER].get('empty') and not any(
        HELPER in args for entry in entries for op,args,_ in entry.get('ops',())
        if op in (-1,-2,0x30,0x32)),'Occupied Paul helper')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in residents.GLYPHS.items():
            check(glyphs.setdefault(k,c)==c,'Paul glyph')
        for i in INDEX:
            rows=[]
            pending=b''
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pending+pre
                    continue
                post=h('2c')if ops[-1].code==44 else b''
                if n==73700:
                    block=prisoners(cart,db,glyphs,ops)
                elif n in VOICED:
                    block=nina.render(n,mode,variants(cart,db,n,ops,glyphs))
                else:
                    row=town.source_row(db,glyphs,n,ops)
                    block=nina.render(n,mode,[(None,row['ja'],row['en'])])
                if n==37625:
                    check(pre==h('28')and post==h('2c') and
                          result.setdefault(HELPER,(block,b''))==(block,b''),'Let Paul go')
                    pending=pre+h('4f40')+HELPER.to_bytes(2,'big')+post
                    continue
                if n==74048:
                    pre+=h("4f1d")
                if n in (73754,73796):
                    check(pre.endswith(h('4b0129')),'Captives')
                    pre=pre[:-1]+h('4f1d3c0001a2')
                if n in (73757,73802):
                    check(pre==h('28'),'Rescue question')
                    pre=h('3c001122')
                if n in (73779,73844,74056,74093):
                    pre+=h('4f40')
                if n==74124:
                    pre+=h('24')
                    text=block[0]['en'].strip()
                    block[0]['pages']=((' '*round((144-batch.width(text))/8)+text,),)
                block[0]['pre']=pre+block[0]['pre']
                block[-1]['post']+=post
                rows.extend(block)
    return result


BANKS={'71':(0x41,),'7D':(0x42,),'4F':(0x48,),'75':(0x47,HELPER,0x49,0x4a)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not remaining,'Unplaced bandit event')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
