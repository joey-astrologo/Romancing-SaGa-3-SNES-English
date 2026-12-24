"""Free a complete MP selector slot inside previously allocated skill artwork."""
from . import latest, relocation, rowan_columns, rowan_expansion, roster, regression as r
from .remaster import check

CODE=0x01d108
SIZE=320
POOLS=((CODE,54,SIZE),(0x18ebbc,38,0),(0x18f17a,45,0),(0x27fde0,38,0),(0x29fd84,45,0))


def build(row):
    rom,image,report=row[:3]
    check(r.sha(image)==report["sha256"]==rowan_expansion.PARENT,"Expected Rowan")
    spans={int(d["offset"],16):d["size"] for d in report["spans"]}
    check(all(spans[p]==n*14 for p,n,_ in POOLS),"Wrong column pool")
    packed=rowan_columns.pack(image,POOLS)
    changes=[(p,packed[p:p+n]) for p,n in sorted(spans.items()) if packed[p:p+n]!=image[p:p+n]]
    trial=roster.combine(row,changes,lineage="juniper_columns_parent",
                         replacements={p:r.sha(image[p:p+len(b)]) for p,b in changes})
    check(trial[1][CODE:CODE+SIZE]==b"\xff"*SIZE,"Occupied MP space")
    check(rom[CODE:CODE+SIZE]==trial[1][CODE:CODE+SIZE],"Not native padding")
    # Retire exactly the blank prefix so later changes own a separate span.
    ledger=trial[2]
    end=int(ledger["events"]["401"]["end"],16)-relocation.BUS
    planned=[]
    for span in ledger["spans"]:
        p=int(span["offset"],16)
        if p!=relocation.HEADER:
            start=p+SIZE if p==CODE else p
            planned.append((start,trial[1][start:p+span["size"]]))
    delta=relocation.audit_spans(rom,trial[1],planned,end)
    check(delta["sha256"]==ledger["sha256"] and
          delta["changed_bytes"]==ledger["changed_bytes"],"Skill packing drift")
    ledger["spans"]=delta["spans"]
    ips=latest.ips(trial[1],ledger["spans"])
    check(latest.apply(rom,ips)==trial[1],"Packing IPS mismatch")
    ledger["ips"]=r.sha(ips)
    return trial
