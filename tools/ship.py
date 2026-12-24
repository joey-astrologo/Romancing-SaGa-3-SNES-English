"""Julian's ship news and Ellen's two answers in event 84A."""
from dataclasses import dataclass
import json
import struct

from . import arrival, cartridge, exchange, font, kitchen, latin, lettering, name_window
from . import opening_english, opening_fit, relocation, sinon
from .remaster import check

START, ELLEN, FROM, TO = 0x3C1A84, 0x3C1A86, 0x3C1A8A, 0x3C1A93
NEWS, REPLY, OKAY, END = 0x3C1AA2, 0x3C1AAE, 0x3C1AB4, 0x3C1ABA
MASKS = exchange.MASKS - 11*64


def english(db):
    rows = {n:[v for v in json.loads(cells) if v] for n,cells in db.execute(
        "SELECT line,en_cells FROM messages WHERE line IN (59844,59864)")}
    news,reply = rows[59844],rows[59864]
    check(len(news)==7 and news[::2]==["*NPCname $01","*place $19","*place $09","*pause"]
          and news[1].startswith(", ") and news[1].endswith(" ") and news[3].startswith(" ")
          and news[3].endswith(" ") and news[5]==".","Changed ship lookups or punctuation")
    check(len(reply)==5 and reply[1:3]==["*pause","*newline"] and reply[4]=="*pause",
          "Changed Ellen pauses")
    places = dict(db.execute("SELECT slot,archive_en FROM slots WHERE category='places' AND slot IN (25,9)"))
    check(places=={25:"Yarmouth",9:"Myules"},"Review port names")
    return ("Ellen,",news[1][2:]+places[25],news[3][1:]+places[9]+news[5],reply[0],reply[3])


@dataclass(frozen=True)
class Ship(kitchen.Kitchen):
    news: tuple
    ship_masks: bytes

    @property
    def ship_resumes(self):
        return (*self.kitchen_resumes,*(self.at(pc+2) for pc in (ELLEN,FROM,TO)))

    @property
    def tail_delta(self):
        return self.at(END)-END

    def control_delta(self,addr):
        # The two kitchen transfers precede this extra text. Only the final
        # transfer to 84C moves by the full amount.
        return self.tail_delta if (addr&65535)>=(self.at(END)&65535) else super().tail_delta

    def ship_indices(self,hero,keep):
        if hero in ("thomas","sarah"):
            return b""
        custom = hero=="ellen" and not keep
        return bytes(c-128 for start,_,tokens in self.runs if START<=start<END
                     for i,token in enumerate(tokens) if token[0]>=0x50 and (start!=ELLEN+2 or custom or i)
                     for c in token[1:])

    def verify_ship(self,folder,shots,rom,hero,keep):
        from .combined import LetteredPage
        masks = (folder/"ship.bin").read_bytes()
        stack = [row.split()[1:5] for row in (folder/"stack.tsv").read_text().splitlines()]
        resumes = [f"{pos+relocation.BUS:06X}" for pos in self.ship_resumes[3:]]
        calls = [row for row in stack if row[1] in resumes]
        if hero in ("sarah","thomas"):
            check(not masks and not calls and "1AA2" not in shots,"Kitchen branch read ship data")
            return
        custom = hero=="ellen" and not keep
        end = f"{sinon.END+self.tail_delta & 65535:04X}"
        check(calls==[["1",addr,end,"D575" if custom and i==0 else "D570" if i==0 else "D571"]
                      for i,addr in enumerate(resumes)],"Wrong ship name stack or length")
        offsets = range(192 if custom else 0,len(self.ship_masks))
        check(masks==b"".join(struct.pack("<H",i) for i in offsets),"Unexpected ship mask reads")
        lines = self.news[:3]
        name_ink = None
        name_slots = [0,1,2,3]
        if custom:
            lines = (opening_fit.SLOT,*lines[1:])
            name_slots = [*range(7),8]
            name_ink = {(14*i+x,y) for i,c in enumerate(sinon.RENAMED[1]) for x,y in font.glyph(rom,c)}
            name_ink.update((112+x,y) for x,y in latin.compose(",",lettering.SHIP)[0])
        base = name_slots[-1]+1
        tiles = (name_slots,range(base,base+10),range(base+10,base+24))
        page = LetteredPage(lines,(),glyphs=lettering.SHIP)
        lower = (folder/"1AA2-lower.bin").read_bytes()
        tick = opening_english.verify_tiles(lower,page,tuple(map(len,tiles)),slots=14,height=4,
                                           tile_ids=tiles,name_ink=name_ink)
        check(tick==shots["1AA2"],"Stale ship text")
        for count,key in enumerate(("1AB4","1ABA"),1):
            snapshot = (folder/(key+"-lower.bin")).read_bytes()
            check(snapshot[2:]==lower[2:] and int.from_bytes(snapshot[:2],"little")==shots[key],
                  "Ellen disturbed Julian's window")
            upper = LetteredPage(self.news[3:3+count],(),glyphs=lettering.SHIP)
            tick = opening_english.verify_tiles((folder/(key+".bin")).read_bytes(),upper,
                                               (6,4)[:count],starts=(base+26,base+32))
            check(tick==shots[key],"Stale Ellen reply")

    def extra_indices(self,hero,keep):
        return super().extra_indices(hero,keep)+self.ship_indices(hero,keep)


def compile_event(rom,scene,lines,glyphs):
    check(scene.data[scene.at(START)-arrival.TARGET:]==rom[START:sinon.END],"Changed kitchen tail")
    for slot,raw in ((0x19,"A5 E5 A0 8E"),(9,"A1 B5 AA 8E")):
        pos = 0x3D1DC0+10*slot
        check(rom[pos:pos+10]==bytes.fromhex(raw)+b"P"*6,"Changed port table")
    check(len(lines)==5 and set("".join(lines))<=glyphs.keys(),"Incomplete ship alphabet")
    check(tuple(latin.compose(t,glyphs)[1] for t in lines)==(29,156,93,36,49),"Changed ship widths")
    ellen,origin,destination,okay,what = lines

    # Compose each row as a whole. The four native place draws supply
    # the last 64 pixels, including any letter crossing the boundary.
    def blocks(line,n):
        return tuple(cartridge.encode_blocks(line,n,glyphs,limit=14))
    masks = name_window.default_masks(ellen,glyphs,3)
    for line,count in ((origin,10),(destination,7)):
        masks += name_window.default_masks(line,glyphs,count)[-4*64:]
    blank,br = b"\x50",b"\x24"
    skip = bytes.fromhex("4E 01 50")
    runs = ((START,ELLEN,(skip,skip)),
            (ELLEN+2,FROM,(*blocks(",",1),br,*blocks(origin,10)[:6])),
            (FROM+2,TO,(br,*blocks(destination,6)[:3])),
            (TO+2,NEWS,(blank,)*7),
            (REPLY,OKAY,(*blocks(okay,3),blank,blank,blank)),
            (OKAY+1,END,(br,*blocks(what,4))))
    data = scene.data
    for start,end,tokens in reversed(runs):
        data = data[:scene.at(start)-arrival.TARGET]+b"".join(tokens)+data[scene.at(end)-arrival.TARGET:]
    check(arrival.TARGET+len(data)<=MASKS and MASKS+len(masks)==exchange.MASKS and
          rom[arrival.TARGET:arrival.TARGET+len(data)]==b"\xff"*len(data) and
          rom[MASKS:exchange.MASKS]==b"\xff"*len(masks),"Unsafe ship placement")
    return Ship(**{**vars(scene),"data":data,"runs":scene.runs+runs},news=lines,ship_masks=masks)
