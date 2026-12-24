"""Pack the pilot and translated event copies into one private 4 MiB trial."""
from bisect import bisect_left
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from . import batch, cartridge, dialogue_timing, latest, regression as r, relocation
from . import return_check, selector, storage, window_batch
from .remaster import check

BUS = relocation.BUS
POOLS = (0x216000, 0x2D6000, 0x2F6000)
SIZE = 8192
BITMAP = 0x2DF000
TABLE = 0x2DFC00
CODE = 0x2DFE00
LATIN = 0x3A5C1C
INDEX = 0x2DFE78


def assemble(name="markers",count=0):
    source = Path(__file__).resolve().parents[1]/"asm"/(name+".asm")
    if name=="indexed":
        defines = dict(Origin=selector.CODE&65535,Count=count,Entries=BUS+TABLE,FirstRow=BUS+INDEX)
    else:
        defines = dict(Origin=CODE&65535, OriginBank=(BUS+CODE)&0xFF0000, Bitmap=BUS+BITMAP,
                       Pilot=BUS+cartridge.EXCHANGE_CODE, Latin=BUS+LATIN)
    flags = [arg for name,value in defines.items() for arg in ("-D",f"{name}={value}")]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\nmarkers.o\n")
        subprocess.run(["wla-65816",*flags,"-o","markers.o",source],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","markers.bin"],cwd=tmp,check=True)
        return (path/"markers.bin").read_bytes()


def index_rows(rows):
    ids = sorted(n for n,_,_ in rows)
    check(0<len(ids)<=256 and len(set(ids))==len(ids) and 0<=ids[0]<=ids[-1]<selector.COUNT,
          "Invalid indexed directory")
    return bytes(min(bisect_left(ids,n),len(ids)-1) for n in range(0,selector.COUNT,8))


def pack(events):
    """Largest first. Keep each event whole in the least occupied bank."""
    copies = {key:bytes.fromhex(event["copy"]) for key,event in events.items() if "copy" in event}
    used = [0]*len(POOLS)
    starts = {}
    for key in sorted(copies,key=lambda k:(-len(copies[k]),k)):
        index = used.index(min(used))
        starts[key] = POOLS[index]+used[index]
        used[index] += len(copies[key])
        check(0<len(copies[key]) and used[index]<=SIZE,"Event does not fit a script pool")
    return copies,starts,used


def bitmap(markers):
    data = bytearray(len(POOLS)*SIZE//8)
    for address in markers:
        pos = address-BUS-1
        index = next((i for i,a in enumerate(POOLS) if a<=pos<a+SIZE),None)
        check(index is not None,"Invalid marker address")
        byte,bit = divmod(index*SIZE+pos-POOLS[index],8)
        data[byte] |= 1<<bit
    return bytes(data)


def validate_space(db,rom,report):
    # Fixed experimental allocations only. Reject collisions with known data,
    # including the unused portion of the pilot's 128-character reservation.
    free = storage.runs(rom,storage.reserved(db,rom,report))
    for start,end in [*((p,p+SIZE) for p in POOLS),(BITMAP,0x2E0000)]:
        check(any(a<=start<end<=b for a,b in free),f"Unavailable trial region {start:06X}")


def build():
    rom,(pilot,records,pages,report) = latest.pilot()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        validate_space(db,rom,report)
        events = window_batch.scan(db,rom)["events"]
    copies,starts,used = pack(events)
    rows = [(int(k,16),int(v["start"],16)-BUS,int(v["end"],16)-BUS)
            for k,v in report["events"].items()]
    check({n for n,_,_ in rows}==batch.PILOT,"Pilot changed")
    markers = set()
    lines = []
    for key,start in starts.items():
        data = copies[key]
        end = start+len(data)
        rows.append((int(key,16),start,end))
        items = [p for p in events[key]["passages"] if "payload" in p]
        info = dict(start=f"{BUS+start:06X}",end=f"{BUS+end:06X}")
        _,found = return_check.mapping(rom,int(key,16),items,info)
        expected = set()
        for item in items:
            pos = item["relative"]
            payload = bytes.fromhex(item["payload"])
            check(data[pos:pos+len(payload)]==payload,"Misplaced passage")
            lines.append(item["line"])
            for i in return_check.dispatches(payload):
                if 0x50<=payload[i]<0x60:
                    expected.add(BUS+start+pos+i+1)
        check(expected==found and expected.isdisjoint(markers),"Wrong block addresses")
        markers.update(found)
    check(len(copies)==48 and len(lines)==98,"Changed dialogue batch")
    width,mask = cartridge.FINAL_WIDTHS,cartridge.TRIAL_MASKS
    prefix = len(batch.PILOT_FONT)
    check(len(batch.FONT)<=cartridge.FONT_SLOTS and pilot[width:width+prefix]==batch.WIDTHS[:prefix]
          and pilot[mask:mask+prefix*64]==batch.MASKS[:prefix*64],"Pilot glyphs changed")
    check(pilot[cartridge.HOOK:cartridge.HOOK+5]==bytes.fromhex("5C 10 5B FA EA")
          and pilot[LATIN:LATIN+11]==bytes.fromhex("A9 00 00 38 E5 8D 85 93 A2 3E 00"),
          "Pilot compositor moved")
    dispatch = assemble()
    directory = selector.encode(rows)
    bits = bitmap(markers)
    index = index_rows(rows)
    lookup = assemble("indexed",len(rows))
    check(len(lookup)<=84 and INDEX+len(index)+1<=0x2E0000,"Indexed lookup exceeds reserved space")
    check(BITMAP+len(bits)==TABLE and TABLE+len(directory)<=CODE and CODE+len(dispatch)<=INDEX,
          "Dialogue tables overlap")
    replace = {selector.CODE,selector.TABLE,width,mask,cartridge.HOOK,relocation.HEADER}
    edits = []
    for span in report["spans"]:
        pos = int(span["offset"],16)
        if pos not in replace:
            edits.append((pos,pilot[pos:pos+span["size"]]))
    edits.extend((start,copies[key]) for key,start in starts.items())
    edits.extend([(width,batch.WIDTHS),(mask,batch.MASKS),(selector.CODE,lookup),(INDEX,index),
                  (TABLE,directory),(BITMAP,bits),(CODE,dispatch),
                  (cartridge.HOOK,b"\x5c"+(CODE+BUS).to_bytes(3,"little")+b"\xea")])
    image,audit = relocation.apply(rom,edits,int(report["events"]["401"]["end"],16)-BUS)
    for key in ("start","end","event"):
        del audit[key]
    audit.update(directory=selector.verify(rom,image,rows,table=TABLE),pilot=report["sha256"],
                 events={f"{n:03X}":dict(start=f"{a+BUS:06X}",end=f"{b+BUS:06X}",size=b-a)
                         for n,a,b in sorted(rows)},scripts=sum(used),passages=len(lines),
                 used=used,index=len(index),lookup=len(lookup),markers=len(markers),bitmap=len(bits),dispatch=len(dispatch),glyphs=len(batch.FONT))
    audit["by_bank"] = dialogue_timing.validate_markers(events,starts,POOLS,image[BITMAP:TABLE])
    check(latest.apply(rom,latest.ips(image,audit["spans"]))==image,"Trial IPS differs")
    return rom,image,audit,events,rows,markers


if __name__=="__main__":
    result = build()[2]
    (r.WORK/"multibank.json").write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k not in ("spans","events","banks")})
