"""Zweig tournament dialogue. Keep the registration state machine in its native bank."""
from . import elder as base, zweig_gate as gate, town_choices as town, residents, field_blocks, batch, checkpoint
from .remaster import check
r=base.r
ROOT=r.WORK/'duke'
h=bytes.fromhex
LINES={0x5cc:gate.LINES[0x5cc]+(82537,82545,82555,82563),0x5d0:(82743,)}
# Each call returns to the original Japanese script. The menu handler, map,
# draw, match transitions and rewards retain their original locations.
SITES={0x7ac:(0x3b9757,0x3b9767),0x7ad:(0x3b976d,0x3b9799),
       0x7af:(0x3b9858,0x3b9872),0x7b0:(0x3b987b,0x3b9896),0x7b1:(0x3b98a5,0x3b98b4),
       0x7b2:(0x3b98bf,0x3b9933)}


def groups(cart,*,parent=base):
    from contextlib import closing
    import sqlite3
    check(r.sha(cart)==parent.SHA,'Zweig parent')
    gate.source(cart)
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update({0x231f:'握',0x22e6:'優'})
        def prompt(n,pre=b'',post=b''):
            label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
            return dict(line=n,number=n,label=label,ja=ja,en=en,pre=pre,post=post,width=9,
                        height=1 if n>=82471 else 3,pages=gate.PAGES[n],mode='m' if n>=82471 else 's')
        result[0x7ac]=([prompt(82439)],b'')
        solo,group=prompt(82450),prompt(82460)
        size=lambda row:len(town.compile_group(([row],b'')).data)
        solo['pre']=h('4f40')+gate.COUNT+h('4e024e')+bytes([size(solo)+2])
        solo['post']=bytes([0x4e,size(group)])
        group['post']=h('2c2a2825')
        result[0x7ad]=([solo,group]+[prompt(n,h('26'),h('24') if n!=82475 else b'') for n in (82471,82473,82475)],b'')
        entries,forms=town.archive()
        for i,ids in ((0x5cc,LINES[0x5cc][-4:]),(0x5d0,LINES[0x5d0])):
            code,runs=town.split(entries[i],forms)
            for j,(ops,n) in enumerate(zip(runs[-len(ids):],ids)):
                row=town.source_row(db,glyphs,n,ops)
                w=9 if n in (82537,82545,82555) else 14
                ht=3 if w==9 else 4
                pre=code[0] if i==0x5d0 else b''
                post=h('2c')
                pages=residents.pages(row['en'],w,ht)
                if n==82555:
                    pre=h('24')
                if n==82743:
                    check(pre.endswith(h('4f1b29')),'Round announcement')
                    pre=pre[:-3]+h('4f1a29')
                    w,ht=8,2
                    pages=(('    '+row['en'].strip('⏸ '),),)
                k=i if i==0x5d0 else 0x7af+j
                result[k]=([dict(row,number=n,width=w,height=ht,mode='w' if w==14 else 's',pre=pre,post=post,pages=pages)],
                           code[-1] if i==0x5d0 else b'')
        for k in SITES:
            check(entries[k].get('empty') and not any(k in args for entry in entries for op,args,_ in entry.get('ops',[])
                  if op in (-1,-2,48,50)),'Used tournament helper')
    return result


def changes(cart,*,parent=base,bank='4D',additional=None):
    scripts={k:town.compile_group(g)for k,g in groups(cart,parent=parent).items()}
    if additional:
        check(not scripts.keys()&additional.keys(),'Overlapping event IDs')
        scripts.update(additional)
    edits=field_blocks.edits(cart,scripts,bank=bank)
    for i,(start,stop) in SITES.items():
        call=i.to_bytes(2,'big')
        edits.append((start,cart[start:start+2],h('4e')+bytes([stop-start-4])))
        edits.append((stop-2,cart[stop-2:stop],call))
    return edits


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def replay(key):
    from . import zweig_gate_run as u
    if key not in ('signup1','signup2'):
        return u.inputs(key)
    delay=int(key[-1])
    tape,_=u.inputs('signup')
    check(tape[30082]==255 and tape[30083]!=255,'Signup input')
    return tape[:30083]+bytes([255])*delay+tape[30083:-delay],[]


def route(cart,key='signup'):
    from . import zweig_gate_run as u
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    tape,shots=replay(key)
    u.c.capture(path,cart,tape,shots,state=u.t.ROOT/'paired/base/walk/s29480.bin',ram=[*shots,30223] if key=='signup' else shots)


CASES={'award':(0x5cc,'','8d=0 36=0',2),'singular':(0x5cc,'0','8d=0 36=0',1),
       'plural':(0x5cc,'0','8d=0 36=0',2),'closed':(0x5cc,'','8d=f 36=0',2)}
RESUME_PC={'award':0xfb984d}


def capture(cart,key):
    from . import bracket,teak_trade
    if key in ('draw','final'):
        if not (bracket.folder(cart,key)/'sha256.txt').exists():
            bracket.capture(cart,key)
        return
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,count=CASES[key]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{RESUME_PC.get(key,0xfb9756):X}',RS_END='3B993B',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_PAY='1',RS_TOWN_DUKE=key,RS_TOWN_LIMIT='3000')
    if key=='award':
        extra.update(RS_TOWN_LAST='17',RS_TOWN_NEXT='00')
    elif picks:
        extra.update(RS_TOWN_LAST='11',RS_TOWN_NEXT='73')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)
