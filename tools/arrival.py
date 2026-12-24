"""First two speeches of the Sinon tavern, followed by the original name branch."""
from dataclasses import dataclass
import hashlib
import json

from . import cartridge, latin, lettering, opening_english, relocation, sinon
from .remaster import check

TARGET = 0x3CE400
GREETING, PAUSE = 0x3C1944, 0x3C1950
WEATHER, WAIT = 0x3C196F, 0x3C1999


def english(db):
    rows = db.execute("""SELECT line,offset,size,en_cells FROM event_instructions
        JOIN messages USING(line) WHERE event_id=0x84A AND line IN (59681,59695,59701)
        ORDER BY offset""").fetchall()
    check([row[:3] for row in rows] == [(59681,GREETING,13),(59695,WEATHER,42),(59701,WAIT+2,1)],
          "Check the Sinon speech boundaries")
    greeting, weather, pause = ([s for s in json.loads(row[3]) if s] for row in rows)
    check(len(greeting)==2 and greeting[1:]==pause==["*pause"] and len(weather)==1,
          "Changed Steam arrival controls")
    words = weather[0].split()
    lines = (" ".join(words[:7]), " ".join(words[7:13]), " ".join(words[13:]))
    check(" ".join(lines) == weather[0], "Unexpected weather spacing")
    return (greeting[0], *lines)


@dataclass(frozen=True)
class Arrival:
    lines: tuple
    welcome: tuple
    rain: tuple
    data: bytes

    @property
    def start(self):
        return TARGET + GREETING - sinon.START

    @property
    def pause(self):
        return self.start + sum(map(len,self.welcome))

    @property
    def weather(self):
        return self.pause + WEATHER - PAUSE

    @property
    def wait(self):
        return self.weather + sum(map(len,self.rain))

    @property
    def delta(self):
        return self.wait - WAIT

    @property
    def indices(self):
        return bytes(c-128 for token in self.welcome+self.rain for c in token[1:])

    def translate_steps(self, steps):
        """Replace just the two speech runs in the Japanese dispatch model."""
        for step in steps:
            if not step.startswith("FC"):
                yield step
                continue
            pc = int(step[:6],16)-relocation.BUS
            if GREETING <= pc < PAUSE:
                if pc == GREETING:
                    yield from dispatches(self.start,self.welcome)
                continue
            if WEATHER <= pc < WAIT:
                if pc == WEATHER:
                    yield from dispatches(self.weather,self.rain)
                continue
            delta = (TARGET-sinon.START if pc < GREETING else
                     self.pause-PAUSE if pc < WEATHER else self.delta)
            yield f"{pc+relocation.BUS+delta:06X}" + step[6:]

    def original_trace(self, rows):
        """Restore the stock bank FC addresses of the unmodified second half."""
        result = []
        end = TARGET+len(self.data)
        for tick,kind,value in rows:
            parts = value.split()
            if kind == "event" and parts[0] == "84A":
                check(value == f"84A FC E400 {end&65535:04X}", "Wrong arrival bounds")
                value = "84A FC 192C 1B63"
            elif (kind == "caller" and parts[1]=="84A" or kind == "gate" or
                  kind == "read" and parts[0].startswith("FCE")):
                idx = 2 if kind == "caller" else 0
                addr = int(parts[idx],16)
                if kind == "gate":
                    addr += 0xFC0000
                check(self.wait+relocation.BUS <= addr < end+relocation.BUS, "Wrong tavern address")
                parts[idx] = f"{addr-self.delta:06X}"[2 if kind=="gate" else 0:]
                value = " ".join(parts)
            result.append((tick,kind,value))
        return result

    def verify_render(self, folder, shots, extra=b""):
        from .combined import LetteredPage
        for key,lines,blocks,slots,height in (
                ("1950",self.lines[:1],(9,),9,3), ("199B",self.lines[1:],(13,13,10),14,4)):
            page = LetteredPage(lines,(),glyphs=lettering.TAVERN)
            data = (folder/(key+".bin")).read_bytes()
            tick = opening_english.verify_tiles(data,page,blocks,slots=slots,height=height)
            check(tick == shots[key], "Stale tavern tiles")
        widths = bytes(i+j for i in self.indices+extra for j in (0,1))
        check((folder/"widths.bin").read_bytes()==widths, "Unexpected tavern width reads")


def compile_event(rom, lines, glyphs):
    check(hashlib.sha256(rom[sinon.START:sinon.END]).hexdigest() == sinon.SPEC.digest,
          "Changed Japanese event 84A")
    check(len(lines)==4 and set("".join(lines)) <= glyphs.keys(), "Incomplete tavern alphabet")
    widths = tuple(latin.compose(line,glyphs)[1] for line in lines)
    check(tuple((w+15)//16 for w in widths) == (8,13,13,9), "Unexpected arrival line widths")
    rows = [tuple(cartridge.encode_blocks(line,n,glyphs,limit=14)) for line,n in zip(lines,(8,13,13,9))]
    # Transparent final draws keep the original 9 and 38 dispatch frames.
    # Leave the original wait 2B 08 and both button pauses untouched.
    welcome = (*rows[0], b"\x50")
    rain = (*rows[1], b"\x24", *rows[2], b"\x24", *rows[3], b"\x50")
    data = (rom[sinon.START:GREETING] + b"".join(welcome) + rom[PAUSE:WEATHER]
            + b"".join(rain) + rom[WAIT:sinon.END])
    pool = relocation.banks(rom)["3C"]
    check(pool["end"] <= TARGET and TARGET+len(data) <= pool["end"]+pool["ff_bytes"]
          and rom[TARGET:TARGET+len(data)] == b"\xff"*len(data), "Unsafe tavern placement")
    return Arrival(lines,welcome,rain,data)


def dispatches(start, tokens):
    for token in tokens:
        yield f"{start+relocation.BUS:06X} {token[0]:02X}"
        start += len(token)
