"""Compare tournament tiles, draw, controls and follow-up formation window."""
from PIL import ImageChops
from . import bracket as b
from .trade_actions_check import trace,image
from .remaster import check
r=b.r
DRAW=bytes.fromhex('00050407010b0c08090f030a')
LEFT=bytes.fromhex('02060f0d0e01030405070809')
GATE=bytes.fromhex('0c030702040a000f0605080b')


def cells(old,new,roster,names,winner=None):
    scale={224:1,446:2,448:2}.get(new.height)
    check(scale and old.size==new.size and new.width==512,'Tournament dimensions')
    regions=[(i,32+320*(j//6),23+32*(j%6))for j,i in enumerate(roster)]
    if winner is not None:
        regions.append((winner,192,103))
    diff=ImageChops.difference(old,new)
    for i,x,y in regions:
        ink={(left+u-1,v*scale+dy)for left,s in b.runs(i,names[i][1])
             for u,v in b.latin.compose(s,b.batch.FONT)[0]for dy in range(scale)}
        # The sprite occupies the middle of Team SaGa. The transfer comparison
        # below also checks that the reserved columns contain no lettering.
        got={(u,v)for u in range(128)if i!=15 or not 36<=u<92 for v in range(16*scale)
             if new.getpixel((x+u,y*scale+v))==(8,8,8)}
        check(ink==got,'Bracket pixels '+str(i))
        diff.paste((0,0,0),(x,y*scale,x+128,(y+16)*scale))
    check(not diff.getbbox(),'Changed art outside bracket cells')
    return len(regions)


def signup(parent,cart,names):
    paths=[b.folder(k,'gate')for k in (parent,cart)]
    both=[]
    for path,c in zip(paths,(parent,cart)):
        tape=path.with_suffix('.keys').read_bytes()
        check((path/'sha256.txt').read_text().strip()==r.sha(c) and
              r.sha(tape)=='dc12455fbf52a2e8c3806de83035259360a3b39c2faa11773b08b2372f2fa4b1','Wrong gate fixture')
        rows=[s.split()for s in (path/'field.tsv').read_text().splitlines()]
        check(len(rows)==1206 and all(int(s[0])==i and int(s[14])==tape[i]for i,s in enumerate(rows,29480)),'Gate inputs')
        check(rows[30222-29480][1]=='B3B','Tournament entry')
        for tick in (30223,30685):
            ram=(path/f'w{tick}.bin').read_bytes()
            check(len(ram)==131072 and r.sha(ram)==rows[tick-29480][13],'Gate state')
        check(ram[0x700:0x70c]==GATE,'Different registration draw')
        both.append(rows)
    check(all(x[:13]+x[14:]==y[:13]+y[14:]for x,y in zip(*both)),'Gate progress')
    a,d=[(p/'w30685.bin').read_bytes()for p in paths]
    check({i for i,(x,y)in enumerate(zip(a,d))if x!=y and not 0x2b28<=i<0x3328}==
          {0x614,0x678,0x679,0x1f55,0x1f56,0x1f57,0x1f68},'Gate scratch and stack')
    for tick in (29660,29860,30060):
        check((paths[0]/f't{tick}.png').read_bytes()==(paths[1]/f't{tick}.png').read_bytes(),'Registration changed')
    return cells(*(image(p/'t30686.png')for p in paths),GATE,names)


def formation(paths,packet):
    for n in (1,2):
        a,d=[(p/f'row{n}.bin').read_bytes()for p in paths]
        expected=bytearray(a)
        expected[:176],expected[512:688]=packet[:176],packet[176:]
        check(len(d)==1024 and d==expected,'Tournament formation redraw')
    ink=b.latin.compose('Tournament',b.batch.FONT)[0]
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for tick in (1850,2250,2520,3000):
        old,new=(image(p/f'{tick}.png')for p in paths)
        diff=ImageChops.difference(old,new)
        diff.paste((0,0,0),(32,31,120,47))
        check(not diff.getbbox(),'Outside formation')
        # The window edge shows through at two transparent checkerboard pixels.
        edge={(3,13),(3,15)}
        check(all(old.getpixel((32+x,31+y))==(24,)*3 for x,y in edge),'Formation window border')
        for shape,c in ((ink,222),(outline|edge,24)):
            mask={(x,y)for x in range(88)for y in range(16)if new.getpixel((32+x,31+y))==(c,)*3}
            check(shape==mask,'Tournament label or outline')


def compare(left,right,mode):
    check(left==right and left[-1][1]=='done','Tournament timing or state')
    def log(key):
        return [(n,s)for n,k,s in right if k==key]
    roster=LEFT if mode=='left'else DRAW
    check(log('draw')==[(1005,DRAW.hex()+'fff000ff')] and log('shown')==[(1005,roster.hex()+'fff000ff')],'Roster')
    check(log('team')==[(1005+j//4,f'{j} {i} {512*(j%4):04x}')for j,i in enumerate(roster)],'Team IDs')
    check(log('accept')==[(1651,log('open')[0][1]+' 203')],'Input acceptance')
    if mode in ('draw','left'):
        check(log('battle')==[(1667,roster.hex()+'fff000ff 177 255')] and
              log('redraw')==[(1814,'FD0096 0604 6'),(2343,'FD0096 0604 6')],'Battle transition')
    else:
        check(log('request')[-2:]==[(1713,'5CD'),(1723,'5D0')],'Return to hall')
    return roster


def verify(cart):
    parent=b.base.read()
    names=b.labels(cart)
    for pc,_,new in b.changes(parent):
        check(cart[pc:pc+len(new)]==new,'Tournament patch')
    for lo,hi in [(0x3b9756,0x3b993b),(0x5c075,0x5caad),(0x5cab4,0x5cb9f),(0x5f669,0x5f69a),(0x3d0000,0x3d0140)]:
        check(cart[lo:hi]==parent[lo:hi],'Unexpected registration, draw or native name change')
    seen=set()
    count=signup(parent,cart,names)
    for mode in b.MODES:
        paths=[b.folder(c,mode)for c in (parent,cart)]
        roster=compare(trace(parent,paths[0]),trace(cart,paths[1]),mode)
        for j,i in enumerate(roster):
            art=(paths[1]/f'{j}.bin').read_bytes()
            check(art[::2]==b.art(i,names[i][1]) and art[1::2]==bytes(256),'Bracket tile buffer')
            seen.add(i)
        for tick in (1200,1350,1510,1645):
            old,new=(image(p/f'{tick}.png')for p in paths)
            if mode=='draw' and tick==1350:
                # One walking pose differs. Confirm that the new frame repeats
                # its 1200 pose and isolate the old change to Julian's legs.
                other=image(paths[0]/'1200.png')
                check(ImageChops.difference(old,other).getbbox()==(398,248,432,280) and
                      not ImageChops.difference(new,image(paths[1]/'1200.png')).getbbox(),'Walking pose')
                old=other
            count+=cells(old,new,roster,names,dict(final=0,win=15).get(mode))
        if mode in ('draw','left'):
            formation(paths,b.formation(parent)[-1][2])
        else:
            check((paths[0]/'1850.png').read_bytes()==(paths[1]/'1850.png').read_bytes(),'Return to hall')
            a,d=[image(p/'2250.png')for p in paths]
            pixels=[(x,y)for x,y in zip(a.getdata(),d.getdata())if x!=y]
            check((mode=='win' and not pixels) or (mode=='final' and len(pixels)==241 and
                  all(x in ((123,8,16),(173,123,115),(198,189,165))and all(7<=i-j<=9 for i,j in zip(x,y))
                      for x,y in pixels)),'Unexpected hall palette')
    check((b.folder(cart,'final')/'2250.png').read_bytes()==
          (b.folder(parent,'win')/'2250.png').read_bytes(),'Unknown hall animation frame')
    check(seen==set(range(16)),'Missing team')
    return dict(teams=len(seen),labels=count,gate_frames=1206,battle=1667,formation_draws=4,hall_palette_pixels=241)
