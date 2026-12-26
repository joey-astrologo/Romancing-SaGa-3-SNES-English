"""Julian's assignment and the captain’s cabin on the voyage to Zweig."""
from contextlib import closing
import json
import sqlite3
from . import hyssop as parent,larkspur_ship as ship
from .remaster import check

r,p,f,h=ship.r,ship.p,ship.f,ship.h
ROOT=r.WORK/'larkspur-guardian'
REGIONS={(0x4b4,):(0x732470,0x732998),(0x427,0x429,0x4b9):(0x7329b0,0x732ca8)}
BOUNDS={0x427:(0x16cf,0x1795),0x429:(0x17b7,0x17e5),0x4b4:(0x40f1,0x41ac),0x4b9:(0x4272,0x42ae)}
STARTS={51627:0x1724,51691:0x17b7,48167:0x40f9,48187:0x417c,48303:0x42a0}
TEXT={
    51627:"I offer my thanks for all you have|done for me. Not just as a companion,|but as a true friend./",
    51691:"Monika will be wed to the young|Lord of Zweig.|You will act as her escort./",
    48167:"These are the captain's quarters.|He's been generous to let me stay here./I never knew how many oddities|the world had in store.|Just look at this map!/All these places I've never heard of,|let alone visited.",
    48187:"...What's wrong,|@? It was always going to|turn out like this for me./Don't fret. I've accepted my lot in life./This is my duty to my brother|and country.",
    48303:"I thought I heard|something just now.../"}
LINES=tuple(TEXT)


def source(base):
    raw=r.rom_bytes()
    for n,(a,z)in BOUNDS.items():
        check(base[0x3b0000+a:0x3b0000+z]==raw[0x3b0000+a:0x3b0000+z],'Changed Japanese script')
        check(base[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied escort selector')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev['*place $14']=h('3b14')
        for group,k,name in [('places',20,'Zweig'),('characters',6,'Monika')]:
            a,blob,en=db.execute('select offset,raw,unity_en from slots where category=? and slot=?',(group,k)).fetchone()
            check(base[a:a+len(blob)]==blob and en==name,'Changed reference')
        for k,text in TEXT.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(k,)).fetchone())
            eng=''.join(en).replace('*place $14','Zweig').replace('*NPCname $06','Monika').replace('*NPCname $00','@')
            if k==51627:
                eng=eng.replace('*pause*newline',' ')
            def plain(t):
                return [' '.join(z.split())for z in t.split('/')]
            check(plain(eng.replace('*pause','/').replace('*newline',' '))==plain(text.replace('|',' ')),
                  'Wrong Steam record '+str(k))
            jp=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([v for v in ja if not v.startswith(';')]))
            if k==48167:
                jp=jp.replace(h('e7245f79'),h('e75f79'))
            at=STARTS[k]
            check(raw[0x3b0000+at:0x3b0000+at+len(jp)]==jp,'Wrong Japanese '+str(k))
            result[k]=(at,at+len(jp))
    return result


def event(base):
    check(r.sha(base)==parent.SHA,'Wrong Hyssop')
    spans=source(base)
    events,edits,marks,paths,waits={}, {}, [], {}, {}
    for group,(first,limit)in REGIONS.items():
        check((first,limit)in p.free(p.b.read())and base[first:limit]==r.rom_bytes()[first-0x400000:limit-0x400000],
              'Occupied captain’s cabin allocation')
        at=len(marks)
        data=bytearray()
        def pc():
            return first+len(data)
        for n in group:
            start=pc()
            low,end=BOUNDS[n]
            for k,(a,z)in spans.items():
                if not low<=a<end:
                    continue
                gap=base[0x3b0000+low:0x3b0000+a]
                if k==51627:
                    # 426 arrives with 4D active. 429 already uses 4F1D.
                    check(gap.endswith(h('4f0c28')),'Unexpected farewell speaker')
                    gap=gap[:-1]+h('4f1d28')
                data.extend(gap)
                for j,page in enumerate(TEXT[k].rstrip('/').split('/')):
                    if j:
                        data.extend(h('4f40'))
                    width=9 if k==48303 else 14
                    begin=len(marks)
                    for i,row in enumerate(page.split('|')):
                        if i:
                            data.append(0x24)
                        if row:
                            for block in ship.old.glyphs(row,width,'@'if '@'in row else''):
                                marks.append(pc())
                                data.extend(block)
                    paths[k,j]=marks[begin:]
                    if k!=48303 and j<TEXT[k].count('/'):
                        waits[k,j]=pc()
                        data.append(0x2c)
                low=z
            data.extend(base[0x3b0000+low:0x3b0000+end])
            events[n]=(start,pc())
            edits[f.slot(n)]=f.event_direct.SLOT.pack(start&65535,0x73,pc()&65535)
            data.append(0)
        check(pc()<=limit,'Voyage overflow '+hex(pc()))
        edits[first]=bytes(data)
        for addr,mask in p.map_edits(base,first,pc()-1,marks[at:]):
            check(addr not in edits,'Overlapping marker bytes')
            edits[addr]=mask
    return dict(edits=sorted(edits.items()),marks=marks,paths=paths,events=events,waits=waits,lines=LINES)


def build(base):
    return p.c.q.yew.join(base,base,event(base)['edits'])


SHA='c470f25f9ec94ef328e2500a93fd460bde4f785241da15dcd9d90d57c79b9881'
FINAL=ROOT/SHA[:8]
