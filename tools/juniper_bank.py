"""Exercise one new event slot in the private ExHiROM experiment."""
from concurrent.futures import ThreadPoolExecutor
import struct

from . import directory_trial, event_direct, linked_check, regression as r
from . import rowan_expansion as rowan, sfc
from .remaster import check

EVENT=0x858
SOURCE=0x3c2b6e
DEST=0x424000
SIZE=643
ENTRY=directory_trial.TABLE+EVENT*event_direct.SLOT.size
BODY="5182352b926fa35675221b9c42aba3b9cc8bf420c9ee93871ff2d2d7e8706f64"


# English guards may patch only explicitly reviewed existing hooks.
HOOKS={0x3a5b00:(bytes.fromhex("5cc097ed"),bytes.fromhex("5c000245"))}
LIMIT=0x426000
WORKSPACE=((0x450200,0x450400),(0x450400,0x450940))
BITMAP=0x414000


def insert(image,blob,markers,*,edits=()):
    """Override 858 in a fresh expanded control. PCs point at glyph operands."""
    check(r.sha(image) in (rowan.EXPANDED,"a2a195877a3f09886f8e9dd9bfa4b5581c48c7ade9ce324df92a509315a3b2e9"),
          "Expected expanded Rowan or the compact MP build")
    check(r.sha(image[SOURCE:SOURCE+SIZE])==BODY and image[ENTRY:ENTRY+5]==bytes(5),
          "Wrong 858 source or existing override")
    end=DEST+len(blob)
    check(DEST<end<=LIMIT and image[DEST:LIMIT]==image[DEST-0x400000:LIMIT-0x400000]
          and image[0x414800:0x414c00]==bytes(1024),"Occupied or invalid script area")
    cart=bytearray(image)
    used=set()
    for addr,data in edits:
        stop=addr+len(data)
        check(data and (any(a<=addr<stop<=b for a,b in WORKSPACE) or
              (addr in HOOKS and (image[addr:stop],data)==HOOKS[addr])),"Unapproved name patch")
        check(used.isdisjoint(range(addr,stop)),"Overlapping name patches")
        used.update(range(addr,stop))
        cart[addr:stop]=data
    cart[DEST:end]=blob
    for pc in markers:
        check(DEST<pc<end and 0x50<=cart[pc-1]<=0x5f,"Bad 858 glyph position")
        byte,bit=divmod((pc-1)&65535,8)
        check(not cart[BITMAP+byte]&(1<<bit),"Duplicate English marker")
        cart[BITMAP+byte]|=1<<bit
    event_direct.SLOT.pack_into(cart,ENTRY,DEST&65535,DEST>>16,end&65535)
    total=sum(cart)&65535
    for offset in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,offset,total^65535,total)
    check(sum(cart)&65535==total,"Wrong ExHiROM checksum")
    return bytes(cart)


def move(image):
    return insert(image,image[SOURCE:SOURCE+SIZE],())


def relocate(trial):
    image,_,_=rowan.relocate(trial)
    return image,move(image)


def capture(root,trial):
    images=relocate(trial)
    root=root.resolve()
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(linked_check.replay,root,name,image,fixture="plan",return_event=EVENT,grant_last=10500)
              for name,image in zip(("control","trial"),images)]
        directory_trial.sweep(root,images[1],trial[4],direct=True)
        for job in jobs:
            job.result()
    for name,image in zip(("control","trial"),images):
        (root/name/"sha256.txt").write_text(r.sha(image))


def directory(rom,rows,spans,text,size=SIZE):
    expected={n:(a+0xc00000,b+0xc00000) for n,_,a,b in sfc.event_ranges(rom)}
    for n,a,b in rows:
        addr=a+0xc00000
        mapped=rowan.exp.address(addr) if n in spans else addr
        expected[n]=(mapped,mapped+b-a)
    check(expected[EVENT]==(SOURCE+0xc00000,SOURCE+0xc00000+SIZE),"Unexpected 858 override")
    expected[EVENT]=(DEST,DEST+size)
    check(len(expected)==3072 and text.splitlines()==[
        f"{n:03X}\t{a>>16:02X}\t{a&65535:04X}\t{b&65535:04X}\t1" for n,(a,b) in sorted(expected.items())],
        "Unexpected event slot or lookup count")
    return len(expected)


def mapped(line,kind):
    fields=line.split()
    if kind=="trace" and fields[1:3]==["event","858"]:
        check(fields==["7861","event","858","FC","2B6E","2DF1"],"Wrong original 858")
        fields[3:]=["42","4000","4283"]
    for index in {"calls":(3,6),"windows":(3,),"stock":(1,),"slots":(2,),"trace":()}[kind]:
        offset=int(fields[index],16)-SOURCE-0xc00000
        if 0<=offset<SIZE:
            fields[index]=f"{DEST+offset:06X}"
            if kind=="calls":
                check(fields[index+1]=="2DF1","Wrong saved event end")
                fields[index+1]="4283"
    return fields


def verify(root,trial):
    import json
    from .comparison import comparison
    old,spans,_=rowan.relocate(trial)
    new=move(old)
    check((root/"selector/sha256.txt").read_text()==r.sha(new),"Wrong sweep image")
    result=dict(sha256=r.sha(new),slots=directory(trial[0],trial[4],spans,(root/"selector/lookups.tsv").read_text()))
    left,right=root/"control",root/"trial"
    names={f"page{i}.bin" for i in range(1,13)}
    for folder,cart in ((left,old),(right,new)):
        check((folder/"sha256.txt").read_text()==r.sha(cart) and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"] and
              {p.name for p in folder.glob("page*.bin")}==names,"Wrong replay inputs or pages")
    for kind,n in (("trace",12),("calls",380),("slots",528),("stock",261),("windows",3055)):
        f=kind+".tsv"
        expected=[mapped(line,kind) for line in (left/f).read_text().splitlines()]
        actual=[line.split() for line in (right/f).read_text().splitlines()]
        check(len(expected)==n and expected==actual,"Unexpected relocated "+kind)
        if kind=="calls":
            check(any(x[2:8]==["85A","44749F","7698","01","424220","4283"] for x in actual),
                  "Missing 85A nested return")
        result[kind+"_rows"]=n
    check(r.read_trace(right)[-2:]==[(10428,"event","85A 44 749F 7698"),(10500,"done","7")],
          "Incomplete 858 replay")
    check(all((left/f).read_bytes()==(right/f).read_bytes() for f in names),"Changed text page")
    result["pages"]=len(names)
    page,compare=comparison(root,"Juniper storage","Rowan",[("plan","Event 858")],switchable=True)
    compare("plan","A new address for the war council",
            "Both copies use the original Japanese text. This assisted test runs the scene in another room. "
            "Compare the 12 text buffers before the call to 85A. The emulator can capture the moving border "
            "one refresh apart. Every text buffer and dispatch frame is checked separately.",
            "Page",[(str(i),f"control/page{i}",f"trial/page{i}") for i in range(1,13)],
            captions=("Original event at FC:2B6E","Copied event at 42:4000"))
    (root/"index.html").write_text("\n".join(page)+"</body></html>")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
