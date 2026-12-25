"""Katarina’s and Monika’s controller routes through the opening storm."""
from pathlib import Path
import ctypes
import json
import sys
import zlib
from unittest.mock import patch
from . import sage_openings as source, juniper_names as names, throne_hair, dill_layout
from .remaster import check

s,r,core=source.s,source.r,names.core
ROOT=r.WORK/'dill-storm'
POINTS=(1023,1120,1198,1490,1739,1770,1829,1888,2249,2429,2520,2578,2608,2668,2890,4200)
def keys(hero):
    if hero=='katarina':
        return bytes(next((v for v in [core.button(f,'wait')] if v!=None),255) for f in range(1,8001))
    schedule,at=names.keys('monika','Luna',creation_delete=True)
    first=at-10
    data=bytearray([255])*first
    for i in range(1,first+1):
        if i<300:
            if i>=120 and i%30<4:
                data[i-1]=core.START
        else:
            data[i-1]=next((v for tick,v in schedule.items()if tick<=i<tick+4),255)
    data.extend(zlib.decompress((s.FINAL/'routes/monika/states.z').read_bytes())[1282::1283])
    return bytes(data)


def worker(digest,hero,points,presses,edit=""):
    check(r.sha(Path('test.sfc').read_bytes())==digest,'Wrong storm image')
    shots={f:f't{f}'for f in json.loads(points)}
    buttons=bytearray(keys(hero))
    for lo,hi,button in json.loads(presses):
        buttons[lo:hi]=bytes([button])*(hi-lo)
    lib=s.t.k.road.a.library()
    def press(frame,key):
        tick=frame-1
        ptr=lib.retro_get_memory_data(2)
        if edit and tick in (2800,3400):
            from . import name_entry
            check(hero=='monika' and ctypes.string_at(ptr+0xf300,8)==name_entry.encode(
                ('Luna' if tick==2800 else edit).ljust(8)),'Unexpected edited name')
            ctypes.memmove(ptr+0xf300,name_entry.encode((edit if tick==2800 else 'Luna').ljust(8)),8)
        if tick>=980:
            raw=ctypes.string_at(ptr,131072)
            def num(p,n=2):
                return int.from_bytes(raw[p:p+n],'little')
            print(tick,f'{num(0xd51b):03X}',f'{num(0x78,3):06X}',f'{num(0x7b):04X}',num(0x77,1),
                  f'{num(0xd51d,3):06X}',raw[0xd56d:0xd575].hex(),num(0xf000,1),num(0x914),buttons[tick],
                  raw[0xf300:0xf308].hex(),r.sha(raw[0xf000:0xf500]),file=log)
        return None if buttons[tick]==255 else buttons[tick]
    with open('storm.tsv','w')as log,patch.object(core,'button',press),patch.dict(core.NATURAL,{'field-katarina':shots}):
        core.run(r.CORES/'snes9x_libretro.dylib',Path('test.sfc').resolve(),r.fills()['FF'],'field-katarina')


def capture(root,image,hero,points=POINTS,presses=(),edit=""):
    offset=600 if hero=='monika'else 0
    throne_hair._capture(root/hero,image,r.sha(image),hero,json.dumps([x+offset for x in points]),
                         json.dumps(presses),edit,module='tools.dill_storm')


def pair(root,image,**kwargs):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(lambda hero:capture(root,image,hero,**kwargs),('katarina','monika')))


if __name__=='__main__':
    worker(*sys.argv[1:])

START,END=0x538a20,0x539200
SLOT=0x410000+5*0x840
LO,HI=source.RANGES[0x840]
encode=s.bedroom.encode
a=s.bedroom.a
INTRO=('This weather surely','bodes ill. ...I pray all is','well with my brother.')
STRIKE=("Then it's decided.",'Tonight we strike.')


def event(base,*,full=False,waits=(32,32),wide=False):
    check(r.sha(base[LO:HI])=='4dc78b9d34fb4aba8cc654f96d62caa396f923c2a7d31571ea17a34633192252' and
          base[SLOT:SLOT+5]==bytes.fromhex('4670449a72'),'Wrong prior event 840')
    check(r.sha(base[START:END])=='e1a1e8e0d4824f5be7fbaae268ca55c7a272e0583fb061e55ae4230e0de6212e'
          and base[START:END]==r.rom_bytes()[START-0x400000:END-0x400000],'Occupied opening space')
    for k in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,0x410000+5*k)
        check(bank!=0x53 or lo>=END&65535 or hi<START&65535,'Overlapping storm event')
    records=source.source(base)
    script=bytearray(base[LO:records[58412]['start']])
    marks,holds,stops=[],[],[]
    def pc():
        return START+len(script)
    def blocks(data):
        for block in data:
            marks.append(pc())
            script.extend(block)
    def hold(n):
        script.extend([0x2b,n])
        holds.append(pc())
    def pause():
        stops.append(pc())
        script.append(0x2c)
    def copy(start,end):
        fragment=base[start:end]
        for k,x in enumerate(fragment):
            if 0x447089<=start+k<0x4470ec or 0x447112<=start+k<0x447179:
                check(x==0x24 or x>=0x80 or 0x50<=x<=0x5f,'Unexpected old storm text')
                if x<0x60 and x!=0x24:
                    marks.append(pc()+k)
            if start+k in (0x4470f1,0x447179):
                stops.append(pc()+k)
        script.extend(fragment)
    en=[''.join(records[i]['english']).replace('*newline','')for i in (58412,58414)]
    check(' '.join(en)==' '.join(INTRO) and all(a.batch.width(v)<=144 for v in INTRO),'Storm line overflow')
    check(a.batch.width('bodes ill.')<=48<a.batch.width('bodes ill. '),'Invalid timed split')
    if wide:
        check(script[-8:]==bytes.fromhex('3c050f234f300801'),'Wrong window')
        script[-8:]=bytes.fromhex('3c000f224f300d01')
        blocks(encode(en[0]))
        hold(waits[0])
        script.append(0x24)
        blocks(encode(en[1]))
    else:
        blocks(encode(INTRO[0]))
        script.append(0x24)
        blocks(encode(INTRO[1])[:3])
        hold(waits[0])
        blocks(encode(INTRO[1])[3:])
        script.append(0x24)
        blocks(encode(INTRO[2]))
    hold(waits[1])
    copy(records[58414]['end']+2,records[58449]['start'])
    check(' '.join(STRIKE)+'*pause'==''.join(records[58449]['english']),'Changed strike line')
    blocks(encode(STRIKE[0]))
    script.append(0x24)
    blocks(encode(STRIKE[1]))
    pause()
    copy(records[58449]['end'],records[58462]['start'])
    extra=[]
    if full:
        extra=conspiracy(base,records,script,pc,copy,blocks,pause)
    else:
        copy(records[58462]['start'],HI)
    limit=pc()
    check(limit<END,'Storm overflow')
    edits=[(SLOT,s.t.b.sinon.castle.slot_data(START,limit)),(START,bytes(script)+b'\0')]
    return dict(events={0x840:(START,limit)},marks=marks,waits=holds,stops=stops,edits=edits+extra)


def build(base,**kwargs):
    info=event(base,**kwargs)
    limit=info['events'][0x840][1]
    return s.t.b.q.a.join(base,base,info['edits']+dill_layout.expand(base,info['marks'],limit))

PAGES={
    58462:(('That fool Mikhail','was arrogant enough to rush into','battle with only a small retinue.'),
           ('Once we stake claim to Loanne,','he will have no choice but to submit.')),
    58493:(('And then...at long last I will take','my rightful place as the marquis of','Loanne!'),),
    58513:(('And when victory is','ours, I hope that you','will grant me the honor'),
           ('of serving by your side','as chancellor, Milord...?')),
    58535:(('Hahahaha!',),),
    58540:(('Ahahaha!',),),
    58549:(('Fear not. Your loyalty','will be repaid in kind.'),('But there is still one','loose end to tie up.'),
           ('Make absolutely certain','that Monika','is detained.')),
    58565:(('Understood, Milord.',),('It never hurts to have','a trump up our sleeve.')),
}
NAMED={'That fool Mikhail':('4a05','a18785aa',3),'Once we stake claim to Loanne,':('3b08','ac82e598',7),
       'Loanne!':('3b08','ac82e598',0),'that Monika':('4a06','a49787',1)}


def conspiracy(base,records,script,pc,copy,blocks,pause):
    import struct
    from . import name_entry
    table,faces,actors=bytearray(),bytearray(),[]
    def named(text):
        instruction,raw,first=NAMED[text]
        code=bytes.fromhex(raw)
        size=len(code)
        row=encode(text)
        blocks(row[:first])
        script.extend(bytes.fromhex(instruction))
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0x9200+len(faces),0xd56d+size,code[:2],code[-2:]))
        masks=a.name_window.default_masks(text,a.batch.FONT,max(len(row),size+first))
        faces.extend(masks[first*64:(first+size)*64])
        blocks(row[first+size:])
    def emit(text):
        if text=='that Monika':
            branch=len(script)
            script.extend(bytes.fromhex('4f5c060000'))
            named(text)
            ends=[]
            for i in range(2):
                script.extend(bytes.fromhex('4e00'))
                ends.append(len(script))
                script[branch+3+i]=len(script)-branch-5
                blocks(encode('that')[:1])
                for _ in range(i+1):
                    script.extend(bytes.fromhex('4a06'))
                    actors.append(pc())
            for pos in ends:
                script[pos-1]=len(script)-pos
        elif text in NAMED:
            named(text)
        else:
            blocks(encode(text))
    cur=records[58462]['start']
    for line,pages in PAGES.items():
        record=records[line]
        english=''.join(record['english']).replace('*newline','').replace('*NPCname $05','Mikhail')
        english=english.replace('*NPCname $06','Monika').replace('*place $08','Loanne')
        check([p.strip()for p in english.split('*pause')]==[' '.join(page)for page in pages]+[''],
              f'Steam mismatch {line}')
        copy(cur,record['start'])
        cur=record['end']
        for i,page in enumerate(pages):
            for j,row in enumerate(page):
                if i or j:
                    script.append(0x24)
                check(a.batch.width(row.replace('Monika','WWWWWWWW'))<=(208 if line<=58493 else 128),
                      'Storm overflow '+row)
                if line in (58535,58540):
                    row=' '*((144-a.batch.width(row)+4)//8)+row
                emit(row)
            if line!=58535:
                if line==58540:
                    script.append(0x24)
                pause()
    copy(cur,HI)
    check(len(table)==40 and len(faces)==960 and len(actors)==3 and a.batch.width('that ')==27,
          'Different opening names')
    check(r.sha(base[0x679040:0x6798e0])=='b2498424cda544d759d06c022c66a5d84d495509c4549eadf9e68a32a064b4d7'
          and base[0x5d60b0:0x5d60b4]==bytes.fromhex('5c607a5d') and
          base[0x5d33c3:0x5d33c7]==bytes.fromhex('5c701a5d'),'Changed opening hooks')
    code=name_entry.assemble('dill_storm')
    check(len(code)==0x653 and pc()==0x538fe2 and base[0x5d1d30:0x5d1d32]==bytes.fromhex('8327')
          and base[0x5d3180:0x5d3182]==bytes.fromhex('e5b8')
          and base[0x5d1a70:0x5d1a76]==bytes.fromhex('cf301d5dd021')
          and base[0x5d1a97:0x5d1a9b]==bytes.fromhex('5c00315d')
          and base[0x5d3100:0x5d3106]==bytes.fromhex('cf80315dd01e')
          and base[0x5d3124:0x5d3128]==bytes.fromhex('5c404753'),'Unknown storm dispatch')
    expected=bytes.fromhex('c98327d070c98327')+base[0x5d1a76:0x5d1a94]+bytes.fromhex('4c4096eaeaeaea4c6096')
    check(code[0x5c0:0x600]==expected.ljust(64,b'\0') and code[0x600:0x635]==base[0x5d1cf0:0x5d1d25]
          and code[0x635:]==bytes.fromhex('c9e5b8f00ec9e28ff010c9e5b8d0005c404753eaeaea5c06315d5c009167'),
          'Unexpected storm miss timing')
    carry=a.name_window.default_masks('that',a.batch.FONT,2)[-64:]
    return [(0x679040,code[:0x11a]),(0x679600,code[0x5c0:]),(0x679180,struct.pack('<4H',*(x&65535 for x in (pc(),*actors)))),
            (0x679190,bytes(table)),(0x679200,bytes(faces)),(0x6795c0,carry),
            (0x5d60b0,bytes.fromhex('5c409067')),(0x5d33c3,bytes.fromhex('5c009667'))]

# Two additional A presses inside the conversation reproduce the same
# transition frame as Sage. This is emulator input only.
def inserted(image):
    return image[SLOT:SLOT+3]==bytes.fromhex('208a53')


def button(tick,offset=0):
    t=tick-offset
    check(2609<=t<2673,'Outside storm input window')
    return core.A if any(n<=t<n+4 for n in (2622,2637,2669))else None
