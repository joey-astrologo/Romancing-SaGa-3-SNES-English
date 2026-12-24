"""Bound all 256 streams read through the C1:AA99 battle graphics table."""
from . import popup_english, popup_status, regression as r, sfc
from .remaster import check

TABLE=0x228000
START=TABLE+3*256
END=0x23f453
LOADER=(0x1a9f4,0x1abf9)
POPUPS=(0x5d,0x5f)


def decode(image,start,stop,width):
    """Expand 32 separate tiles, never passing the next pointer or tile end."""
    check(width in (16,24) and 0<=start<stop<=len(image),"Invalid sprite boundary")
    tiles=[]
    cursor=start
    for tile in range(32):
        raw=bytearray()
        while len(raw)<width:
            if cursor>=stop:
                raise ValueError(f"Missing tile {tile} data at {cursor:06X}")
            value=image[cursor]
            cursor+=1
            if value:
                raw.append(value)
                continue
            if cursor==stop:
                raise ValueError(f"Missing tile {tile} run count at {cursor:06X}")
            # DEC $0D67 from zero wraps to FF and emits 256 bytes before
            # the next CPX. Reject that case just like any oversized run.
            count=image[cursor] or 256
            cursor+=1
            if len(raw)+count>width:
                raise ValueError(f"Run exceeds tile {tile} at {cursor-2:06X}")
            raw.extend(bytes(count))
        tiles.append(bytes(raw))
    return cursor,tuple(tiles)


def streams(rom):
    """Yield (ID, first byte, exclusive stop, tile width) for the original image."""
    check(r.sha(rom)==sfc.SHA256,"Expected Rev 1 stream directory")
    offsets=[int.from_bytes(rom[x:x+3],"little")-0xc00000 for x in range(TABLE,START,3)]
    check(offsets[0]==START and offsets[-1]==END-64,"Unexpected sprite table bounds")
    for i,(start,limit) in enumerate(zip(offsets,offsets[1:]+[END])):
        width=16 if i<0x40 else 24
        cursor,_=decode(rom,start,limit,width)
        check(cursor==limit-(2 if i==0x63 else 0) and
              (i!=0x63 or cursor==0x22fffe and rom[cursor:limit]==b"\xff\xff"),
              f"Unexpected sprite padding at {i:02X}")
        yield i,start,cursor,width


def audit(rom,image,*,strict=True):
    """Compare all original records. Only exact approved popup overlays pass.

    Set strict=False for an inventory of older builds with altered streams.
    The loader and table must always match. A changed table would invalidate
    the original boundaries used for this comparison.
    """
    check(len(image)==len(rom) and image[TABLE:START]==rom[TABLE:START],"Changed sprite directory")
    a,b=LOADER
    check(image[a:b]==rom[a:b],"Changed sprite reader")
    records=list(streams(rom))
    allowed={"stock":rom,"popup_english":popup_english.build(rom),"popup_status":popup_status.build(rom)}
    permitted=None
    for name,ref in allowed.items():
        if all(image[start:end]==ref[start:end] for i,start,end,_ in records if i in POPUPS):
            permitted=name
            break
    changed={}
    approved=[]
    for i,start,end,width in records:
        source=rom[start:end]
        actual=image[start:end]
        if actual==source:
            continue
        ident=f"{i:02X}"
        try:
            cursor,_=decode(image,start,end,width)
            check(cursor==end,f"Sprite ends early at {cursor:06X}")
            error=None
        except ValueError as exc:
            error=str(exc)
        if i in POPUPS and permitted and error is None:
            approved.append(ident)
        else:
            changed[ident]=dict(start=f"{start:06X}",end=f"{end:06X}",width=width,
                differences=sum(a!=b for a,b in zip(source,actual)),error=error)
    if strict:
        check(not changed,"Unapproved sprite streams "+", ".join(changed))
    return dict(streams=len(records),compressed=sum(end-start for _,start,end,_ in records),
                expanded=sum(width*32 for _,_,_,width in records),overlay=permitted,
                approved=approved,changed=changed)


if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image",type=Path)
    parser.add_argument("--inspect",action="store_true",help="list differences in a historical image")
    parser.add_argument("--ranges",action="store_true",help="include all physical ranges, ends exclusive")
    args=parser.parse_args()
    original=r.rom_bytes()
    result=audit(original,args.image.read_bytes(),strict=not args.inspect)
    if args.ranges:
        result["ranges"]={f"{i:02X}":[f"{a:06X}",f"{b:06X}",size] for i,a,b,size in streams(original)}
    print(json.dumps(result,indent=2))
