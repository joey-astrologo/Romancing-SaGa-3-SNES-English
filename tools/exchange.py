"""Julian's request and Thomas's reply in event 84A."""
from dataclasses import dataclass
import json
import struct

from . import arrival, cartridge, font, latin, lettering, name_window, opening_english, relocation, sinon, tavern
from .remaster import check

MASKS = 0x3CEB80
HEAD, TAIL = 0x3C19B4, 0x3C19CC
REPLY, END = 0x3C19D9, 0x3C19E2


def english(db):
    cells = db.execute("SELECT en_cells FROM messages WHERE line=59720").fetchone()
    branches = tavern.split(json.loads(cells[0]))
    common = branches["julian"]
    check(common[:5]==list("Tom, ") and common[-4:]==[" ","*NPCname $01","?","*pause"],
          "Changed nickname or question")
    for hero,seq in branches.items():
        expected = ["*NPCname $03"]+common[3:] if hero=="thomas" else common
        check(seq==expected, f"Wrong tavern address on {hero}")
    reply = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=59783").fetchone()[0])
    check(len(reply)==2 and reply[1]=="*pause","Changed reply")
    names = dict(db.execute("SELECT slot,archive_en FROM slots WHERE category='characters' AND slot IN (1,3)"))
    check(names=={1:"Ellen",3:"Thomas"},"Review default tavern names")
    return ("".join(common[:4]),"".join(common[5:-4]),names[1]+"?",names[3]+",",reply[0])


@dataclass(frozen=True)
class Exchange(arrival.Arrival):
    text: tuple
    named: tuple
    nickname: tuple
    shared: tuple
    answer: tuple
    masks: bytes

    @property
    def head(self):
        return HEAD+self.delta

    @property
    def join(self):
        return self.head+4+len(b"".join(self.named+self.nickname))

    @property
    def request_pause(self):
        return self.join+len(b"".join(self.shared))

    @property
    def reply(self):
        return self.request_pause+REPLY-TAIL

    @property
    def answer_pause(self):
        return self.reply+len(b"".join(self.answer))

    @property
    def end_delta(self):
        return self.answer_pause-END

    @property
    def tail_delta(self):
        return self.end_delta

    @property
    def resumes(self):
        return (self.head+4,self.request_pause-5)

    def translate_steps(self, steps):
        """Retain the original RAM fetches immediately after each live name."""
        for step in super().translate_steps(steps):
            if not step.startswith("FC"):
                yield step
                continue
            addr = int(step[:6],16)-relocation.BUS
            pc = addr-self.delta
            if pc < HEAD+4:
                yield step
            elif pc == HEAD+4:  # Thomas returns from 4A 03 to the comma.
                yield from arrival.dispatches(self.resumes[0],self.named[1:]+(b"\x4e",))
            elif pc == HEAD+6:
                yield from arrival.dispatches(self.join-len(b"".join(self.nickname)),self.nickname)
            elif pc == 0x3C19BE:
                yield from arrival.dispatches(self.join,self.shared[:-2])
            elif pc == 0x3C19C0:
                yield from arrival.dispatches(self.resumes[1],self.shared[-2:])
            elif TAIL <= pc < REPLY:
                yield f"{self.request_pause+pc-TAIL+relocation.BUS:06X}"+step[6:]
            elif pc == REPLY:
                yield from arrival.dispatches(self.reply,self.answer)
            elif pc >= END:
                yield f"{pc+self.end_delta+relocation.BUS:06X}"+step[6:]

    def control_delta(self,addr):
        return self.tail_delta

    def original_trace(self, rows):
        # The complete steps log checks every speech and nested RAM fetch.
        # Compare the separate control trace without duplicating those records.
        controls = []
        for tick,kind,value in rows:
            if kind in ("read","source"):
                continue
            if (kind=="caller" and value.split()[1]=="84A") or kind=="gate":
                fields = value.split()
                idx = 2 if kind=="caller" else 0
                addr = int(fields[idx],16)
                if (addr & 65535) >= (self.answer_pause & 65535):
                    fields[idx] = f"{addr-self.control_delta(addr)+self.delta:0{len(fields[idx])}X}"
                value = " ".join(fields)
            controls.append((tick,kind,value))
        return super().original_trace(controls)

    def extra_indices(self, hero, keep):
        prefix = (() if keep else self.named[1:]) if hero=="thomas" else self.nickname
        punct = self.shared[-2:-1] if hero=="ellen" and not keep else ()
        tokens = prefix+self.shared[:-3]+punct+self.answer
        return bytes(c-128 for token in tokens for c in token[1:])

    def verify_windows(self, folder, shots, rom, hero, keep):
        from .combined import LetteredPage
        nickname,body,ellen,thomas,reply = self.text
        custom = 0 if keep else tavern.ROUTES[hero][1]
        first = thomas if hero=="thomas" else nickname
        rows = (first,body,ellen)
        counts = (8 if custom==3 else 5 if hero=="thomas" else 3,8,8 if custom==1 else 4)
        tiles = [list(range(sum(counts[:i]),sum(counts[:i+1]))) for i in range(3)]
        page = LetteredPage(rows,(),glyphs=lettering.EXCHANGE)
        name_ink = None
        if custom in sinon.RENAMED:
            row = 0 if custom==3 else 2
            chars = sinon.RENAMED[custom]
            name_ink = {(14*i+x,y) for i,code in enumerate(chars) for x,y in font.glyph(rom,code)}
            name_ink.update((112+x,y) for x,y in page.ink(rows[row][-1]))
            # Eight Japanese letters use seven visible blocks and reserve one.
            tiles[row][-1] += 1
            for indices in tiles[row+1:]:
                for i in range(len(indices)):
                    indices[i] += 1
            from .opening_fit import SLOT
            page = LetteredPage(tuple(SLOT if i==row else t for i,t in enumerate(rows)),(),glyphs=lettering.EXCHANGE)
        data = (folder/"19CC.bin").read_bytes()
        tick = opening_english.verify_tiles(data,page,counts,name_ink=name_ink,tile_ids=tiles)
        lower = (folder/"lower.bin").read_bytes()
        check(tick==shots["19CC"] and lower[2:]==data[2:] and int.from_bytes(lower[:2],"little")==shots["19E2"],
              "Thomas disturbed the request")
        upper = LetteredPage((reply,),(),glyphs=lettering.EXCHANGE)
        tick = opening_english.verify_tiles((folder/"19E2.bin").read_bytes(),upper,(9,),starts=(tiles[-1][-1]+2,))
        check(tick==shots["19E2"], "Stale reply")
        addresses = list(range(256)) if hero=="thomas" and keep else []
        if custom!=1:
            addresses.extend(range(256,448))
        check((folder/"names.bin").read_bytes()==b"".join(struct.pack("<H",i) for i in addresses),
              "Wrong default name masks")
        stack = [row.split() for row in (folder/"stack.tsv").read_text().splitlines()]
        expected = [(self.resumes[0],4 if keep else 8)] if hero=="thomas" else []
        expected.append((self.resumes[1],8 if custom==1 else 3))
        check(len(stack)>=len(expected), "Missing name return")
        for n,(resume,length) in enumerate(expected):
            check(stack[n][1:5]==["1",f"{resume+relocation.BUS:06X}",f"{sinon.END+self.tail_delta & 65535:04X}",
                                  f"{0xD56D+length:04X}"], "Wrong name return or length")


def compile_event(rom, scene, text, glyphs):
    check(scene.data[HEAD+scene.delta-arrival.TARGET:]==rom[HEAD:sinon.END], "Changed arrival branch")
    nickname,body,ellen,thomas,reply = text
    check(tuple(latin.compose(t,glyphs)[1] for t in text)==(26,100,32,44,70),"Changed exchange widths")
    def blocks(t,n):
        return tuple(cartridge.encode_blocks(t,n,glyphs))
    blank,br = b"\x50",b"\x24"
    nick = (*blocks(nickname,2),blank)
    named = (b"\x4a\x03",*blocks(",",1))
    # Skip the final padding block to keep the frame without scrolling a full name.
    shared = (br,*blocks(body,7),blank,br,b"\x4a\x01",*blocks("?",1),b"\x4e\x01\x50")
    answer = (*blocks(reply,5),blank,blank,blank,blank)
    def skip(tokens):
        return bytes((0x4e,len(b"".join(tokens))))
    direct = (*named,skip(nick))
    data = (scene.data[:HEAD+scene.delta-arrival.TARGET]+b"".join((skip(direct),*direct,*nick,*shared))
            +rom[TAIL:REPLY]+b"".join(answer)+rom[END:sinon.END])
    masks = name_window.default_masks(thomas,glyphs,4)+name_window.default_masks(ellen,glyphs,3)
    pool = relocation.banks(rom)["3C"]
    check(arrival.TARGET+len(data)<=MASKS and MASKS+len(masks)<=pool["end"]+pool["ff_bytes"]
          and rom[arrival.TARGET:arrival.TARGET+len(data)]==b"\xff"*len(data)
          and rom[MASKS:MASKS+len(masks)]==b"\xff"*len(masks),"Unsafe exchange placement")
    return Exchange(scene.lines,scene.welcome,scene.rain,data,text,named,nick,shared,answer,masks)
