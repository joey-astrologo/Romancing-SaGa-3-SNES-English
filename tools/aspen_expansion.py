"""Separate ExHiROM trial of all three primary event pools. Birch is the default layout."""
import argparse
from dataclasses import dataclass
import json
import os
import struct
import subprocess
import tempfile
from pathlib import Path

from . import birch_expansion as base, camp_guard, camp_next, camp_willow, directory_trial, event_bank
from . import cartridge, event_direct, multibank as mb, multibank_check as mc, regression as r
from . import name_entry, selector
from .remaster import check

PARENT="256dba80616d44a6b465fab1bed3f142adfc8940486c33a375714dbcb8834a63"
SOURCE=0x2D5C00
DEST=0x445C00
CODE,MASKS=0x450000,0x450100
GUARDS=(0x215850,0x215960,0x215E00,0x2D94C0,0x2D97C0,0x2D9A00,0x2D9B40,
        0x2D9B80,0x2DC3C0,0x2DC580,0x2DC700,0x2F3880,0x2FC5D0)
EXTRA={
    "deep852":(16500,35),"extra4AC":(13964,26),"passages5B8":(12954,10),
    "passages840":(3500,0),"follow554":(9534,10),"passages85A":(9894,11),
    "later531":(9260,7),"passages722":(8994,7),"follow6E6":(9714,2),
    "extra487":(11300,16),"deep49F":(9400,4),"extra75D":(11300,6),
    "followA16":(10022,2),"later4B5":(9260,3),"passages00E":(8044,1),
}
EVENTS=tuple(int(key[-3:],16) for key in EXTRA)
LIMITS={**EXTRA,**base.LIMITS}
REGIONS={
    "directory":(0x410000,15360),"markers":(0x414000,4096),"dispatcher":(0x415800,65),
    "E1":(0x426000,8037),"EF":(0x436000,8011),"ED":(0x445FBF,8244),
    "reader":(CODE,109),"graphics":(MASKS,192),
}


@dataclass(frozen=True)
class Layout:
    parent: str = PARENT
    version: str = "birch"
    growth: int = 0
    align_miss: bool = False
    markers: int = 1536
    overflow: bool = False
    guard: str = "7c0452c7c3e51b62f0f835f58858cbdd97b9452880e9c7fab9d84fdc1b2a365e"

    @property
    def assets(self):
        return "assets" if self.version=="birch" else "assets-"+self.version

    @property
    def regions(self):
        regions={**REGIONS,"EF":(0x436000,8011+self.growth)}
        if self.overflow:
            regions.update(reader=(CODE,200),dispatcher=(event_bank.CODE,102))
        return regions


def check_layout(parent,cart,layout=Layout()):
    """Reject stray writes to mirrors, the duplicate header or the EF extension."""
    check(len(parent)==0x400000 and len(cart)==0x800000,"Unexpected image size")
    expected=bytearray(parent)
    expected[0xFFD5]=0x35
    expected[0xFFD7]=13
    expected[0xFFDC:0xFFE0]=cart[0xFFDC:0xFFE0]
    last=0x410000
    for pos,size in sorted(layout.regions.values()):
        check(pos>=last and (pos&65535)+size<=0x8000,"Overlapping or mirrored area")
        start=pos-0x400000
        expected[start:start+size]=cart[pos:pos+size]
        last=pos+size
    check(cart[0x400000:]==expected,"Unplanned changes in expansion mirrors")
    check(cart[0x2F8800:0x2F8E00]==parent[0x2F8800:0x2F8E00] and
          cart[0x215B40:0x215C00]==(parent[0x215B40:0x215C00] if layout.overflow else bytes(192)),
          "EF overflow would alias bank 43")
    if layout.overflow:
        from . import spruce_expansion
        spruce_expansion.check_dispatch(cart)


def move_guard(cart,layout=Layout(),trial=None):
    """Move the real nested-name routine and three 16-pixel graphics blocks."""
    a,b=camp_guard.CODE,camp_guard.MASKS
    code=cart[a:a+(189 if layout.overflow else 109)]
    masks=cart[b:b+192]
    check(cart[camp_guard.HOOK:camp_guard.HOOK+4]==bytes.fromhex("5c 80 ce ed") and
          r.sha(cart[a:b])==layout.guard and
          r.sha(masks)=="8a4121cc1169fa0b9fbaa27f85a30533b81db3fb01eafe4fad9e702844728655",
          "Changed Monika reader")
    if layout.version=="rowan" and trial[2].get("rowan_rescue"):
        from . import rowan_alder
        code=rowan_alder.redirect(cart,code,trial)
    elif layout.version in ("alder","hazel","rowan"):
        from . import alder_expansion
        code=alder_expansion.redirect(cart,code,trial,version=layout.version)
    elif layout.overflow:
        from . import camp_spruce
        check(code==camp_spruce.assemble(0x883b,0x88b7),"Wrong name branches")
        code=camp_spruce.assemble(0x883b,0x88b7,expanded=True)
        check(len(code)==200,"Expanded guard size changed")
    else:
        check(code[4]==0xEF and code[83:87]==bytes.fromhex("bf 40 cf ed"),"Wrong nested name path")
        code[4]=0x43
        code[84:87]=MASKS.to_bytes(3,"little")
    cart[camp_guard.HOOK+1:camp_guard.HOOK+4]=CODE.to_bytes(3,"little")
    for src,dest,data in ((a,CODE,code),(b,MASKS,masks)):
        cart[dest:dest+len(data)]=data
        count=189 if layout.overflow and src==a else len(data)
        cart[src:src+count]=b"\xff"*count


def relocate(trial,*,align=False,layout=Layout()):
    # Check the marker manifest before any dispatcher reuses a bitmap page.
    normal,extra=camp_next.bitmaps(trial[5])
    check(layout.overflow or extra[320:]==bytes(192),"EF overflow would alias bank 43")
    check(trial[1][mb.BITMAP:mb.TABLE]==normal and
          trial[1][camp_next.BITMAP:camp_next.BITMAP+512]==extra,"Changed marker manifest")
    image,spans,moving=base.relocate(trial,layout.parent,overflow=layout.overflow)
    cart=bytearray(image)
    for pos,size in ((DEST,0x2400),layout.regions["reader"],(MASKS,192)):
        original=pos-0x400000
        check(cart[pos:pos+size]==trial[1][original:original+size],"Changed expansion mirror")
    check(cart[mb.CODE+6:mb.CODE+10]==bytes.fromhex("c9 ed f0 0f"),"Wrong ED marker comparison")
    cart[mb.CODE+7]=0x44
    for pos in GUARDS:
        check(cart[pos:pos+8]==bytes.fromhex("c9 ed f0 04 5c 90 5b fa"),"Wrong name guard")
        cart[pos+1]=0x44
    move_guard(cart,layout,trial)
    check(not (align and layout.align_miss),"Incompatible timing trials")
    if not align:
        # The two-bank timing pad delays item confiscation by one frame
        # after the opening and the final primary pool move to bank 44.
        padded=name_entry.assemble("event_direct",defines=("AlignHit",))
        direct=name_entry.assemble("event_direct")
        check(cart[selector.CODE:selector.CODE+len(padded)]==padded and
              len(padded)==len(direct)+1,"Unexpected direct lookup")
        cart[selector.CODE:selector.CODE+len(padded)]=direct+b"\xff"
    if layout.align_miss:
        code=name_entry.assemble("event_direct",defines=("AlignMiss",))
        check(len(code)==len(direct)+2 and cart[selector.CODE:selector.CODE+len(code)]==direct+b"\xff"*2,
              "Native event timing adjustment overlaps another routine")
        cart[selector.CODE:selector.CODE+len(code)]=code
    for n,a,b in trial[4]:
        if n not in EVENTS:
            continue
        check(SOURCE<=a<b<=SOURCE+0x2400 and cart[a:b]==bytes.fromhex(trial[3][f"{n:03X}"]["copy"]),
              "Unexpected ED event")
        entry=directory_trial.TABLE+n*event_direct.SLOT.size
        check(event_direct.SLOT.unpack_from(cart,entry)==(a&65535,0xED,b&65535),"Wrong ED lookup")
        cart[entry+2]=0x44
        dest=DEST+a-SOURCE
        cart[dest:dest+b-a]=cart[a:b]
        cart[a:b]=b"\xff"*(b-a)
        spans[n]=(a+mb.BUS,b+mb.BUS)
    start=SOURCE
    if trial[2].get("rowan_rescue"):
        from . import rowan_rescue
        start=rowan_rescue.END
        expected=bytearray(trial[1][SOURCE:start])
        check(expected[5:9]==bytes.fromhex("5c be ce ed"),"Changed ED guard")
        expected[6:9]=bytes.fromhex("49 00 45")
        check(cart[SOURCE:start]==expected,"Damaged resident ED code or graphics")
    check(len(spans)==(46 if layout.version in ("hazel","rowan") else 47) and
          cart[start:SOURCE+0x2400]==b"\xff"*(SOURCE+0x2400-start),"Incomplete ED migration")
    moving.update(m for m in trial[5] if 0xED5C00<m<=0xED8000)
    total=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total,"Wrong expanded checksum")
    check_layout(trial[1],cart,layout)
    return bytes(cart),spans,moving


def asset_addresses(trial,layout=Layout()):
    event=trial[3]["852"]
    def pointer(p):
        return f"{address(p-2):06X}"
    # The two additional live-name observers must match the 4 MiB recording.
    observers=dict(RS_CAPTURE=str(r.TEST/"camp_birch.lua"))
    if layout.version in ("linden","spruce","alder","hazel","rowan"):
        observers.update(RS_CAPTURE=str(r.TEST/"camp_aspen.lua"),
                         RS_ESCORT=pointer(event["escort"]["actor"]),
                         RS_REQUEST=pointer(event["request"]["actor"]))
    return dict(**observers,
                RS_PLACE=pointer(event["north"]["place"]),RS_ACTOR=pointer(event["greeting"]["actor"]),
                RS_CAMP_SINON=pointer(event["vale"]["place"]),RS_CEDAR=pointer(event["cedar"]["place"]),
                RS_MAPLE=pointer(event["maple"]["actor"]),RS_BIRCH=pointer(event["birch"]["actor"]),
                RS_WILLOW=" ".join(f"{address(pc):06X}" for pc in camp_willow.lookups(trial,True).values()),
                RS_BROOK=" ".join(pointer(p) for p in event["brook"]["resumes"]),
                RS_GROVE=pointer(event["grove"]["actor"]),RS_GODWIN=pointer(event["north"]["godwin"]),
                RS_NORTH=pointer(event["north"]["actor"]))


def assets(folder,trial,cart,key,layout=Layout()):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Unexpected power-on fixture")
    name=camp_guard.CASES[key]
    growth=72 if layout.version in ("hazel","rowan") else layout.growth
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(cart)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"aspen-assets.lua"),
                   RS_SHARED_GUARD=str(r.TEST/"camp_guard.lua"),RS_GUARD_PC=f"{0x437487+growth:06X}",
                   RS_GUARD_WAIT=f"{0x4374EB+growth:06X}",RS_GUARD_NAME=name+"50"*(8-len(name)//2) if name else "",
                   **asset_addresses(trial,layout))
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=350",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=380,check=True)
        check(path.read_bytes()==cart,"Changed asset trial cartridge")
    (folder/"sha256.txt").write_text(r.sha(cart))


def marker_probe(folder,cart,*,overflow=False,arrival=False):
    """Enter the actual FF:1FF7 dispatcher, rejoining the loop at both exits."""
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
    # The bedroom adds a third renderer for inline names. Rejoin the
    # same English observation point after its 16-bit prologue.
    from . import fennel_input
    if fennel_input.installed(cart):
        start=cart.index(bytes.fromhex("c2 20 e6 78 a5 8d 0a 0a 0a 0a"),0x67a200,0x67a280)
        image[start+2:start+6]=bytes.fromhex("5C 1C 5C FA")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"markers.sfc"
        target.write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=90",target,r.TEST/"aspen-markers.lua"],
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder),RS_EF_EXTRA=str(int(overflow)),
                                    RS_ARRIVAL_MARKERS=str(int(arrival))),cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=105)
        check(target.read_bytes()==image,"Marker fixture changed")
    (folder/"sha256.txt").write_text(r.sha(cart))


def limits_for(layout):
    if layout.version=="rowan":
        return {**LIMITS,"extra854":(11300,12),"passages722":(9120,8),
                "extra855":(11300,14),"extra856":(11300,12),"extra857":(11300,10)}
    if layout.version in ("alder","hazel","rowan"):
        return {**LIMITS,"extra854":(11300,12),"passages722":(9120,8)}
    return {**LIMITS,"extra854":(11300,12)} if layout.overflow else LIMITS


def capture(root,trial,layout=Layout()):
    root=root.resolve()
    cart,_,_=relocate(trial,layout=layout)
    limits=limits_for(layout)
    check(set(limits)<=dict(mc.routes(trial[2])).keys(),"Missing expanded script route")
    event_bank.capture(root,trial,cart,direct=True,routes=limits)
    base.marker_probe(root/"markers43",cart)
    marker_probe(root/"markers44",cart,overflow=layout.overflow)
    stress=root/"stress"
    stress.mkdir()
    rows=event_direct.stress_rows()
    directory_trial.sweep(stress,event_direct.install(cart,rows,{},align_miss=layout.align_miss),rows,direct=True)
    for key in camp_guard.CASES:
        assets(root/layout.assets/key,trial,cart,key,layout)


def address(pc):
    """The low words, nested return offsets and exclusive ends are unchanged."""
    if 0xED5C00<=pc<0xED8000:
        return pc-0xED0000+0x440000
    return base.address(pc)


def mapped(row,kind,spans):
    if kind=="trace" and row[1]=="event":
        n=int(row[2],16)
        if n in spans:
            lo,hi=spans[n]
            check(row[3:]==[f"{lo>>16:02X}",f"{lo&65535:04X}",f"{hi&65535:04X}"],
                  "Unexpected original script destination")
            row[3]=f"{address(lo)>>16:02X}"
    columns={"calls":(3,6),"windows":(3,),"stock":(1,),"slots":(2,),"trace":()}
    if kind=="trace" and row[1]=="gate" and row[2] in ("EF7576","EF757B","EF756C"):
        columns[kind]=(2,)
    if kind=="trace" and row[1].startswith("request-"):
        columns[kind]=(3,6)
    if kind=="trace" and row[1] in ("buffer","resumed","native","bold","live","returned",
                                      "bold853","kana853","keyboard853"):
        columns[kind]=(2,5)
    for col in columns[kind]:
        row[col]=f"{address(int(row[col],16)):06X}"
    return row


def compare_scene(old,new,spans,moving,*,route=None,limit=None):
    logs={}
    for kind in ("trace","calls","windows","stock","slots"):
        name=kind+".tsv"
        expected=[mapped(line.split(),kind,spans) for line in (old/name).read_text().splitlines()]
        actual=[line.split() for line in (new/name).read_text().splitlines()]
        check(expected==actual,"Changed "+kind+" in "+new.name)
        logs[kind]=actual
    if limit is not None:
        last,pages=limit
    elif route=="julian854":
        last,pages=16500,32
    elif new.name=="extra854":
        last,pages=11300,12
    else:
        last,pages=LIMITS[route or new.name]
    check(logs["trace"][-1]==[str(last),"done","7"],"Missing end of replay")
    files={p.name for p in old.glob("page*.bin")}
    check(len(files)==pages and files=={p.name for p in new.glob("page*.bin")},"Missing dialogue page")
    for name in files:
        check((old/name).read_bytes()==(new/name).read_bytes(),"Changed "+new.name+"/"+name)
    cues={p.name for p in old.glob("cue*")}
    check(cues=={p.name for p in new.glob("cue*")},"Changed timed window capture")
    for name in cues:
        if name.endswith(".bin"):
            check((old/name).read_bytes()==(new/name).read_bytes(),"Changed timed tiles")
    seen={int(row[3],16) for row in logs["windows"] if row[2]=="glyph"} & {address(p) for p in moving}
    return dict(calls=len(logs["calls"]),windows=len(logs["windows"]),pages=pages,markers=len(seen)),seen


def verify_markers(root,moved,*,overflow=None):
    ed={p for p in moved if p>>16==0x44}
    count=base.verify_markers(root,moved-ed)
    expected=bytes(49 if 0x440000+i in ed else 48 for i in range(65536))+b"0"*(2*9216+2*1536)
    if overflow is not None:
        # EF:8801..8E00 reach the extension only in normal mode. Neither
        # bank 43 nor the retired primary EF pool can trigger those bits.
        expected=expected[:-3072]+bytes(49 if 0xef8801+i in overflow else 48 for i in range(1536))
        expected+=b"0"*3072
    check((root/"markers44/routes.bin").read_bytes()==expected and len(ed)==759 and
          sum(p<=0x446000 for p in ed)==11,"Wrong ED markers or alias")
    return count+len(expected)


def verify_directory(root,trial,cart,spans,*,align_miss=False):
    lines=(root/"selector/lookups.tsv").read_text().splitlines()
    check(len(lines)==3072,"Missing direct slots")
    for n,(lo,hi) in spans.items():
        row=lines[n].split()
        check(row==[f"{n:03X}",f"{address(lo)>>16:02X}",f"{lo&65535:04X}",f"{hi&65535:04X}","1"],
              "Wrong expanded destination")
        row[1]=f"{lo>>16:02X}"
        lines[n]=" ".join(row)
    real=mc.selector_probe.verify(trial[0],trial[4],"\n".join(lines))
    synthetic=root/"stress/selector"
    rows=event_direct.stress_rows()
    check((synthetic/"sha256.txt").read_text()==r.sha(event_direct.install(cart,rows,{},align_miss=align_miss)),
          "Changed stress cartridge")
    full=mc.selector_probe.verify(trial[0],rows,(synthetic/"lookups.tsv").read_text())
    check(real["max_probes"]==full["max_probes"]==1 and full["hits"]==3072,"Direct lookup drift")
    return real,full


def asset_trace(key):
    """Default Monika reads three 64-byte blocks. Edited names take the native loop."""
    count=len(camp_guard.CASES[key])//2 or 3
    result=[]
    for first,n in ((14026,count),(14321,4),(14568,5),(14940,4)):
        for index in range(n):
            result.append(f"{first+index} call {CODE:06X}")
            if first==14026 and key=="default":
                result.extend(f"{first+index} mask {MASKS+64*index+i:06X}" for i in range(64))
    return result


def verify_assets(root,reference,digest,spans,moving,layout=Layout()):
    snapshots={}
    for key in camp_guard.CASES:
        controls=root/"controls853" if layout.overflow else reference/"camp"
        old,new=controls/(key+"-trial"),root/layout.assets/key
        check((old/"image.sha256").read_text().strip()==layout.parent and
              (new/"sha256.txt").read_text()==digest,"Wrong camp fixture")
        report,_=compare_scene(old,new,spans,moving,route="deep852")
        check((new/"guard.bin").read_bytes()==(old/"guard.bin").read_bytes(),"Changed nested name graphics")
        lines=(new/"asset.tsv").read_text().splitlines()
        check(lines==asset_trace(key),"Unexpected expanded code or graphics reads for "+key)
        snapshots[key]=dict(pages=report["pages"],calls=sum(" call " in line for line in lines),
                            reads=sum(" mask " in line for line in lines))
    return snapshots


def verify(root,trial,reference,layout=Layout()):
    cart,spans,moving=relocate(trial,layout=layout)
    digest=r.sha(cart)
    check((reference/"test.sfc").read_bytes()==trial[1],"Wrong expansion control")
    limits=limits_for(layout)
    for name in (*limits,"selector","markers43","markers44",*r.LIBRETRO):
        check((root/name/"sha256.txt").read_text()==digest,"Wrong trial image in "+name)
    real,full=verify_directory(root,trial,cart,spans,align_miss=layout.align_miss)
    moved={address(m) for m in moving}
    extra={p for p in trial[5] if 0xef8800<p<=0xef8e00} if layout.overflow else None
    cursors=verify_markers(root,moved,overflow=extra)
    visits=set()
    scenes={}
    for key in limits:
        scenes[key],seen=compare_scene(reference/"matrix"/key,root/key,spans,moving|(extra or set()),limit=limits[key])
        visits.update(seen)
    if layout.version=="rowan":
        from . import rowan_expansion
        visits.update(rowan_expansion.punctuation(root/"branches",trial,visits,digest))
    check(visits==(moved|(extra or set())) and len(moved)==len(moving)==layout.markers,"Incomplete expanded marker coverage")
    screens=base.compare_cores(root,reference,digest,layout.version,spans)
    names=verify_assets(root,reference,digest,spans,moving,layout)
    return dict(sha256=digest,events=len(spans),bytes=sum(b-a for a,b in spans.values()),
                markers=len(moved),cursors=cursors,scenes=scenes,selector=real,full=full,
                screens=screens,assets=names,regions=layout.regions)


def main():
    from . import birch_build
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,default=r.WORK/"birch2")
    parser.add_argument("--recheck",type=Path)
    args=parser.parse_args()
    trial=birch_build.build()
    if args.recheck:
        root=args.recheck
    else:
        root=Path(tempfile.mkdtemp(prefix="aspen-expansion-",dir=r.WORK))/"expanded"
        capture(root,trial)
    result=verify(root,trial,args.reference)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(root,result)


if __name__=="__main__":
    main()
