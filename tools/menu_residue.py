"""Identify still-intact equipment graphics as each 640-byte menu row replaces them."""
from . import digits_hazel, status_panel
from .remaster import check


def alder_to_hazel(base,trial,actor):
    old=b"".join(status_panel.tiles(t,n) for _,_,n,t in status_panel.FIELDS)
    new=digits_hazel.tiles(trial,(10,10))+packed_labels()
    return old[:1280],new[:1280]


def packed_labels():
    data=bytearray()
    seen=set()
    for index,(_,_,count,label) in enumerate(status_panel.FIELDS):
        cells=status_panel.tiles(label,count)
        for start in range(0,len(cells),64):
            tile=cells[start:start+64]
            if index<3 or tile not in seen:
                data.extend(tile)
                seen.add(tile)
    check(len(data)==1984,"Changed packed labels")
    return bytes(data)


def hazel_to_rowan(base,trial,actor):
    from . import digits_rowan, rowan_crowns
    tech={"Khalid":26,"Thomas":11}[actor]
    _,old=alder_to_hazel(base,base,actor)
    labels=packed_labels()
    check(labels[448:512]==labels[640:704]==bytes(64),"Unexpected blank equipment cell")
    if rowan_crowns.active(trial):
        check(labels[704:960]==rowan_crowns.labels(rowan_crowns.OLD),"Unexpected prior equipment words")
        labels=labels[:704]+rowan_crowns.labels()+labels[960:]
    new=digits_hazel.tiles(trial,(10,10))+digits_rowan.tiles(trial,(tech,tech))+labels[:640]+labels[704:]
    return old,new[:1280]


def suffixes(rows,calls):
    """Only the first three name draws per page can still contain the old panel."""
    out={}
    for i,line in enumerate(rows):
        if line.split()[0] not in ("page","school"):
            continue
        first=int(rows[i+2].split()[1])
        check([c[:2] for c in calls[first-1:first+2]]==[(0,10),(640,10),(1280,10)],
              "Changed menu page initialization")
        for j in range(3):
            check(rows[i+2+2*j]==f"C5D7A6 {first+j}","Changed list draw order")
            out[f"{first+j}-before.bin"]=max(640,640*j)
            if j<2:
                out[f"{first+j}-after.bin"]=640*(j+1)
    check(out,"Missing menu pages")
    return out


def compare(before,after,start,panels,name):
    old,new=panels
    check(len(before)==len(after)==1920 and len(old)==len(new)==1280 and start in (640,1280)
          and before[:start]==after[:start] and before[start:]==old[start-640:]
          and after[start:]==new[start-640:],"Changed equipment or menu staging in "+name)
