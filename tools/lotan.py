"""Isolate Thomas's kitchen from the live-name compositor added for Katarina."""
from . import redbud as t, lotus_run as l, cumin_walk as c
from .remaster import check
from concurrent.futures import ThreadPoolExecutor
import re

r,h=t.r,bytes.fromhex
ROOT=r.WORK/'lotan'
REF=ROOT/'split'


def edits(b):
    check(r.sha(b)==t.SHA,'Expected Redbud')
    check(r.sha(b[0x5d6000:0x5d6040])=='a603acd3bb17a5d105d39a3417652d4bdba68c2748bf625ec61f2be0adb89b23'
          and b[0x67a230:0x67a23d]==h('3f6cfeed f00d fa a778 c9ff f00d'),'Changed shared gate')
    # The kitchen mask was copied to 5D:CC30 when Dill expanded the table.
    # Only reuse part of the obsolete copy, well clear of the face data.
    check(b[0x5d6258:0x5d6288]==b[0x5dcc88:0x5dccb8] and
          r.sha(b[0x5d6258:0x5d6287])=='e531829a057081a5988e242239792a4eb95878df830a1040bfdd548ae368a7a3',
          'Changed retired mask')
    for m in re.finditer(rb'(?=(..\x5d))',b,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not(0x5d602b<=addr<0x5d6030 or 0x5d6258<=addr<0x5d6287),'Reference to spare area')
    check(b[0x5d1000:0x5d1005]==h('c9009c902f') and b[0x5d1034:0x5d1038]==h('5c00605d') and
          b[0x5dcf30:0x5dcf32]==h('fd9b') and not b[0x5dcf2f]&0xe0,'Changed upper guard')
    # BCS supplies the carry for SBC. Save only the mask byte on the stack.
    # After AND #7 the high byte is zero, so an 8-bit PLA restores the same
    # 16-bit value. These savings offset the taken branch and JMP. Keep the
    # three-byte AND for timing. Enter the original handler at its bit test.
    upper=h('e90084 da 4a4a4a aa e220 a57a c953 d018 bf30cc5d '
            '48 c220 29ff00 a578 3a 290700 aa e220 68 5c30a267 fa e220 5c105bfa')
    check(len(upper)==47 and upper[16+upper[15]:]==h('fa e220 5c105bfa'),'Bad bank fallback')
    return [(0x5d6005,h('cf2e605d b020')),(0x5d6020,h('5c1f5841')),
            (0x5d602b,h('4c5862 0087')),(0x5d6258,upper)]


def build():
    b=t.read()
    return t.yew.join(b,b,edits(b))


def record(root,b):
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(b)
    def capture(key):
        if key=='long':
            c.capture(root/key,b,c.thomas(),[114405,121858,123432],ram=[123494,125650])
        elif key=='probe':
            t.prev.qc.run.probe(root/key,b)
        elif key=='clocks':
            t.prev.qc.run.probe(root/key,b,fixture='lotan.lua')
        else:
            l.capture(root/key,b,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,['long','clocks','probe',*l.CASES]))
