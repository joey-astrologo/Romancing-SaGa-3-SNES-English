"""Wider battle command and speech layouts on the private centered candidate."""
from . import holly_center as parent
from .remaster import check

a=parent.a
r=parent.r
ROOT=r.WORK/"laurel-wide"
CART=parent.ROOT/"trial/test.sfc"
CODE=0x5bda80
ROWS={
    0xb0:("Dragon's Descent",4,7,18),
    0xbe:("Hypergravity",3,5,9),
    0xcb:("Ray of Hope",3,5,7),
    0xcc:("Parhelion",2,4,11),
    0xd1:("Lunar Mirror",4,5,2),
    0xd2:("Glamor Glow",3,5,3),
}
STRIPS={4:(176,231,112),5:(136,211,160),7:(128,225,208)}


def speech(name,w):
    ink=a.letters(name)
    first,mark,n=STRIPS[w]
    if name in ("Hypergravity","Lunar Mirror"):mark+=1
    x0=mark-4-max(x for x,y in ink)
    buf=bytearray(b"\x00\xff"*n)
    for x,y in ink|{(mark-x0,y)for y in (3,4,5,6,7,8,9,11,12)}:
        x+=x0-first
        check(0<=x<n//2 and 0<=y<16,"Spell outside speech mask")
        p=y//8*n+x//8*16+2*(y%8)
        bit=128>>(x%8)
        buf[p]|=bit
        buf[p+1]^=bit
    return bytes(buf)


def edits(image):
    check(r.sha(image)==parent.SHA and parent.build(parent.CART.read_bytes())==image,
          "Expected centered parent")
    check(image[CODE:0x5bf000]==image[CODE-0x400000:0x1bf000],"Occupied expanded mirror")
    check(image[0x3fe113:0x3fe115]==b"\xd0\x10" and image[0x3fe130:0x3fe134]==bytes(4)
          and image[0x2a0fde:0x2a0fe0]==b"\xd0\x19" and image[0x2a0f70:0x2a0f74]==bytes(4),
          "Changed width gates")
    check(image[0x5ba022:0x5ba025]==bytes.fromhex("4c0f58") and
          image[0x5bd518:0x5bd51b]==bytes.fromhex("4cd450"),"Changed prior exit")
    yew=parent.short.yew
    names=yew.inventory.names(yew.CART.read_bytes())
    code=a.art.name_entry.assemble("laurel_wide")
    check(len(code)<0x580,"Reader overflow")
    data=bytearray(code.ljust(0x580,b"\0"))
    for k,(name,width,w,cost)in ROWS.items():
        check(names[k]["name"]==name and names[k]["glyphs"]==width,"Changed spell")
        data.extend(a.label(name,w))
        data.extend(speech(name,w).ljust({4:288,5:320,7:416}[w],b"\0"))
    check(CODE+len(data)==0x5bef80,"Unexpected tile positions")
    check(image[0x3fe146:0x3fe150]==bytes.fromhex("c9c002d023a57ec90404"),"Early path")
    return [(0x2a0f70,bytes.fromhex("5ca0da5b")),(0x2a0fdf,b"\x90"),
            (0x3fe114,b"\x1b"),(0x3fe130,bytes.fromhex("5c80da5b")),
            (0x3fe146,bytes.fromhex("8907d0d0235c00de5b")),
            (0x5ba023,b"\x20\xdb"),(0x5bd519,b"\x40\xdc"),(CODE,bytes(data))]


def apply(image):
    return parent.short.yew.yew.join(image,image,edits(image))
