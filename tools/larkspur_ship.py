"""Crew, attendants, Julian and the illicit cargo on Monika’s wedding voyage."""
from contextlib import closing
import json
import sqlite3
from . import purslane as parent,larkspur_pool as p,larkspur_return as old
from .remaster import check

r,f,h=p.r,p.f,p.h
ROOT=r.WORK/'larkspur-ship'
REGIONS={(0x4b2,0x4b6,0x4b7):(0x7312c0,0x731890),
         (0x4b5,0x4b8):(0x7318a8,0x731e20),(0x4ba,):(0x731e38,0x732458)}
PRIOR={0x4b5:(0x447f2f,0x447fac,'4f5585e1e8304e096b95fde40d60b384107910ff5edcb96ab2f7cfe504c6f5ac'),
       0x4ba:(0x427cac,0x427d8e,'2c640468fcdd5142f708fac977d1a64c1ec15942bc7aa76c836ac59bccbdcf4b')}
BOUNDS={0x4b2:(0x40b9,0x40d0),0x4b5:(0x41ac,0x4213),0x4b6:(0x4213,0x4228),
        0x4b7:(0x4228,0x4236),0x4b8:(0x4236,0x4272),0x4ba:(0x42ae,0x4386)}
STARTS={48138:0x40ba,48205:0x41b4,48219:0x41fa,48222:0x41fe,48224:0x4204,48232:0x4213,
        48240:0x4229,48271:0x4264,48329:0x42ca,48354:0x432a,48365:0x434b}
TEXT={
    48138:"With this ship, we'll be in|Zweig in no time!",
    48205:"The ship appears to be fine, and all|crew members have been investigated|and cleared. With this strong wind, we|should dock in Zweig before nightfall./",
    48219:'Julian...',48222:'...I...',48224:'Excuse me, Milady!',
    48232:"I wish for Milady's happiness.",
    48240:"The sea is so beautiful./",
    48271:"I thought I heard|something just now...",
    48329:'''Phew! I thought this cargo lost./The Group's got some real guts sneaking|such "valuable cargo" on a chartered|ship to Loanne. But as long as we get|paid, I'm not gonna ask any questions./''',
    48354:"Speaking of getting paid,|how much you wager|this is worth?",
    48365:"Whoa!"}
PREVIOUS=(48224,48365)
LINES=tuple(k for k in TEXT if k not in PREVIOUS)


def source(base):
    raw=r.rom_bytes()
    for n,(a,z)in BOUNDS.items():
        check(base[0x3b0000+a:0x3b0000+z]==raw[0x3b0000+a:0x3b0000+z],'Changed Japanese script')
        selected=f.event_direct.SLOT.unpack_from(base,f.slot(n))
        if n in PRIOR:
            x,y,sha=PRIOR[n]
            check(selected==(x&65535,x>>16,y&65535)and r.sha(base[x:y])==sha,'Different pilot')
        else:
            check(selected==(0,0,0),'Occupied ship selector')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'員':h('223a'),'調':h('2224'),'べ':h('dd'),'*place $14':h('3b14')})
        for group,k,name in [('places',20,'Zweig'),('characters',0,'Julian')]:
            a,blob,en=db.execute('select offset,raw,unity_en from slots where category=? and slot=?',(group,k)).fetchone()
            check(base[a:a+len(blob)]==blob and en==name,'Changed voyage name')
        for k in TEXT:
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(k,)).fetchone())
            eng=''.join(en).replace('*place $14','Zweig').replace('*NPCname $00','Julian')
            def plain(t):
                return [' '.join(z.split())for z in t.split('/')]
            if k==48205:
                eng=eng.replace('*pause*newline',' ')
            check(plain(eng.replace('*pause','/').replace('*newline',' '))==plain(TEXT[k].replace('|',' ')),
                  'Wrong Steam record '+str(k))
            jp=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([t for t in ja if not t.startswith(';')]))
            if k==48205:
                # The SFC joins two breaks and tests the caller before the last pause.
                jp=jp[:-1].replace(h('e72420f6'),h('e720f6')).replace(h('c5245dba'),h('c55dba'))
            at=STARTS[k]
            check(raw[0x3b0000+at:0x3b0000+at+len(jp)]==jp,'Wrong Japanese '+str(k))
            result[k]=(at,at+len(jp))
    return result


def event(base):
    check(r.sha(base)==parent.SHA,'Wrong Purslane')
    spans=source(base)
    events,edits,marks,paths,waits={}, {}, [], {}, {}
    for group,(first,limit)in REGIONS.items():
        check((first,limit)in p.free(p.b.read())and base[first:limit]==r.rom_bytes()[first-0x400000:limit-0x400000],
              'Occupied voyage allocation')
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
                data.extend(base[0x3b0000+low:0x3b0000+a])
                for j,page in enumerate(TEXT[k].rstrip('/').split('/')):
                    if j:
                        data.extend(h('4f40'))
                    width=14 if k in (48205,48232,48329)else 9
                    rows=page.split('|')
                    check(len(rows)<=(4 if width==14 else 3),'Too many lines')
                    begin=len(marks)
                    for i,row in enumerate(rows):
                        if i and f.batch.width(rows[i-1])<=16*(width-1):
                            data.append(0x24)
                        for block in old.glyphs(row,width):
                            marks.append(pc())
                            data.extend(block)
                    if k==48365:
                        # Keep the original Whoa! and its two skipped padding cells.
                        data.extend(h('4e01504e0150'))
                    if k in PREVIOUS:
                        pilot=PRIOR[n]
                        check(data[marks[begin]-first:]in base[pilot[0]:pilot[1]],'Changed previous caption')
                    paths[k,j]=marks[begin:]
                    if k==48329:
                        waits[k,j]=pc()
                        data.append(0x2c)
                low=z
            data.extend(base[0x3b0000+low:0x3b0000+end])
            events[n]=(start,pc())
            edits[f.slot(n)]=f.event_direct.SLOT.pack(start&65535,0x73,pc()&65535)
            data.append(0)
        check(pc()<=limit,'Voyage overflow')
        edits[first]=bytes(data)
        for addr,mask in p.map_edits(base,first,pc()-1,marks[at:]):
            check(addr not in edits,'Overlapping marker bytes')
            edits[addr]=mask
    return dict(edits=sorted(edits.items()),marks=marks,paths=paths,events=events,waits=waits,lines=LINES)


def build(base):
    return p.c.q.yew.join(base,base,event(base)['edits'])


SHA='03e7982be5e4654f7659fb508c642a1d083bf76e5c0efd5b26f4cf459a751f30'
FINAL=ROOT/SHA[:8]
