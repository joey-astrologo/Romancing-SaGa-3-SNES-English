"""Append Skills records to the verified Ridge strip dictionary."""
import struct

from . import batch, latin, name_entry, regression as r, skill_strips, storage
from .remaster import check

COMPRESSED = "b4fff86881f1471865a49bb456daad2c81afe91adeae7cf0dd082cc1ca7bc834"
# Only use whole unused regions from the compressed spell and weapon graphics.
TABLE = 0x3dd930
ROOM = 1744
AREAS = ((0x3d59e0,1568),(0x26db50,2224),(0x3999f0,1551),(0x26e890,1391))
TABLES = ((0x2bf500,109),(0x2bf9d0,110),(0x2bfd40,75),(0x226ecc,84))


def compact(image):
    result = skill_strips.layout(image,avoid=[p for p,_ in storage.STARTUP])
    check(r.sha(result[0])==COMPRESSED,"Wrong Vale strip layout")
    return result


def dictionary(image):
    """Follow the existing long pointers. Reuse both columns and whole lines."""
    code = name_entry.assemble("skill_strips")
    check(image[skill_strips.START:skill_strips.END]==code,"Expected shared strip reader")
    def address(p):
        target = int.from_bytes(image[p:p+3],"little")-0xc00000
        check(0<=target<len(image),"Bad compressed skill pointer")
        return target
    masks,streams = {},{}
    for base,n in TABLES:
        for pos in range(base,base+8*n,8):
            seq = address(pos+3)
            columns = []
            for j in range(image[pos+6]):
                p = address(seq+3*j)
                strip = bytes(image[p:p+14])
                check(len(strip)==14 and masks.setdefault(strip,p)==p,"Invalid shared column")
                columns.append(strip)
            check(streams.setdefault(tuple(columns),seq)==seq,"Invalid shared list")
    check(len(masks)==1211 and len(streams)==357,"Unexpected compressed graphics")
    return masks,streams


def columns(text,count):
    ink,width = latin.compose(text,batch.FONT)
    check(width<=count*16 and all(1<=x<=count*16 and 1<=y<=14 for x,y in ink),"Skill overflow "+text)
    result = [bytearray(14) for _ in range((max(x for x,_ in ink)+7)//8)]
    for x,y in ink:
        result[(x-1)//8][y-1] |= 128>>((x-1)%8)
    return tuple(map(bytes,result))


def pack(image,entries):
    masks,streams = dictionary(image)
    data = {p:bytearray() for p,_ in AREAS}
    def store(blob):
        for base,cap in AREAS:
            pos = len(data[base])
            if pos+len(blob)<=cap:
                data[base].extend(blob)
                return base+pos
        raise ValueError("Ran out of reclaimed mask space")
    def pointer(pos):
        return (pos+0xc00000).to_bytes(3,"little")
    records = bytearray()
    last = -1
    for _,src,count,text in sorted(entries,key=lambda item:item[1]):
        check(last<src and 0<count<=255,"Duplicate skill address or invalid cell count")
        last = src
        row = columns(text,count)
        if row not in streams:
            for strip in row:
                if strip not in masks:
                    masks[strip] = store(strip)
            streams[row] = store(b"".join(pointer(masks[strip]) for strip in row))
        records.extend(struct.pack("<HB",src,count)+pointer(streams[row])+bytes([len(row),14]))
    check(0<len(records)<=ROOM,"Skill table overflow")
    chunks = [(TABLE,bytes(records)),*((p,bytes(b)) for p,b in data.items() if b)]
    for pos,blob in chunks:
        check(image[pos:pos+len(blob)]==b"\xff"*len(blob),f"Occupied skill storage {pos:06X}")
    return chunks,dict(fields=len(records)//8,lists=len(streams)-357,columns=len(masks)-1211,
                       bytes=sum(len(b) for _,b in chunks))


def edits(image):
    from . import tech_final
    check(tech_final.TABLE==TABLE,"Unexpected technique table")
    return sorted(tech_final.hooks(image)+pack(image,tech_final.entries(image))[0])


def apply(image):
    out = bytearray(image)
    for pos,blob in edits(image):
        out[pos:pos+len(blob)] = blob
    total = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,total^65535,total)
    return bytes(out)
