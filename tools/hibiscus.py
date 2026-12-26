"""Loanne government indicators on the Iris pilot."""
import json
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path
from contextlib import closing
from . import gardenia as g,gardenia_cold as cold
from .remaster import check

r,h,batch=g.r,g.h,g.batch
PARENT=cold.IRIS
ROOT=r.WORK/'hibiscus'
NATIVE={0x90f:(0x3c58e3,0x3c5932),0x911:(0x3c5976,0x3c59c3),
        0x912:(0x3c59c3,0x3c5a11),0x913:(0x3c5a11,0x3c5a5d)}
LABELS={
    0x911:('・Populace: ','Joyous','Happy','Content','Indifferent','Dissatisfied','Upset','Angry'),
    0x912:('・Industry: ','Ideal','Strong','Sufficient','Normal','Insufficient','Weak','None'),
    0x913:('・Prestige: ','Best','Strong','Sufficient','Normal','Insufficient','Weak','None'),
}
LEVELS={0x911:0x7c,0x912:0x7d,0x913:0x78}
THRESHOLDS=(255,200,150,100,50,1)
BASE={0x911:53770,0x912:53799,0x913:53828}
LINES={k:tuple(n+i for i in (0,3,7,11,15,19,23,25))for k,n in BASE.items()}
RECORDS=sorted([53716,53737]+[n for lines in LINES.values()for n in lines])
FORMATS=[53730,53732,53735]
EXTRA={'福':'238b','満':'2334','充':'23bd','弱':'21c7'}
AREAS={(0x539a40,0x539b88):(0x911,0x912),
       (0x539b90,0x539c00):(0x90f,),
       (0x533268,0x533340):(0x913,)}


def parent():
    return dict(cold.images())['trial']


def source(cart):
    p=list(g.sfc.pointers(r.rom_bytes()))
    check(NATIVE=={k:(p[k-1][3],p[k][3])for k in NATIVE},'Different status pointers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=g.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({k:h(v)for k,v in EXTRA.items()})
        def cells(number,label):
            ja,en=db.execute('select ja_cells,en_cells from messages where line=?',(number,)).fetchone()
            check(json.loads(en)==[label]and len(json.loads(ja))==1,'Different local label')
            return b''.join(rev[c]for c in json.loads(ja)[0])
        for k,words in LABELS.items():
            raw=[cells(n,label)for n,label in zip(LINES[k],words)]
            orig=group(k,raw,True)[0]
            lo,hi=NATIVE[k]
            check(cart[lo:hi]==orig,'Wrong source or label condition')
        for n,ja,en in ((53730,['*longNumber #F31c'],['*ThousandAddComma']),
                        (53732,['*tenThousand','万'],['*tenThousandAddComma','0,000']),
                        (53735,['*hundredMillion','億'],['*hundredMillionAddComma','00 million'])):
            raw=db.execute('select ja_cells,en_cells from messages where line=?',(n,)).fetchone()
            check([json.loads(x)for x in raw]==[ja,en],'Currency format changed')
        check(cells(53716,'・Funds: ')==h('ec20e520d2')and cells(53737,' aurums')==h('86e5a8a2'),'Funds label')


def group(k,words,native=False):
    data,marks=bytearray(),[]
    for i,word in enumerate(words):
        if native:
            text=word
        elif i==0:
            text=b''.join(g.blocks(word[1:].rstrip()))
        else:
            text=h(batch.pack(word,5)['encoded'])
        blanks=0 if native else 4-sum(v<128 for v in text)
        if 1<=i<=6:
            data.extend((0x4f,0x21,LEVELS[k],THRESHOLDS[i-1],0x4e,len(text)+1+blanks))
        if not native:
            marks.extend(len(data)+j for j,v in enumerate(text)if v<128)
        data.extend(text)
        data.extend(bytes([0x50])*blanks)
        if 1<=i<=6:
            data.append(0x2e)
    return bytes(data),marks


def funds(cart):
    a,b=NATIVE[0x90f]
    original=cart[a:b]
    data=bytearray(original[:6]+b'\x24'+original[6:20]+original[21:32])
    marks,defines=[],{}
    def append(text):
        marks.extend(len(data)+j for j,v in enumerate(text)if v<128)
        data.extend(text)
    def put(key):
        defines[key]=0x9b90+len(data)
    append(b''.join(g.blocks('Funds:')))
    data.extend(original[37:41])
    first=len(data)
    data.extend(h('4e00')+original[43:52])
    data.extend(h('4e053ef31c'))
    put('Exact')
    data.extend(h('4e024f3d'))
    put('Thousands')
    jump=len(data)
    data.extend(h('4e00'))
    put('Singular')
    append(h(batch.pack(' aurum',4)['encoded']))
    data.append(0x50)
    skip=len(data)
    data.extend(h('4e00'))
    data[first+1]=len(data)-first-2
    data.extend(h('4f3e'))
    put('Millions')
    # The last two zeros fit beside the returned pair. No extra script
    # tick is needed for the million unit.
    text='million'
    raw=h(batch.pack(text,4)['encoded'])
    check(raw[-2]<128 and batch.decode(raw[:-2])[0]==batch.latin.compose(text,batch.FONT)[0],'Million tail')
    append(raw[:-2])
    data[jump+1]=len(data)-jump-2
    put('Plural')
    append(h(batch.pack(' aurums',4)['encoded']))
    data[skip+1]=len(data)-skip-2
    put('Limit')
    return bytes(data),marks,defines


def code(defines,pitch):
    with tempfile.TemporaryDirectory()as tmp:
        path=Path(tmp)
        (path/'link').write_text('[objects]\nhibiscus.o\n')
        args=[s for key,n in dict(defines,Pitch=pitch).items()for s in ('-D',f'{key}={n}')]
        subprocess.run(['wla-65816',*args,'-o','hibiscus.o',r.ROOT/'asm/hibiscus.asm'],cwd=tmp,check=True)
        subprocess.run(['wlalink','-b','link','hibiscus.bin'],cwd=tmp,check=True)
        return (path/'hibiscus.bin').read_bytes()


def guard(cart):
    check(r.sha(cart)==PARENT,'Wrong Iris parent')
    stock=r.rom_bytes()
    for a,b in [*AREAS,(0x6bd900,0x6bdd00),(0x5d31f0,0x5d3210)]:
        check(cart[a:b]==cart[a-0x400000:b-0x400000]==stock[a-0x400000:b-0x400000],'Occupied status area')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x6b]))',cart,re.S):
        check(all(not a<=int.from_bytes(m[1],'little')<b for a,b in [*AREAS,(0x6bd900,0x6bdd00),(0x5d31f0,0x5d3210)]),'Occupied reference')
    for k in range(3072):
        a,bank,z=g.engine.event_direct.SLOT.unpack_from(cart,g.home.slot(k))
        check(all((bank<<16|z)<lo or (bank<<16|a)>=hi for lo,hi in AREAS),'Occupied script')
        if k in NATIVE:
            lo,hi=NATIVE[k]
            check(a==bank==z==0 and cart[lo:hi]==stock[lo:hi],'Occupied event')
    check(cart[0x5d6005:0x5d6009]==h('cf30cf5d')and cart[0x5dcf30:0x5dcf32]==h('f999'),'Wrong marker limit')


def event(cart,pitch=8):
    guard(cart)
    source(cart)
    check(pitch in (7,8),'Unsupported ordinary digit pitch')
    panel,flags,defines=funds(cart)
    payload=code(defines,pitch)
    check(cart[0x536f80:0x536f90]==h('ad1bd5c96c0bd035bd22d5c9506cd02d')and cart[0x536fbd:0x536fc3]==h('e2205c90805d')and len(payload)<=1024,'Occupied funds hook')
    # Input A16, X=0 for depth 2, X=5 for depth 3. The ordinary
    # depth-two path costs 32+24+22+14+16+24 = 132 master clocks.
    # Original SEP, JML, LDA dp, CMP, BNE, REP also cost 132.
    stub=h('c91309 d004 5c00d96b 8a d003 4c9880 e220 4c7480')
    check(cart[0x5d8090:0x5d809b]==h('a577c902d0dec220ad6dd5'),'Changed shallow path')
    edits,marks,events=[(0x536fbd,h('5cf0315d')),(0x5d31f0,stub),(0x6bd900,payload)],[],{}
    for (lo,hi),keys in AREAS.items():
        origin,_,table=next(m for m in [*g.MARKERS,(0x530000,0x538000,0x540000)] if m[0]<=lo<hi<=m[1])
        payload,bits=bytearray(),bytearray((hi-lo+7)//8)
        for k in keys:
            script,offsets=(panel,flags)if k==0x90f else group(k,LABELS[k])
            first=lo+len(payload)
            payload.extend(script)
            last=lo+len(payload)
            check(last<=hi,'Status overflow %03X %d %d'%(k,len(script),hi-first))
            if last<hi:
                payload.append(0)
            events[k]=(first,last)
            for n in offsets:
                pc=first+n
                bits[(pc-lo)//8]|=1<<(pc%8)
                marks.append(pc)
            edits.append((g.home.slot(k),g.engine.event_direct.SLOT.pack(first&65535,0x53,last&65535)))
        ptr=table+(lo-origin)//8
        check(not any(cart[ptr:ptr+len(bits)]),'Occupied status markers')
        edits.extend([(lo,bytes(payload)),(ptr,bytes(bits))])
        if hi==0x539c00:
            edits.append((0x5dcf30,(last&65535).to_bytes(2,'little')))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x54\x5d]))',cart,re.S):
        addr=int.from_bytes(m[1],'little')
        check((addr==0x5dcf30 and m.start()==0x5d6005)or
              all(not a<=addr<a+len(raw)for a,raw in edits),'Unexpected marker reference')
    return dict(edits=sorted(edits),events=events,marks=marks)


def build(cart,pitch=8):
    return g.yew.join(cart,cart,event(cart,pitch)['edits'])


SHA='b51f3a1dec826b1c7de0c7838272a54690f2c052737c2eff5be8d8adbc4e5303'
NARROW='e5fab09ac7aa73241ab5150fd109efa3d5c4013b86f6c68d45048b5883b94219'
