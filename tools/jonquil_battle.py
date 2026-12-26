"""Two Robin-route formations in Yarmouth, after the three new speeches."""
from contextlib import closing
import re
import sqlite3
from . import jonquil as j, redbud_wave as w, verbena_speed_check as s
from .remaster import check

r,h,q=j.r,bytes.fromhex,s.v.q
ROOT=r.WORK/'jonquil-battle'
SPANS=((0x6d5477,0x6d5500,'20710446d952bcd50c3da1ce4c2668ba771f951fc3a78e082703ecc197e961b7'),
       (0x6e3500,0x6e3e00,'aee7de71b9f71b5af8c93de6653c381761b4e2fc837000e07e8a22dc51b4add7'),
       (0x6e4100,0x6e4700,'449d7e95c9a86490296f9045a3a40aa1972a77e58699d7d7b9b2a3b5c51f61c7'))
PRIOR=((0x3a5e20,0x3a5e7e,'9168333193a325acf5b35eb6d89a3d64d28ca0471e23f4fbcfb8f8c8dc769f6e'),
       (0x5eea00,0x5eea40,'68f7554c34dcb82cc2cffde0154df6130fa4682d149719581360cdb416671ba1'),
       (0x6d5400,0x6d5477,'a72deb74c8adccc8122112cc6b5cc2d3a97ef06afbdbd3b288ecd0fb62db703d'),
       (0x6da810,0x6da8b4,'f883b0b352275621f884637db23567a611e5505645605094389761f9d17337fe'),
       (0x5edb00,0x5edb80,'743bb50e6d5639af57527daa0180768a1b53a54f00475e20ef4ec05d4f5060f3'),
       (0x5e62c0,0x5e62e6,'c1af58e6c6b80c1ed172e11680a8d5cc51413c4b7e527240be8be42057dc72fc'),
       (0x5ecb00,0x5ecb6b,'c5ce0aee681746c841c64d2c4686f94b4da9eab8bd87747aeaaa79396f71ff1d'))
SOURCES=(('skills',154,0x2dc4,'空気投げ','Tumble'),('skills',150,0x2d9c,'キック','Kick'),
         ('enemy_skills',31,0x32f6,'毒牙','Poison Fangs'),('enemy_skills',32,0x3300,'毒撃','Poison Strike'),
         ('enemies',17,0x0b08,'ワーバット','Warbat'),('enemies',18,0x0b10,'土魚','Soilfish'))
WAIT=(243198,205038,22698,22852,13334,10142,12942)
LEAD=(24200,24000,30000,55000,10000)


def guard(image):
    original=r.rom_bytes()
    for a,b,digest in (*SPANS,*PRIOR):
        check(r.sha(image[a:b])==digest,'Changed reader or occupied storage')
    for a,b,_ in SPANS:
        first,last=a-0x400000,b-0x400000
        check(image[a:b]==image[first:last]==original[first:last],'Different expansion mirror')
    check(image[0x5eea36:0x5eea40]==s.v.sage.reader()[54:64]==bytes(10),'Changed Sage padding')
    check(image[0x6daa10:0x6dab70]==w.tiles(0)and image[0x2f2f60:0x2f2fc0]==w.birch.TOP[-96:]
          and image[0x2f4820:0x2f4880]==w.birch.BOTTOM[-96:],'Different original title or frame')
    spans=[(a,b)for a,b,_ in SPANS]+[(0x5eea36,0x5eea40)]
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x5e\x6d\x6e]))',image,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not any(a<=addr<b for a,b in spans),'Existing long access')
    for pc in range(0x410000,0x413c00,5):
        start=int.from_bytes(image[pc:pc+3],'little')
        end=start+int.from_bytes(image[pc+3:pc+5],'little')
        check(not any(a<end and start<b for a,b in spans),'Overlapping event')
    for addr in (0x5eea36,0x6d5477,0x6e3502,0x6e3580,0x6e3600,0x6e3700,0x6e3780,0x6e3802,0x6e3900,
                 0x6e3a00,0x6e3b00,0x6e3c00,0x6e3cc0,0x6e3d60,0x6e4100,0x6e4180,0x6e4202,0x6e4262,
                 0x6e4300,0x6e4500,0x6e45a0,0x6e4640,0x6e46a0):
        check(addr.to_bytes(3,'little')not in image,f'Prior reference to {addr:x}')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for category,slot,ptr,jp,name in SOURCES:
            pc=0x3d0000+ptr
            n=8 if category=='enemies'else 10
            row=db.execute('SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category=? AND slot=?',
                           (category,slot)).fetchone()
            check(row==(pc,jp,jp,name,image[pc:pc+n]),'Changed Steam source '+name)


def fill(name,start,span,begin,end):
    ink,outline=w.p.oc.c.points(name)
    dx=(begin+end-1-max(x for x,y in ink)-min(x for x,y in ink))//2
    data=bytearray(4*span)
    for half in (0,1):
        for y in range(8):
            for x in range(span):
                pt=x+start-dx,y+8*half
                pixel=1 if pt in ink else 3 if pt in outline else 2*((x+y)&1)
                if x+start<begin:
                    pixel=3 if x+start==begin-1 else 1
                pos=half*span*2+16*(x//8)+2*y
                data[pos]|=(pixel&1)<<(7-x%8)
                data[pos+1]|=(pixel>>1)<<(7-x%8)
    return bytes(data)


def strike():
    # Two clear pixels either side including the inset of the left tile.
    body=fill('Poison Strike',0,72,-2,72)
    out=bytearray(b''.join(h('fc85fc86')*4+body[n:n+144]+h('fc84')*8 for n in (0,144)))
    ink,_=w.p.oc.c.points('Poison Strike')
    x=min(a for a,y in ink)
    for y in range(16):
        if (x,y)in ink:
            k=176*(y//8)+2*(y%8)
            out[k]|=1
            out[k+1]|=1
    return bytes(out)


def edits(image,wait=WAIT,lead=LEAD):
    guard(image)
    code=w.p.d.name_entry.assemble('jonquil_battle')
    data=[(0x3a5e6a,h('c52d')),(0x5eea09,h('2c')),(0x5eea36,h('5c02356e')),
          (0x6da846,h('5c80356e')),(0x6d5404,h('72')),(0x6d5412,h('64')),(0x6d5477,h('5c00366e')),
          (0x6e3502,code)]
    for i,(title,size,gaps,n,src,y)in enumerate((('Tumble',56,(11,11),128,0x4100,15),('Kick',40,(10,10),96,0x4202,1))):
        code=h('da5a8b')+b''.join(q.transfer(src+n*row,0x8430+512*row,n,0x6e)for row in (0,1))
        code+=q.s.c.q.wait(wait[i])+h('cad0fd ab7a a0')+w.word(y)+h('fa68286b')
        data.extend([(0x6e3700+i*0x80,code),(0x6e0000+src,q.a.pack(title,size,gaps))])
    data.extend([(0x6e3cc0,fill('Warbat',64,80,64,150)),(0x6e4300,strike()),
                 (0x6e4500,fill('Warbat',56,80,50,136)),(0x6e4640,fill('Soilfish',32,48,36,80))])
    for i,pc in enumerate((0x6e3802,0x6e3900)):
        # Keep the prior enemy title's measured frame copy sequence.
        code=w.code(0,1,1)
        code=code[code.index(h('6828a20100')):code.index(h('ea'*10))]
        if i:
            code=code.replace(h('a210aa'),h('a20043')).replace(h('547e6d'),h('547e6e'))
        code=code[:2]+q.s.c.q.wait(lead[i])+code[5:]+q.s.c.q.wait(wait[2+i])+h('cad0fdab7afa68286b')
        data.append((pc,code))
    for i,(dst,src,n)in enumerate(((0xb470,0x4500,160),(0xa440,0x4640,96),(0xa680,0x3cc0,160))):
        code=q.s.c.q.wait(lead[2+i])
        # Use Y for the wait. X still points to the first native glyph.
        step=2 if i==1 else 1
        code=code[:-3]+h('a0')+code[-2:]+h('88d0fd')+h('e8')*step+h('86aa e67e e67e 22da aafe 08')
        code+=h('ca')*step+h('86aa c67e c67e e664 c23048da5a8b')
        code+=b''.join(q.transfer(src+n*row,dst+512*row,n,0x6e)for row in (0,1))
        code+=q.s.c.q.wait(wait[4+i])+h('cad0fdab7afa68286b')
        data.append((0x6e3a00+i*256,code))
    direct={0x3a5e6a,0x5eea09,0x5eea36,0x6da846,0x6d5404,0x6d5412}
    for pc,value in data:
        check(pc in direct or any(lo<=pc and pc+len(value)<=end for lo,end,d in SPANS),'Out of reserved span')
    return sorted(data)


def apply(image):
    return w.p.d.yew.join(image,image,edits(image))


SHA='a675c8607e1af8206f72fa1d130f44e4eadbc10a5538fb9f628f942ec1be2ff6'
FINAL=ROOT/'aligned'
UPPER=((0,0x2dc4,0xfd,0x153d,0x105,0,0xb3c,10),(0,0x2d9c,0xfd,0x153d,0x105,0,0xb3c,10),
       (0,0x32f6,0xfd,0x15a6,0x105,0,0xb3c,10),(0,0x3300,0xfd,0x1597,0x105,0,0xb3c,10))
LOWER=((3,0xb08,0xfd,0x15a6,0x1909,6,0xb3c,8),(3,0xb10,0xfd,0x1597,0x1107,3,0xb3c,8),
       (3,0xb08,0xfd,0x1597,0x120b,6,0xb3c,8))
TICKS={'matador':(*range(52224,52233),52245,52300,*range(52380,52389),52400,52500,52700,53000,53347,53458,54349),
       'pierce':(*range(53066,53076),53100,53250,*range(53390,53402),53410,53999,*range(54058,54069),54140,
                 54242,*range(54246,54257),54349)}


def fixtures(upper):
    active=UPPER if upper else LOWER
    rows=list(active)
    for row,width in zip(active,(4,3,2,2)if upper else(6,3,6)):
        for k,n in ((3,0x15c4),(4,row[4]+2),(5,width+1),(6,0x1b3c),(7,8 if upper else 10)):
            rows.append((*row[:k],n,*row[k+1:]))
    if upper:
        rows.extend((*w.probe.ACTIVE,s.v.ROW))
        rows.extend((0,p,0xfd,a,0x105,0,0xb4a,10) for p,a in
                    ((0x2874,0x153d),(0x29fa,0x155b),(0x2cee,0x153d),(0x2db0,0x153d),
                     (0x2dd8,0x153d),(0x28ec,0x153d),(0x2b62,0x154c),(0x32ec,0x1597),(0x3350,0x1597)))
    else:
        rows.append(w.probe.q.MATCH[-1])
        rows.extend(w.probe.q.others()[-2:])
    return tuple(rows)


def record(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==trial,'Unexpected overlay')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    data,shots=s.q.run.k.inputs('cold',True)
    def side(tag,cart):
        d=root/tag
        s.q.run.k.c.capture(d/'cold',cart,data,shots,ram=sorted(set(shots)|set(s.run.SAMPLES)),
                            checkpoints=[s.q.run.FIRST,*s.run.TICKS])
        state=d/'cold'/f's{s.q.run.FIRST}.bin'
        for name in s.run.CASES:
            s.q.run.capture(d/name,cart,s.run.tape(name),state,ram=s.q.IDLE if name=='idle'else TICKS.get(name,()))
        for name,ticks in TICKS.items():
            s.q.run.k.c.capture(d/'cpu'/name,cart,s.run.tape(name),state=state,checkpoints=ticks)
        w.probe.capture(d/'up',cart,fixtures(True))
        w.probe.q.capture(d/'low',cart,fixtures(False))
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()
