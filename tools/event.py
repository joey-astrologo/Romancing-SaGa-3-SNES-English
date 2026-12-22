"""Shared storage and fixed-location assembly for decoded Japanese Rev 1 events."""
from dataclasses import dataclass
import hashlib
import json
import struct

from . import sfc
from .remaster import check


@dataclass(frozen=True)
class Instruction:
    op: str
    args: tuple = ()


def encode_one(instruction, inverse, forms):
    op, args = instruction.op, instruction.args
    if op == "speech":
        text = bytearray()
        for symbol in args:
            code = sfc.control(symbol) or inverse.get(symbol)
            check(code is not None, f"Unencodable symbol {symbol!r}")
            text.extend(code)
        return bytes(text)
    check(op in forms, f"Unknown instruction {op}")
    code, fmt = forms[op]
    try:
        return code.to_bytes(2 if code > 255 else 1, "big") + struct.pack(fmt, *args)
    except struct.error as exc:
        raise ValueError(f"Invalid arguments for {op}") from exc


@dataclass(frozen=True)
class Event:
    number: int
    start: int
    end: int
    base: int
    pointers: int
    digest: str
    lines: tuple

    def boundaries(self, rom):
        previous, current = struct.unpack_from("<HH", rom, self.pointers)
        check((self.base+previous, self.base+current) == (self.start, self.end),
              f"Wrong event {self.number:03X} pointer bounds")

    def assemble(self, program, mapping, encode):
        inverse = sfc.reverse(mapping)
        result = bytearray()
        layout = []
        for instruction in program:
            encoded = encode(instruction, inverse)
            layout.append((self.start + len(result), len(encoded), instruction))
            result.extend(encoded)
        check(self.start + len(result) == self.end,
              f"Event {self.number:03X} size changed to {len(result)}")
        return bytes(result), layout

    def save(self, db, rom, mapping, decode, assemble):
        self.boundaries(rom)
        program = decode(rom[self.start:self.end], mapping)
        data, layout = assemble(program, mapping)
        check(data == rom[self.start:self.end], f"Event {self.number:03X} round trip failed")
        lines = iter(self.lines)
        for offset, size, ins in layout:
            line = next(lines) if ins.op == "speech" else None
            if line is not None:
                rows = db.execute("""SELECT offset,size,ja_cells FROM event_matches JOIN messages USING(line)
                                     WHERE event_id=? AND line=?""", (self.number, line)).fetchall()
                check(len(rows) == 1 and rows[0][:2] == (offset, size)
                      and tuple(sfc.symbols(json.loads(rows[0][2]))) == ins.args,
                      f"Speech disagrees with remaster line {line}")
            db.execute("INSERT INTO event_instructions VALUES (?,?,?,?,?,?)",
                       (self.number, offset, size, ins.op, json.dumps(ins.args, ensure_ascii=False), line))
        return self.start, data

    def reassemble(self, db, rom, assemble):
        """Rebuild from saved instructions, replacing both cumulative boundary words."""
        self.boundaries(rom)
        mapping = {bytes.fromhex(k): v for k,v in db.execute("SELECT code,glyph FROM glyphs")}
        rows = db.execute("""SELECT offset,size,opcode,arguments,line FROM event_instructions
                             WHERE event_id=? ORDER BY offset""", (self.number,)).fetchall()
        program = [Instruction(op, tuple(json.loads(args))) for _,_,op,args,_ in rows]
        data, layout = assemble(program, mapping)
        check([(p,n) for p,n,_ in layout] == [row[:2] for row in rows], "Instruction boundary changed")
        check(tuple(row[4] for row in rows if row[4] is not None) == self.lines, "Speech references changed")
        check(hashlib.sha256(data).hexdigest() == self.digest, f"Event {self.number:03X} program changed")
        pointers = struct.pack("<HH", self.start-self.base, self.start+len(data)-self.base)
        rebuilt = (rom[:self.pointers] + pointers + rom[self.pointers+4:self.start]
                   + data + rom[self.end:])
        check(rebuilt == rom, "Rebuilt Japanese image differs from input")
        return rebuilt, layout
