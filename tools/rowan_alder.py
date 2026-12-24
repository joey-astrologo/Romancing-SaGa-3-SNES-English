"""Move Alder’s live Julian code and masks out of the E3 battle graphics."""
from . import camp_alder as alder, camp_rowan as camp, regression as r
from .remaster import check


START = 0x2D5C00
COPY = START+57
KEYBOARD = COPY+61
MASKS = KEYBOARD+65
STOP = MASKS+192
VWF = 0x6A200
CALLERS = ((VWF,388,alder.VWF,alder.PIECES[2][0],KEYBOARD),
           (camp.CODE,316,camp.CODE+13,alder.PIECES[0][0],START))
SOURCES = (*alder.PIECES,*((p,64) for p in alder.MASKS))
REPLACEMENTS = {
    0x2375ff:"5fdbf69d1461d0dfe516c71f9d19de61b82c5d1e562ad565e58511076c2fb7e7",
    0x2376a3:"fb0500ae4e2e299c1fe65879c76b17afa6c3ab24e5ddeb33f3c76f4de4f1951c",
    0x23cd3c:"f05af6193e27d600a9599dd1b7d2addf5856d754a3bcbcf9c633789c95d52aa2",
    0x2378e3:"e01e8b838b46987df5b59b7ec89392b7f26a34281a8e55e3701377b3f5e0cb2e",
    0x23c212:"5f1be0f8dbb082a22e1da05b706a5e26a1ddeae0ab67aae953edc7178389dfc6",
    0x23c315:"5f2ca2a1fcfec91d38c1dc01dbd548cd166c724b62aaf67963feaebeaa0aab83",
    VWF:"52830c3ca6f6c91cc1da06f6bbd81ebb63189568f1219d59c46661903feea830",
    camp.CODE:"f6229105af28f6f40a4c00b44baff76380584d643250ba93a2aabd08e51d1517",
}


def word(pos):
    return (pos&0xffff).to_bytes(2,"little")


def jump(pos):
    return b"\x5c"+(pos+camp.mb.BUS).to_bytes(3,"little")


def relocate(pieces):
    """Keep every local branch and rebase the absolute JMP and three indexed loads."""
    check([(p,len(b)) for p,b in pieces]==list(alder.PIECES),"Changed Alder segments")
    (_,entry),(_,copy),(_,keyboard) = pieces
    check(entry.count(bytes.fromhex("4ca376"))==1 and
          copy.count(bytes.fromhex("bf0000e3"))==1 and
          keyboard[-4:]==bytes.fromhex("5c308def"),"Changed Alder control flow")
    entry = entry.replace(bytes.fromhex("4ca376"),b"\x4c"+word(COPY))
    for i,old in enumerate(alder.MASKS):
        inst = b"\xa2"+word(old)
        check(copy.count(inst)==1,"Changed Alder tile selector")
        copy = copy.replace(inst,b"\xa2"+word(MASKS+64*i))
    copy = copy.replace(bytes.fromhex("bf0000e3"),bytes.fromhex("bf0000ed"))
    data = entry+copy+keyboard+camp.name_window.default_masks("Julian.",camp.batch.FONT,3)
    check(len(data)==STOP-START==375,"Changed Alder size")
    return data


def edits(image,*,expanded=False):
    """Return full guarded caller spans, contiguous ED copy and original E3 runs."""
    check(image[START:STOP]==b"\xff"*(STOP-START),"Occupied Alder destination")
    rom = r.rom_bytes()
    changes = []
    for pos,n in SOURCES:
        check(rom[pos:pos+n]==b"\xff"*n and r.sha(image[pos:pos+n])==REPLACEMENTS[pos],
              f"Changed Alder data {pos:06X}")
        changes.append((pos,rom[pos:pos+n]))
    for pos,n,site,old,new in CALLERS:
        data = image[pos:pos+n]
        check(r.sha(data)==REPLACEMENTS[pos] and image[site:site+4]==jump(old),"Changed Alder caller")
        index = site-pos
        changes.append((pos,data[:index]+jump(new)+data[index+4:]))
    _,pieces = camp.assemble(0xEF88AC,0x2F892C,expanded=expanded)
    changes.append((START,relocate(pieces)))
    return sorted(changes)


def redirect(cart,code,trial):
    """Leave the ED code in place while redirecting the Monika return to bank 45."""
    actor = trial[3]["854"]["alder"]["actor"]
    end = int(trial[2]["events"]["854"]["end"],16)
    old,before = camp.assemble(actor,end)
    new,after = camp.assemble(actor,end,expanded=True)
    a,b = relocate(before),relocate(after)
    check(code==old and len(new)==200 and cart[START:STOP]==trial[1][START:STOP]==a and
          a[5:9]==bytes.fromhex("5cbeceed") and b[5:9]==bytes.fromhex("5c490045") and
          a[:5]+a[9:]==b[:5]+b[9:],"Wrong relocated Monika return")
    for _,_,site,_,dest in CALLERS:
        check(cart[site:site+4]==jump(dest),"Changed relocated Alder caller")
    cart[START:STOP] = b
    return new
