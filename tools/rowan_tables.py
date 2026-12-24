"""Return native battle and help data to FE without changing the skill reader."""
from . import latest, regression as r, relocation, rowan_rescue, rowan_wallet_relay as wallet
from . import rowan_columns as columns, skill_linden
from .remaster import check

PARENT="30cd4df8977704e473a51350dc3637f0130151964c224461d1d6bc4bd0300f5c"
# One pointer list is shared by two records. Keep the final column whole,
# even though only the last three bytes overlap the formation table.
STRIPS=((0x3e3d43,42,(0x2bfc93,)),(0x3e9194,57,(0x2bf6f3,0x2bfccb)),
        (0x3e9150,14,(0x2abfe5,)))
END=0x2f8c40
START=END-sum(n for _,n,_ in STRIPS)
LOBO=0x3e9fb7
TARGET=LOBO+2
HOOK=0x3fecf3
AREA=(0x2d5b8b,rowan_rescue.END)
ENTRY=(0x217f66,0x217fa8)
RESERVED=(AREA,(START,END),ENTRY,(0x2e0000,0x2ee000),(0x3e3800,0x3e39a5),
          (0x3e3c65,0x3e3e4b),(0x3e915b,0x3e919c),
          (0x3e94c3,0x3e95c3),(0x3e670b,0x3e675d),(0x3e9fb2,LOBO+1))
ACTIONS=((0x2e3a00,0x10fbea,128,0x399f15+137),(0x2e3c00,0x26936f,128,0x399f15+149),
         (0x2e6580,0x26cb5f,64,0x19e150+15),(0x2e6780,0x2be4a4,64,0x19e150+27))
REWARD=(0x2e3700,0x3ce93d,80,0x18decb+12)
LISTS=(0x3e3c65,0x3dab74,222,(0x2bf84b,0x2bf72b,0x2bfe6b,0x2bf663,0x2bf7eb))
ADDED=(*wallet.DESTINATIONS[:4],(START,END-START),(TARGET,56),(0x3e91cd,138))


def free_ranges(image,rows):
    return rowan_rescue.free_ranges(image,[*rows,(-3,START,END),(-4,*ENTRY)])


def address(p):
    return (p+relocation.BUS).to_bytes(3,"little")


def edits(base):
    check(base[START:END]==b"\xff"*(END-START),"Occupied EF skill storage")
    changes=wallet.edits(base)
    for old,new,n,p in (*ACTIONS,REWARD):
        check(base[new:new+n]==b"\xff"*n,"Occupied battle panel destination")
        changes.extend(((old,b"\xff"*n),(new,base[old:old+n])))
        if old==REWARD[0]:
            check(base[p-1:p+3]==b"\xbf"+address(old),"Wrong item panel")
            changes.append((p,address(new)))
        else:
            check(base[p-1:p+2]==b"\xa2"+address(old)[:2] and
                  base[p+6:p+11]==bytes((n-1,0,0x54,0x7e,0xee)),"Wrong action transfer")
            changes.extend(((p,address(new)[:2]),(p+10,address(new)[2:])))
    old,new,n,refs=LISTS
    changes.extend(((old,b"\xff"*n),(new,base[old:old+n])))
    for i,p in enumerate(refs):
        check(base[p:p+3]==address(old+45*i),"Changed first skill lists")
        changes.append((p,address(new+45*i)))
    packed=bytearray()
    for src,size,refs in STRIPS:
        for ref in refs:
            check(base[ref:ref+3]==address(src),"Changed skill pointer")
            changes.append((ref,address(START+len(packed))))
        packed.extend(base[src:src+size])
        changes.append((src,b"\xff"*size))
    check(base[HOOK-1:HOOK+3]==b"\x5c"+address(LOBO) and base[TARGET+54:TARGET+56]==b"\xff\xff",
          "Changed Lobo continuation")
    # Only relative branches and long calls inside the continuation.
    return sorted([*changes,(START,bytes(packed)),(HOOK,address(TARGET)),
                   (LOBO,b"\xff\xff"+base[LOBO:LOBO+56])])


def verify(rom,base,image):
    for start,end in RESERVED[3:]:
        check(image[start:end]==rom[start:end],f"Changed native data at {start:06X}")
    check(image[HOOK-1:HOOK+3]==b"\x5c"+address(TARGET) and
          image[TARGET:TARGET+56]==base[LOBO:LOBO+56],"Broken Lobo continuation")
    skill_linden.categories(image)
    check(columns.decode(image)[0]==columns.decode(base)[0],"Changed Skills output")
    for old,new,n,p in (*ACTIONS,REWARD):
        dest=image[p:p+3] if old==REWARD[0] else image[p:p+2]+image[p+10:p+11]
        check(dest==address(new) and image[new:new+n]==base[old:old+n],"Broken panel transfer")
    offset=START
    for src,n,refs in STRIPS:
        check(image[src:src+n]==rom[src:src+n] and
              all(image[p:p+3]==address(offset) for p in refs),"Broken skill relocation")
        offset+=n
    wallet.prior(image)


def build(parent):
    rom,base,audit,events,rows,markers=parent
    check(r.sha(base)==audit["sha256"]==PARENT and ("2F8B8F",177) in audit["script_gaps"] and
          not any(lo<=p-relocation.BUS-1<hi for p in markers for lo,hi in RESERVED[:3]),"Unsafe EF skill storage")
    limit=int(audit["events"]["401"]["end"],16)-relocation.BUS
    packed=columns.pack(base)
    image,_=relocation.apply(packed,edits(packed),limit)
    verify(rom,base,image)
    spans={int(d["offset"],16):d["size"] for d in audit["spans"]}
    del spans[relocation.HEADER]
    for p,n in (*wallet.SOURCES,*((p,n) for p,_,n,_ in (*ACTIONS,REWARD)),(LOBO,56),(0x3e9194,195),(0x3e8c3a,1316),(0x3e3c65,264)):
        check(spans.pop(p)==n,"Unexpected FE allocation")
    spans.update(((0x3e8c3a,1302),*ADDED))
    delta=relocation.audit_spans(rom,image,[(a,image[a:a+n]) for a,n in spans.items()],limit)
    report=dict(audit,rowan_tables_parent=PARENT,script_gaps=[(f"{a:06X}",b-a) for a,b in free_ranges(image,rows)])
    report.update({key:delta[key] for key in ("sha256","checksum","changed_bytes","spans")})
    patch=latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"FE recovery IPS failed")
    report["ips"]=r.sha(patch)
    return rom,image,report,events,rows,markers
