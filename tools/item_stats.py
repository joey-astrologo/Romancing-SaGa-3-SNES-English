"""Shop, bag and equipment stat labels using the private Menus cell reader."""
from pathlib import Path
import struct
import subprocess
import tempfile

from . import batch, latin, regression as r, shop_prompts as shop
from .remaster import check

CODE, TABLE = 0x52E00, 0x16A700
CALLS = {0x55939:0,0x57272:0,0x5A67C:0,0x56DBB:8,0x56FEC:16,0x57098:44}
TYPES = ("Sl","Bl","Pi","Sh","Ht","Cl","Lt","St")
AILMENTS = (("KO",2),("Stone",2),("Para",2),("Sleep",2),("Blind",2),("Mind",2),("Ps",1),("Stun",3))


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\nitem_stats.o\n")
        subprocess.run(["wla-65816","-o","item_stats.o",r.ROOT/"asm/item_stats.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","item_stats.bin"],cwd=tmp,check=True)
        code = (path/"item_stats.bin").read_bytes()
    check(len(code)<=256 and all(code[i:i+2]==b"\x08\xda" for i in set(CALLS.values())),
          "Changed stat entry points")
    return code


def pack():
    table = bytearray(160)
    tiles = {}
    def put(text,cells,dx=None):
        if dx is None:
            dx = (16*len(cells)+2-latin.compose(text,batch.FONT)[1])//2
        run = shop.cell_data(text,len(cells),dx) if text else bytes(32)
        for i,key in enumerate(cells):
            data = bytes(run[i*32:i*32+32])
            if data not in tiles:
                tiles[data] = 0xA700+len(table)
                table.extend(data)
            struct.pack_into("<H",table,key*2,tiles[data])
    put("Wpn ATK",[0,1,5,6])
    put("Skill",[8,9])
    put("DEF",[11,12],4)
    put("",[13],0)
    # Two cells also serve as the complete DEF value on evasion shields.
    put("Evade",[14,15])
    put("",[16],0)
    for i,text in enumerate(("Phys","Mag","Ailm")):
        put(text,[18+2*i,19+2*i],3)
    put("Blocks",[32,33,34])
    for i,text in enumerate(TYPES):
        put(text,[36+i])
    for i,(text,count) in enumerate(AILMENTS):
        put(text,range(48+4*i,48+4*i+count))
    return bytes(table)


def edits(image):
    reader = shop.assemble()
    check(image[shop.CODE:shop.CODE+len(reader)]==reader,"Missing shop reader")
    chunks = [(CODE,assemble()),(TABLE,pack())]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Stat storage in use")
    for pos,delta in CALLS.items():
        check(image[pos:pos+3]==bytes.fromhex("20 03 de"),"Changed glyph reader call")
        chunks.append((pos,struct.pack("<BH",0x20,0x2E00+delta)))
    return sorted(chunks)


def build(parent=None,*,techniques=True):
    """Apply every new span against pristine Rev 1 and retain a complete patch audit."""
    from contextlib import closing
    import sqlite3
    from . import latest, relocation, storage
    rom,menus,audit,*rest = parent or shop.build(weapons=True)
    check(audit.get("weapons") and r.sha(menus)==audit["sha256"],"Expected verified Menus base")
    chunks = edits(menus)
    if techniques:
        from . import battle_techniques
        chunks.extend(battle_techniques.edits(menus))
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        free = storage.runs(rom,storage.reserved(db,rom,audit),minimum=16)
    for pos,data in chunks:
        if len(data)>4:
            check(any(a<=pos and pos+len(data)<=b for a,b in free),f"Reserved storage at {pos:06X}")
    for span in audit["spans"]:
        start = int(span["offset"],16)
        if start!=relocation.HEADER:
            chunks.append((start,menus[start:start+span["size"]]))
    end = int(audit["events"]["401"]["end"],16)-relocation.BUS
    image,delta = relocation.apply(rom,chunks,end)
    report = dict(audit,stats=True,techniques=techniques,menus=audit["sha256"])
    for key in ("sha256","checksum","spans","changed_bytes"):
        report[key] = delta[key]
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Stat patch failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,*rest
