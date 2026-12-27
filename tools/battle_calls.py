"""Party battle speech for the technique announcement reader."""
from . import battle_shortcuts, battle_moves as moves, checkpoint, snapdragon as base
from .remaster import check
r=base.r
ROOT=r.WORK/'battle-calls'
CASES=(0,0x2856,0x286a,0x28ec,0x29f0,0x2b8a,0x2b94,0x2da6,0x2f36,0x301c,0x3bc0,0x3e18)


EDGES=(0x3012,0x2f5e,0x2eb4,0x28ce,0x2f7c,0x2842)


def capture(cart,cases=CASES,key='assist'):
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'start.mss').write_bytes((battle_shortcuts.center.CONTROL/'start.mss').read_bytes())
    (folder/(key+'.txt')).write_text(' '.join(map(str,cases)))
    battle_shortcuts.spell_menu.capture(folder/key,cart,script='battle_calls.lua',last=12400)


def paper(cart,n):
    # The balloon routine rounds the tile span to an even number.
    p=0x17e5e3+2*n
    return 14*(int.from_bytes(cart[p:p+2],'little')//32)+18


# Offset the ink inside the first tile for the two placements chosen
# in the Thomas preview. Other speakers still use the live origin.
PAD={'Sparkling Mist':4,'Flashfire':2}


def shape(name):
    from . import magnolia_center
    points=moves.latin.compose(name,moves.batch.FONT)[0]
    left=min(x for x,y in points)
    ink={(x-left,y) for x,y in points}
    mark=max(x for x,y in ink)+4
    ink.update((mark,y) for y in magnolia_center.MARK)
    width=mark+1
    pad=PAD.get(name,0)
    span=(width+pad+7)//8*16
    raw=bytearray(b'\x00\xff'*span)
    for x,y in ink:
        x+=pad
        p=magnolia_center.at(x,y,span)
        raw[p]|=128>>(x%8)
        raw[p+1]^=128>>(x%8)
    return width,ink,(bytes(raw[:span]),bytes(raw[span:]))


def sizes(cart,src,name):
    w,_,rows=shape(name)
    raw=cart[0x3d0000+src:0x3d0000+src+10]
    count=pos=0
    while pos<10 and raw[pos]!=0x50:
        count+=1
        pos+=1+(raw[pos]<0x24)
    for cells in range(max(count+2,4),13):
        span=paper(cart,cells)
        if span>=w+20:
            return cells,(span-w)//2-2-PAD.get(name,0)
    raise ValueError('Balloon clipped '+name)


def labels(cart):
    # C2:CBED excludes enemy actors, attacks below 13 and action 145.
    return {src:name for src,(_,name,_,_) in moves.records(cart).items()
            if 0x2842<=src<0x31c0 and src!=0x2d6a or 0x3bc0<=src<0x3e40}


def layout(cart):
    import struct
    stock=r.rom_bytes()
    gaps={0x52:checkpoint.mirror_gaps(stock,cart,0x52,0x4600,0x5000),
          0x50:checkpoint.mirror_gaps(stock,cart,0x50,0x9650,0x9660)}
    span=next(g for g in gaps[0x52] if g[0]<=0xd500 and g[1]>=0xdc00)
    gaps[0x52].remove(span)
    names=labels(cart)
    shapes={name:shape(name)[2] for name in set(names.values())}
    loc={}
    out={}
    for name,(a,b) in sorted(shapes.items(),key=lambda item:(-len(item[1][0]),item[0])):
        for bank in gaps:
            free=gaps[bank].copy()
            if not any(y-x>=len(a)for x,y in free):
                continue
            top=checkpoint.fit(free,len(a))
            if not any(y-x>=len(b)for x,y in free):
                continue
            bottom=checkpoint.fit(free,len(b))
            gaps[bank]=free
            out[bank<<16|top]=a
            out[bank<<16|bottom]=b
            loc[name]=(top,bottom,bank,len(a)-1)
            break
        check(name in loc,'Speech area full')
    table=bytearray(2560)
    other=bytearray(640)
    for src,name in names.items():
        cells,bias=sizes(cart,src,name)
        dest,first=(table,0x27c0) if src<0x31c0 else (other,0x3bc0)
        struct.pack_into('<BBHHBBH',dest,src-first,cells,bias,*loc[name],0x5352)
    out[0x524600]=bytes(table)
    out[0x52d500]=bytes(other)
    return out


def changes(cart):
    from . import name_entry
    data=layout(cart)
    code=name_entry.assemble('battle_calls')
    check(len(code)<=1024,'Speech code size')
    data[0x52d800]=code
    h=bytes.fromhex
    return [(0x2cbff,h('22d00fea'),h('2200d852')),
            (0x2cd06,h('22d0fad9'),h('2260d852')),
            (0x2cc1a,h('22800fea'),h('2280d852'))]+[
                (pc,cart[pc:pc+len(v)],v) for pc,v in data.items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def audit(cart):
    import struct
    names=labels(cart)
    widths=set()
    for src,name in names.items():
        pos=src+(0x521e40 if src<0x31c0 else 0x529940)
        cells,bias,top,bottom,bank,last,tag=struct.unpack_from('<BBHHBBH',cart,pos)
        check(tag==0x5352 and (cells,bias)==sizes(cart,src,name) and bank in (0x50,0x52),
              'Bad bubble descriptor '+name)
        widths.add(cells)
        w,ink,rows=shape(name)
        check(max(x for x,y in ink if x<w-1)==w-5,'Punctuation '+name)
        for offset,row in zip((top,bottom),rows):
            addr=bank<<16|offset
            check(last+1==len(row) and offset+last<65536 and cart[addr:addr+last+1]==row,
                  'Bad speech tiles '+name)
        # The paper starts on a fourteen-pixel grid. Its four possible
        # offsets relative to the eight-pixel tiles repeat every 56 pixels.
        for k in range(1,5):
            offset=(14*k+bias)//8*8-(14*k-6)
            left=offset+PAD.get(name,0)
            right=paper(cart,cells)-left-w
            check(offset>=0 and offset+len(row)//2<=paper(cart,cells) and
                  abs(left-right)<10,'Speech margin '+name)
    return dict(sources=len(names),names=len(set(names.values())),cells=sorted(widths))


def folders(cart,key):
    return tuple(ROOT/h[:8]/key for h in (base.SHA,r.sha(cart)))


def verify(cart):
    from . import magnolia_slots
    names=labels(cart)
    result={}
    for key,ids in (('cast',(0,)),('edge',EDGES),('assist',CASES)):
        before,after=folders(cart,key)
        for p,h in zip((before,after),(base.SHA,r.sha(cart))):
            log=[line.split() for line in (p/'calls.tsv').read_text().splitlines()]
            check((p/'sha256.txt').read_text().strip()==h and [(int(s[0]),s[1]) for s in log]==
                  [(i,k) for i in ids for k in ('in','out')],'Wrong bubble capture')
        for start,end in zip(log[::2],log[1::2]):
            idx=int(start[0])
            src=idx or 0x2f36
            name=names[src]
            cells,bias=sizes(cart,src,name)
            check(int(start[3],16)==src and int(start[5],16)==cells and start[9]==end[9] and
                  end[3]=='9B25' and end[5]==start[5],'Unbalanced bubble return')
            xy=int(start[4],16)
            x=(14*((xy%256)//2)+bias)//8*8
            y=xy//256
            buf=bytearray((p/f'{idx}in.bin').read_bytes())
            check(len(buf)==14336,'Incomplete bubble')
            for j,row in enumerate(shape(name)[2]):
                off=(y+j)*512+2*x
                check(buf[off:off+len(row)]==b'\x00\xff'*(len(row)//2),'Border '+name)
                buf[off:off+len(row)]=row
            check(buf==(p/f'{idx}out.bin').read_bytes(),'Tile mismatch '+name)
            m=magnolia_slots.measure(p/f'{idx}.png',name,y*8-1)
            check(m['end']-m['start']+1==paper(cart,cells) and
                  abs(m['left']-m['right'])<10,'Shifted bubble '+name)
            if name in PAD:
                check(m['left']==m['right']==40,'Approved margins')
            result[src]=[m['left'],m['right']]
        if key=='cast':
            data=(before/'state.bin').read_bytes()
            check(len(data)==2308*2000 and data==(after/'state.bin').read_bytes(),'Changed cast')
    return result
