"""Widen only the two attested Yarmouth Warbat action titles."""
from contextlib import closing
import sqlite3
import re
from . import pansy as p, redbud as base, action_birch as birch, redbud_wave_draw as probe
from .remaster import check

r,h,word,ROOT=base.r,bytes.fromhex,p.word,probe.ROOT
ROWS=((0x32f6,31,'毒牙','Poison Fangs',2,72,(2,3)), (0x379c,150,'超音波','Ultrasonic Wave',3,88,(3,3)))
SPARE=(
 (0x5ea07d,0x5ea081,'6dfc42340344dcafe263856e373a427c474742f9fddda9f83f2fcf21e0bb9f2f'),
 (0x5ed354,0x5ed358,'9de1ee39e1f56d88108b62c11f5fddf01d87615258f8318898311ebf65f03941'),
 (0x6da800,0x6dada0,'781146809df87b084e4b207262e16d61e9b84ad9f1baf4976d391dea4bb597bc'))
PRIOR=(
 (0x5ea000,0x5ea07d,'d8dd49c36ab92e29416200baa670fb1ecb3d85b97394b00188dd5142c6e8920e'),
 (0x5ed300,0x5ed354,'ee62854d72ec8b716470bdb2a4a9df57d5cb116ee462efa032a832cff3cedaca'),
 (0x3a5e20,0x3a5e7e,'9168333193a325acf5b35eb6d89a3d64d28ca0471e23f4fbcfb8f8c8dc769f6e'),
 (0x5e6b80,0x5e6b90,'bf3a15d2a7367143a26b0d775d45f44cdbf99984861bcf59345fa59a28f4e75c'),
 (0x5e6c80,0x5e6c90,'d3bbc761bbde8bff830fb2457de527f042c76d095a58a79e726091e58d0684b9'),
 (0x2cc41,0x2cc90,'70d17454cfdfc35152ab2f8de361748e0714ef7e0745e99f6345cb6525ea40f0'),
 (0x5ea100,0x5ea172,'eddbd35ddd011192adfdcbe30bd196413839b8f93125b5b8c186ef6513bc979b'))


def guard(image):
    original=r.rom_bytes()
    for start,end,digest in PRIOR+SPARE:
        check(r.sha(image[start:end])==digest,'Modified storage or caller')
    for start,end,_ in SPARE:
        a,b=start-0x400000,end-0x400000
        check(image[start:end]==image[a:b]==original[a:b],'Changed mirror')
    for pc in (0x6da810,0x6da900,0x6daa10,0x6dac00,0x5ea07d,0x5ed354):
        check(pc.to_bytes(3,'little')not in image,'Existing label address '+hex(pc))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x6d\x5e]))',image,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not any(start<=addr<end for start,end,_ in SPARE),'Earlier far reference')
    for j in range(0x410000,0x413c00,5):
        addr=int.from_bytes(image[j:j+3],'little')
        limit=addr+int.from_bytes(image[j+3:j+5],'little')
        check(not any(addr<end and limit>start for start,end,_ in SPARE),'Event overlap')
    check(image[0x2f2f60:0x2f2fc0]==birch.TOP[-96:]and image[0x2f4820:0x2f4880]==birch.BOTTOM[-96:],
          'Changed stock border')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for ptr,slot,jp,en,*_ in ROWS:
            pc=0x3d0000+ptr
            row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots WHERE category='enemy_skills' AND slot=?",(slot,)).fetchone()
            check(row==(pc,image[pc:pc+10],jp,jp,en),'Wrong skill source')


def layout(i):
    _,_,_,title,_,width,margins=ROWS[i]
    ink=p.oc.c.points(title)[0]
    dx=margins[0]-2-min(x for x,y in ink)
    ink={(x+dx,y)for x,y in ink}
    check(width-1-max(x for x,y in ink)==margins[1],'Different ink coverage')
    return ink


def tiles(i):
    ink=layout(i)
    width=ROWS[i][5]
    edge={(x+u,y+v)for x,y in ink for u,v in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    check(min(x for x,y in edge)>=-1 and max(x for x,y in edge)<width,'Clipped action')
    stride=2*width+32
    mask=bytearray(2*stride)
    for half in (0,1):
        mask[half*stride:half*stride+16]=h('fc85fc86')*4
        for x in range(-1,width):
            for y in range(8):
                point=x,y+8*half
                color=1 if point in ink else 3 if point in edge else 2*((x+y)&1)
                k=half*stride+16+(x//8)*16+y*2
                for j in (0,1):
                    mask[k+j]|=((color>>j)&1)<<(7-x%8)
        mask[(half+1)*stride-16:(half+1)*stride]=h('fc84')*8
    return bytes(mask)


SHA='5fdc72f5fbca4733af20e9eafe553e5a09f90b753a9843cd5d01b1af5133095a'
WAITS=(695,607,695,516)


def code(i,lead,delay):
    value=p.d.name_entry.assemble('redbud_wave',defines=('WAVE',)if i else ())
    return value.replace(h('eeee'),word(lead)).replace(h('dddd'),word(delay))


def chunks(w):
    return [(0x5ea004,h('78')),(0x5ea07d,h('5c10a86d')),(0x5ed304,h('4f')),(0x5ed354,h('5c00a96d')),
            (0x6da810,code(0,*w[:2])),(0x6da900,code(1,*w[2:])),(0x6daa10,tiles(0)),(0x6dac00,tiles(1))]


def edits(image,waits=WAITS):
    guard(image)
    items=chunks(waits)
    check(all(pos+len(data)<=other for (pos,data),(other,_)in zip(items,items[1:])),'Action data overlap')
    return items


def apply(image,waits=WAITS):
    return base.yew.join(image,image,edits(image,waits))
