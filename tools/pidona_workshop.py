"""Nora and Cain in the Pidona workshop. Add to the existing high-bank reader."""
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
from . import kalmia_run as t, name_window
from .remaster import check

k,r=t.k,t.r
f,h=k.f,k.h
ROOT=r.WORK/'pidona-workshop'
PARENT=t.SHA
NATIVE={0x505:(0x3b567f,0x3b59c8),0x506:(0x3b59c8,0x3b5a8e),
        0x507:(0x3b5a8e,0x3b5b55),0x508:(0x3b5b55,0x3b5c1d)}
POOLS={0x505:(0x55bf78,0x55ccf8),0x506:(0x55b900,0x55bd60),
       0x507:(0x55d708,0x55d968),0x508:(0x55d968,0x55dc30)}
SOURCES={
    63884:(0x5694,0x569b),63893:(0x56a5,0x56aa),63902:(0x56b0,0x56be),
    63915:(0x56d2,0x56e6),63934:(0x56ee,0x56fc),63939:(0x56fd,0x5724),
    63992:(0x5725,0x5737),64003:(0x573d,0x58f6),64069:(0x5901,0x592e),
    64080:(0x5934,0x5969),64099:(0x5975,0x5994),64120:(0x59af,0x59b8),
    64124:(0x59b9,0x59c0),64139:(0x59d3,0x59e6),64154:(0x59ef,0x59f6),
    64157:(0x59f7,0x5a02),64161:(0x5a03,0x5a3a),64183:(0x5a45,0x5a71),
    64202:(0x5a72,0x5a89),64233:(0x5aaa,0x5ad9),64244:(0x5ade,0x5aee),
    64253:(0x5af4,0x5b17),64259:(0x5b19,0x5b30),64267:(0x5b31,0x5b48),
    64293:(0x5b71,0x5b9f),64304:(0x5ba4,0x5bb4),64313:(0x5bba,0x5bdf),
    64321:(0x5be1,0x5bf8),64329:(0x5bf9,0x5c10)}
ROLES=(63915,63939,64139,64183)
NAMES={63893:('Nora!',0),64120:('Help Nora.',1),64202:("The name's Nora.",3)}


def parent():
    return k.build(k.parent())


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 63884 and 64329 order by line').fetchall()
        rev=f.sfc.reverse({h(code):glyph for code,glyph in db.execute('select code,glyph from glyphs')})
    rev.update({a:h(b)for a,b in zip('へ一親派港べ混直ぱ掛印調沈','9e e5 216b 22b0 22d8 dd 2225 21d2 2267 22e0 22e3 2224 2350'.split())})
    check(r.sha(json.dumps(rows,separators=(',',':')).encode())==
          'fe8751a39f6d9ebc8d7b976f84f46b167ea4d24262797c6d26bdece350a78101','Changed Steam records')
    check(base[0x3cdc45:0x3cdc4c]==h('33a9472e2e562e') and base[0x3cdd76:0x3cdd88]==h('33a946682e33a9034e024e03c2652ec55d68')
          and base[0x3cdca7:0x3cdcb0]==h('33a9030bc0c55c8053'),'Changed dialogue helpers')
    pages,voices={},{}
    for n,j,e in rows:
        jp,en=json.loads(j),json.loads(e)
        if n==64181:
            check(jp==[';*newline']and en==[''],'Not blank')
            continue
        a,b=SOURCES[n]
        def voice(text,hero):
            return text[text.index('*'+hero)+1:text.index('*end'+hero)]
        if n in ROLES:
            jp=voice(jp,'male')+['*pause']
        raw=b''.join(f.sfc.control(z)or rev[z]for z in f.sfc.symbols(jp))
        # These three Japanese suffixes dispatch through conditional helper events.
        if n in (63915,64139):
            raw=raw[:-3]+h('0bb6eb2c')
        elif n==63939:
            raw=raw.replace(h('c265e7'),h('0bcbe7'))
        elif n==64183:
            raw=raw[:-5]+h('0bbfeb2c')
        elif n in (64202,64267,64329):
            raw=raw[1:]
        actual=base[0x3b0000+a:0x3b0000+b]
        check(actual.replace(b'$',b'')==raw.replace(b'$',b''),'No Japanese match '+str(n))
        def layout(tokens):
            text=''.join(tokens).replace('*NPCname $19','Nora').replace('*newline',' ')
            wide=n in (64003,64069,64080,64253,64313,64267,64329)
            if n in (64233,64293):
                text=text.replace('Pirate! ','Pirate!*pause')
            if n==64202:
                return (("You have a point.",),("The name's Nora.","Put 'er there, partner."))
            return tuple(f.wrap(line,wide)for line in text.split('*pause')if line.strip())
        if n in ROLES:
            for role,hero in zip(f.SPEAKERS,f.HEROES):
                tag='male'if role<4 else hero if n==63939 else'female'
                voices[n,role]=layout(voice(en,tag))
        else:
            pages[n]=layout(en)
    return pages,voices


def assemble(names,events):
    pairs=dict(Story=events[0x505][1],Recruit=events[0x506][1],Call=names[63893],Option=names[64120],Name=names[64202])
    flags=[arg for key,v in pairs.items()for arg in ('-D',f'{key}={v&65535}')]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'link').write_text('[objects]\ncode.o\n')
        subprocess.run(['wla-65816',*flags,'-o','code.o',r.ROOT/'asm/pidona_workshop.asm'],cwd=d,check=True)
        subprocess.run(['wlalink','-b','link','code.bin'],cwd=d,check=True)
        return (d/'code.bin').read_bytes()


def event(base):
    guard(base)
    pages,voices=source(base)
    marks,events,edits,pauses,names,paths=[],{},[],[],{},{}
    def pc():
        return start+len(data)
    def gap():
        # Keep every possible long-ROM operand in the source intact, even when it is inline data.
        for destination in ISLANDS:
            if 0<destination-pc()<24:
                length=destination-pc()+16
                data.extend((0x4e,length))
                data.extend(base[pc():pc()+length])
    def emit(line):
        raw=h(f.batch.pack(line,14)['encoded'])
        blocks=list(re.finditer(rb'[\x50-\x5f][\x80-\xff]*',raw))
        if n in NAMES and line==NAMES[n][0]:
            keep=NAMES[n][1]
            for m in blocks[:keep]:
                marks.append(pc())
                data.extend(m[0])
            data.extend(h('4a19'))
            names[n]=pc()
            return
        for m in blocks:
            gap()
            marks.append(pc())
            data.extend(m[0])
    def wait():
        pauses.append((n,pc()))
        data.append(0x2c)
    def say(pages,final=True):
        for j,page in enumerate(pages):
            if j:
                data.extend(h('4f40'))
            for i,line in enumerate(page):
                if i:
                    data.append(0x24)
                if n==64003:
                    line=' '*round((224-f.batch.width(line))/8)+line
                emit(line)
            if j+1<len(pages) or final:
                wait()
    for event_id,(start,stop)in POOLS.items():
        data=bytearray()
        old,limit=NATIVE[event_id]
        for n,(a,b)in SOURCES.items():
            lo,hi=0x3b0000+a,0x3b0000+b
            if not old<=lo<hi<=limit:
                continue
            data.extend(base[old:lo])
            if n in (63939,63992,64157,64161,64183,64202,64233,64267,64293,64329):
                data.extend(h('4f40'))
            if n in ROLES:
                options=[(0,3),(4,7)]if n!=63939 else[(0,3)]+[(i,i)for i in range(4,8)]
                for low,high in options:
                    data.extend([0x33,0xa9,low*16+high,0x4e,2,0x4e,0])
                    here=len(data)
                    at=len(marks)
                    say(voices[n,low],False)
                    check(0<len(data)-here<256,'Voice too long')
                    data[here-1]=len(data)-here
                    for role in range(low,high+1):
                        check(voices[n,role]==voices[n,low],'Different voice')
                        paths[n,role]=marks[at:]
                wait()
            else:
                say(pages[n],n not in (63893,64120,64124))
                if n==64120:
                    data.append(0x24)
            old=hi
        data.extend(base[old:limit])
        check(pc()<stop,f'Overflow {event_id:03x} {pc():06x} / {stop:06x}')
        events[event_id]=(start,pc())
        edits.extend([(start,bytes(data)),(f.slot(event_id),f.event_direct.SLOT.pack(start&65535,0x55,pc()&65535))])
    code=assemble(names,events)
    check(len(code)<=0x88,'Reader too large')
    masks=b''.join(name_window.default_masks(line,f.batch.FONT,3+prefix)[prefix*64:]for line,prefix in NAMES.values())
    check(len(masks)==576,'Name mask count')
    edits.extend([(0x55600d,b'\x62'),(0x556070,h('4c80d1')),(0x55d180,code),(0x55d208,masks)])
    bitmap=k.extension(marks)[2][1]
    for lo,hi in events.values():
        first,last=(lo-k.FIRST)//8,(hi-k.FIRST+7)//8
        edits.append((k.TABLE+first,bitmap[first:last]))
    return dict(events=events,edits=edits,marks=marks,pauses=pauses,pages=pages,voices=voices,names=names,paths=paths)


def build(base):
    image=f.yew.join(base,base,event(base)['edits'])
    for at in ISLANDS:
        check(image[at-8:at+9]==base[at-8:at+9],'Changed guarded mirror access')
    return image


REGIONS={
    POOLS[0x505]:'be5191e82c26f120018b752f263c57a202b723c983a851456f756d74c44fd8e8',
    POOLS[0x506]:'f4f9070ef6671e77b3576338cb1701f0e0561bebbc4a1d49443c995e2a55bfff',
    POOLS[0x507]:'ef9a2efe6c8341b1a6c76bacaa66e0a445312f83340121c257385ddb9186c566',
    POOLS[0x508]:'f5ee6f1cc23e6690455dca61ec904b59fa1804a36a4a324ce78d60017372bff0',
    (0x55d180,0x55d448):'686dbb580b2d620222d29ca8588d1f49bfee7493260e1b6abf13b505e388c679',
}
ISLANDS=(0x55c4d5,0x55c57d,0x55c6dd,0x55c9d5)


def guard(base):
    stock=r.rom_bytes()
    check(len(base)==0x800000 and base[0x3b567f:0x3b5c1d]==stock[0x3b567f:0x3b5c1d]and
          r.sha(base[0x3b567f:0x3b5c1d])=='59966d43d98de7457f6ac76c9ac51cd5422324be7b5afc16c0b8bbf2a372987b',
          'Changed native conversation')
    native=tuple(f.sfc.event_ranges(stock))
    for n,span in NATIVE.items():
        check(native[n][2:]==span and base[f.slot(n):f.slot(n)+5]==bytes(5),'Slot already assigned')
    for (lo,hi),digest in REGIONS.items():
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==stock[lo-0x400000:hi-0x400000] and
              r.sha(base[lo:hi])==digest,'Occupied workshop region')
    check(r.sha(base[0x556000:0x556080])=='03f8d3dc93ff063e2e11f23e5e8465837e5eca41df138c57155d46ff5af9e3f8'
          and base[0x3d1548:0x3d1550]==h('9ae5a85050505050')
          and base[0x67a1f0:0x67a1f8]==h('bf00a06c5c1f5841')and base[0x67a21b]==0xd4,'Unexpected reader or Nora')
    check(r.sha(base[0x55dc38:0x55ea2f])=='2255767ba1abd10d367613e222387c3b804d94679ebda0ed0828c8b0d9a61cb2'and
          r.sha(base[0x55f158:0x55f56a])=='644243a78ca47f5ecddf582d1847825a5a69e5ef72b482c73ce87b7adddb5d39'and
          r.sha(base[k.TABLE:k.TABLE+k.LENGTH])=='d6f88b063e6941adf6431c6b40acdc14bb3080252cede14954a3b39aebbf8e57'
          and not any(base[k.TABLE:k.TABLE+1127]),'Changed Kalmia markers or scripts')
    for i in range(3072):
        lo,page,hi=f.event_direct.SLOT.unpack_from(base,f.slot(i))
        check(page!=0x55 or hi<0xb900 or (i,lo,hi) in ((0x636,0xdc38,0xea2f),(0x637,0xf158,0xf56a)),
              'Other event occupies high 55')
    for image in (base,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x55))',image,re.S):
            dest=int.from_bytes(m[1],'little')
            if m.start()in (0xbe6f0,0x4be6f0,0x3b4b34,0x7b4b34,0x3c6db0,0x7c6db0,0x451111)and dest in ISLANDS:
                continue
            check(not any(lo<=dest<hi for lo,hi in (*REGIONS,(0x556070,0x556073))),'Unexpected long operand')
