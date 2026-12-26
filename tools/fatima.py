"""Move the approved four manual pages of 847 onto the Azalea event bank."""
import re
import struct
from . import azalea_run, marjoram_tavern as m, yew
from .remaster import check

r, h = m.r, bytes.fromhex
ROOT = r.WORK / 'fatima'
START = 0x422728
MASK = 0x414000 + (START & 65535) // 8
AREAS = ((START, START+1920), (0x67d500, 0x67dc00),)


def parent():
    image = (azalea_run.ROOT/'test.sfc').read_bytes()
    check(r.sha(image) == azalea_run.SHA, 'Expected Azalea')
    return image


def guard(base):
    m.wording(m.source(base))
    stock = r.rom_bytes()
    for lo, hi in AREAS:
        check(base[lo:hi] == stock[lo-0x400000:hi-0x400000], 'Occupied tavern range')
    for g in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x42\x67]))',base,re.S):
        pc = int.from_bytes(g[1],'little')
        check(not any(lo <= pc < hi for lo,hi in AREAS), 'Existing tavern reference')
    for i in range(3072):
        lo,bank,hi=m.a.event_direct.SLOT.unpack_from(base,0x410000+i*5)
        check(bank!=0x42 or hi<START%65536 or lo>=START%65536+1920, 'Event overlap')
    check(base[m.SLOT:m.SLOT+5] == h('a26942ee6c') and base[MASK:MASK+240] == bytes(240),
          'Changed event or occupied glyph map')
    check(base[0x453000:0x453016] == h('ad1bd5 c95208 9008 5c004045 eaeaeaea e2205c905bfa') and
          base[0x542247:0x54224b] == h('5c002d53') and base[0x415835:0x41583b]==h('c2205c1c5cfa')
          and base[0x67a237:0x67a23d]==h('a778c9fff00d'), 'Changed bank 42 handlers')


def event(base):
    guard(base)
    source = m.event(m.f.read(), manual=True)
    old = dict(source['edits'])
    data = old[m.START]
    check(len(data)==1920 and len(old[0x67d590])==40, 'Unexpected manual layout')
    shift = START-m.START
    table = bytearray(old[0x67d590])
    for i,pc in enumerate(source['calls']):
        check(struct.unpack_from('<H',table,i*10)[0]==pc%65536, 'Changed live name order')
        struct.pack_into('<H',table,i*10,(pc+shift)%65536)
    marks = [p+shift for p in source['marks']]
    bits = bytearray(240)
    for p in marks:
        bits[(p-START)//8] |= 1 << (p%8)
    end = START+len(data)-1
    # Bank 42 has its own first-depth name reader and variable name selection.
    code = old[0x67d500].replace(h('5c2a2154'), h('5c4a4045'))
    # The previous fallback expects A8. Enter the shared bank 53 selector only for the new 4F 5C.
    pointer = data.index(h('4f5c04'))+1+START
    gate = h('c942 d016 c220 a578 c9') + struct.pack('<H',pointer%65536) + h('d00b a57b c9') + struct.pack('<H',end%65536) + h('d004 e220 8006 e220 5c002d53 5c062254')
    edits = [(m.SLOT,m.a.event_direct.SLOT.pack(START%65536,0x42,end%65536)),
             (START,data),(MASK,bytes(bits)),(0x453010,h('5c00d567')),
             (0x542247,h('5c40db67')),(0x67db40,gate),(0x415835,h('5c37a267')),
             (0x67d500,code),(0x67d580,struct.pack('<HH',end%65536,40)),
             (0x67d590,bytes(table)),(0x67d600,old[0x67d600])]
    return dict(events={0x847:(START,end)},marks=marks,edits=edits,
                calls={p+shift:v for p,v in source['calls'].items()},
                waits=[(n,j,p+shift) for n,j,p in source['waits']])


def build(base):
    return yew.join(base,base,event(base)['edits'])


def record(folder, base, cart):
    from concurrent.futures import ThreadPoolExecutor
    check(cart == build(base), 'Unexpected Fatima data')
    folder.mkdir(parents=True)
    (folder/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(m.capture,folder/'aligned'/key, cart, *m.route(key))
                for key in ('manual', 'slow', *m.NAMES)]
        jobs.extend((pool.submit(m.capture,folder/'before',base,m.TICKS),
                     pool.submit(m.capture,folder/'forest',base,m.FOREST),
                     pool.submit(m.capture,folder/'long',cart,m.FOREST,m.PHASE)))
        for job in jobs:
            job.result()


# This first complete relocation is a negative control. Do not include it in a playable build.
FAILED = 'bcd3855b1ea3e0384c1b616d79178cb9305e053f9dd8b3bf59eb001b2b24e1b9'


def compare():
    from .fennel_preview import header,pic
    root = ROOT/'third'
    base = parent()
    trial = build(base)
    check(trial==(root/'test.sfc').read_bytes() and r.sha(trial)==FAILED,'Wrong 847 experiment')
    m.read(root/'before',azalea_run.SHA,m.TICKS,())
    old = m.read(root/'forest',azalea_run.SHA,m.FOREST,())
    new = m.read(root/'long',FAILED,m.FOREST,m.PHASE)
    for key,end in [('manual',3518),('slow',3997),('I',3788),('Luna',4448),('WWWWWWWW',4059)]:
        rows=m.read(root/'aligned'/key,FAILED,*m.route(key))
        check(next(int(row[0]) for row in rows if row[1]=='84A')==end,'Changed tavern exit')
    check(m.ink(root/'aligned',timed=False)==62,'Changed Fatima lettering')
    differences = [next(int(x[0]) for x,y in zip(old,new) if x[j]!=y[j]) for j in (13,11,8,1)]
    check(differences==[7144,13041,13405,16933],'Different 847 forest divergence')
    out = [header('Khalid’s memory','DIAGNOSTIC').replace('FENNEL','FATIMA'),
           '''<aside>Excluded from the playable files. The four button pauses are approved.
           The camera and the first forest fight still need a timing fix.</aside>
           <p>The relocated scene passes 62 line comparisons and three custom name checks.
           Khalid returns to the tavern on frame 3,518 at the original speed and 3,997 in the
           slower test. The map position first differs at 7,144, the party data at 13,041
           and the random number sequence at 13,405. Subsequent battles differ with the same inputs.</p>''']
    for title,before,after in [('The innkeeper','before/t1019','aligned/manual/t1019'),
                               ('Fatima’s name','before/t3352','aligned/manual/t3329'),
                               ('Forest · frame 22,300','forest/t22300','long/t22300'),
                               ('Forest · frame 28,600','forest/t28600','long/t28600')]:
        out.append('<h2>'+title+'</h2><section>'+pic(ROOT,root/(before+'.png'),'Azalea')+
                   pic(ROOT,root/(after+'.png'),'Excluded relocation')+'</section>')
    return '\n'.join(out+['</main></html>'])


if __name__=='__main__':
    (ROOT/'index.html').write_text(compare())
