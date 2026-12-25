"""Private follow-up. Route only the two long Myules refusals through an 9 × 3 bubble."""
import re
from . import rosemary_pub_party as d
from .remaster import check

r,a=d.r,d.a
START=0x535590
END=0x535640
ROOT=d.ROOT/'larger'
SLOT=d.p.gate.TABLE+5*0x4d0
ROBIN,MINSTREL=16132,16139


def guard(base):
    rom=r.rom_bytes()
    check(a.event_direct.SLOT.unpack_from(base,d.p.gate.TABLE+5*0xb32)==(0x5360,0x53,0x539b)and
          r.sha(base[0x535360:0x53539c])=='849c8e7b22946ad5730d1e60687b11704af3d719fc3b496c6cdb1d4267205213'and
          r.sha(base[0x5354d8:0x53552e])=='dca8af8f33770e6952e9a0460547881fdbc4db19a34adbac56a0442aae1c867a',
          'Missing party trial')
    check(base[START:END]==base[START-0x400000:END-0x400000]==rom[START-0x400000:END-0x400000]and
          r.sha(base[START:END])=='c9cf35e1b99ae5f736afdb19f1f21c1b2487682f2c2d380436a687d18f7c7b90'and
          r.sha(base[0x3b4961:0x3b498a])=='198834a2e53696fd56524c09d7878afe504987b54c1c278ae740491c90a0c8da',
          'Unexpected Myules window script or mirror')
    lo,hi=d.p.gate.marker(START),d.p.gate.marker(END)
    check(not any(base[lo:hi])and base[SLOT:SLOT+5]==bytes(5),'Occupied wide directory')
    check(a.event_direct.SLOT.unpack_from(base,d.p.gate.TABLE+5*0x4e1)[:2]==(END&65535,0x53),
          'Different adjacent road event')
    for n in range(3072):
        start,bank,end=a.event_direct.SLOT.unpack_from(base,d.p.gate.TABLE+5*n)
        check(bank!=0x53 or 0x530000+end<START or 0x530000+start>=END,'Wide refusal overlap')
    expected={pos+mirror for pos in (0x3a2c55,0x3cad12,0x3cc381)for mirror in (0,0x400000)}
    hits={}
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x54]))',base,re.S):
        addr=int.from_bytes(m[1],'little')
        if START<=addr<END or lo<=addr<hi:
            hits[m.start()]=addr
    expected=dict.fromkeys(expected,0x535605)
    expected.update({0x98b2d:0x535623,0x498b2d:0x535623})
    check(hits==expected and
          all(base[k-8:k+12]==rom[(k%0x400000)-8:(k%0x400000)+12]for k in hits),
          'Unexpected wide reference')


def words(t):
    pixels=d.latin.compose(t,a.batch.FONT)[0]
    x0=min(x for x,y in pixels)
    x1=max(x for x,y in pixels)
    shift=(143-x1-x0)//2
    left,rest=divmod(shift,16)
    pad=(rest+3)//4
    text=' '*pad+t
    x=rest-4*pad
    spans=[]
    for c in text:
        advance=d.latin.letter(c,a.batch.FONT)[1]
        spans.append((x,x+advance,128+tuple(a.batch.FONT).index(c)))
        x+=advance
    for _ in range(left):
        yield b'\x50'
    for start in range(0,x,16):
        group=[(i,v) for i,end,v in spans if i<start+16 and end>=start]
        check(start-15<=group[0][0]<=start,'Bad offset')
        yield bytes([0x50+start-group[0][0],*(v for _,v in group)])


def event(base,*,timers=(16,16)):
    check(timers in ((16,16),(64,48)),'Unknown timer pair')
    guard(base)
    d.source()
    data=bytearray()
    marks=[]
    def jump(actor):
        data.extend([0x45,0x15,actor,0x4e,0])
        return len(data)-1
    robin=jump(13)
    minstrel=jump(17)
    data.extend(base[0x3b4961:0x3b496d])
    data.extend(b'\x4e\x00')
    done=[len(data)-1]
    for line,idx,timer in zip((ROBIN,MINSTREL),(robin,minstrel),timers):
        data[idx]=len(data)-idx-1
        data.extend(bytes.fromhex('3c 03 0e 23 4f 30 08 05'))
        for j,text in enumerate(d.REFUSALS[line]):
            if j:
                data.append(0x24)
            for block in words(text.strip()):
                if len(block)>1:
                    marks.append(START+len(data))
                data.extend(block)
        data.extend([0x2b,timer])
        if line==ROBIN:
            data.extend(b'\x4e\x00')
            done.append(len(data)-1)
    for idx in done:
        data[idx]=len(data)-idx-1
    data.extend(base[0x3b496d:0x3b498a])
    end=START+len(data)
    check(end<END,f'Long reply overflow {end:06X}')
    bits={}
    for pc in marks:
        addr=d.p.gate.marker(pc)
        bits[addr]=bits.get(addr,0)|(1<<(pc%8))
    edits=[(START,bytes(data)+b'\0'),(SLOT,a.event_direct.SLOT.pack(START&65535,0x53,end&65535))]
    edits.extend((pos,bytes([v]))for pos,v in sorted(bits.items()))
    return dict(edits=edits,events={0x4d0:(START,end)},marks=marks)


def build(base,**kw):
    return d.p.yew.join(base,base,event(base,**kw)['edits'])


def matched(base):
    return build(base,timers=(64,48))
