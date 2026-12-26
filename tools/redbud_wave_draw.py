"""Assisted isolated action title transfers in Mesen."""
from . import pansy_draw as q, redbud as base
from .remaster import check
r=base.r
ROOT=r.WORK/'redbud-wave'
ACTIVE=((0,0x32f6,0xfd,0x1597,0x105,0,0xb3c,10),(0,0x379c,0xfd,0x1597,0x105,0,0xb3c,10))


def capture(root,image,rows=ACTIVE):
    root.mkdir(parents=True)
    (root/'start.mss').write_bytes((q.k.center.CONTROL/'start.mss').read_bytes())
    (root/'cases.tsv').write_text(''.join(' '.join(f'{value:X}'for value in row)+'\n'for row in rows))
    q.k.spell_menu.capture(root/'draw',image,script='redbud_wave.lua',last=13500)


def fixtures():
    rows=list(ACTIVE)
    for case in ACTIVE:
        for col,value in [(3,0x15a6),(4,0x107),(5,6),(6,0x1b3c),(7,8)]:
            changed=list(case)
            changed[col]=value
            rows.append(tuple(changed))
    rows.extend((0,source,0xfd,0x1597,0x105,0,0xb4a,10)for source in
                (0x3274,0x3350,0x360c,0x3738,0x3792,0x37a6,0x32ec,0x37b0))
    return tuple(rows)


def replay(root,control,trial):
    for tag,cart in [('control',control),('trial',trial)]:
        capture(root/tag,cart,fixtures())


def expected(data,which,origin):
    from . import redbud_wave as w
    result=bytearray(data)
    border=0x8280+which*32-origin
    result[border:border+96]=w.birch.TOP[-96:]
    result[border+1536:border+1632]=w.birch.BOTTOM[-96:]
    tiles=w.tiles(which)
    length=len(tiles)//2
    for half in (0,1):
        start=0x8430-origin+512*half
        result[start:start+length]=tiles[length*half:length*(half+1)]
    return bytes(result)


CLOCKS=(0,-6,270,388,414,502,592,280,312,424,512,602,0,0,0,0,0,0,78,54)
WIDTHS=(2,3,2,2,6,2,2,3,3,6,3,3,1,4,5,8,6,3,2,4)


def verify(root,control,trial):
    rows=fixtures()
    logs=[]
    paths=[root/tag/'draw' for tag in ('control','trial')]
    for path,image in zip(paths,(control,trial)):
        check((path/'sha256.txt').read_text().strip()==r.sha(image),'Different assisted cartridge')
        check((path.parent/'start.mss').read_bytes()==(q.k.center.CONTROL/'start.mss').read_bytes()and
              (path.parent/'cases.tsv').read_text()==''.join(' '.join(f'{x:X}'for x in row)+'\n'for row in rows),
              'Different assisted controls')
        logs.append([line.split()for line in (path/'draw.tsv').read_text().splitlines()])
        check(len(logs[-1])==len(rows)*2,'Short assisted trial')
    for i,row in enumerate(rows):
        _,ptr,bank,actor,origin,_,event,length=row
        a,b=[v[2*i:2*i+2]for v in logs]
        check(a[0]==b[0] and a[0][:2]==[str(i+1),'C2CC78'] and
              a[0][3:9]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}',f'{WIDTHS[i]:04X}',f'{actor:04X}',f'{length:02X}']
              and a[0][17]==f'{event:04X}','Different panel request')
        x,y=a[1],b[1]
        check(len(x)==len(y)==19 and x[:2]==[str(i+1),'C2CC7C'] and x[:14]+x[16:]==y[:14]+y[16:],
              'Register or frame difference')
        check(int(y[14])-int(x[14])==CLOCKS[i] and int(y[15])-int(x[15])==int(i==6),'Different master clock or scanline')
        for key in ('C2CC78','C2CC7C'):
            before,after=[(path/f'{i+1}-{key}.bin').read_bytes()for path in paths]
            if i<2 and key=='C2CC7C':
                before=expected(before,i,0x8200)
            check(len(before)==14336 and before==after,f'Wrong assisted buffer {i+1}')
    return dict(active=2,other=len(rows)-2,master_clocks=list(CLOCKS),line_shifts={'7':1})
