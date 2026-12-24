"""The last five pauses of 84A, with Loanne and Julian supplied by the SFC."""
from dataclasses import dataclass
import json
import struct

from . import arrival, cartridge, latin, name_window, relocation, ship, sinon
from .remaster import check

START, LOANNE, CARGO, INVITE = 0x3C1ABC, 0x3C1AC3, 0x3C1AD3, 0x3C1AED
REPLY, GO, JULIAN, FRIENDS, END = 0x3C1AF3, 0x3C1B03, 0x3C1B08, 0x3C1B2F, 0x3C1B5D
TABLE, MASKS = 0x2DC7E0, 0x2DC800
PAUSES = (CARGO,INVITE,GO,FRIENDS,END)


def english(db):
    lines = {n:[t.strip() for t in json.loads(cells) if t.strip()] for n,cells in db.execute(
        "SELECT line,en_cells FROM messages WHERE line IN (59872,59891)")}
    check(lines[59872]==["I mean, they should have a load of rare stuff, right?","*pause","*newline",
                         "C'mon! Why don't we go have a look?","*pause","*newline",
                         "I bet we can find something you'd like.","*pause"],"Review Julian's invitation")
    reply = lines[59891]
    check(reply==["I don't mind going with you...","*newline","...ya know, as friends.","*pause","*newline",
                  "Because that's what we are. I mean, sure, maybe we used to play house when we were kids.",
                  "*pause","*newline","But that's all in the past.","*pause"],"Review Ellen's answer")
    names = dict(db.execute("""SELECT category,archive_en FROM slots WHERE
        (category='characters' AND slot=0) OR (category='places' AND slot=8)"""))
    check(names=={"characters":"Julian","places":"Loanne"},"Wrong tavern names")
    return ("I mean, they must've brought a load", "of rare stuff to "+names["places"]+".",
            "C'mon, let's go have a look!", "I bet we'll find something you'd like.",
            reply[0], "...ya know,", names["characters"]+",", "as friends.",
            "Because that's what we are.", "I mean, sure, maybe we used to play",
            "house when we were kids.",reply[-2])


@dataclass(frozen=True)
class Ending(ship.Ship):
    closing: tuple
    table_and_masks: bytes

    @property
    def ending_resumes(self):
        return (*self.ship_resumes,self.at(LOANNE+2),self.at(JULIAN+2))

    @property
    def tail_delta(self):
        return self.at(END)-END

    def closing_indices(self,hero,custom):
        if hero in ("thomas","sarah"):
            return b""
        return bytes(c-128 for start,_,tokens in self.runs if start>=START
                     for i,t in enumerate(tokens) if t[0]>=0x50 and (start!=JULIAN+2 or custom or i)
                     for c in t[1:])

    def extra_indices(self,hero,keep,custom=False):
        return super().extra_indices(hero,keep)+self.closing_indices(hero,custom)


def compile_event(rom,scene,lines,glyphs):
    check(scene.data[scene.at(START)-arrival.TARGET:]==rom[START:sinon.END],"Changed ship tail")
    check(len(lines)==12 and set("".join(lines))<=glyphs.keys(),"Ending alphabet")
    widths = tuple(latin.compose(t,glyphs)[1] for t in lines)
    check(widths==(189,128,144,190,151,55,36,57,151,191,136,135),"Ending layout changed")
    def blocks(i,n):
        return tuple(cartridge.encode_blocks(lines[i],n,glyphs,limit=14))
    blank,br,skip = b"\x50",b"\x24",bytes.fromhex("4E 01 50")
    # A full 14-block row wraps automatically. Spend spare frames without
    # another draw where that would change the next scroll.
    runs = (
        (START,LOANNE,(*blocks(0,12),blank,br,*blocks(1,8)[:4])),
        (LOANNE+2,CARGO,(blank,)),
        (CARGO+1,INVITE,(br,*blocks(2,9),br,*blocks(3,12))),
        (REPLY,GO,(*blocks(4,10),blank,blank,blank,skip)),
        (GO+1,JULIAN,(br,*blocks(5,4))),
        (JULIAN+2,FRIENDS,(*cartridge.encode_blocks(",",1,glyphs),br,*blocks(7,4),
                           *(skip,)*9,br,*blocks(8,10),*(blank,)*3,*(skip,)*7)),
        (FRIENDS+1,END,(br,*blocks(9,12),blank,br,*blocks(10,9),blank,blank,br,*blocks(11,9),blank,blank)))
    data = scene.data
    for start,end,tokens in reversed(runs):
        data = data[:scene.at(start)-arrival.TARGET]+b"".join(tokens)+data[scene.at(end)-arrival.TARGET:]
    pool = relocation.banks(rom)["3C"]
    check(arrival.TARGET+len(data)<=pool["end"]+pool["ff_bytes"] and
          rom[arrival.TARGET:arrival.TARGET+len(data)]==b"\xff"*len(data),"Unsafe ending placement")
    table = bytearray()
    for pc,slot,raw,index in ((ship.FROM,25,"A5 E5 A0 8E",3),(ship.TO,9,"A1 B5 AA 8E",7),
                              (LOANNE,8,"AC 82 E5 98",18),(JULIAN,0,"A6 A9 82 AE",22)):
        pos,n = (0x3D1DC0+10*slot,10) if slot else (0x3D1480,8)
        check(rom[pos:pos+n]==bytes.fromhex(raw)+b"P"*(n-4),"Wrong four-byte name")
        resume = scene.at(pc+2)+sum(len(b"".join(t))-(end-start) for start,end,t in runs if end<=pc)
        table.extend(struct.pack("<H4sH",resume&65535,bytes.fromhex(raw),index))
    masks = (scene.ship_masks+scene.masks+name_window.default_masks(lines[1],glyphs,8)[-256:]
             +name_window.default_masks(lines[6],glyphs,4))
    limit = MASKS+len(masks)
    check(TABLE+len(table)==MASKS and limit<=cartridge.TRIAL_MASKS and
          rom[TABLE:limit]==b"\xff"*(limit-TABLE),"Unsafe name storage")
    return Ending(**{**vars(scene),"data":data,"runs":scene.runs+runs},
                  closing=lines,table_and_masks=bytes(table)+masks)
