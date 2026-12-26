"""Spoken Snake Shot and Artful Slash in Katarina's throne room battle."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import re
import sqlite3
from . import peony_run as m, dill_actions as d, name_entry, yew
from .remaster import check

q,t,r,h=m.q,m.t,m.r,bytes.fromhex
ROOT=r.WORK/'orchid'
FINAL=ROOT/'final'
PARENT=q.SHA
SHA='56a51c759e6b7166cd17249e84ca5adcb1f7faff31eb2b7eefeab8d000d22080'
ROWS=((0x2b8a,0x155b,0x130f,10,'Snake Shot',97,218,187,96,256,0xa8c0,0x9d00),
      (0x286a,0x154c,0x0712,7,'Artful Slash',17,204,203,128,160,0x9100,0xa000))
PAPER=((92,222),(120,222))
START={22609:0,22843:1,23849:0,24263:1,25009:1,25425:0,26169:1,26550:0,27435:1,27860:0,28636:0,29429:0}
AREA=((0x5edea0,0x5ee000,'0ade879eaac3a5ca14b5dfe62ea54efe7d6d74d0e55c96b139e15241d4785b31'),
      (0x5ef8e0,0x5ef900,'93cb254ac043e4d1db278ae606976477e4b5fa84255ea30bbe674ee01bf4ae24'),
      (0x689d00,0x689f00,'f434def9475c6a3a3d501f487bdab808bbe496ac2f942800d7a71748887a0259'),
      (0x68a000,0x68a140,'c3b4c28e8cab5afefc6c43f93f7c9bddd00f00d490a66c76f198729ae801d973'))
WAITS=(0x1d7e*36+28,0x10dd*36+14)


def parent():
    base=(m.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Peony image')
    return base


def guard(image):
    original=r.rom_bytes()
    for start,end,digest in AREA:
        a,b=start-0x400000,end-0x400000
        check(r.sha(image[start:end])==digest and image[start:end]==image[a:b]==original[a:b],
              'Occupied speech mirror')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x5e\x68]))',image,re.S):
        pc=int.from_bytes(match[1],'little')
        check(not any(a<=pc<z for a,z,_ in AREA),'Existing speech reference '+hex(pc))
    check(r.sha(image[0x5ef900:0x5ef9fa])=='f4cd2ce9b397e04fb9dba1e41134406b41bfc885d50e69f973af9dad2d8421d1'
          and image[0x2cc1a:0x2cc1e]==h('22800fea')
          and image[0x2cc1e:0x2cc22]+image[0x20707:0x20726]+image[0x2cc25:0x2cc37]==image[0x5ef9c0:0x5ef9f5],
          'Changed speech reader or caller')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for row,jp in zip(ROWS,('スネークショット','かすみ二段')):
            pc=0x3d0000+row[0]
            data=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category='skills' AND slot=?",(row[5],)).fetchone()
            check(data==(pc,jp,jp,row[4],image[pc:pc+10]),'Changed Steam text')
    check(r.sha(image)==PARENT,'Expected Peony')


def tiles(i):
    row=ROWS[i]
    art=bytearray(d.tiles(row))
    if i==0:
        for y in range(16):
            j=d.center.at(120,y,256)
            check(art[j:j+2]==h('00ff'),'Ink touches border')
            art[j:j+2]=h('02ff')
    return bytes(art)


def edits(image,waits=WAITS):
    guard(image)
    reader=name_entry.assemble('orchid')
    check(len(reader)<=112 and len(waits)==2,'Speech guard overflow')
    changes=[(0x5ef906,h('11')),(0x5ef918,h('c7')),(0x5ef8e0,h('4ca0de')),(0x5edea0,reader)]
    for i,row in enumerate(ROWS):
        n,dst,src=row[-3:]
        code=h('da5a8b')+b''.join(d.q.transfer(src+n*j,dst+512*j,n,0x68)for j in (0,1))
        code+=d.q.s.c.q.wait(waits[i])+h('cad0fd ab7afa68286b')
        check(len(code)<=112,'Delay overflow')
        changes.extend([(0x5edf10+112*i,code),(0x680000+src,tiles(i))])
    return sorted(changes)


def build(image,**kwargs):
    return yew.join(image,image,edits(image,**kwargs))


def schedule():
    keys,shots,ram,states=t.victory()
    both=[22624,22860,29715]
    return keys,sorted(shots+both),sorted(ram+both),states


def record(root=FINAL):
    from . import orchid_clock,orchid_run
    base=parent()
    cart=build(base)
    check(r.sha(cart)==SHA,'Wrong Orchid image')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as out:
        out.write(cart)
    keys,shots,ram,states=schedule()
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(q.f.capture,root/'khalid',cart),
              pool.submit(t.walk.capture,root/'town',cart,t.t.adjusted(cart),t.t.t.LONG_SHOTS,
                          checkpoints=[11824],ram=t.t.t.LONG_SAMPLES)]
        for tag,image in zip(('control','trial'),(base,cart)):
            jobs.append(pool.submit(t.walk.capture,root/tag,image,keys,shots,ram=ram,checkpoints=states))
        for job in jobs:
            job.result()
    orchid_run.replay(root)
    orchid_clock.record(root/'clocks')
