"""One Mesen checkpoint for actor, target and lower-name transfers."""
from . import pansy as p
from .remaster import check

k=p.oc.draw.j.k
MATCH=((1,0x15a8,0xfd,0x154c,0x105,3,0xb3c,8),(1,0x14e8,0xfd,0x155b,0x105,3,0xb3c,8),
       *((2,0xb08,0xfd,a,0x105,5,0xb3c,8)for a in (0x153d,0x154c,0x155b)),
       (3,0xb08,0xfd,0x1597,0x1105,6,0xb3c,8))


def capture(root,image,rows=MATCH):
    root.mkdir(parents=True)
    (root/'start.mss').write_bytes((k.center.CONTROL/'start.mss').read_bytes())
    (root/'cases.tsv').write_text(''.join(' '.join(f'{value:X}'for value in row)+'\n'for row in rows))
    k.spell_menu.capture(root/'draw',image,script='pansy.lua',last=13500)


def others():
    entries=[]
    for i in (0,2,5):
        for col,value in ((3,0x15a6),(4,0x107 if i!=5 else 0x1107),(5,MATCH[i][5]+1),(6,0xb4a)):
            copy=list(MATCH[i])
            copy[col]=value
            entries.append(tuple(copy))
    for ptr,width in ((0x1480,4),(0x1490,2),(0x14b8,4)):
        entries.append((1,ptr,0xfd,0x153d,0x105,width,0xb4a,8))
    entries.extend((2,ptr,0xfd,0x153d,0x105,width,0xb4a,8)for ptr,width in
                   ((0x0b78,2),(0x0b80,2),(0x1200,3),(0x1080,6),(0x1100,6),(0x1178,7)))
    entries.extend([(3,0x0b78,0xfd,0x1597,0x1307,3,0xb4a,8),
                    (3,0x0c80,0xfd,0x1597,0x1105,5,0xb4a,8)])
    return tuple(entries)


def record(root,base,trial):
    for tag,cart in [('base',base),('trial',trial)]:
        capture(root/tag,cart,MATCH+others())


def verify(root,base,trial):
    cases=MATCH+others()
    paths=[root/tag/'draw' for tag in ('base','trial')]
    logs=[]
    for path,image in zip(paths,(base,trial)):
        check((path.parent/'start.mss').read_bytes()==(k.center.CONTROL/'start.mss').read_bytes() and
              (path.parent/'cases.tsv').read_text()==''.join(' '.join(f'{v:X}'for v in row)+'\n'for row in cases),
              'Different trial input')
        check((path/'sha256.txt').read_text().strip()==p.r.sha(image),'Wrong assisted image')
        logs.append([x.split()for x in (path/'draw.tsv').read_text().splitlines()])
        check(len(logs[-1])==2*len(cases),'Incomplete draw table')
    timing=[]
    for i,(kind,ptr,bank,owner,origin,width,event,length) in enumerate(cases):
        pc=(0xc237cb,0xc244db,0xc2c9e2)[kind-1]
        a,b=(s[i*2:i*2+2]for s in logs)
        check(a[0]==b[0] and a[0][:2]==[str(i+1),f'{pc:X}'] and
              a[0][3:9]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}',f'{width:04X}',f'{owner:04X}',f'{length:02X}']
              and a[0][17]==f'{event:04X}','Unexpected assisted draw')
        x,y=a[1],b[1]
        check(len(x)==len(y)==19 and x[:2]==[str(i+1),f'{pc+4:X}'] and
              x[:14]+x[15:]==y[:14]+y[15:],'Changed return, frame or scanline')
        timing.append(int(y[14])-int(x[14]))
        for j,addr in enumerate((pc,pc+4)):
            before,after=[(path/f'{i+1}-{addr:X}.bin').read_bytes()for path in paths]
            expect=bytearray(before)
            if j and i<len(MATCH):
                label=next(row[-1] for row in p.LABELS if row[0]==ptr)
                mask=p.lower_mask()if kind==3 else p.s.cedar.tiles(label,width)
                n=len(mask)//2
                for half in (0,1):
                    pos=(0x2230 if kind==3 else 0x230)+512*half
                    expect[pos:pos+n]=mask[half*n:(half+1)*n]
            check(len(expect)==14336 and expect==after,f'Changed staging {i+1}')
    check(timing==CLOCKS,'Changed draw timings')
    return dict(labels=len(MATCH),other=len(others()),clocks=timing)


CLOCKS=[-26,10,-56,-56,-56,0,320,0,468,192,428,0,0,154,296,236,192,484]+[0]*11
