"""Execute whole events from ExHiROM bank 42 in a disposable Harbor cartridge."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import struct

from . import camp_next, directory_trial as directory, harbor_build, linked_check
from . import multibank as mb, multibank_check as mc, name_entry, regression as r, selector
from .remaster import check

PARENT = "3790d338298169efe60f4b69c4b82a572440996f9a21f5048aef8703d1fa2c32"
EVENTS = (0x84C,0x510)
ROUTES = ("deep84C","follow510")
BANK = 0x420000
BITMAP = 0x414000
CODE = 0x415800
HOOK = mb.CODE+14


def relocate(trial,*,expected=PARENT,selected=EVENTS):
    image,report,events,rows,markers = trial[1:]
    check(r.sha(image)==report["sha256"]==expected,"Expected final Harbor" if expected==PARENT else "Unexpected expansion source")
    cart = bytearray(directory.expand(trial))
    check(cart[HOOK:HOOK+4]==bytes.fromhex("5c105bfa") and
          cart[mb.CODE+76:mb.CODE+80]==bytes.fromhex("48c220a5"),"Changed marker reader")
    code = name_entry.assemble("event_bank")
    check(len(code)<=128,"Overflowed experimental code")
    cart[CODE:CODE+len(code)] = code
    cart[HOOK:HOOK+4] = bytes([0x5c])+CODE.to_bytes(3,"little")
    spans = {}
    for i,(number,a,b) in enumerate(sorted(rows)):
        if number not in selected:
            continue
        check(0x216000<=a<b<=0x218000 and bytes.fromhex(events[f"{number:03X}"]["copy"])==image[a:b],
              "Invalid event source")
        dest = BANK+(a&65535)
        cart[dest:dest+b-a] = image[a:b]
        cart[a:b] = b"\xff"*(b-a)
        entry = directory.TABLE+i*selector.ROW.size
        check(cart[entry:entry+7]==selector.encode([(number,a,b)]),"Wrong original directory row")
        cart[entry+4] = BANK>>16
        spans[number] = (a+mb.BUS,b+mb.BUS)
    check(set(spans)==set(selected),"Missing trial events")
    moving = {p for p in markers if any(lo<p<=hi for lo,hi in spans.values())}
    mapped = bytearray(4096)
    for p in moving:
        offset,bit = divmod((p-1)&65535,8)
        mapped[offset] |= 1<<bit
    cart[BITMAP:BITMAP+len(mapped)] = mapped
    normal,extra = camp_next.bitmaps(markers-moving)
    check(cart[camp_next.BITMAP:camp_next.BITMAP+512]==extra,"Unexpected overflow change")
    cart[mb.BITMAP:mb.TABLE] = normal
    checksum = sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Changed expansion checksum")
    return bytes(cart),spans,moving


def replay(root,trial):
    capture(root,trial,relocate(trial)[0])


def capture(root,trial,cart,*,direct=False,routes=ROUTES):
    root = root.resolve()
    root.mkdir()
    def run(core):
        folder = root/core
        folder.mkdir()
        r.launch_core(folder,cart,core,r.fills()["FF"],"field-julian")
        (folder/"sha256.txt").write_text(r.sha(cart))
        directory.save(root,cart,core)
    def scene(route):
        linked_check.replay(root,route,cart,**dict(mc.routes(trial[2]))[route])
        (root/route/"sha256.txt").write_text(r.sha(cart))
    with ThreadPoolExecutor(4) as pool:
        tasks = [pool.submit(scene,key) for key in routes]+[pool.submit(run,c) for c in r.LIBRETRO]
        directory.sweep(root,cart,trial[4],direct=direct)
        mc.marker_probe(root/"markers",cart,None,expanded=True)
        for task in tasks:
            task.result()


def move_cursor(pos,spans):
    if any(lo<=pos<hi for lo,hi in spans.values()):
        return BANK+(pos&65535)
    return pos


def compare_scene(old,new,spans,moving,*,limits=None):
    """Translate only the program counter and saved caller fields in the control."""
    logs = {}
    for kind,columns in (("calls",(3,6)),("windows",(3,)),("stock",(1,)),("slots",(2,)),("trace",())):
        name = kind+".tsv"
        expected = [line.split() for line in (old/name).read_text().splitlines()]
        for row in expected:
            for i in columns:
                address = int(row[i],16)
                # Pop and done can report the exclusive end. Use the
                # corresponding limit to distinguish an adjacent event.
                if kind=="calls" and any(address==end and int(row[i+1],16)==end&65535
                                         for _,end in spans.values()):
                    address = BANK+(address&65535)
                row[i] = f"{move_cursor(address,spans):06X}"
            if kind=="trace" and row[1]=="event" and int(row[2],16) in spans:
                check(row[3]=="E1","Unexpected control bank")
                row[3] = "42"
        actual = [line.split() for line in (new/name).read_text().splitlines()]
        check(expected==actual,"Changed "+kind+" trace in "+new.name)
        logs[kind] = actual
    last,pages = (limits or {"deep84C":(18500,58),"follow510":(13854,22)})[new.name]
    check(logs["trace"][-1]==[str(last),"done","7"],"Missing end of replay")
    if new.name=="follow510":
        returns = [(int(row[0]),row[6]) for row in logs["calls"] if row[1]=="pop" and row[5]=="01"]
        check(returns==[(7863,"426CF0"),(12761,"426D03"),
                        (13316,"426D59"),(13402,"426D88")],"Changed nested return")
    files = {f.name for f in old.glob("page*.bin")}
    check(files=={f.name for f in new.glob("page*.bin")} and
          len(files)==pages,"Missing window dumps")
    for file in files:
        check((old/file).read_bytes()==(new/file).read_bytes(),"Changed dialogue tiles in "+file)
    seen = {int(row[3],16) for row in logs["windows"] if row[2]=="glyph"}
    return dict(calls=len(logs["calls"]),windows=len(logs["windows"]),pages=len(files),
                markers=len(seen & moving)),seen & moving


def verify(root,trial,reference):
    return compare(root,trial,reference,*relocate(trial))


def compare(root,trial,reference,cart,spans,moving,*,version="harbor",expected=PARENT,limits=None):
    routes = limits or ROUTES
    digest = r.sha(cart)
    check((reference/"test.sfc").read_bytes()==trial[1] and
          r.sha(trial[1])==expected,"Wrong expansion reference")
    if expected==PARENT:
        check(json.loads((reference/"results.json").read_text())["sha256"]==expected,
              "Wrong Harbor recordings")
    for name in (*routes,"selector",*r.LIBRETRO):
        check((root/name/"sha256.txt").read_text()==digest,"Wrong expanded cartridge in "+name)
    # The row ends and low words stay fixed. Validate changed banks before
    # using the ordinary verifier to check the rest of all 3072 destinations.
    lookups = (root/"selector/lookups.tsv").read_text().splitlines()
    for n,(lo,hi) in spans.items():
        row = lookups[n].split()
        check(row[:4]==[f"{n:03X}","42",f"{lo&65535:04X}",f"{hi&65535:04X}"],"Wrong expanded location")
        row[1] = "E1"
        lookups[n] = " ".join(row)
    selector_report = mc.selector_probe.verify(trial[0],trial[4],"\n".join(lookups))
    moved = {move_cursor(pos,spans) for pos in moving}
    bitmap = bytes(49 if BANK+i+1 in moved else 48 for i in range(32768))
    kept = trial[5]-moving
    original = bytes(49 if 0xE16001+i in kept else 48 for i in range(8192))
    check((root/"markers/routes.bin").read_bytes()==bitmap+b"0"*32768+original+b"00",
          "Changed bank 42 marker routing")
    visits = set()
    scenes = {}
    for key in routes:
        scenes[key],seen = compare_scene(reference/"matrix"/key,root/key,spans,moved,limits=limits)
        visits.update(seen)
    check(visits==moved,"Incomplete English marker coverage")
    screenshots = 0
    for core in r.LIBRETRO:
        for name,ref in ((core,reference/"matrix"/(core+"-multibank-field-julian")),
                         (core+"-save",reference/"saves"/(core+"-save-"+version)),
                         (core+"-load",reference/"saves"/f"{core}-load-{core}-{version}-{version}")):
            folder = root/name
            if name!=core:
                check((folder/"image.sha256").read_text()==digest,"Wrong expanded save build")
                for file in ("initial.srm","final.srm"):
                    check((folder/file).read_bytes()==(ref/file).read_bytes(),"Changed SRAM on "+name)
            game = json.loads((ref/"core.json").read_text())
            if name==core:
                for state in game["state"].values():
                    pc = int(state["pc"],16)
                    check(spans[0x84C][0]<=pc<spans[0x84C][1],"Control left the tavern script")
                    state["pc"] = f"{move_cursor(pc,spans):06X}"
            check(game==json.loads((folder/"core.json").read_text()),"Changed core state on "+name)
            for shot in game["captures"].values():
                file = shot+".png"
                check((ref/file).read_bytes()==(folder/file).read_bytes(),"Changed screen "+name+"/"+file)
                screenshots += 1
    check(screenshots==57,"Incomplete expanded screens")
    return dict(sha256=digest,events=len(spans),bytes=sum(b-a for a,b in spans.values()),
                markers=len(visits),cursors=73730,scenes=scenes,selector=selector_report,screens=screenshots)


def main():
    import argparse
    import tempfile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,default=r.WORK/"harbor3")
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    trial = harbor_build.build()
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="bank-"))/"expanded"
    if not args.recheck:
        replay(root,trial)
    report = verify(root,trial,args.reference)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    print(root,report)


if __name__=="__main__":
    main()
