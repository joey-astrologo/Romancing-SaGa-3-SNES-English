"""Apply the private 145-entry pager after Elm and the keyboard guards."""
from . import help_atlas as atlas, regression as r, rowan_expansion as rx
from .remaster import check

PARENT="830260dbfec62a83cfc26af4f2321ee5d34373416f25b6740bd937dcef784626"
TRIAL="b196431fccdc5487966a217a259ae68a5c9bc82e7347479d9f752287d11243dc"

ELM="9b7f63453fe1b4bc30a4f31257b3d6e92a2225adb48e88fc674594ce2cd7029e"
NAMED="18710e64c277978aadab559babfb68c62062825fa2a43936589692f653c7e032"
INTERMEDIATE={PARENT:TRIAL,ELM:NAMED}


def edits(image,rowan):
    """Return checked physical writes only. Both checksum headers are separate."""
    check(len(image)==0x800000 and r.sha(image) in INTERMEDIATE and r.sha(rowan)==rx.PARENT,
          "Expected Juniper tavern, centered Elm, Delete and roster Back, plus the original Rowan")
    chunks=[]
    for p,n in ((0x52993,12),(0x53ae0,30),(0x54080,0x300),(0x55600,0x200),
                (0x5d848,256),(0x5dd2f,256),(0x5f3c0,0x130),(0x3e94c3,256)):
        check(image[p:p+n]==rowan[p:p+n],"Menu reader changed")
    for p,before,after in atlas.HOOKS:
        old,new=bytes.fromhex(before),bytes.fromhex(after)
        check(len(old)==len(new) and image[p:p+len(old)]==old,"Unexpected hook target")
        chunks.append((p,new))
    for p,data in atlas.parts(rowan):
        check(image[p:p+len(data)]==rowan[p-0x400000:p-0x400000+len(data)],"Expansion mirror used")
        chunks.append((p,bytes(data)))
    chunks.sort()
    check(all(p+len(blob)<=q for (p,blob),(q,_) in zip(chunks,chunks[1:])),"Overlapping edits")
    return chunks


def _layout(image,rowan):
    """Intermediate only. The caller must also restore the native HDMA height."""
    out=bytearray(image)
    for p,blob in edits(image,rowan):
        out[p:p+len(blob)]=blob
    total=sum(out)&65535
    for p in (0xffdc,0x40ffdc):
        out[p:p+4]=(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little")
    check(r.sha(out)==INTERMEDIATE[r.sha(image)] and sum(out)&65535==total,"Unexpected merged pager")
    return bytes(out)


def pair(parent,*,names=False):
    from . import camp_elm,creation_back,creation_delete,juniper_tavern
    image=juniper_tavern.expanded(parent)
    image=camp_elm.build(image,center=True)
    image=creation_back.apply(creation_delete.apply(image))
    if names:
        from . import juniper_names
        image=juniper_names.install(image,align=True)
    return image,attach(image,parent[1])


def attach(image,rowan):
    """Merge the two-line descriptions and the HDMA restoration together."""
    from . import help_modes
    return help_modes.apply(_layout(image,rowan),rowan)
