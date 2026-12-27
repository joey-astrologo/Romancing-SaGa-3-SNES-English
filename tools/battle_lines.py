"""SFC battle event strings ordered by the FD:9800 directory."""
from . import battle_open as opening, checkpoint
from .remaster import check

r=opening.r
base=opening.base
ROOT=r.WORK/'battle-lines'
CASES=(21,*range(51,70))


def fixture(cart,key):
    check(cart[0x2ce72:0x2ce75]==bytes.fromhex('2211b9'),'Reward entry')
    return cart[:0x2ce72]+bytes.fromhex('4c64ca' if key.startswith('muse') else '4c54ce')+cart[0x2ce75:]


def capture(cart,cases=CASES,key='scene'):
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(parents=True,exist_ok=True)
    seed=r.WORK/'reward-birch/checkpoints/menus6E6/start.mss'
    (folder/'start.mss').write_bytes(seed.read_bytes())
    (folder/(key+'.txt')).write_text(' '.join(map(str,cases)))
    opening.shortcuts.spell_menu.capture(folder/key,fixture(cart,key),script='battle_lines.lua',last=11520)


def sources(cart):
    from contextlib import closing
    import sqlite3
    stock=r.rom_bytes()
    check(stock[0x3d9800:0x3d988e]==cart[0x3d9800:0x3d988e] and
          stock[0x3d9a86:0x3d9a99]==cart[0x3d9a86:0x3d9a99] and
          stock[0x3d9b3c:0x3d9cad]==cart[0x3d9b3c:0x3d9cad],'Battle scripts changed')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=dict(db.execute("select id,en from strings where category='final_battle'"))
        defeat=db.execute("select en from strings where category='system' and id=299").fetchone()[0]
    # SFC groups the two Dream Eater lines after the challenge and the praise.
    order=(2,3,6,7,8,9,10,11,12,13,4,5,14,15,16,17,18,19,20)
    result={21:(299,'{hero}\n'+defeat)}
    for i,k in enumerate(order,51):
        line=rows[k].replace('$26','{skill}').replace('{M_NAME}','{enemy}')
        if k==11:
            line=line.replace(' do with',' do\nwith')
        if k==9:
            line=line.replace(' smiled\nand','\nsmiled and')
        check(' '.join(line.split())==' '.join(rows[k].replace('$26','{skill}').replace(
              '{M_NAME}','{enemy}').split()),'Changed battle wording')
        result[i]=(k,line)
    return result


def variables(cart):
    from . import battle_moves, battle_targets, battle_loot, battle_lists
    d={0x280+8*i:n for i,n in battle_loot.names(cart).items()}
    d.update({0xa80+8*i:n for i,n in battle_targets.names(cart).items()})
    d.update({p:n for p,(_,n,_,_) in battle_moves.records(cart).items()})
    d.update({p:n for p,(_,n) in battle_lists.entries(cart).items() if p>=0x9a00})
    return d


def program(cart,i,text):
    from . import batch
    import re,struct
    a,z=struct.unpack_from('<HH',cart,0x3d9800+2*i)
    src=cart[0x3d9a00+a:0x3d9a00+z]
    # Preserve the native per-glyph and explicit waits. Split at each inserted name.
    segments=[[]]
    while src:
        op=src[0]
        if op==0x25:
            segments[-1].append(src[1])
        elif op in (0x26,0x28,0x29):
            segments.extend([op,[]])
        elif op!=0x24:
            segments[-1].append(1)
        src=src[1+(op<0x24 or op==0x25):]
    pieces=re.split(r'(\{\w+\})',text)
    check(len(segments)==len(pieces),'Variable count')
    result=bytearray()
    for part,ops in zip(pieces,segments):
        if isinstance(ops,int):
            check(part=={0x26:'{skill}',0x28:'{hero}',0x29:'{enemy}'}[ops],'Wrong battle name')
            result.append({0x26:251,0x28:249,0x29:250}[ops])
            continue
        count=ops.count(1)
        step=0
        pos=0
        def emit(fragment):
            result.extend(252 if c=='\n' else batch.CODES[c] for c in fragment)
        for n in ops:
            if n==1:
                step+=1
                end=(step*len(part)+count-1)//count
                emit(part[pos:end])
                result.append(254)
                pos=end
            else:
                result.extend((253,n))
        emit(part[pos:])
    return bytes(result)+b'\xff'


def balloon(cart,i):
    from . import battle_calls, reward_willow as w
    name=sources(cart)[i][1]
    width=w.batch.width(name)
    n={54:5,55:9}[i]
    paper=battle_calls.paper(cart,n)
    bias=0 if i==54 else (paper-width)//2-2
    size=(width+7)//8*8
    for x in range(0,8,2):
        offset=(x+bias)//8*8-x+6
        check(0<=offset<=paper-size,'Balloon overflow')
    return n,bias,w.text_strips(name,size,2 if i==54 else 0,speech=True)


def layout(cart):
    from . import batch, battle_growth, name_entry
    import struct
    stock=r.rom_bytes()
    old=battle_growth.layout(battle_growth.base.read())
    spans=[(pc&65535,(pc&65535)+len(raw))for pc,raw in old.items()]
    spans.extend([(0x6800,0x6b00),(0x6200,0x65a0),(0x7300,0x7640),(0x9480,0x9840),
                  (0xa600,0xa820),(0xb0c0,0xb500)])
    gaps=checkpoint.mirror_gaps(stock,cart,0x60,0xb960,0xbf00,reserved=spans)
    data={}
    def emit(raw):
        addr=checkpoint.fit(gaps,len(raw))
        data[0x600000+addr]=raw
        return struct.pack('<H',addr)
    names=variables(cart)
    strings={s:emit(bytes(batch.CODES[c] for c in s)+b'\xff')for s in sorted(set(names.values()))}
    # The low byte selects a bucket of (bank FD high byte, text pointer) entries.
    buckets=[bytearray()for i in range(256)]
    for ptr,label in sorted(names.items()):
        buckets[ptr%256]+=bytes([ptr>>8])+strings[label]
    data[0x60b100]=b''.join(emit(bytes(bucket)+b'\0')for bucket in buckets)
    table=bytearray(140)
    for i,(_,line) in sources(cart).items():
        table[2*i:2*i+2]=emit(program(cart,i,line))
    data[0x60b300]=bytes(table)
    checkpoint.mirror_gaps(stock,cart,0x60,0xb100,0xb410,span=(0xb100,0xb410))
    records=bytearray()
    for i in (54,55):
        n,bias,(top,bottom)=balloon(cart,i)
        records+=bytes([n,bias])+emit(top)+emit(bottom)+struct.pack('<H',len(top)-1)
    data[0x60b400]=bytes(records)
    code=name_entry.assemble('battle_lines')
    check(len(code)<=0x500,'Battle reader too large')
    data[0x60b960]=code
    half=name_entry.assemble('battle_names')[0x1a5:]
    check(half==cart[0x62e400:0x62e400+len(half)] and len(half)<=128,'Bold glyph code')
    data[0x60be60]=half
    return data


def changes(cart):
    return [(0x2ca85,bytes.fromhex('22daaafe'),bytes.fromhex('2200bc60')),
            (0x2d1dc,bytes.fromhex('22a5b6fe'),bytes.fromhex('2260b960'))]+[
        (pc,cart[pc:pc+len(d)],d) for pc,d in layout(cart).items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,opening.changes(cart)+changes(cart))


GROUPS={'dialogue':CASES,'edited':(121,221),'museparty':(54,55),
        'headers':(52,53,58,59,61,62,63,64,65,66,67,68,69)}


def folders(cart,key):
    return tuple(ROOT/h[:8]/key for h in (base.SHA,r.sha(cart)))


def audit(cart):
    from . import batch
    import struct
    def word(addr):
        return struct.unpack_from('<H',cart,0x600000+addr)[0]
    def encoded(ptr,raw):
        start=0x600000+ptr
        check(cart[start:start+len(raw)]==raw,'Incorrect script at %04X'%ptr)
    for i,(_,text) in sources(cart).items():
        encoded(word(0xb300+2*i),program(cart,i,text))
        for row in text.splitlines():
            check(batch.width(row.format(hero='WWWWWWWW',enemy='',skill=''))<=144,'Battle width')
    names=variables(cart)
    for addr,label in names.items():
        check(0<addr>>8 and batch.width(label+'...')<=144,'Variable label')
        ptr=word(0xb100+2*(addr%256))
        while cart[0x600000+ptr] not in (0,addr>>8):
            ptr+=3
        check(cart[0x600000+ptr]==addr>>8,'Missing battle name')
        encoded(word(ptr+1),bytes(batch.CODES[c]for c in label)+b'\xff')
    return len(names)


def verify(cart):
    from . import batch,latin
    from PIL import Image
    parent=base.read()
    texts=sources(cart)
    evidence={}
    for key,ids in GROUPS.items():
        records=[]
        for p,image in zip(folders(cart,key),(parent,cart)):
            check((p/'sha256.txt').read_text().strip()==r.sha(fixture(image,key)),'Wrong event fixture')
            lines=[s.split()for s in (p/'lines.tsv').read_text().splitlines() if ' name ' not in s]
            check([(int(row[0]),row[1])for row in lines]==[(i,tag)for i in ids for tag in ('in','out')],
                  'Incomplete event replay')
            records.append([row[:4]+row[5:8]+row[9:12] for row in lines])
        check(records[0]==records[1],'Battle script timing or state drift')
        for i in ids:
            hero={121:'JulianA',221:'WWWWWWWW'}.get(i,'Katarina')
            text=texts[i%100][1].format(hero=hero,skill='Pollen',enemy='Gwayne')
            left,top,color,span=32,31,222,144
            if key=='museparty':
                left,top,color,span=(138 if i==54 else 120),103,24,(64 if i==54 else 104)
                n,bias,strips=balloon(cart,i)
                pos=int(records[1][2*ids.index(i)][3],16)
                check(pos=={54:0x9b78,55:0x9b7d}[i],'Wrong reply')
                buf=bytearray((p/f'{i}in.bin').read_bytes())
                for j,row in enumerate(strips):
                    start=512*(13+j)+2*((7*{54:20,55:16}[i]+bias)&0xf8)
                    check(buf[start:start+len(row)]==b'\x00\xff'*(len(row)//2),'Balloon edge')
                    buf[start:start+len(row)]=row
                check(buf==(p/f'{i}out.bin').read_bytes(),'Stray balloon write')
            rows=text.splitlines()
            ink={(left+x,top+16*j+y) for j,s in enumerate(rows)for x,y in latin.compose(s,batch.FONT)[0]}
            with Image.open(p/f'{i}.png') as img:
                pixels=img.convert('RGB')
                actual={(x,y)for y in range(top,top+16*len(rows))for x in range(left,left+span)
                        if pixels.getpixel((x,y))==(color,)*3}
            check(ink==actual,'Wrong ink '+text)
        evidence[key]=len(ids)
    return evidence
