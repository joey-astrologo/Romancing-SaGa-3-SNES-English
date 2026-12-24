"""Recover compressed sprite bytes by moving English code into a reserved ED gap."""
from . import camp_hazel, latest, regression as r, relocation, rowan_alder, rowan_hp
from .remaster import check

START,END=0x2d5c00,0x2d5fbf
BATTLE=((0x236727,96),(0x23ce96,96),(0x236880,61),(0x237784,73),(0x23d4f0,31),(0x23cfb4,73))
CALLERS=((0x3a592f,209),(0x18db70,144),(0x3a5e20,90),(0x3902a0,78),
         (0x3fecb6,64),(0x0effb0,63),(0x19bfb0,69),(0x19e150,45))
SOURCES=(*BATTLE,*rowan_alder.SOURCES,(rowan_hp.OLD,rowan_hp.SIZE))
POPUPS=((0x22f773,26),(0x22f9be,104),(0x22fa26,26),(0x22fa40,19))


def free_ranges(image,rows):
    return camp_hazel.free_ranges(image,[*rows,(-2,START,END)])


def battle_edits(image):
    data={p:image[p:p+n] for p,n in (*BATTLE,*CALLERS)}
    check(r.sha(b"".join(data.values()))=="234413d9e6a07df3b861c10a5c8b27e95e70809bc5bf677930c9d64f2ff2913a",
          "Changed forest or victory graphics and callers")
    placed={}
    pos=0x2d5d80
    for p,n in BATTLE:
        placed[p]=pos
        pos+=n
    check(pos==0x2d5f2e and image[0x2d5d80:pos]==bytes([255])*430,"Occupied ED battle area")
    moves=[(placed[p],data[p]) for p,n in BATTLE]
    restore=[(p,bytes([255])*n) for p,n in BATTLE]
    # Keep the MVN instruction length and both tile strip boundaries intact.
    copy=bytearray(data[0x3a592f])
    for index,bank,old in ((33,41,0x236727),(84,95,0x23ce96)):
        check(copy[index:index+3]==b"\xa2"+(old&65535).to_bytes(2,"little") and
              copy[bank-2:bank+1]==bytes.fromhex("547ee3"),"Unexpected action copy")
        copy[index+1:index+3]=(placed[old]&65535).to_bytes(2,"little")
        copy[bank]=0xed
    data[0x3a592f]=bytes(copy)
    for addr,key,offset in ((0x236880,0x18db70,0),(0x237784,0x3a5e20,0),
                            (0x23d4f0,0x3902a0,0),(0x23cfb4,0x3fecb6,0),
                            *((0x237784,k,64) for k in (0x0effb0,0x19bfb0,0x19e150,0x3902a0))):
        old=rowan_alder.jump(addr+offset)
        check(data[key].count(old)==1,"Unexpected battle jump")
        data[key]=data[key].replace(old,rowan_alder.jump(placed[addr]+offset))
    return [*moves,*restore,*((p,data[p]) for p,_ in CALLERS)]


def edits(image):
    check(image[START:END]==bytes([255])*(END-START),"Occupied ED gap")
    return sorted([*battle_edits(image),*rowan_hp.edits(image),*rowan_alder.edits(image)])


def build(parent):
    rom,base,audit,events,rows,markers=parent
    check(r.sha(base)==audit["sha256"] and ("2D5C00",959) in audit["script_gaps"]
          and not any(START<=m-relocation.BUS-1<END for m in markers),"Unsafe ED gap")
    limit=int(audit["events"]["401"]["end"],16)-relocation.BUS
    changes=edits(base)
    image,_=relocation.apply(base,changes,limit)
    spans={int(item["offset"],16):item["size"] for item in audit["spans"]}
    del spans[relocation.HEADER]
    for pos,data in changes:
        if START<=pos<END:
            check(pos+len(data)<=END and pos not in spans,"Out of bounds relocation")
            spans[pos]=len(data)
        else:
            check(spans.get(pos)==len(data),"Partial replacement of a code span")
    for p,n in SOURCES:
        check(spans.pop(p)==n and image[p:p+n]==rom[p:p+n]==bytes([255])*n,"Unrestored sprite record")
    allowed=bytearray(rom[0x228000:0x23f453])
    for p,n in POPUPS:
        allowed[p-0x228000:p-0x228000+n]=base[p:p+n]
    check(image[0x228000:0x23f453]==allowed,"Additional changes to sprite data")
    rowan_hp.verify(image)
    delta=relocation.audit_spans(rom,image,[(a,image[a:a+n]) for a,n in spans.items()],limit)
    report=dict(audit,rowan_rescue=r.sha(base),script_gaps=[(f"{a:06X}",b-a) for a,b in free_ranges(image,rows)])
    report.update({key:delta[key] for key in ("sha256","checksum","changed_bytes","spans")})
    patch=latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Recovered IPS failed")
    report["ips"]=r.sha(patch)
    return rom,image,report,events,rows,markers
