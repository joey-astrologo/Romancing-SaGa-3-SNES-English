"""Overlap identical tails and heads of the existing 14-byte skill columns."""
from . import regression as r, vale_skills
from .remaster import check

# Every slot is inside an existing column allocation. No new FF runs.
# Reserve the front of each region for the payloads displaced from EE/FE.
POOLS=((0x10fbea,71,128),(0x13fd19,52,50),(0x25fcdd,55,40),(0x26936f,82,128),
       (0x26cb5f,84,64),(0x2be4a4,62,64),(0x3ce93d,77,80),(0x3dab74,83,222))
TABLES=(*vale_skills.TABLES,(vale_skills.TABLE,78))


def pointer(image,p):
    a=int.from_bytes(image[p:p+3],"little")-0xc00000
    check(0<=a<0x400000,"Bad skill pointer")
    return a


def decode(image):
    """Resolve every record through both levels, preserving order and dimensions."""
    records=[]
    refs={}
    for start,n in TABLES:
        for p in range(start,start+8*n,8):
            row=pointer(image,p+3)
            width=image[p+6]
            check(0<width<=2*image[p+2] and 11<=image[p+7]<=14,"Bad skill dimensions")
            parts=[]
            for pos in range(row,row+3*width,3):
                a=pointer(image,pos)
                refs.setdefault(a,set()).add(pos)
                parts.append(image[a:a+14])
            records.append((image[p:p+3],image[p+6:p+8],b"".join(parts)))
    check(len(records)==456,"Wrong skill count")
    return records,refs


def pack(image,pools=POOLS):
    records,refs=decode(image)
    remaining={p:image[p:p+14] for start,count,_ in pools for p in range(start,start+count*14,14)}
    check(remaining.keys()<=refs.keys(),"Not a skill column")
    # Choose the longest available overlap, breaking ties by original address.
    by_prefix={}
    for p,data in remaining.items():
        for i in range(14):
            by_prefix.setdefault(data[:i],set()).add(p)
    out=bytearray(image)
    for start,count,skip in pools:
        limit=start+14*count
        out[start:limit]=b"\xff"*(14*count)
        cursor=start+skip
        while remaining:
            length=min(cursor-start-skip,13)
            overlap=next(i for i in range(length,-1,-1) if by_prefix.get(bytes(out[cursor-i:cursor])))
            if cursor+14-overlap>limit:
                break
            p=min(by_prefix[bytes(out[cursor-overlap:cursor])])
            mask=remaining.pop(p)
            for n in range(14):
                by_prefix[mask[:n]].remove(p)
            dest=cursor-overlap
            out[dest:dest+14]=mask
            cursor=dest+14
            for pos in refs[p]:
                out[pos:pos+3]=(dest+0xc00000).to_bytes(3,"little")
    check(not remaining,f"Unplaced skill columns {len(remaining)}")
    check(records==decode(out)[0],"Skill graphics changed after packing")
    return bytes(out)
