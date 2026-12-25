"""Rapid Volley and fourth-row Id Break on the existing seven-cell bow menu."""
from . import caper_fifth as fifth
from .remaster import check

c,r=fifth.c,fifth.r
ROOT=r.WORK/'chive/paired'
DELAYS={'widevolley':1564,'lastid':1420}
h=bytes.fromhex


def image():
    base=(fifth.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==fifth.SHA,'Wrong fifth-row correction')
    return base


def build(base):
    check(r.sha(base)==fifth.SHA,'Wrong bow parent')
    code=c.q.name_entry.assemble('chive_commands')
    check(0x40<len(code)<0x60,'Bow code overflow')
    # Reuse only the two reviewed records and the Steam-checked strip.
    # The original width hook, five-cell dispatcher and delays stay out.
    source=dict(c.edits(c.image()))
    parts=[(0x6aa400,code),(0x6aa000,source[0x6aa000])]
    for name,count in DELAYS.items():
        pc=0x6a0000+c.ROWS[name][0]
        parts.append((pc,source[pc][:14]+count.to_bytes(2,'little')))
    for pc,data in parts:
        check(base[pc:pc+len(data)]==base[pc-0x400000:pc-0x400000+len(data)] and
              pc.to_bytes(3,'little')not in base,'Occupied bow storage')
    for pc,old,new in (
        (0x6a900f,'f012','b012'),
        (0x6a9023,'daa27098801b000000000000000000','f0034c00a4ea daa270988015 4c20a4'),
        # The extra branch and NOP cost one loop for either Shadow Weave row.
        (0x6a987e,'2106','2006'),(0x6a988e,'0806','0706'),
        (0x6a9094,'d0e0','d099'),(0x6a9150,'c9d42c','4c40a4'),
    ):
        check(len(h(old))==len(h(new))and base[pc:pc+len(h(old))]==h(old),'Changed bow dispatch')
        parts.append((pc,h(new)))
    return c.q.walk.travel.t.s.t.q.c.yew.join(base,base,parts)


SHA='5b3cbacff7bf2c9c706fe347c69320c759c50853600e23773cc1b80c107bee1c'
