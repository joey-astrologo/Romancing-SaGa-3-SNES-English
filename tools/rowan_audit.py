"""Fail closed on changes to the native battle records and mass battle maps."""
import struct
from . import regression as r, sfc
from .remaster import check

# Half-open physical intervals. Include adjacent native data in each bank,
# without reserving the unrelated FF holes used by the repaired build.
BATTLE=((0x3e0000,0x3e8c3a),(0x3e915b,0x3e919c),(0x3e925b,0x3e92b3),
        (0x3e939b,0x3e9fb8),(0x3ea000,0x3eef5f))
READERS=((0x2041f,0x204ea),(0x20727,0x2073e),(0x209ec,0x20ba0),
         (0x21384,0x213ec),(0x217e6,0x217f1),(0x22450,0x224ff),
         (0x24fdb,0x25021),(0x2a70f,0x2a8c6),(0x2aa14,0x2aad3),
         (0x2d16b,0x2d178),(0x2f207,0x2f227),(0x2f346,0x2f401),
         (0x542a1,0x542b8),(0x546c5,0x54730))
GRAPHICS=((0x32402,0x32480),(0x3431b,0x34350),(0x36dff,0x36e68),
          (0x36fbe,0x370a6),(0x372ba,0x3731a),(0x38130,0x38270),
          (0x3f2e5,0x3f3e5),(0x2fc056,0x2fc5c9),(0x2fc756,0x2fcc51),
          (0x39b000,0x39d69d),(0x3aaec1,0x3aaf41))
DMA=(0x2e0000,0x2ee000)
SPRITES=((0x11080,0x110a1),(0x11339,0x11487),(0x26d000,0x26db50),
         (0x26e580,0x26e800),(0x26fa00,0x26fb59),(0x26fd00,0x26fdf0),
         (0x240000,0x24ff32),(0x250000,0x25fcdd),(0x260000,0x26936f),(0x270000,0x27fde0))
PACKED=((0x370180,0x37ffd7),(0x360000,0x36fffd),(0x350000,0x35ffe8),(0x218000,0x21a938))
TRANSFER=((0x60509,0x6059b),(0x6066a,0x6071b),(0x60940,0x609b7),
          (0x60ce4,0x60dda),(0x60fc6,0x610da),(0x6aa6b,0xce9bc),
          (0x370000,0x3700c0),(0x3f0e44,0x3f103b))
FONTS=((0x2c0000,0x2d0000),(0x3ef000,0x3efc60),(0x3fd90b,0x3fe013),(0xab4,0xae6))
GUARDS=(*BATTLE,*READERS,*GRAPHICS,DMA,*SPRITES,*PACKED,*TRANSFER,*FONTS)
PLACEHOLDERS=(109,129,166,169)


def pair_keys(image,start,end):
    """C2:A75A / C2:4FDB skip the two-byte header and count pairs."""
    pos=start
    keys=set()
    while pos<end:
        key,count=image[pos:pos+2]
        check(key!=255 and key not in keys and count>0,"Invalid pair row")
        keys.add(key)
        pos+=2+count*2
    check(pos==end,"Battle pair row overrun")
    return keys


def battle(image):
    pos=0x3e3800
    categories={}
    for i in range(16):
        count=image[pos]
        for key in image[pos+1:pos+1+count]:
            categories.setdefault(key,i)
        pos+=count+2
    check(pos==0x3e39a6 and len(categories)==224,"Changed Skills category scan")
    pairs=pair_keys(image,0x3e3a4b,0x3e3c65)
    other=pair_keys(image,0x3e3e4b,0x3e3e99)
    flagged={i for i in range(256) if image[0x3e0f06+14*i]&128}
    check(len(pairs)==66 and len(other)==9 and flagged-pairs==set(PLACEHOLDERS),"Unexpected action keys")
    for key in PLACEHOLDERS:
        p=0x3d2c02+10*(key-109)
        check(image[p:p+10]==bytes.fromhex("6f6352"+"50"*7) and image[0x3e94c3+key]==255,
              "Unknown action without a pair record")
    eligible=[i for i in range(256) if image[0x3e1d06+16*i]&8 and image[0x3e1d0e+16*i]!=255]
    check(len(eligible)==48 and eligible[0]==0x1d and eligible[-1]==0xba,"Changed enemy lookup")
    for start,stride,width,end in ((0x3e394b,2,1,0x3e39ad),(0x3e670b,5,2,0x3e675b),
                                    (0x3e9fb2,1,1,0x3e9fb7)):
        stop=next((p for p in range(start,end+1,stride) if image[p:p+width]==b"\xff"*width),None)
        check(stop==end,"Wrong native terminator")
    pointers=struct.unpack_from("<256H",image,0x3e7f5b)
    check(pointers[0]==0x815b and pointers[-1]==0x8c32 and
          all(x+6<=y for x,y in zip(pointers,pointers[1:])),"Encounter offsets changed")
    check(image[0x3e8c32:0x3e8c3a]==bytes.fromhex("00ff110000ff0000"),"Changed final encounter")
    selectors=sorted({image[0x3e0001+p] for p in pointers}-{255})
    check(selectors==[0,1,2,3,5,6,7] and 0x3e915b+8*max(selectors)+8==0x3e919b,
          "Changed encounter selectors")
    return dict(skills=len(categories),action_rows=len(pairs),secondary_rows=len(other),
                enemy_candidates=len(eligible),encounters=len(pointers),selectors=selectors,
                skill_help=len(list(sfc.skill_help(image))),placeholders=list(PLACEHOLDERS))


def plane(image,pos,end):
    """C3:244A decodes one byte of each word, terminating on zero."""
    out=bytearray()
    while pos<end:
        tag=image[pos]
        pos+=1
        if not tag:
            check(len(out)==1024,"Wrong mass battle map size")
            return pos,out
        n=(tag&127)+1
        size=n if tag&128 else 1
        check(pos+size<=end and len(out)+n<=1024,"Map run overrun")
        out.extend(image[pos:pos+n] if tag&128 else bytes([image[pos]])*n)
        pos+=size
    raise ValueError("Missing map terminator")


def maps(image):
    offsets=struct.unpack_from("<12H",image,0x39b000)
    check(offsets[0]==0 and offsets[-1]==0x2685,"Changed map directory")
    for a,z in zip(offsets,offsets[1:]):
        pos,end=0x39b018+a,0x39b018+z
        pos,low=plane(image,pos,end)
        pos,high=plane(image,pos,end)
        check(pos==end,"Trailing map bytes")
        yield tuple(x+((y&3)<<8) for x,y in zip(low,high))


def map_damage(image,original):
    """Diagnostic for older builds. Check all decoded cells before row substitutions."""
    changed={i for i in range(1024) if image[0x2e0000+i*32:0x2e0020+i*32]!=
             original[0x2e0000+i*32:0x2e0020+i*32]}
    return [sum(tile in changed for tile in row) for row in maps(original)]


def graphics(image):
    # C3:6FC4 reads the thirty scenario offsets. The next table starts at EF:C792.
    scenarios=[image[0x2fc05f+p] for p in struct.unpack_from("<30H",image,0x2fc756)]
    layouts=list(maps(image))
    check(set(scenarios)==set(range(11))-{2} and [i for i,x in enumerate(scenarios) if x==4]==[10,28],
          "Unexpected mass battle selector")
    frames=0
    ends=[]
    for i,offset in enumerate(struct.unpack_from("<40H",image,0x2fcbb1)):
        count=image[0x2fcc01+i*2]
        start=0x2ea000+offset
        end=start+count*(128 if i<30 else 512)
        check(0x2ea000<=start<end<=0x2ee000,"Animation source outside DMA bank")
        frames+=count
        ends.append(end)
    check(frames==157 and max(ends)==0x2ee000,"Changed animation bounds")
    return dict(maps=len(layouts),cells=sum(map(len,layouts)),scenarios=len(scenarios),
                animations=len(ends),frames=frames,protected_bytes=DMA[1]-DMA[0])


def word(image,p):
    return struct.unpack_from("<H",image,p)[0]


def absolute(image,p):
    return word(image,p)+((image[p+2]-0xc0)<<16)


def stream_tiles(image,start,end):
    """C1:1400 expands a rectangular set of 32-byte tiles."""
    width,height=image[start:start+2]
    check(width*height>0,"Empty sprite")
    p=start+2
    for _ in range(width*height):
        left=32
        while left:
            check(p<end,"Truncated sprite tile")
            value=image[p]
            p+=1
            if value:
                left-=1
            else:
                check(p<end and 0<image[p]<=left,"Invalid sprite run")
                left-=image[p]
                p+=1
    check(p==end,"Sprite did not reach next record")
    return width*height


def sprites(image):
    # E6:FA00 stores bank then address. E6:FD00 uses bank E7.
    primary=[word(image,p+1)+((image[p]-0xc0)<<16) for p in range(0x26fa00,0x26fb59,3)]
    secondary=[0x270000+word(image,p) for p in range(0x26fd00,0x26fdf0,2)]
    records=[0x26d000+word(image,p) for p in range(0x26e580,0x26e800,2)]
    for p,end in zip(records,records[1:]+[0x26db4e]):
        layers,extras=image[p+4:p+6]
        stop=p+6+3*layers
        check(stop+2*extras+(2 if image[p+3]&64 else 0)==end,"Unexpected sprite layout length")
        check(image[p]<len(primary) and all(i<len(secondary) for i in image[p+6:stop:3]),
              "Unknown sprite record")
    counts=[]
    for starts in (primary,secondary):
        boundaries={0x24:0x24ff32,0x25:0x25fcdd,0x26:0x26936f,0x27:0x27fde0}
        counts.append(sum(stream_tiles(image,p,nxt if nxt>>16==p>>16 else boundaries[p>>16])
                          for p,nxt in zip(starts,starts[1:]+[0])))
    check(counts==[8543,4000],"Unexpected large sprite count")
    return dict(layouts=len(records),primary=len(primary),secondary=len(secondary),tiles=sum(counts))


def transfers(image):
    # Hardware reads in groups of three. The sample loop uses BNE and
    # the second loop uses BPL, reading a final partial or extra group.
    for table,count,start,stop in ((0x60ce4,82,0x6aa6b,0xba876),(0x60fc6,92,0xba876,0xce9bb)):
        records=sorted(absolute(image,table+3*i) for i in range(count))
        check(records[0]==start,"Wrong audio directory")
        for p,end in zip(records,records[1:]+[stop]):
            n=word(image,p)
            check(0<n<0x8000 and p+2+n==end,"Audio transfer length")
            if table==0x60ce4:
                check(n%3==0,"Audio sample alignment")
            else:
                check(p+2+3*(n//3+1)<=0xce9bc,"Audio transfer overrun")
    # FF:0E90 checks all three terminal bytes. The last byte at F7:FFD6
    # also serves as the unchanged leading FF in the new wallet strip.
    offsets=[absolute(image,p) for p in range(0x370000,0x3700c0,3)]
    for (first,last),(start,end) in zip(((0,11),(11,28),(28,53),(53,64)),PACKED):
        entries=offsets[first:last]
        check(entries[0]==start,"Unexpected graphics directory")
        for p,nxt in zip(entries,entries[1:]+[end]):
            check(image.find(b"\x00\xff\xff",p,nxt)==nxt-3,"Changed graphics terminator")
    return dict(audio_records=174,packed_records=len(offsets))


def audit(image):
    original=r.rom_bytes()
    check(len(image)==len(original),"Wrong native cartridge size")
    for start,end in GUARDS:
        if image[start:end]!=original[start:end]:
            pos=next(i for i in range(start,end) if image[i]!=original[i])
            raise ValueError(f"Changed native table, reader or graphics at {pos+0xc00000:06X}")
    return dict(battle=battle(image),graphics=graphics(image),sprites=sprites(image),transfers=transfers(image))
