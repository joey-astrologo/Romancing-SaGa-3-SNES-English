"""Require a known FC read and protect the new Skills storage in room 4C0."""
from . import linked_check, regression as r, storage, tech_heading, tech_next
from .remaster import check


def ranges(parent):
    spans = [storage.ROOM_4C0]
    for module in (tech_heading,tech_next):
        spans.extend((pos,pos+len(data)) for pos,data in module.edits(parent))
    return sorted(spans)


def replay(root,parent,image,*,regions=None):
    linked_check.replay(root,"watch4C0",image,return_event=0x4c0,fixture="passages",
                        last=10074,watch_ranges=regions or ranges(parent))
    (root/"watch4C0/sha256.txt").write_text(r.sha(image))


def verify(root,parent,image,*,regions=None,masked_reads=()):
    folder = root/"watch4C0"
    check((folder/"sha256.txt").read_text()==r.sha(image),"Wrong watched cartridge")
    watched = [tuple(int(v,16) for v in line.split()) for line in (folder/"ranges.tsv").read_text().splitlines()]
    check(watched==(regions or ranges(parent)),"Changed watched allocations")
    a,b = storage.ROOM_4C0
    check(parent[a:b]==image[a:b]==b"\xff"*(b-a),"Changed room data")
    hits = [(int(frame),int(address,16)) for frame,address in
            (line.split() for line in (folder/"access.tsv").read_text().splitlines())]
    expected = [(9385,0xfcf279)]
    if regions is not None:
        # Vale expanded the watch to include all prior graphics. The first
        # boot transfer crosses a frame boundary. A later one reads 32 bytes.
        for start,end in storage.STARTUP:
            check(image[start:end]==b"\xff"*(end-start),"Changed startup data")
        expected = ([(30 if p<0xc666fd else 31,p) for p in range(0xc666c0,0xc668ef)]
                    +list(masked_reads)
                    +[(771,p) for p in range(0xfdf060,0xfdf080)]+expected)
    check(hits==expected,"Missing room read or unexpected menu access")
    for name in ("trace.tsv","windows.tsv","calls.tsv","page9.bin"):
        check((folder/name).read_bytes()==(root/"matrix/passages4C0"/name).read_bytes(),"Changed watched "+name)
    result = dict(protected=b-a,accesses=len(hits),distinct=len({addr for _,addr in hits}),menu_regions=len(watched)-1)
    if regions is not None:
        result.update(startup_reserved=sum(end-start for start,end in storage.STARTUP),
                      startup_reads=len(hits)-1-len(masked_reads))
        if masked_reads:
            result["discarded_high_bytes"] = len(masked_reads)
    return result
