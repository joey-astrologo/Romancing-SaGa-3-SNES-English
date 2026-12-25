"""Complete Steam's guest-room scene while keeping the original name calls live."""
import re
import struct
from . import thyme_bedroom as original, name_entry
from .remaster import check

t,r=original.t,original.r
a=t.k.a
ROOT=r.WORK/'sage-bedroom'
START,END=0x538700,0x538a10
SLOT=t.k.SLOT+5*(0x4dd-0x84b)
AREAS={START:(END,'144cbad52e2be279826549711ac100b4101a94ad89bb1807f8d536564dc02a94'),
       0x5d7be0:(0x5d8000,'31241914c7251e94768835f0efecb7b926eb673cd7b1fed0d9183238c071da2d'),
       0x5dca40:(0x5dd000,'c52b522550e41ddd105a58b3767764e434a3bc6edcd70cccab368050a14db9fc')}
PAGES={
    45974:(("I-it's me,", 'Monika.'),),
    45990:(('Is something the','matter, Milady?'),),
    46000:(("Maybe I'm just",'overthinking','things, but...'),('Would you mind terribly','if I rested here?')),
    46010:(('Lady Monika,','are you frightened, too?'),),
    46020:(('Julian','and I will stand guard','while you sleep.'),("You needn't worry.",)),
}
encode=t.b.sinon.castle.encode


def guard(base):
    check(base[SLOT:SLOT+5]==bytes.fromhex('9677421279'),'Unexpected bedroom selector')
    org=r.rom_bytes()
    for addr,(end,sha) in AREAS.items():
        check(r.sha(base[addr:end])==sha and base[addr:end]==org[addr-0x400000:end-0x400000],
              'Bedroom allocation occupied')
    for n in range(3072):
        first,bank,last=a.event_direct.SLOT.unpack_from(base,t.k.b.sinon.g.f.TABLE+5*n)
        check(all((bank<<16|first)>=end or (bank<<16|last)<addr for addr,(end,_) in AREAS.items()),
              'Overlapping guest event')
    for source in (org,base):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d]))',source,re.S):
            dest=int.from_bytes(m[1],'little')
            check(not any(k<=dest<hi for k,(hi,_) in AREAS.items()),f'Possible guest reference at {m.start():X}')


def event(base,*,timed=True):
    guard(base)
    source=original.source(base)
    offset=START-original.START
    cursor=source[45974]['start']
    script=bytearray(base[original.START:cursor])
    # The first three translated lines were already placed in bank 42.
    marks=[]
    waits=[]
    for pos,stop in ((0x4277de,0x427811),(0x427816,0x42782c),(0x42785f,0x427874)):
        check(base[stop]==0x2c and all(0x50<=v<0x60 or v>=0x80 for v in base[pos:stop]),'Changed prior page')
        marks.extend(offset+i for i in range(pos,stop) if base[i]<0x60)
        waits.append(offset+stop)
    check(len(marks)==21,'Changed prior text blocks')
    table,faces=bytearray(),bytearray()
    names,actors=[],[]
    def pc():
        return START+len(script)
    def draw(block):
        marks.append(pc())
        script.extend(block)
    def named(text,actor,first):
        raw=bytes.fromhex(t.k.tav.TOKENS[actor][1])
        k=0x3d1480+8*actor
        check(base[k:k+len(raw)+1]==raw+b'P','Changed live name')
        blocks=encode(text)
        for v in blocks[:first]:
            draw(v)
        script.extend([0x4a,actor])
        names.append(pc())
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0x7be0+len(faces),0xd56d+len(raw),raw[:2],raw[-2:]))
        n=len(raw)
        face=a.name_window.default_masks(text,a.batch.FONT,max(len(blocks),n+first))
        faces.extend(face[first*64:(first+n)*64])
        for v in blocks[first+n:]:
            draw(v)
    def emit(text):
        check(a.batch.width(text.replace('Monika','WWWWWWWW').replace('Julian','WWWWWWWW'))<=128,'Too wide')
        if text=='Monika.':
            named(text,6,0)
        elif text=='Julian':
            named(text,0,0)
        elif text=='Lady Monika,':
            # Select the complete default mask or a live spelling. For one
            # or two letters we need one extra transfer to finish the comma.
            branch=len(script)
            script.extend(bytes.fromhex('4f5c060000'))
            named(text,6,1)
            jumps=[]
            for j in (0,1):
                script.extend(bytes.fromhex('4e00'))
                jumps.append(len(script))
                script[branch+3+j]=len(script)-branch-5
                draw(encode('Lady')[0])
                for _ in range(1+j):
                    script.extend(bytes.fromhex('4a06'))
                    actors.append(pc())
            for j in jumps:
                script[j-1]=len(script)-j
        else:
            for block in encode(text):
                draw(block)
    for line,pages in PAGES.items():
        item=source[line]
        exact=''.join(item['english']).replace('*NPCname $06','Monika').replace('*NPCname $00','Julian')
        check(exact.replace('*newline','').removesuffix('*pause').split('*pause')==
              [' '.join(page) for page in pages],'Changed Steam bedroom text')
        script.extend(base[cursor:item['start']])
        cursor=item['end']
        for i,page in enumerate(pages):
            for j,row in enumerate(page):
                if i or j:
                    script.append(0x24)
                emit(row)
            if line==45974:
                script.extend(base[cursor:cursor+2])
                cursor+=2
                waits.append(pc())
            else:
                waits.append(pc())
                script.append(0x2c)
    script.extend(base[cursor:original.LIMIT])
    limit=pc()
    check(limit<END and len(names)==len(actors)==3 and len(faces)==640 and len(waits)==10,
          f'Bedroom script layout {limit:X}')
    bits=bytearray((END-START)//8)
    for pos in marks:
        j,k=divmod(pos-START,8)
        bits[j]|=1<<k
    bitmap=t.k.MASK+(START-t.k.START)//8
    check(not any(base[bitmap:bitmap+len(bits)]),'Overlapping kitchen markers')
    code=name_entry.assemble('sage_bedroom')
    check(len(code)<=0x1c0 and a.batch.width('Lady W')-a.batch.width('W')==29,'Unexpected reader layout')
    carry=a.name_window.default_masks('Lady',a.batch.FONT,2)[-64:]
    edits=[(SLOT,t.b.sinon.castle.slot_data(START,limit)),(START,bytes(script)+b'\0'),(bitmap,bytes(bits)),
           (0x5dca40,code),(0x5dcc00,struct.pack('<4H',*(i&65535 for i in [limit,*actors]))),
           (0x5dcc10,bytes(table)),(0x5d7be0,bytes(faces)),(0x5d7e80,carry)]
    # Share the 84B marker table. Its name guard keeps its original limit.
    for addr,old,new in [(0x5d6005,'cf00615d','cf00cc5d'),(0x5dc03e,'5c905bfa','5c40ca5d'),
                         (0x542308,'d02d','d04c'),(0x542356,'00000000','5c00cb5d'),
                         (0x54244f,'d02f','d0a7'),(0x5423f8,'00000000','5c80cb5d')]:
        check(base[addr:addr+len(bytes.fromhex(old))]==bytes.fromhex(old),'Changed hook '+hex(addr))
        edits.append((addr,bytes.fromhex(new)))
    if timed:
        tail=name_entry.assemble('sage_punctuation')
        check(len(tail)==31 and base[0x542380:0x54239f]==bytes(31) and
              base[0x2f87c0:0x2f87dd]==bytes.fromhex('a57729ff00c90200d02aad24d529ff00c9ef00d01fad1bd5c95608d017')
              and base[0x2f87f4:0x2f87f8]==bytes.fromhex('5c1ca3c6'),'Changed depth-two punctuation')
        edits=[item for item in edits if item[0]not in (0x542308,0x542356)]
        edits.extend([(0x542308,bytes.fromhex('d076')),(0x542380,tail)])
    return dict(events={0x4dd:(START,limit)},edits=edits,marks=marks,waits=waits,names=names,actors=actors)


def build(base,*,timed=True):
    return t.b.q.a.join(base,base,event(base,timed=timed)['edits'])


def aligned(base):
    """Select 4DD only on the depth-two path, before the ferry loop."""
    edits=event(base)['edits']
    # Restore the original ferry miss. A depth other than two branches
    # from 8094 to a relocated copy of the old rejection path at 8074.
    edits=[e for e in edits if e[0]!=0x5dc03e]
    for addr,old,new in [
            (0x5d8094,'d032','d0de'),
            (0x5d8074,'00'*4,'5c80805d'),
            (0x5d8080,'00'*10,'a577 c902 f010 5c905bfa'),
            (0x5d80c6,'e2205c10c05d','4c12c0 eaeaea'),
            (0x5dc00a,'00'*6+'a577 c902 f004 5c905bfa c220',
             'e220 4c40ca 000000 ad1bd5 c9dd04 f0f0 ebea')]:
        # 80C6 arrives in A16 after checking depth. Replace the second
        # depth check with LDA $D51B / CMP #$04DD / BEQ $C00A. XBA and
        # NOP keep the old clock on a miss. The ferry loop reloads A.
        check(base[addr:addr+len(bytes.fromhex(old))]==bytes.fromhex(old),'Changed depth guard '+hex(addr))
        edits.append((addr,bytes.fromhex(new)))
    check(base[0x5dc01c:0x5dc026]==bytes.fromhex('a20500 9b a20000 b91dd5'),'Changed ferry loop')
    return t.b.q.a.join(base,base,edits)
