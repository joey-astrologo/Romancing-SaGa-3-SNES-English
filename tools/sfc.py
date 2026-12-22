"""Rev 1 file offsets. All associations here are hypotheses until traced in game."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
import re
import struct

from .remaster import check

SHA256 = "3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897"
# category, base, record size, number of slots, additional Unity source
FIXED = [
    ("formations", 0x3D0000, 10, 32, None),
    ("items", 0x3D0280, 8, 256, "r3itemname"),
    ("enemies", 0x3D0A80, 8, 320, None),
    ("characters", 0x3D1480, 8, 256, "r3npcname"),
    ("titles", 0x3D1C80, 10, 28, None),
    ("places", 0x3D1DC0, 10, 256, "r3mapname"),
    ("skills", 0x3D27C0, 10, 256, None),
    ("enemy_skills", 0x3D31C0, 10, 256, None),
    ("formation_skills", 0x3D3BC0, 10, 64, None),
    ("companies", 0x3D3E40, 14, 203, None),
    ("teams", 0x3D5960, 8, 16, None),
]
BANKS = (0x3A0000, 0x3B0000, 0x3C0000)
OPENING = {59172: 0x3C1430, 59200: 0x3C1484, 59209: 0x3C14A7, 59222: 0x3C14DA}
# Confirmed at the event reader or the business text renderer in Mesen.
RENDERED = {
    0x3BEC8F: (b"\x22\x27", "交"), 0x3BED87: (b"\x23\xC3", "抗"),
    0x3D7D0A: (b"\x22\xE9", "値"), 0x3D7D10: (b"\x23\x6E", "額"),
    0x3D7D28: (b"\x23\x6F", "求"), 0x3D7D4E: (b"\x20\xE7", "情"),
    0x3D7D50: (b"\x20\xE3", "報"), 0x3D7D57: (b"\x21\xAF", "件"),
    0x3D7D5F: (b"\x22\x03", "盟"), 0x3D7D63: (b"\x22\xAC", "総"),
    0x3D7D71: (b"\x23\x0D", "／"), 0x3D7D7D: (b"\x22\xA4", "想"),
    0x3D898C: (b"\x23\x0F", "："),
}
CONTROL = {"*newline": b"\x24", "*pause": b"\x2c"}
NPC = re.compile(r"\*NPCname \$([0-9A-Fa-f]{2})")


def tokenize(raw):
    i = 0
    while i < len(raw):
        n = 2 if 0x20 <= raw[i] <= 0x23 else 1
        check(i + n <= len(raw), "Truncated double-byte character")
        yield raw[i:i+n]
        i += n


@dataclass
class Slot:
    category: str
    slot: int
    offset: int
    raw: bytes
    tokens: list
    ja: str
    en: str
    alt_ja: str
    alt_en: str

    @property
    def conflict(self):
        return bool((self.ja and self.alt_ja and self.ja != self.alt_ja) or
                    (self.en and self.alt_en and self.en != self.alt_en))


def slots(rom, assets, tables):
    for category, base, width, count, asset in FIXED:
        other = assets[asset][2].splitlines()[2:] if asset else None
        check(not asset or len(other) == count, f"Unexpected row count for {asset}")
        for i in range(count):
            pos = base + i * width
            raw = rom[pos:pos+width]
            tokens = list(tokenize(raw))
            while tokens and tokens[-1] == b"P":
                tokens.pop()
            ja, en = tables[category].get(i + 1, (None, None))
            aj, ae = other[i].split("|")[:2] if other else (None, None)
            yield Slot(category, i, pos, raw, tokens, ja, en, aj, ae)


def pointers(rom):
    for bank in BANKS:
        prior = -1
        for i, (delta,) in enumerate(struct.iter_unpack("<H", rom[bank:bank+0x800])):
            check(prior <= delta < 0xF800, f"Unexpected pointer at {bank+2*i:06X}")
            yield bank, i, bank + 2*i, bank + 0x800 + delta
            prior = delta


def symbols(cells):
    """Preserve unsupported directives as whole tokens. Do not guess their bytecodes."""
    result = []
    for cell in cells:
        if cell.startswith(";"):
            continue
        if cell.startswith("*"):
            result.append(cell.split(";")[0].strip())
        else:
            result.extend(cell)
    return result


def control(token):
    if token in CONTROL:
        return CONTROL[token]
    match = NPC.fullmatch(token)
    if match:
        return bytes([0x4A, int(match[1], 16)])
    return None


def fixed_votes(records):
    votes = defaultdict(Counter)
    for rec in records:
        text = rec.alt_ja or rec.ja
        if not text or rec.conflict or len(text) != len(rec.tokens):
            continue
        # Kana spellings sometimes replace two-byte kanji in the remaster.
        if any(len(t) == 2 and "ぁ" <= c <= "ヿ" for t, c in zip(rec.tokens, text)):
            continue
        for code, char in zip(rec.tokens, text):
            votes[code][char] += 1
    return votes


def best(votes):
    return {code: counts.most_common(1)[0][0] for code, counts in votes.items()
            if len(counts) == 1 or counts.most_common(2)[0][1] > counts.most_common(2)[1][1]}


def seed(rom, blocks, votes):
    mapping = best(votes)
    mapping[b"P"] = "　"
    for i in range(10):
        mapping[bytes([0x23, i])] = chr(0xFF10 + i)
    # These four offsets were located with independent kana fragments in the opening.
    seen = set()
    for line, _, _, _, _, ja, _ in blocks:
        if line not in OPENING:
            continue
        seen.add(line)
        pos = OPENING[line]
        for symbol in symbols(ja):
            raw = control(symbol)
            if raw:
                check(rom.startswith(raw, pos), f"Opening control mismatch at {pos:06X}")
            else:
                raw = next(tokenize(rom[pos:pos+2]))
                check(mapping.get(raw, symbol) == symbol, f"Opening mismatch at {pos:06X}")
                mapping[raw] = symbol
                votes[raw][symbol] += 1
            pos += len(raw)
    check(seen == set(OPENING), "Opening messages changed")
    return mapping


def reverse(mapping):
    by_char = defaultdict(list)
    for code, char in mapping.items():
        by_char[char].append(code)
    return {char: values[0] for char, values in by_char.items() if len(values) == 1}


def event_ranges(rom):
    # Rev 1 routine at file offset 0x1B4C uses the previous end as the next start.
    for bank, slot, offset, end in pointers(rom):
        if slot == 0:
            start = bank + 0x800
        yield ((bank - BANKS[0]) >> 6) + slot, offset, start, end
        start = end


def search_space(rom):
    ends = defaultdict(list)
    for bank, _, _, end in pointers(rom):
        ends[bank].append(end)
    return [(bank + 0x800, rom[bank+0x800:limits[-1]], limits) for bank, limits in ends.items()]


def occurrences(parts, space):
    """Keep overlaps and never span a bank or its suspected pointer table."""
    for start, data, ends in space:
        pos = data.find(parts)
        while pos >= 0:
            offset = start + pos
            if offset + len(parts) <= ends[bisect_right(ends, offset)]:
                yield offset
            pos = data.find(parts, pos + 1)


def learn(space, blocks, mapping, votes):
    # Infer unknown characters only when a long known fragment anchors the entire
    # run and multiple distinct Japanese strings independently support the pair.
    examples = {tuple(symbols(row[5])) for row in blocks}
    for _ in range(5):
        inv = reverse(mapping)
        evidence = defaultdict(Counter)
        for seq in sorted(examples):
            codes = [control(c) or inv.get(c) for c in seq]
            if None not in codes or codes.count(None) > len(seq)//3:
                continue
            if any(c.startswith("*") and not code for c, code in zip(seq, codes)):
                continue
            # Pick the longest contiguous sequence of known bytes as an anchor.
            runs = [m.span() for m in re.finditer("1+", "".join("1" if x else "0" for x in codes))]
            a, b = max(runs, key=lambda span: span[1]-span[0])
            anchor = b"".join(codes[a:b])
            if b-a < 4 or len(anchor) < 6:
                continue
            hits = list(occurrences(anchor, space))
            if len(hits) != 1:
                continue
            start = hits[0]
            base, data, limits = next(item for item in space if item[0] <= start < item[2][-1])
            end_index = bisect_right(limits, start)
            floor = limits[end_index-1] - base if end_index else 0
            # Unknown kanji consume two bytes. Reject ambiguous parse boundaries.
            unknown = [c for c, code in zip(seq, codes) if not code]
            pattern = re.compile(b"".join(re.escape(code) if code else
                rb"([\x20-\x23].|[\x50-\xff])" for code in codes), re.S)
            stop = start - base - sum(len(c or b"?") for c in codes[:a])
            parses = []
            for pos in range(max(floor, stop-codes[:a].count(None)), stop+1):
                match = pattern.match(data, pos)
                if not match or base + match.end() > limits[end_index]:
                    continue
                proposed = {}
                for code, char in zip(match.groups(), unknown):
                    if code in mapping or proposed.get(code, char) != char:
                        break
                    if len(code) == 2 and "ぁ" <= char <= "ヿ":
                        break
                    proposed[code] = char
                else:
                    parses.append(proposed)
            if len(parses) == 1:
                for code, char in parses[0].items():
                    evidence[code][char] += 1
        before = len(mapping)
        for code, counts in evidence.items():
            if len(counts) == 1 and sum(counts.values()) >= 2:
                mapping[code] = next(iter(counts))
                votes[code].update(counts)
        if len(mapping) == before:
            break


def match_symbols(row):
    seq = symbols(row[5])
    if row[0] == 63203:
        # The SFC wraps automatically at the first remaster line break.
        # The second break is explicit. Preserve both in the original cells.
        check(seq.count("*newline") == 2, "Unexpected phames1 layout")
        seq.remove("*newline")
    return tuple(seq)


def align(blocks, space, mapping):
    inv = reverse(mapping)
    sequences = [match_symbols(r) for r in blocks]
    frequency = Counter(sequences)
    for row, seq in zip(blocks, sequences):
        codes = [control(c) or inv.get(c) for c in seq]
        unsupported = any(c.startswith("*") and not code for c, code in zip(seq, codes))
        text_len = sum(not c.startswith("*") for c in seq)
        hits = []
        if unsupported:
            status = "unsupported_control"
        elif not text_len:
            status = "no_japanese_text"
        elif None in codes:
            status = "unknown_glyph"
        elif text_len < 3:
            status = "short"
        else:
            hits = list(occurrences(b"".join(codes), space))
            if not hits:
                status = "no_hit"
            elif len(hits) > 1 or frequency[seq] > 1:
                status = "ambiguous"
            elif row[0] in OPENING:
                status = "seed"
            else:
                status = "unique_candidate"
        yield row, status, frequency[seq], hits, codes


def decode(tokens, mapping):
    inv = reverse(mapping)
    return [mapping[t] if t in mapping and inv.get(mapping[t]) == t
            else "<" + t.hex().upper() + ">" for t in tokens]


def encode(parts, mapping):
    inv = reverse(mapping)
    return b"".join(bytes.fromhex(c[1:-1]) if c.startswith("<") and len(c) > 1
                    else inv[c] for c in parts)


# Each array includes a final sentinel offset. See Rev 1 readers 0542B0 and 043AAB.
VARIABLE = [("help", 0x3D6000, 0x3D6200, 185), ("business", 0x3D7800, 0x3D7D00, 536)]
SKILL_LOOKUP = 0x3E94C3


def skill_help(rom):
    """Map the 256 SFC skill IDs to help slots. FF means no entry for this reader."""
    data = rom[SKILL_LOOKUP:SKILL_LOOKUP+256]
    check(len(data) == 256, "Truncated skill help lookup")
    for skill, value in enumerate(data):
        check(value == 255 or value < VARIABLE[0][3], f"Invalid help slot for skill {skill}")
        yield skill, SKILL_LOOKUP + skill, None if value == 255 else value


def descriptions(rom, mapping):
    for section, index, base, count in VARIABLE:
        offsets = struct.unpack_from(f"<{count+1}H", rom, index)
        check(offsets[0] == 0 and offsets[-1] < 0x2000, "Unexpected description range")
        for i, (start, end) in enumerate(zip(offsets, offsets[1:])):
            check(start <= end, "Description offsets out of order")
            raw = rom[base+start:base+end]
            yield section, i, base + start, raw, decode(tokenize(raw), mapping)


def rebuild(rom, recs, mapping, matches, extra_spans=()):
    """Reconstruct fixed records, pointer words and matched spans in memory."""
    rebuilt = bytearray(rom)
    covered = bytearray(len(rom))

    def put(pos, value):
        check(rom.startswith(value, pos), f"Round trip mismatch at {pos:06X}")
        rebuilt[pos:pos+len(value)] = value
        covered[pos:pos+len(value)] = b"\1" * len(value)

    for rec in recs:
        raw = encode(decode(rec.tokens, mapping), mapping)
        check(len(raw) <= len(rec.raw), "Slot overflow")
        put(rec.offset, raw.ljust(len(rec.raw), b"P"))
    for _, addr, slot in skill_help(rom):
        put(addr, bytes([255 if slot is None else slot]))
    indexes = {section: index for section, index, _, _ in VARIABLE}
    for section, slot, pos, raw, parts in descriptions(rom, mapping):
        if slot == 0:
            size = 0
            put(indexes[section], bytes(2))
        encoded = encode(parts, mapping)
        check(len(encoded) == len(raw), "Description size changed")
        put(pos, encoded)
        size += len(encoded)
        put(indexes[section] + 2*(slot+1), struct.pack("<H", size))
    for event_id, pos, start, end in event_ranges(rom):
        if event_id % 1024 == 0:
            size = 0
        size += end - start
        put(pos, struct.pack("<H", size))
    for _, _, _, hits, codes in matches:
        for pos in hits:
            put(pos, b"".join(codes))
    for pos, data in extra_spans:
        put(pos, data)
    check(rebuilt == rom, "ROM comparison failed")
    return sum(covered)
