"""Three actual Robin speech bubbles on alternative Yarmouth command tapes."""
from contextlib import closing
from functools import lru_cache
import re
import sqlite3
from . import verbena_speed as v, verbena_robin_draw as probe, orchid as o
from .remaster import check

ROOT,r,h=probe.ROOT,v.r,v.h
ROWS=((0x2b62,0x155b,0x1312,7,'Feint',93,204,185,120,176,0xa8f0,0xb400),
      (0x2b94,0x155b,0x130e,11,'Piercing Lightning',98,232,212,96,288,0xa8c0,0xb680),
      (0x2ba8,0x155b,0x130d,12,'Screwdriver',100,232,189,80,320,0xa8a0,0xb910))
PAPER=((120,222),(92,236),(78,236))
SPANS=((0x6db210,0x6db3e0,'d4712789ad8f7fd14e16e9b6f768488be29cdc4c7671f764fae592b9760c4cc8'),
       (0x6db400,0x6db560,'4775a4ff9f1f7a5042b3458b8ff3bde2b365d434a143ca641758795cecc2f88e'),
       (0x6db680,0x6db8c0,'9f9ec3db7267157b7f88f1f9b0cd3c8f7aee586f8ad21bc10f8edb47227d85ba'),
       (0x6db910,0x6dbb90,'24e0c5037f7b449c072fd930e1d02c314822bf3d37fd05322064c78af7734f99'),
       (0x5ede80,0x5ede8c,'d90c5dbfb41d4e5b4f03257a5ac723430daffc27662faaa7b23d854e9ec23a84'))
PRIOR=((0x5edea0,0x5edf10,'144b2d761942071d6831ecba1c367098f4a78fb2782ed3010428c18755542947'),
       (0x5ef900,0x5ef9fa,'95ae1c001a91244740c43d92ffd642f44435b75d9c17f343e99378c3f7e1879e'),
       (0x2a0f80,0x2a0fc9,'a6525b1cdab1b91ff42e287b923df78a9a3d0f6842f4e2e76d655318dbdca145'))


def guard(image):
    original=r.rom_bytes()
    for start,end,digest in (*SPANS,*PRIOR):
        check(r.sha(image[start:end])==digest,'Changed reader or occupied storage')
    for start,end,_ in SPANS:
        a,b=start-0x400000,end-0x400000
        check(image[start:end]==image[a:b]==original[a:b],'Unverified mirror')
    for pc in (0x5ede80,0x6db210,0x6db290,0x6db300,0x6db340,0x6db380,0x6db400,0x6db680,0x6db910):
        check(pc.to_bytes(3,'little')not in image,'Existing destination')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x6d\x5e]))',image,re.S):
        pc=int.from_bytes(match[1],'little')
        check(not any(lo<=pc<hi for lo,hi,_ in SPANS),'Existing far access')
    for j in range(0x410000,0x413c00,5):
        start=int.from_bytes(image[j:j+3],'little')
        end=start+int.from_bytes(image[j+3:j+5],'little')
        check(not any(lo<end and hi>start for lo,hi,_ in SPANS),'Event collision')
    check(image[0x2cc1a:0x2cc1e]==h('22800fea')and
          image[0x2cc1e:0x2cc22]+image[0x20707:0x20726]+image[0x2cc25:0x2cc37]==image[0x5ef9c0:0x5ef9f5],
          'Changed native caller or mark')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for row,jp in zip(ROWS,('フェイント','ライトニングピアス','スクリュードライバー')):
            pc=0x3d0000+row[0]
            data=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category='skills' AND slot=?",(row[5],)).fetchone()
            check(data==(pc,jp,jp,row[4],image[pc:pc+10]),'Changed Steam text')


def tiles(i):
    row=ROWS[i]
    buf=bytearray(o.d.tiles(row))
    if i:
        for y in range(16):
            pos=o.d.center.at(232-row[8],y,row[9])
            check(buf[pos:pos+2]==h('00ff'),'Ink touches border')
            buf[pos:pos+2]=h('0afe')
    return bytes(buf)


@lru_cache(None)
def reader():
    return o.name_entry.assemble('verbena_robin')


WAITS=(153498,313762,356296)


def chunks(waits):
    items=[(0x5ef906,b'\x01'),(0x5edea9,b'\xd6'),(0x5ede80,h('5c10b26d 209ef9 5c90b26d')),(0x6db210,reader())]
    for i,row in enumerate(ROWS):
        n,dst,src=row[-3:]
        code=h('da5a8b')+b''.join(o.d.q.transfer(src+n*j,dst+512*j,n,0x6d)for j in (0,1))
        code+=o.d.q.s.c.q.wait(waits[i])+h('cad0fd ab7afa68286b')
        check(len(code)<=64,'Delay overflow')
        items.extend([(0x6db300+i*64,code),(0x6d0000+src,tiles(i))])
    return sorted(items)


def edits(image,waits=WAITS):
    guard(image)
    return chunks(waits)


def apply(image,waits=WAITS):
    return o.yew.join(image,image,edits(image,waits))


SHA='080c2ac7043ede43cb89887203e4cb28375ccb5ed775d07472a66c8a06e3979f'
FINAL=ROOT/'aligned'
SAMPLES={'feint':(50534,50546,50547,50548,50555,50560,50600,50710),
         'pierce':(50590,50604,50605,50606,50614,50638,50679,50900,52652,52669,52670,52671,52681,52689,52711,52800)}


def record(root,control,trial):
    from . import verbena_speed_run as s
    from concurrent.futures import ThreadPoolExecutor
    check(apply(control)==trial,'Wrong layer')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    def side(tag,cart):
        path=root/tag
        tape,shots=s.q.run.k.inputs('cold',True)
        s.q.run.k.c.capture(path/'cold',cart,tape,shots,ram=sorted(set(shots)|set(s.SAMPLES)),
                            checkpoints=[s.q.run.FIRST,*s.TICKS])
        state=path/'cold'/f's{s.q.run.FIRST}.bin'
        for key in s.CASES:
            s.q.run.capture(path/key,cart,s.tape(key),state,ram=s.q.IDLE if key=='idle'else SAMPLES.get(key,()))
        for case,ticks in SAMPLES.items():
            s.q.run.k.c.capture(path/'cpu'/case,cart,s.tape(case),state=state,checkpoints=ticks)
        probe.capture(path/'draws',cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',control),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    base=v.apply(v.verbena.read())
    trial=apply(base)
    check(r.sha(trial)==SHA,'Changed Robin image')
    record(FINAL,base,trial)
