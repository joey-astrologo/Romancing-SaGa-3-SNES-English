"""Slot names, the save and load menus and the Loanne Palace place field."""
import struct

from . import batch, latin, name_entry, shop_prompts
from .remaster import check

DATA = 0x16B900
FIELDS = (("Play Time",5,False),("Empty",3,True),("Load",3,True),("Location",3,False))
OVERWRITE = (("Overwrite save?",12,True),("Yes",2,True),("No",3,True))
PALACE = "Loanne Palace"


def tiles():
    # Empty cells and repeated headings share 32-byte tile records.
    table = bytearray(2*64)
    addresses = {}
    index = 0
    for text,cells,center in (*FIELDS,*FIELDS[:2],("Save",3,True),FIELDS[3],
                              *OVERWRITE,("Saved.",9,True),(PALACE,10,False)):
        offset = (16*cells-latin.compose(text,batch.FONT)[1])//2 if center else 1
        data = shop_prompts.cell_data(text,cells,offset)
        for p in range(0,len(data),32):
            tile = bytes(data[p:p+32])
            if tile not in addresses:
                addresses[tile] = DATA%65536+len(table)
                table.extend(tile)
            struct.pack_into("<H",table,2*index,addresses[tile])
            index += 1
    check(index==64 and len(table)<=0x700,"Slot label overflow")
    return bytes(table)


def edits(image):
    code = name_entry.assemble("save_labels")
    check(not any(code[0x70:0x4E0]) and len(code)<=0x570,"Save labels crossed a ROM boundary")
    spans = [(DATA,tiles()),(0x5FA90,code[:0x70]),(0x5FF70,code[0x4E0:])]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied save label storage")
    check(image[0x3D1FFA:0x3D2004]==bytes.fromhex("ac82e5982104213a20ca")
          and image[0x5F96C:0x5F96F]==bytes.fromhex("5a c2 20"),"Changed place or menu reader")

    def edit(pos,before,after):
        a,b = bytes.fromhex(before),bytes.fromhex(after)
        check(len(a)==len(b) and image[pos:pos+len(a)]==a,f"Changed save call {pos:06X}")
        spans.append((pos,b))

    edit(0x5CE33,"20 70 29","20 90 fa")
    for pos in (0x5CEDB,0x5D813):
        edit(pos,"20 2d de","20 d0 fa")
    # Add three cells for Location. Move the confirmation and saved
    # notice up three cells, leaving all other tile indices in place.
    for call,target in ((0x58443,"a0"),(0x57FF8,"e8")):
        edit(call,"20 03 de","20 "+target+" fa")
        edit(call-15,"a9 c0 02","a9 80 03")
        edit(call-7,"a9 0b 00","a9 0e 00")
    edit(0x5CD7D,"a0 7e 00","a0 ac 03")
    edit(0x580BC,"a9 60 1d","a9 c0 1d")
    edit(0x580C2,"a9 00 05","a9 40 04")
    edit(0x580CA,"a9 14 00","a9 11 00")
    edit(0x580D1,"20 03 de","20 b0 fa")
    edit(0x581C5,"a9 60 1d","a9 c0 1d")
    edit(0x581DA,"20 03 de","20 c0 fa")
    edit(0x581F4,"a0 ac 03","a0 b8 03")
    return sorted(spans)
