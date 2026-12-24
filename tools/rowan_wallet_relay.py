"""Move six wallet fragments off native FE battle tables and EE graphics."""
from . import regression as r, wallet_english
from .remaster import check

# Restore entire original spans, even when some bytes already read FF.
# All addresses are physical. No instruction sizes or control flow change.
MOVES=((0x3e3e07,0x2d5b8c,68),(0x3e9598,0x2d5bd0,41),(0x3e675c,0x2d5f2f,40),
       (0x3e38d7,0x217f66,66),(0x2e3751,0x13fd19,50),(0x2e37e2,0x25fcdd,40))
SOURCES=tuple((old,n) for old,new,n in MOVES)
DESTINATIONS=tuple((new,n) for old,new,n in MOVES)
CALLERS=((0x26b6cd,43),(0x2a1fef,33),(0x2cfaa,4),(0x23ffc1,60))
DIGESTS={
    0x2cfaa:"108acb4df62a07355210dbfce43e2e4abf1f9beb09493a8ab7603dc6a4069227",
    0x23ffc1:"85ae1e108d92f0848ff816937e2336af32ce6865e282aeafcaf34c4f49f8dbde",
    0x26b6cd:"65f57550b25bffcdb40fbc2c3a2443f838c2f5b5a45f081636d0ac90925839f8",
    0x2a1fef:"7eec7bb5acb29f4bf995c18de99570847568bf36a702b8284f0a1ee1ae633945",
    0x2e3751:"863292b8af8959f34c1fa26501eb234edd0bebff2d53b43a6782deb868cc9215",
    0x2e37e2:"86e6bb8c9bb6ef1c389c40d177bce7e0db4c164ffb1d35445cab0caa2720ae7d",
    0x3e38d7:"baf2b0e9a6a30145462b1e5546fbd1bff68aaf4410a667693b8c86271cbc4163",
    0x3e3e07:"a329400af7dfa9a30e4fa2e8940fd284cde31702b2b803cc02393f301a240237",
    0x3e675c:"ca375d65123690f83276c91505c5be47dc76120dd07112516a998247d7b0b9f5",
    0x3e9598:"e20e2cb3486b4b09ee3fda693663ca76324cbba566fd25560a227de383d75978",
}
FIXUPS=((0x26b6cd,"a29895a92800547efe","a2d05ba92800547eed"),
        (0x26b6cd,"5c5c67fe","5c2f5fed"),(0x2a1fef,"5c073efe","5c8c5bed"),
        (0x2cfaa,"22d738fe","22667fe1"),(0x23ffc1,"5c5137ee","5c19fdd3"),
        (0x3e675c,"a2e237a92700547eee","a2ddfca92700547ee5"))


def relocate(raw,address,reverse):
    updated=raw
    for caller,old,new in FIXUPS:
        if caller!=address:
            continue
        a,b=(bytes.fromhex(v) for v in ((new,old) if reverse else (old,new)))
        check(updated.count(a)==1 and len(a)==len(b),"Changed wallet operand")
        updated=updated.replace(a,b)
    check(r.sha(updated if reverse else raw)==DIGESTS[address],f"Changed wallet fragment at {address:06X}")
    return updated


def rebase(image,*,reverse):
    payload=[]
    for old,new,n in MOVES:
        src,dst=(new,old) if reverse else (old,new)
        raw=relocate(image[src:src+n],old,reverse)
        check(image[dst:dst+n]==bytes([255])*n,f"Occupied wallet destination at {dst:06X}")
        payload.extend(((dst,raw),(src,bytes([255])*n)))
    for address,n in CALLERS:
        payload.append((address,relocate(image[address:address+n],address,reverse)))
    return sorted(payload)


def edits(image):
    return rebase(image,reverse=False)


def prior(image):
    """Validate the new layout before checking the older renderer's dependencies."""
    data=bytearray(image)
    for p,raw in rebase(image,reverse=True):
        data[p:p+len(raw)]=raw
    check(image[0x3e675b:0x3e675d]==b"\xff\xff","Missing battle terminator")
    check(all(image[p:p+len(raw)]==raw for p,raw in edits(data)),"Wallet move did not round-trip")
    return data


# The restored native FE tables also affect which instruction of the
# six-byte wait loop the interrupt catches after the battle. Hold each
# sample to the observed PC in this layout, including zero payment.
IRQ={**wallet_english.IRQ,
     "exact":("706e6e6c","706e6e70"),"zero":("6e70706e","6e6e6c6e"),
     "ordinary-1":("6e6e6e6c","706e6e70"),"ordinary-1000":("706e6e6c","6c6e706e"),
     "full-1000":("70707070","6c6e6e6c")}


def zero_trace(a,b):
    """The payment returns before the now-shorter FE:ED55 search.

    The following audio port transfer is sampled at different instructions
    on two frames. Require the complete trace, including every master clock.
    """
    expected=(a/"wallet.tsv").read_text()
    for tick,field,old,new in ((12468,6,"1F62","1F64"),(12471,9,"68AC","6812")):
        rows=[row for row in expected.splitlines() if row.startswith(f"{tick} frame ")]
        check(len(rows)==1 and rows[0].split()[field]==old,"Unexpected zero control trace")
        fields=rows[0].split()
        fields[field]=new
        expected=expected.replace(rows[0]," ".join(fields))
    check(expected==(b/"wallet.tsv").read_text(),"Unexpected zero trial trace")


def verify_zero(a,b):
    # The caller compares the input, gain panel and complete memory pairs
    # with the relocated interrupt pins. No payment call should occur.
    baseline=wallet_english.baseline
    zero_trace(a,b)
    for folder in (a,b):
        check(baseline.verify_trace((folder/"wallet.tsv").read_text(),10000,0)==12432,
              "Changed zero return")
        check((folder/"rewards.tsv").read_text().splitlines()==[
              "12412 C2CDDE FD9A5E 0D16 0009 00","12413 C2CDE2 FD9A5E 0D16 0009 00"]
              and not (folder/"digits.bin").exists(),"Unexpected zero reward call")
    returned=baseline.files_match(a,b,"return.bin",131072)
    check(returned[0xf31a:0xf320]==bytes.fromhex("102700000000"),"Changed zero balance")
    screen=baseline.compare_screen(a,b,"12440.png")
    check(r.sha(screen.tobytes())==baseline.SCREENS["none"],"Unexpected zero payment screen")
    source=(a/"source.bin").read_bytes()[0x8a00:0x9200]
    check(source==(a/"12423-vram.bin").read_bytes()[0x4800:0x5000]==
          (a/"12440-wram.bin").read_bytes()[0x8a00:0x9200]==
          (a/"12440-vram.bin").read_bytes()[0x4800:0x5000],"Changed zero panel")


def verify(root,base,image):
    return wallet_english.verify(root,base,image,relocated=True)


replay=wallet_english.replay
gallery=wallet_english.gallery


def lookup(root,base,image,*,capture=False):
    """Standalone zero-payment diagnostic for the post-battle FE:ED55 search."""
    baseline=wallet_english.baseline
    check(r.sha(base)==baseline.HAZEL,"Expected Hazel for the list probe")
    check(image[0x3e9fb2:0x3e9fb8]==bytes.fromhex("131d252f34ff"),"Changed FE list")
    prior(image)
    result={}
    for side,cart,ends in (("control",base,(0xcd,0xcd,0xc0,0xcd)),("trial",image,(0xb7,)*4)):
        folder=root/side
        if capture:
            baseline.run_case(folder,cart,"zero",script="wallet_relay.lua")
        check((folder/"sha256.txt").read_text().splitlines()==[r.sha(cart),baseline.STATE_SHA],
              "Wrong search capture or state")
        rows=[row.split() for row in (folder/"lookup.tsv").read_text().splitlines()]
        clocks=[int(row[0]) for row in rows]
        check(clocks[0:1]==[149605400] and all(x<y for x,y in zip(clocks,clocks[1:])),
              "Missing list start or non-increasing clock")
        expected=[]
        for key,end in zip((0x11,0x5e,0,5),ends):
            for pos in range(0xfe9fb2,0xfe9f01+end):
                value=cart[pos-0xc00000]
                expected.append([f"{pos:06X}",f"{value:02X}",f"{key:02X}"])
                check((value in (255,key))==(pos==0xfe9f00+end),"Unexpected search match")
        check([row[1:] for row in rows]==expected,"Unexpected FE:ED55 reads")
        result[side]=len(rows)
    zero_trace(root/"control",root/"trial")
    return result
