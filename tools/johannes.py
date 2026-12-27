"""Johannes and the fifth gate after both departures."""
from contextlib import closing
import sqlite3
from .story_images import HONEYDEW as base
from . import field_blocks, town_choices as town, residents, fairies, batch, checkpoint
from . import captain,field_voices as voices
from .field_voices import ACTORS
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'johannes'
h=bytes.fromhex

ROLES={v.lower():role for role,v in enumerate(voices.NAMES)}
CASES={k:(0x75c,'',f'32={0 if role==4 else 7} 39={7 if role==4 else 10:x} a9={role}',1+role%6)
       for k,role in ROLES.items()}
ANNA={'forecast':(4,0,'bc=4 fd=4'),'about':(0,0,'bc=0 ba=0'),'sister':(0,5,'bc=4 ba=0')}
CASES.update({k:(0x984,str(choice),flags+' a9='+str(role),1) for k,(choice,role,flags) in ANNA.items()})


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
    actor=ACTORS[ANNA[key][1] if key in ANNA else ROLES[key]]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK=CASES[key][1] or '0',RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4400',RS_TOWN_LEADER=str(actor),
               RS_TOWN_NAME=encoded(actor,'stock').hex())
    if key not in ANNA:
        extra.update(RS_TOWN_LAST='4f',RS_TOWN_NEXT='52')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={0x75c:'35584w 35586w 35592w:3 35642w',
       0x75d:'35682s 35685s 35692w 35695w 35705w:2 35769w:2 35782s:2',
       0x75f:'35837w 35842w',0x988:'68847s',0x989:'68859s'}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split() if not x.startswith('35682')) for i,specs in INDEX.items()}
VOICED=(35592,35705,35782)


def variants(db,cart,glyphs,n,ops):
    # The port omits Sarah's English tags. Her three Japanese variants
    # agree with Ellen's in both versions, including all punctuation.
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    jp=voices.tagged(ja)
    check(jp[4]==jp[5] and en.endswith('⏸') and '[*sarah]' not in en,'Sarah reply '+str(n))
    ellen=en.split('[*ellen]')[1].split('[*endellen]')[0]
    en=en[:-1]+'[*sarah]'+ellen+'[*endsarah]⏸'
    versions=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,{})
    if n!=35705:
        check(len(set((j,e)for _,j,e in versions[:4]))==1,'Shared male reply')
        versions=[(range(4),*versions[0][1:])]+versions[4:]
    return versions


def rescue(db,glyphs,n,ops):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    prefix=''.join(glyphs[x.code] for x in ops)
    check(ja==prefix+'を助けに\nアビスへ行くつもりか！','Rescue target')
    return [(None,ja,en)]


def rows(n,mode,versions):
    width,height=(14,4) if mode=='w' else (9,3)
    out=[]
    for roles,ja,en in versions:
        pages=residents.pages(en,width,height)
        check(len(pages)==(2 if n in (35642,35695,68859) else 1),'Page count '+str(n))
        out.append(dict(line=(n,roles[0]) if roles else n,number=n,roles=roles,ja=ja,en=en,
                        pages=pages,width=width,height=height,mode=mode,pre=b'',post=b''))
    if len(out)>1:
        voices.dispatch(out)
    return out


def groups(cart):
    check(r.sha(cart)==base.SHA,'Johannes parent')
    result={}
    entries,_=town.archive()
    check([i for i,e in enumerate(entries) for code,args,_ in e.get('ops',())
           if code in (-1,-2,0x30,0x32) and 0x75f in args]==[0x75d],'Rescue callers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        for i in INDEX:
            group=[]
            pending=b''
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=group,pre
                    break
                if n==35682:
                    check(pre==h('1d3a') and [x.code for x in ops]==[44] and
                          db.execute('select ja,en from messages where line=35682').fetchone()==('⏸','⏸'),'Handoff pause')
                    pending=pre+h('2c')
                    continue
                if n in VOICED:
                    versions=variants(db,cart,glyphs,n,ops)
                elif i==0x75f:
                    versions=rescue(db,glyphs,n,ops)
                else:
                    if n==35769:
                        call=next(j for j,op in enumerate(ops) if op.encode()==h('075f'))
                        check(''.join(glyphs[x.code]for x in ops[call+1:]if x.code!=36)=='を助けにアビスヘ行くつもりか！','Rescue suffix')
                        ops=ops[:call]
                    row=town.source_row(db,glyphs,n,ops)
                    versions=[(None,row['ja'],row['en'])]
                block=rows(n,mode,versions)
                post=h('2c') if ops[-1].code==44 else b''
                if n==35584:
                    check(pre.endswith(h('4d29')),'News panel')
                    pre=pre[:-2]+h('4f1d29')
                if n in (35586,35695):
                    pre+=h('24')
                if n==35769:
                    post=h('24075f')
                if n==35837:
                    check(pre==h('3332774e024e03'),'Rescue flag')
                    size=len(town.compile_group((block,b'')).data)
                    pre=pre[:-1]+bytes([size+1])
                if n==35842:
                    check(pre==h('2e'),'Return after Sarah')
                block[0]['pre']=pending+pre+block[0]['pre']
                block[-1]['post']=post
                group.extend(block)
                pending=b''
    return result


BANK='71'


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g)for i,g in groups(cart).items()},
                               bank=BANK,replaces={0x75d:h('bf7d448a7e')})


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
