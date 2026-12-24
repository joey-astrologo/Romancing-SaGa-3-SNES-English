"""Refresh a selected actor's values without uploading the native labels."""
import struct
from . import name_entry, regression as r, status_panel
from .remaster import check

CALL = 0x53C76
SHIM = 0x52E70
CODE = 0x23F460
GUARD = 0x23FA00
ORIGIN = 0x5D209
END = 0x5D66B
HEADER = (0xD24B,0xD2B5)
# JSRs in the original stat and equipment logic. Their targets use RTS.
CALLS = (0xD20C,0xD281,0xD2A6,0xD2D7,0xD2F2,0xD2FE,0xD317,0xD32E,
         0xD33A,0xD351,0xD368,0xD374,0xD38B,0xD399,0xD39C,0xD3CB,
         0xD400,0xD43D,0xD44A,0xD4FF,0xD513,0xD52C,0xD54B,0xD55F,
         0xD598,0xD5B1,0xD5CA,0xD5DC,0xD632,0xD650,0xD666)


def relocated(pc):
    return CODE+0xC00000+pc-(ORIGIN&65535)


def pack(image):
    native = image[ORIGIN:END]
    check(r.sha(native)=="c855a6e3d0de61fb38cee16cb032ba7fa81c513fb737b42966d34486b23743e5",
          "Changed status implementation")
    body = bytearray(native)
    # The initial panel already installed permanent English labels. Keep
    # their tiles and map. Rejoin at the defense value calculation with a
    # fresh map queue and skip both Japanese label transfers.
    start,stop = 0xD5DF-0xD209,0xD62B-0xD209
    body[start:stop] = bytes.fromhex("a2 00 00 86 10 4c")+struct.pack("<H",relocated(0xD62B)&65535)+bytes(stop-start-8)
    body[-1:] = bytes([0x38,0x6B])  # SEC, RTL
    def local():
        return (CODE&65535)+len(body)
    def redirect(pc,ptr):
        off = pc-0xD209
        check(body[off]==0x20,"Expected status subroutine call")
        struct.pack_into("<H",body,off+1,ptr)

    for pc in HEADER:
        redirect(pc,local())
    body.extend(bytes.fromhex("22 b0 9c fd 60"))  # Atlas title/sex expander
    # Keep all relative branches inside the original code intact. Each
    # local stub pushes a long return to itself, then a short return to
    # the single RTL in C5. JML leaves registers and flags unchanged.
    stubs = {}
    for pc in CALLS:
        addr = struct.unpack_from("<H",native,pc-0xD209+1)[0]
        if addr not in stubs:
            stubs[addr]=local()
            body.extend(struct.pack("<BBHBHBHBB",0x4B,0xF4,local()+10,0xF4,0x2E7E,0x5C,addr,0xC5,0x60))
        redirect(pc,stubs[addr])
    check(CODE+len(body)<=GUARD,"Status redraw overflow")
    return bytes(body)


def edits(image):
    check(image[CALL:CALL+3]==bytes.fromhex("20 45 2e") and
          image[status_panel.CODE:status_panel.CODE+4]==bytes.fromhex("da 5a a5 75"),"Expected Atlas status hooks")
    code = name_entry.assemble("direct_panel")
    split = (GUARD&65535)-(SHIM&65535)
    check(code[15]==0x6B and not any(code[16:split]) and 0<len(code)-split<=0x600,
          "Status switch code overflow")
    chunks = [(SHIM,code[:16]),(CODE,pack(image)),(GUARD,code[split:])]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied status storage")
    return [(CALL,bytes.fromhex("20 70 2e")),*chunks]
