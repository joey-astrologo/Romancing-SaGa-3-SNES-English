"""Two complete script pools in a disposable ExHiROM cartridge."""
import json
import struct

from . import camp_next, directory_trial, event_bank, event_direct
from . import maple_expansion, multibank as mb, multibank_check as mc
from . import regression as r, selector, selector_probe, willow_expansion
from .remaster import check

SOURCE=0x2F6000
DEST=0x436000
COMPARE=mb.CODE+11
EVENTS=(0xB59,0x54E,0x057,0x4AB,0x9FF,0xA22,0x853,0x637,
        0x859,0xAF5,0x561,0x8F1,0x0E7,0x6E7,0x4A0,0x5F4)
EXTRA={
    "extraB59":(11300,8),"follow54E":(13494,29),"follow057":(10074,8),
    "extra4AB":(12688,17),"extra9FF":(11300,13),"passagesA22":(8274,3),
    "passages853":(9354,8),"follow636":(14940,21),"passages859":(11874,21),
    "passagesAF5":(8369,0),"extra561":(11300,8),"extra8F1":(11300,5),
    "extra0E7":(11300,6),"passages6E7":(8274,3),"extra4A0":(11300,4),"follow5F4":(8814,1),
}
LIMITS={**maple_expansion.LIMITS,**EXTRA}


def relocate(trial,expected,*,overflow=False):
    """Preserve low words so embedded branches and return limits stay valid."""
    image,spans,moving=willow_expansion.relocate(trial,expected)
    cart=bytearray(image)
    check(cart[COMPARE-1:COMPARE+3]==bytes.fromhex("c9 ef f0 12"),"Wrong marker dispatch")
    check(cart[DEST:DEST+mb.SIZE]==image[0x36000:0x38000],"Destination in use")
    if overflow:
        from . import spruce_expansion
        spruce_expansion.split_dispatch(cart,trial)
    else:
        check(cart[camp_next.BITMAP+320:camp_next.BITMAP+512]==bytes(192),"EF overflow in use")
    markers={p for p in trial[5] if SOURCE+mb.BUS<p<=SOURCE+mb.BUS+mb.SIZE}
    check(cart[mb.BITMAP+2048:mb.TABLE]==mb.bitmap(markers)[2048:],"Wrong EF bitmap")
    # Reuse the existing third bitmap page and its exact instruction path.
    cart[COMPARE]=DEST>>16
    events=EVENTS
    if trial[2].get("hazel")==61239:
        # The last EF script now lives in overflow and uses the EF-only bitmap.
        check(overflow and (0x5F4,0x2f892c,0x2f899e) in trial[4] and
              cart[0x2f892c:0x2f899e]==bytes.fromhex(trial[3]["5F4"]["copy"]),
              "Changed 5F4 overflow script")
        events=EVENTS[:-1]
    for n,a,b in trial[4]:
        if n not in events:
            continue
        check(SOURCE<=a<b<=SOURCE+mb.SIZE and
              cart[a:b]==bytes.fromhex(trial[3][f"{n:03X}"]["copy"]),"Unexpected EF event")
        entry=directory_trial.TABLE+n*event_direct.SLOT.size
        check(event_direct.SLOT.unpack_from(cart,entry)==(a&65535,0xEF,b&65535),"Wrong EF lookup")
        cart[entry+2]=DEST>>16
        dest=DEST+a-SOURCE
        cart[dest:dest+b-a]=cart[a:b]
        cart[a:b]=b"\xff"*(b-a)
        spans[n]=(a+mb.BUS,b+mb.BUS)
    check(set(spans)==set(events+maple_expansion.EVENTS) and
          cart[SOURCE:SOURCE+mb.SIZE]==b"\xff"*mb.SIZE,"Incomplete EF migration")
    check(all(any(lo<p<=hi for lo,hi in spans.values()) for p in markers),"Orphan EF marker")
    moving.update(markers)
    total=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total,"Wrong expanded checksum")
    return bytes(cart),spans,moving


def capture(root,trial,expected):
    cart,_,_=relocate(trial,expected)
    check(set(LIMITS)<=dict(mc.routes(trial[2])).keys(),"Missing expansion routes")
    event_bank.capture(root,trial,cart,direct=True,routes=LIMITS)
    stress=root/"stress"
    stress.mkdir()
    rows=event_direct.stress_rows()
    directory_trial.sweep(stress,event_direct.install(cart,rows,{},align=True),rows,direct=True)
    marker_probe(root/"markers43",cart)


def marker_probe(folder,cart):
    """Boot a disposable image at the same native-mode loop as mc.marker_probe."""
    import os
    from pathlib import Path
    import subprocess
    import tempfile
    from . import cartridge

    folder=folder.resolve()
    folder.mkdir()
    image=bytearray(cart)
    for reset in (0xFF00,0x40FF00):
        image[reset:reset+4]=bytes.fromhex("5c 00 1c c0")
    init=bytes.fromhex("78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A2 5A A5 A0 A5 5A 4C 20 1C")
    image[0x1C00:0x1C00+len(init)]=init
    image[0x1C20:0x1C26]=bytes.fromhex("E2 20 5C F7 1F FF")
    for pos in (mb.LATIN,cartridge.EXCHANGE_CODE):
        image[pos:pos+4]=bytes.fromhex("5C 20 1C C0")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"markers.sfc"
        target.write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=90",target,r.TEST/"birch-markers.lua"],
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)),cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=105)
        check(target.read_bytes()==image,"Marker fixture changed")
    (folder/"sha256.txt").write_text(r.sha(cart))


def address(pc):
    """Translate only the bank of a PC in either relocated script pool."""
    for old,new in ((0xE16000,0x426000),(0xEF6000,0x436000)):
        if old<=pc<old+mb.SIZE:
            return new+(pc-old)
    return pc


def compare_scene(old,new,spans,moving):
    moved={address(pos) for pos in moving}
    if new.name in maple_expansion.LIMITS:
        first={n:spans[n] for n in maple_expansion.EVENTS}
        return event_bank.compare_scene(old,new,first,moved,limits=maple_expansion.LIMITS)
    # Extra routes have no moved E1 destinations. Robin's first script
    # stays at E1:AA00, then the native interpreter loads 637 from bank 43.
    logs={}
    for kind,columns in (("calls",(3,6)),("windows",(3,)),("stock",(1,)),("slots",(2,)),("trace",())):
        expected=[line.split() for line in (old/(kind+".tsv")).read_text().splitlines()]
        for row in expected:
            for column in columns:
                row[column]=f"{address(int(row[column],16)):06X}"
            if kind=="trace" and row[1]=="event" and int(row[2],16) in spans:
                lo,hi=spans[int(row[2],16)]
                check(row[3:]==[f"{lo>>16:02X}",f"{lo&65535:04X}",f"{hi&65535:04X}"],
                      "Wrong control event in "+new.name)
                row[3]=f"{address(lo)>>16:02X}"
        actual=[line.split() for line in (new/(kind+".tsv")).read_text().splitlines()]
        check(expected==actual,"Changed "+kind+" in "+new.name)
        logs[kind]=actual
    last,pages=EXTRA[new.name]
    check(logs["trace"][-1]==[str(last),"done","7"],"Incomplete replay "+new.name)
    files={p.name for p in old.glob("page*.bin")}
    check(len(files)==pages and files=={p.name for p in new.glob("page*.bin")},"Missing pages")
    for name in files:
        check((old/name).read_bytes()==(new/name).read_bytes(),"Changed page in "+new.name)
    if new.name=="passagesAF5":
        for folder in (old,new):
            check({p.name for p in folder.glob("cue*.png")}==
                  {"cue7988.png","cue8158.png","cue8314.png"},"Wrong AF5 capture timing")
    seen={int(row[3],16) for row in logs["windows"] if row[2]=="glyph"} & moved
    return dict(calls=len(logs["calls"]),windows=len(logs["windows"]),pages=pages,markers=len(seen)),seen


def verify_directory(root,trial,cart,spans):
    lookups=(root/"selector/lookups.tsv").read_text().splitlines()
    check(len(lookups)==selector.COUNT,"Missing direct slots")
    for n,(lo,hi) in spans.items():
        row=lookups[n].split()
        check(row==[f"{n:03X}",f"{address(lo)>>16:02X}",f"{lo&65535:04X}",f"{hi&65535:04X}","1"],
              "Wrong expanded destination")
        row[1]=f"{lo>>16:02X}"
        lookups[n]=" ".join(row)
    report=selector_probe.verify(trial[0],trial[4],"\n".join(lookups))
    folder=root/"stress/selector"
    rows=event_direct.stress_rows()
    check((folder/"sha256.txt").read_text()==r.sha(event_direct.install(cart,rows,{},align=True)),
          "Wrong synthetic selector cartridge")
    full=selector_probe.verify(trial[0],rows,(folder/"lookups.tsv").read_text())
    check(full["hits"]==selector.COUNT and full["max_probes"]==report["max_probes"]==1,
          "Expected one probe per slot")
    return report,full


def verify_markers(root,moved):
    # Exhaust bank 42's lower half and all of bank 43, then verify mode
    # exclusions and the original 8 KiB script regions in both old banks.
    first=bytes(49 if 0x420001+i in moved else 48 for i in range(32768))+b"0"*(32768+8192+2)
    second=bytes(49 if 0x430000+i in moved else 48 for i in range(65536))+b"0"*16384
    check((root/"markers/routes.bin").read_bytes()==first and
          (root/"markers43/routes.bin").read_bytes()==second,"Wrong marker routing")
    check(first.count(b"1")+second.count(b"1")==len(moved),"Marker outside tested ranges")
    return len(first)+len(second)


def compare_cores(root,reference,digest,version,spans):
    screens=0
    for core in r.LIBRETRO:
        for phase,key in (("field",core),("save",core+"-save"),("load",core+"-load")):
            folder=root/key
            if phase=="field":
                ref=reference/"matrix"/(core+"-multibank-field-julian")
            else:
                target=version if phase=="save" else f"{core}-{version}-{version}"
                ref=reference/"saves"/f"{core}-{phase}-{target}"
                check((folder/"image.sha256").read_text()==digest,"Wrong expanded save image")
                for file in ("initial.srm","final.srm"):
                    check((folder/file).read_bytes()==(ref/file).read_bytes(),"Changed SRAM")
            expected=json.loads((ref/"core.json").read_text())
            if phase=="field":
                lo,hi=spans[0x84C]
                for state in expected["state"].values():
                    pc=int(state["pc"],16)
                    check(lo<=pc<hi,"Expected the tavern script")
                    state["pc"]=f"{address(pc):06X}"
            check(expected==json.loads((folder/"core.json").read_text()),"Changed core state "+key)
            for shot in expected["captures"].values():
                name=shot+".png"
                check((ref/name).read_bytes()==(folder/name).read_bytes(),"Changed "+key+" "+name)
                screens+=1
    check(screens==57,"Incomplete expanded screens")
    return screens


def verify(root,trial,reference,expected,version):
    cart,spans,moving=relocate(trial,expected)
    digest=r.sha(cart)
    check((reference/"test.sfc").read_bytes()==trial[1],"Wrong expansion reference")
    for name in (*LIMITS,"selector","markers43",*r.LIBRETRO):
        check((root/name/"sha256.txt").read_text()==digest,"Wrong expansion image in "+name)
    real,full=verify_directory(root,trial,cart,spans)
    moved={address(pos) for pos in moving}
    cursors=verify_markers(root,moved)
    visits=set()
    scenes={}
    for key in LIMITS:
        scenes[key],seen=compare_scene(reference/"matrix"/key,root/key,spans,moving)
        visits.update(seen)
    check(visits==moved and len(visits)==len(moving),"Incomplete marker coverage")
    screens=compare_cores(root,reference,digest,version,spans)
    return dict(sha256=digest,events=len(spans),bytes=sum(b-a for a,b in spans.values()),
                markers=len(visits),cursors=cursors,scenes=scenes,selector=real,full=full,screens=screens)
