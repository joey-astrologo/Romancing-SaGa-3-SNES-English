"""Five-cell bow commands in both learned orders, on the Chive image."""
from . import chive_commands as m
from .remaster import check
c,r=m.c,m.r
ROOT=r.WORK/'mint'
h=bytes.fromhex
DELAYS={'uppervolley':1538,'volley':1547,'weave':1557,'lower':1566}


def image():
    data=(m.ROOT/'test.sfc').read_bytes()
    check(r.sha(data)==m.SHA,'Wrong Chive baseline')
    return data


def split_copy(base):
    # Reuse the original strip reader, with one row and no alternate slot.
    # The width and origin guards must both reject rather than retry.
    guard=bytearray(base[0x6a9044:0x6a907d])
    for offset,old in [(0x1b,'d01c'),(0x23,'d01e'),(0x30,'8039')]:
        check(guard[offset:offset+2]==h(old),'Moved command guard')
        guard[offset+1]=(len(guard)if offset==0x30 else 0x32)-offset-2
    check(guard[0x32:]==h('faa5aa5c46e1ff'),'Missing fallback')
    # Keep both MVN operations together. After the saved A is restored,
    # use X for the final wait immediately before the stock PLX.
    copy=base[0x6a90af:0x6a9111]
    end=base[0x6a9111:0x6a9119]
    check(copy.count(h('547e6a'))==2 and end==h('fa83016828a6aa6b'),'Changed strip copy')
    return bytes(guard)+copy+h('a20301 cad0fd')+end


def build(base):
    check(r.sha(base)==m.SHA,'Unexpected bow menu base')
    code=c.q.name_entry.assemble('mint_commands')
    check(len(code)==0xb6,'Unexpected bow code size')
    parts=[(0x6aa540,code)]
    source=dict(c.edits(c.image()))
    for name,n in DELAYS.items():
        pc=0x6a0000+c.ROWS[name][0]
        parts.append((pc,source[pc][:14]+n.to_bytes(2,'little')))
    # The redraw shares the same geometry and lettering with the first draw.
    for dest,name,count in [(0x9780,'uppervolley',1277),(0x9790,'volley',1551),(0x9990,'lower',1321)]:
        record=source[0x6a0000+c.ROWS[name][0]]
        parts.append((0x6a0000+dest,record[:14]+count.to_bytes(2,'little')))
    parts.append((0x6aa644,split_copy(base)))
    for pc,data in parts:
        check(base[pc:pc+len(data)]==base[pc-0x400000:pc-0x400000+len(data)] and
              pc.to_bytes(3,'little')not in base,'Occupied command storage')
    # EA compares the pointer once before entering Bow. The lower
    # path uses BIT #0 and a taken branch in D9 to preserve the old
    # comparison time, including the shared Knee Split return.
    for pc,old,new in (
        (0x2a0f60,'d011','d015'),
        (0x2a0f6e,'c9b82fd0045c00de5bc9402ff0f75c03e5d9','c9d42c b008 5c03e5d9 5c00de5b 5c40a56a ea'),
        (0x19e503,'c96028d0045c3b906a5c46e1ff'+'00'*5,'890000 f000 c96028d0045c3b906a5c46e1ff'),
        (0x6a9150,'4c40a4','4caca5'),
    ):
        check(len(h(old))==len(h(new))and base[pc:pc+len(h(old))]==h(old),'Changed five-cell dispatch')
        parts.append((pc,h(new)))
    return c.q.walk.travel.t.s.t.q.c.yew.join(base,base,parts)


SHA='ee89368d3220ca16f36f330b73fb3ed38f4bbda190258cacb82820f7273e6ffb'
