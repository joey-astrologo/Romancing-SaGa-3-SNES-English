"""Region map destination labels and the final destination-list sentinel."""
from struct import pack,unpack_from
from . import hollyhock as base,places,batch,latin,checkpoint,creation_grove as grove,name_entry
from .remaster import check
r=base.r
ROOT=r.WORK/'world-map'
END=0x3999e8


def boundary(cart):
    # Keep the star masks in FastROM. The high byte of the final word is
    # discarded by AND #$00FF before the store, as in the original Grove code.
    stars=b''.join(grove.shop_prompts.cell_data(s,4,0)+grove.shop_prompts.cell_data(t,3,0)
                   for s,t in zip(grove.SIGNS,grove.ROLES))
    check(len(stars)==1120 and cart[0x26e2ec:0x26e2f6]==bytes.fromhex('bfe899f929ff0099282b')
          and cart[END+1121]==0xa9,'Star mask reader')
    return [(0x26e2ed,b'\xe8',b'\xe9'),(END,stars+b'\xff',b'\xff'+stars)]


def routes(cart):
    stock=r.rom_bytes()
    table=cart[0x390040:0x390076]
    check(r.sha(table)=='792d6a18cd7f4eeb09aa232026b19a70a07060abf28221bd34f751d554b159c9'
          and cart[0x39915d:END+1]==stock[0x39915d:END+1]
          and r.sha(stock[0x39915d:END+1])=='6971f3a8491b1f2c807252a150e33203f8f246cf2206949b96fb3f66541342f9',
          'Map records or terminator')
    pointers=unpack_from('<27H',table)
    maps=sorted(set(pointers))
    rows=[]
    for addr,end in zip(maps,maps[1:]+[0x99e9]):
        p=0x390000+addr+1
        region=pointers.index(addr)
        j=0
        while p<END and cart[p]!=255:
            flag,i,_,_,size,_,x,y=cart[p:p+8]
            if i!=255:
                rows.append((region,j,flag,i,x,y,size))
            p+=12
            j+=1
        check(p+1==0x390000+end and cart[p]==255,'Map list end')
    return rows


def tiles(name):
    ink,width=latin.compose(name,batch.FONT)
    blocks=(width+15)//16
    check(1<=blocks<=7 and all(0<y<15 for x,y in ink),'Map label bounds '+name)
    outline={(x+i,y+j) for x,y in ink for i in (-1,0,1) for j in (-1,0,1)}
    out=bytearray(blocks*64)
    for x,y in outline:
        j=x//16*64+y//8*32+x%16//8*16+y%8*2
        out[j+1]|=128>>(x%8)
        if (x,y) in ink:
            out[j]|=128>>(x%8)
    return bytes(out)


def layout(cart):
    stock=r.rom_bytes()
    names=places.names(cart)
    ids={row[3] for row in routes(stock)}
    check(len(ids)==52 and max(ids)==89,'Map names')
    free=checkpoint.mirror_gaps(stock,cart,0x79,0x300,0x780)
    code=name_entry.assemble('world_map')
    check(len(code)<=0x380 and not any(code[45:512]) and not any(code[0x260:0x300]),'Map reader size')
    check(cart[0x33eab:0x33edc]==stock[0x33eab:0x33edc] and cart[0x33ed9:0x33edd]==bytes.fromhex('a5db85e0'),'Map reader')
    parts={0x33eac:code[:45],0x790600:code[512:0x260],0x790700:code[0x300:]}
    table=bytearray(4*len(names))
    waits=bytearray(2*len(names))
    for i in sorted(ids):
        data=tiles(names[i])
        n=len(data)//64
        addr=checkpoint.fit(free,len(data))
        parts[0x790000+addr]=data
        table[4*i:4*i+4]=pack('<HBB',addr,n,30-2*n)
        source=cart[0x3d1dc0+10*i:0x3d1dca+10*i].rstrip(b'P')
        count=j=0
        while j<len(source):
            j+=1+(source[j]<0x24)
            count+=1
        check(j==len(source) and 2<=count<=8,'Map source length')
        # Match the map loop's busy period across the original source lengths.
        # The 16-bit DEY loop compensates for native rendering time per
        # character less the cost of each new 16-pixel tile transfer.
        waits[2*i:2*i+2]=pack('<H',2600*count-230*n)
    parts[0x790300]=waits
    parts[0x790400]=table
    return parts


def changes(cart):
    check(r.sha(cart)==base.SHA,'Map parent')
    return boundary(cart)+[(p,cart[p:p+len(s)],s) for p,s in layout(cart).items()]


def trial():
    c=base.read()
    return checkpoint.compose(c,base.SHA,changes(c))
