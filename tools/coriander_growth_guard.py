"""Constant-time returns to both previous growth renderers for unmatched panels."""
from concurrent.futures import ThreadPoolExecutor
import re
from . import coriander_growth as g
from .remaster import check

h,r,b,TRACE,route=g.h,g.r,g.b,g.TRACE,g.route
ROOT=r.WORK/'growth-guards'
CART={'A':'a99e362c59f6faf76e2337a6b46cb373fdddc6d2e7bf6c482be091f678407016',
      'B':'e270b1d305fa2ba6f8c443ff9af99fe8a2a8c1561c12c9e4d43bdadd9562933c'}
ENTRY=(0x61e2e8,0x61e3e2,0x61e509)


def recipe(layout):
    old=dict(g.recipe(layout))
    # Both first-line renderers already selected FD and set bit 10h of $1E.
    # A=9A5E in 16-bit mode also restores the hidden B accumulator.
    pointer=h('a95e9a85aae220')
    native=pointer+h('a51e5c0dffc0')
    # Non-matches take the same number of clocks whether the selector is
    # 2, 3 or unrelated. Compare the entire two-byte row/column pair.
    bow_miss=h('890000890000')+native
    spear_miss=h('8000')+native
    other=h('8000')*4+h('c220')+native
    bow=h('c220a57a491005f0')+bytes([len(bow_miss)])+bow_miss
    spear=h('c220a57a490c15f0')+bytes([len(spear_miss)])+spear_miss+h('5c09e561')
    skills=(h('a53d4903f0')+bytes([len(spear)+len(other)+4])+h('4901d0')+bytes([len(spear)])+
            spear+other+bow+pointer+g._temporary(1))
    # The second site handles SP only. Preserve MP and all other actors.
    normal=pointer+h('a51e5c70dbd8')
    miss=h('ea')*5+normal
    mp=h('ea')*4+h('8900')*5+h('c220')+normal
    sp=(h('a53dd0')+bytes([11+len(miss)])+h('c220a57a490e15f0')+bytes([len(miss)])+
        miss+h('80')+bytes([len(mp)])+mp+h('80008000ea')+pointer+g._temporary(1))
    for j in range(2):
        skills+=b.q.transfer(0xe600+j*192,0x8ce0+j*512,192,0x61)
        sp+=b.q.transfer(0xe800+j*240,0xacc0+j*512,240,0x61)
    skills+=g._finish(4712)
    sp+=g._finish(24016)
    delay=48940 if layout=='A'else 10596
    spear=pointer+old[0x61e500][16:-len(g._finish(delay))]+g._finish(delay+126)
    hooks=[(pc,old[pc][:-3]+dest.to_bytes(3,'little'))for pc,dest in ((0x2cdd7,ENTRY[1]),(0x2ce34,ENTRY[0]))]
    parts=list(zip(ENTRY,(skills,sp,spear)))
    for (addr,data),prior in zip(parts,(0x61e310,0x61e400,0x61e500)):
        check(addr+data.index(h('22daaafe'))==prior+old[prior].index(h('22daaafe')),
              'Changed native glyph renderer return address')
    return hooks+parts+[(pc,data)for pc,data in old.items()if pc>=0x61e600]


def edits(image,layout):
    g.edits(image,layout)
    for start,end,pin in ((0x3eb585,0x3eb652,'add134ef0375965f6f98a89e3f3ebec6e82cd748a8cfefd67c03fe7695cfb0d3'),
                          (0x3ea414,0x3ea6b0,'320ee7db5724d566eff7c63b5c49314972af0a3cf605170c64037f1cbe8a00c7'),
                          (0x3ec22f,0x3ec364,'752bca302cb1287a8389793e78be9de63ac0ce1479d8755ec5b1c8f27c7d3c5b')):
        check(r.sha(image[start:end])==pin,'Changed original panel setup at '+hex(start))
    original=r.rom_bytes()
    parts=recipe(layout)
    for start,data in parts[2:5]:
        low=start-0x400000
        check(image[start:start+len(data)]==image[low:low+len(data)]==original[low:low+len(data)]
              and start.to_bytes(3,'little')not in image,'Occupied fallthrough reader at '+hex(start))
    for m in re.finditer(rb'(?=[\x22\x5c]..\x61)',image,re.S):
        check(not ENTRY[0]<=int.from_bytes(image[m.start()+1:m.start()+4],'little')<0x61e310,
              'Existing fallthrough reader reference')
    return parts


def apply(image,layout):
    return b.q.s.anise.join(image,image,edits(image,layout))


def replay(root,control,trial,layout,*,workers=2):
    check(trial==apply(control,layout),'Unrelated balanced pair')
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(b.frames.capture,root/side,img) for side,img in zip(b.SIDES,(control,trial))]
        for job in jobs:
            job.result()


def verify(root,control,trial,layout,*,write=False):
    import json
    check(apply(control,layout)==trial,'Unrelated balanced growth image')
    dirs=[root/k for k in b.SIDES]
    for folder,img in zip(dirs,(control,trial)):
        check((folder/'sha256.txt').read_text().strip()==r.sha(img),'Different balanced growth replay')
    # Reuse the original cold evidence, including every pinned transient byte.
    g._memory(dirs,layout,g._field(dirs,layout),trial)
    g._video(dirs,layout,write)
    for name in ('core.json',*(f'w{k}.bin'for k in b.q.n.th.RAM),*(f't{k}.png'for k in b.q.n.th.SHOTS)):
        check((dirs[0]/name).read_bytes()==(dirs[1]/name).read_bytes(),'Different campaign '+name)
    report=dict(control=r.sha(control),trial=r.sha(trial),layout=layout,field=137415,turns=129416,
                frames=len(b.frames.STEPS),visible=len(g.VIDEO),ram=len(g.RAM),cpu=len(b.frames.SNAPS),
                draw_phase=[61109],memory=g.MEMORY[layout],notices=len(g.CASES))
    for name,value in [('results.json',json.dumps(report,indent=2)+'\n'),('index.html',g.gallery(root,report))]:
        if write:
            (root/name).write_text(value)
        check((root/name).read_text()==value,'Stale balanced growth '+name)
    return report
