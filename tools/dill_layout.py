"""Dill extension of the 53:8400–9BFF text marker table."""
from . import sage as s
from .remaster import check

START=0x538400
END=0x539c00
MASK=0x5dcc30
LIMIT=0x5dcf30
OLD=s.t.k.MASK
SIZE=(END-START)//8


def expand(base,marks,limit):
    check(base[0x5d6005:0x5d6009]==bytes.fromhex('cf00cc5d') and
          base[0x5d601c:0x5d6020]==bytes.fromhex('bf00625d') and
          base[0x5dcc00:0x5dcc02]==bytes.fromhex('a589'),'Wrong kitchen and guest table')
    check(base[MASK:LIMIT+2]==s.r.rom_bytes()[MASK-0x400000:LIMIT+2-0x400000] and
          s.r.sha(base[MASK:LIMIT])=='b6829644ed64f5d5409d9caa98d045ff95917eb203e6a7948974dc2dbabcedda',
          'Occupied Dill bitmap')
    data=bytearray(SIZE)
    size=(s.t.k.END-START)//8
    data[:size]=base[OLD:OLD+size]
    check(len(data)==SIZE and sum(bin(x).count('1')for x in data)==236,'Missing previous markers')
    check(0x538a10<limit<=END and marks and len(set(marks))==len(marks),'Bad Dill marker set')
    for pc in marks:
        check(0x538a10<=pc<limit,'Marker outside Dill scripts')
        i,j=divmod(pc-START,8)
        data[i]|=1<<j
    return [(0x5d6005,bytes.fromhex('cf30cf5d')),(0x5d601c,bytes.fromhex('bf30cc5d')),
            (MASK,bytes(data)),(LIMIT,(limit&65535).to_bytes(2,'little'))]
