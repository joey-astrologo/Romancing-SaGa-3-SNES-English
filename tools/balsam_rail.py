"""Guarded split transfers for the cave Broadsword on Purslane."""
import re
import sqlite3
from contextlib import closing

from . import balsam as d, purslane as parent
from .remaster import check

r,h,ROOT=d.r,d.h,d.ROOT
AREAS=((0xed7180,53),(0x689b70,144),(0x68c700,144),(0x6d4780,224),(0x6e7410,224))


def free(image,*,areas=AREAS):
    stock=r.rom_bytes()
    for pc,n in areas:
        source=pc%4194304
        check(stock[source:source+n]==image[source:source+n],'Occupied native bytes '+hex(pc))
        if pc>>16==0xed:
            check(image[source:source+n]==b'\xff'*n,'Used command space')
        elif len(image)>4194304:
            check(image[pc:pc+n]==stock[source:source+n],'Occupied mirror '+hex(pc))
    for match in re.finditer(rb'(?=(..[\xed\x68\x6d\x6e]))',image,re.S):
        addr=int.from_bytes(match[1],'little')
        check(not any(pc<=addr<pc+n for pc,n in areas),'Pointer into Broadsword storage')
    if len(image)>4194304:
        for slot,bank,end in d.c.d.a.f.event_direct.SLOT.iter_unpack(image[0x410000:0x413c00]):
            check(not any((bank<<16|slot)<pc+n and (bank<<16)+(end or 65536)>pc for pc,n in areas),
                  'Active event overlap')


def guard(image):
    free(image)
    for addr,size,digest in d.PRIOR:
        check(r.sha(image[addr:addr+size])==digest,'Changed earlier guard '+hex(addr))
    check(image[0x686c90:0x686c92]==h('7a25')and image[0x688190:0x688192]==h('7f00')
          and image[0x6870c8]==0,'Changed C8 alias lookup')
    for pc in (0x68711f,0x68c2a8):
        check(pc.to_bytes(3,'little')not in image,'Changed caller')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("SELECT category,slot,decoded,archive_ja,archive_en,raw FROM slots WHERE offset=?",
                        (0x3d02c8,)).fetchall()
    check(rows==[('items',9,'ブロードソード','ブロードソード','Broadsword',image[0x3d02c8:0x3d02d0])]
          and image[0x3d02c8:0x3d02d0]==h('dcace5d990e5d950'),'Changed item 9')


def renderer(restore):
    # Both strip transfers finish immediately before the native right
    # border. Preserve A, X, Y and the width after skipping the first kana.
    raw=h('da')+(h('8000 a29b05')if restore else h('eaeaeaea a2cc05'))
    raw+=h('cad0fd e220 e6aa e67ee67e 22daaafe c67ec67e e664 c6aa c230485a8b')
    raw+=d.c.x.transfer(0x4780,0x8a30,224,0x6d)
    raw+=d.c.x.transfer(0x7410,0x8c30,224,0x6e)
    return raw+(h('8000')*5 if restore else h('eaea'))+h('ab7a68fa83016828a6aa6b')


def edits(image):
    guard(image)
    # Earlier initial draws already selected FD, first row, 8 bytes.
    dispatch=h('d01a a5aa c9c802 f00f 2480 c90803 f004 5cfc0eea 5c220fea 5c709b68')
    dispatch+=image[0x2a0f66:0x2a0f7f]
    entry=h('a57e c90404 f004 5c550fea 4c809b')
    # Moulin Rouge shares the low byte. The existing table takes that
    # palace request first. Only unmatched B restorations reach here.
    restore=h('ad1bd5 c93c0b f02d a5aa c9c802 d026 a57e c90404 d01f a580 c90700 d018 '
              'e220 a52a d012 a54b c908 d00c a5ac c9fd d006 c220 fa 4c40c7 c220 fa68285cdaaafe')
    mask=d.battle_cedar.panel('Broadsword')
    spans=[(0x2d7180,dispatch),(0x68711f,h('4c00c7')),(0x689b70,entry),(0x689b80,renderer(False)),
           (0x68c2a8,h('5c8071ed')),(0x68c700,restore),(0x68c740,renderer(True)),
           (0x6d4780,mask[:224]),(0x6e7410,mask[224:])]
    check(len(mask)==448 and all(a+len(b)<=x for (a,b),(x,_) in zip(spans,spans[1:])) and
          all(pc in (0x68711f,0x68c2a8)or any((loc%4194304 if loc>>16==0xed else loc)<=pc and
              pc+len(data)<=(loc%4194304 if loc>>16==0xed else loc)+n for loc,n in AREAS)
              for pc,data in spans),'Broadsword overflow')
    return spans


def apply(image):
    return d.yew.join(image,image,edits(image))


FINAL=ROOT/'purslane'
SHA='dde77213cc759ee2d50472e79f599c36b8773ad0431016d2a68257e2af230413'


ALIGNED=ROOT/'aligned'
ALIGNED_SHA='1e7007003e7ed80bff6773d8a23862767a7d44eba10745b77ac68ebf105d2597'


def aligned_edits(image):
    # 3 no-ops plus 3 branches take 108 master clocks instead of 110.
    spans=dict(edits(image))
    tail=spans[0x68c740]
    check(tail.count(h('8000')*5)==1,'Changed restoration timing')
    spans[0x68c740]=tail.replace(h('8000')*5,h('eaeaea')+h('8000')*3)
    return sorted(spans.items())


def aligned(image):
    return d.yew.join(image,image,aligned_edits(image))


def record(root,base,trial,*,build=aligned):
    from concurrent.futures import ThreadPoolExecutor
    from . import balsam_run as u
    check(build(base)==trial,'Unrelated layer')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(2)as pool:
        pairs=[pool.submit(u.side,root/tag,image)for tag,image in zip(u.SIDES,(base,trial))]
        for job in pairs:
            job.result()


def assisted(root,base,trial,workers=2,*,build=aligned):
    from . import balsam_run as u
    check(build(base)==trial,'Unrelated layer')
    for restore,mode in enumerate(('initial','restore')):
        for tag,img in zip(u.SIDES,(base,trial)):
            u.c.m.capture(root/'probes'/mode/tag,img,u.cases(restore),workers,bool(restore))


def earlier(root,trial):
    from . import oleander_routes as o
    folder=root/'routes'
    folder.mkdir()
    for key in o.n.CASES:
        o.n.capture(folder/'narcissus'/key,trial,key,45)
    o.n.capture(folder/'long',trial,'third',120)
    for hero in o.n.j.START:
        o.n.j.capture(folder/'jasmine'/hero,trial,hero,'restore')
    o.c.c.d.run.victory(folder,trial)
    o.c.c.d.m.q.q.f.capture(folder/'khalid',trial)
