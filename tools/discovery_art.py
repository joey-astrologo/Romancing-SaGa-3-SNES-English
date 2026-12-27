"""Inspect Rev 1 image records, including streams that ordinary text searches miss."""
from . import battle,font,rowan_audit as native
from .remaster import check


def zero_runs(data,p,end,size):
    out=bytearray()
    while len(out)<size:
        check(p<end,'Truncated graphic')
        v=data[p]
        p+=1
        if v:
            out.append(v)
        else:
            check(p<end and 0<data[p]<=size-len(out),'Bad graphic run')
            out.extend(bytes(data[p]))
            p+=1
    return bytes(out),p


def sprites(data):
    first=[native.word(data,p+1)+((data[p]-0xc0)<<16) for p in range(0x26fa00,0x26fb59,3)]
    second=[0x270000+native.word(data,p) for p in range(0x26fd00,0x26fdf0,2)]
    limits={0x24:0x24ff32,0x25:0x25fcdd,0x26:0x26936f,0x27:0x27fde0}
    for rows in (first,second):
        for start,z in zip(rows,rows[1:]+[0]):
            end=z if start>>16==z>>16 else limits[start>>16]
            w,h=data[start:start+2]
            p=start+2
            tiles=[]
            for _ in range(w*h):
                tile,p=zero_runs(data,p,end,32)
                tiles.append(tile)
            check(p==end and len(tiles)==native.stream_tiles(data,start,end),'Sprite boundary')
            yield start,w,h,b''.join(tiles)


def packed(data,start,end):
    """Follow FF:0E44. Return the index/attribute tuples and the trailing byte planes.

    Two optional header fields precede the records. In common-high-byte mode
    FF escapes a command instead of beginning a two-byte literal.
    """
    p=start
    def get():
        nonlocal p
        check(p<end,f'Packed stream overrun at {end:X}')
        b=data[p]
        p+=1
        return b
    for _ in range(2):
        if get():
            get()
    while True:
        if data[p:p+3]==b'\x00\xff\xff':
            check(p+3==end,'Unexpected packed trailer')
            return
        size=get()+1
        width=16
        if p<end and data[p]==255:
            get()
            width=get()
        check(width>0,'Bad layout width')
        fixed=None
        cells=[]
        cursor=0
        while len(cells)<size:
            value=get()
            if fixed is None:
                command=value!=255 and value&3==3
            else:
                command=value==255
                if command:
                    value=get()
            repeat=1
            if not command:
                high,low=(value,get()) if fixed is None else (fixed,value)
            elif value&12==0:
                cursor+=1+(value>>4)
                continue
            elif value&12==4:
                repeat=1+(value>>4)
                high,low=(get() if fixed is None else fixed),get()
            elif value&12==8:
                fixed=get()
                continue
            elif value<16:
                fixed=None
                continue
            else:
                check(fixed is not None,'Unknown packed literal')
                high,low=fixed,255
            for _ in range(min(size-len(cells),repeat)):
                cells.append((high,low,cursor))
                cursor+=1
        attrs=bytearray()
        while len(attrs)<size:
            b=get()
            if b==255:
                attrs.extend(b'\xff'*min(size-len(attrs),get()+1))
            else:
                attrs.append(b)
        yield width,cells,bytes(attrs)


def layouts(data):
    offsets=[native.absolute(data,p) for p in range(0x370000,0x3700c0,3)]
    for (first,stop),(a,z) in zip(((0,11),(11,28),(28,53),(53,64)),native.PACKED):
        check(a==offsets[first],'Wrong layout pointer')
        for p,end in zip(offsets[first:stop],offsets[first+1:stop]+[z]):
            yield p,list(packed(data,p,end))


def raster(raw,bpp,*,separate=False):
    """Each decoded tile as 64 palette indices, without palette assumptions."""
    import numpy as np
    blocks=np.frombuffer(raw,dtype='u1').reshape((-1,bpp,8) if separate else (-1,bpp//2,8,2))
    planes=blocks if separate else blocks.transpose(0,1,3,2).reshape(-1,bpp,8)
    indices=np.unpackbits(planes[:,:,:,None],axis=3)
    return (indices*(1<<np.arange(bpp,dtype='u1'))[None,:,None,None]).sum(axis=1,dtype='u1')


def sheet(tiles,path,wide=64):
    import numpy as np
    from PIL import Image
    padded=np.pad(tiles,((0,(-len(tiles))%wide),(0,0),(0,0)))
    pixels=padded.reshape(-1,wide,8,8).transpose(0,2,1,3).reshape(-1,8*wide)
    tone=np.array([0,101,166,255,70,190,128,241,52,144,191,201,110,160,230,251],dtype='u1')
    Image.fromarray(tone[pixels]).save(path)


def gallery(cart,folder):
    import numpy as np
    from . import sprite_streams as ss
    events=[]
    for i,p,z,width in ss.streams(cart):
        end,tiles=ss.decode(cart,p,z,width)
        events.append(raster(b''.join(tiles),width//8,separate=True))
    sheet(np.concatenate(events),folder/'battle.png')
    giant=list(sprites(cart))
    sheet(raster(b''.join(s[-1] for s in giant),4,separate=True),folder/'large.png')
    maps=list(native.maps(cart))
    raw=raster(cart[0x2e0000:0x2ee000],4)
    sheet(raw,folder/'army.png')
    sheet(raw[np.asarray(maps).reshape(-1)],folder/'maps.png',32)
    for name,p,z,width in [('small',0x3ef000,0x3efc00,2),('reset',0x3fd90b,0x3fe00b,2),
                           ('menu',0x2db600,0x2dc400,2),('icons',0x26f200,0x26fa00,4)]:
        sheet(raster(cart[p:z],width),folder/(name+'.png'),32)


def stamps(cart,glyphs):
    """Check every byte alignment for exact font shapes in two common layouts."""
    heads={}
    for key in glyphs:
        p=font.source(int.from_bytes(key,'big'))
        if len(set(cart[p:p+16]))>=3:
            heads.setdefault(cart[p:p+16],set()).add(cart[p+128:p+144])
    ranks={cart[i:i+16] for i in range(0x3efa00,0x3efc00,16)}
    copies=[]
    rank_copies=[]
    for p in range(len(cart)-15):
        tile=cart[p:p+16]
        if tile in ranks and not 0x3efa00<=p<0x3efc00:
            rank_copies.append(p)
        if tile in heads and not 0x2c0000<=p<0x2d0000:
            for step in (16,128):
                if cart[p+step:p+step+16] in heads[tile]:
                    copies.append((p,step))
    return dict(heads=len(heads),copies=copies,ranks=len(ranks),rank_copies=rank_copies)


def popups(data):
    from . import popup_status
    for p,size in ([(battle.locations(i)[0],26) for i in range(10,14)] +
                   [(p,size) for p,size,_ in popup_status.RECORDS]):
        check(data[p:p+2]==b'\0\x18','Expected blank tile')
        tile,end=zero_runs(data,p+2,p+size,24)
        check(end==p+size,'Wrong popup boundary')
        yield tile


def audit(cart,patched,glyphs,folder):
    from . import sprite_streams as ss
    import numpy as np
    stats=ss.audit(cart,patched[:len(cart)])
    check(stats['overlay']=='popup_status','Missing popup replacement')
    for a,z in (*native.PACKED,*native.SPRITES[-4:],(0x370000,0x3700c0),
                (0x3efa00,0x3efc00),(0x3f0e44,0x3f103b)):
        check(cart[a:z]==patched[a:z],f'Graphics changed at {a:X}')
    original=list(popups(cart))
    p=0x22f9be
    current=[]
    for i in range(8):
        tile,p=zero_runs(patched,p,0x22fa26,24)
        if any(tile):
            current.append(tile)
    check(p==0x22fa26 and len(current)==5,'Unexpected shared popup layout')
    from . import popup_status
    for start,size,_ in popup_status.RECORDS:
        tile,p=zero_runs(patched,start+2,start+size,24)
        check(p==start+size,'Unexpected Blind layout')
        current.append(tile)
    check(len(set(original))==7 and set(original).isdisjoint(current),'Popup glyphs')
    expanded=[]
    for i,a,z,w in ss.streams(cart):
        _,tiles=ss.decode(patched,a,z,w)
        expanded.extend(tiles)
    stats['retained_shapes']=[i for i,tile in enumerate(expanded) if tile in original]
    stats['literal_shapes']=[patched.find(tile) for tile in original if tile in patched]
    sheet(raster(b''.join(original[:4]+[bytes(24)]+original[4:]+current),3,separate=True),folder/'popups.png',8)
    sheet(raster(cart[0x3efa00:0x3efc00],2),folder/'ranks.png',16)
    giant=list(sprites(cart))
    # Keep the supplied width of every rectangle. The palette here is illustrative.
    blocks=[]
    for _,w,h,blob in giant:
        tiles=raster(blob,4,separate=True).reshape(h,w,8,8)
        blocks.append(np.pad(tiles,((0,1),(0,16-w),(0,0),(0,0))))
    sheet(np.concatenate(blocks).reshape(-1,8,8),folder/'rectangles.png',16)
    return dict(battle=stats,large=native.sprites(cart),maps=len(list(native.maps(cart))),
                stamps=stamps(cart,glyphs))


def staff_sheet(cart,path):
    from PIL import Image
    import numpy as np
    raw=np.frombuffer(cart[0x3a6000:0x3a8000],dtype='u1').reshape(-1,2,8,2,8)
    halves=raw.transpose(0,2,1,4,3).reshape(-1,16,2)
    pixels=np.unpackbits(halves,axis=2).reshape(-1,32,16,16).transpose(0,2,1,3)
    Image.fromarray(255*pixels.reshape(-1,512)).save(path)
