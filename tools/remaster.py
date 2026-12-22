"""Readers for the supplied Unity 2017 TextAssets and the RS3 streaming archive."""
import struct


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def u32(buf, offset):
    return struct.unpack_from("<I", buf, offset)[0]


def unity_text(buf):
    _, size, version, base = struct.unpack_from(">4I", buf)
    check(size == len(buf) and version == 17 and buf[16] == 0, "Unsupported Unity container")
    end = buf.find(b"\0", 20, 100)
    check(end >= 20, "Missing Unity version")
    engine = buf[20:end].decode()
    check(buf[end + 5] == 0, "Expected stripped type trees")
    pos = end + 6
    count = u32(buf, pos)
    pos += 4
    classes = []
    for _ in range(count):
        cid = u32(buf, pos)
        classes.append(cid)
        pos += 23 + (16 if cid == 114 else 0)
    count = u32(buf, pos)
    pos = (pos + 7) & ~3
    check(pos + count * 20 <= base, "Object directory overrun")
    assets = {}
    for path_id, rel, length, kind in struct.iter_unpack("<qIII", buf[pos:pos+count*20]):
        start = base + rel
        stop = start + length
        check(stop <= size and kind < len(classes), f"Invalid Unity object {path_id}")
        if classes[kind] != 49:
            continue
        n = u32(buf, start)
        field = start + 4 + ((n + 3) & ~3)
        check(field + 4 <= stop, f"Invalid asset name length at {start}")
        name = buf[start+4:start+4+n].decode()
        offset = field + 4
        length = u32(buf, field)
        check(offset + length <= stop, f"Short asset {name}")
        if name.startswith(("r3", "bmd_", "btl_", "breath_")):
            check(name not in assets, f"Repeated asset {name}")
            assets[name] = (path_id, offset, buf[offset:offset+length].decode("utf-8"))
    return engine, assets


def directory(idx, size):
    tag, length, count, unit, tag2, block = struct.unpack_from("<4sIII4sI", idx)
    check((tag, length, unit, tag2) == (b"THDR", 8, 16, b"TFIL"), "Unexpected archive header")
    check(block == count * 12 + 4 and len(idx) == count * 12 + 32, "Unexpected archive size")
    entries = {key: (offset * unit, n) for key, offset, n in
               struct.iter_unpack("<III", idx[24:-8])}
    check(len(entries) == count, "Duplicate archive key")
    cursor = unit
    for start, n in sorted(entries.values()):
        check(start == cursor and start + n <= size, f"Archive bounds error at {start}")
        cursor = (start + n + unit - 1) // unit * unit
    check(cursor == size, "Archive length disagrees with index")
    return entries


def records(index, data, pos, last_id=None, count=None, start=0):
    """Offsets are cumulative UTF-8 byte ends, including across group boundaries."""
    items = {}
    previous = 0
    while (len(items) < count if count is not None else previous < last_id):
        key, end = struct.unpack_from("<II", index, pos)
        pos += 8
        check(previous < key and (last_id is None or key <= last_id), "Unordered text IDs")
        check(start <= end <= len(data), f"Invalid string boundary for {key}")
        items[key] = data[start:end].decode()
        previous, start = key, end
    return items, pos, start


def groups(index, data):
    pos = start = 0
    result = []
    while pos < len(index):
        # Some IDs are absent. Each header gives the last ID, not the row count.
        items, pos, start = records(index, data, pos + 4, u32(index, pos), start=start)
        result.append(items)
    check(start == len(data), "Unconsumed group text")
    return result


def narrative(buf):
    count, = struct.unpack_from("<H", buf)
    data = buf[2+count*8:]
    result, _, end = records(buf, data, 2, count=count)
    check(end == len(data), "Unconsumed narrative text")
    return result


GROUP_NAMES = (
    "characters enemies places items item_help formations formation_help titles "
    "skills enemy_skills skill_help formation_skills formation_skill_help system "
    "teams trade_routes companies goods goods_help trade_actions trade_action_help "
    "trade_events industries industry_help town_help army_formations army_formation_help "
    "army_orders army_order_help army_roles log_titles regions final_battle"
).split()

# Japanese first. Keep archive keys so each record can be traced to its source.
STREAMS = {
    "group_index": (0x7B4AD8F4, 0xA6BDBA9F),
    "group_data": (0x7F4A41E8, 0x849AE63B),
    "narrative": (0x4B470DE0, 0x7EAA7B9C),
    "battle": (0x32AB209F, 0x20E4BF96),
    "credits": (0x86139BDA, 0x943EBCC4),
}


def stream_tables(entries, buf):
    def get(key):
        offset, n = entries[key]
        return buf[offset:offset+n]

    tables = {}
    for lang in range(2):
        def read(name):
            return get(STREAMS[name][lang])

        grouped = groups(read("group_index"), read("group_data"))
        check(len(grouped) == len(GROUP_NAMES), "Unexpected group count")
        localized = dict(zip(GROUP_NAMES, grouped))
        localized["narrative"] = narrative(read("narrative"))
        localized["battle"] = dict(enumerate(read("battle").decode().splitlines()))
        credits = {}
        for line in read("credits").decode().splitlines():
            key, value = line.split("\t", 1)
            check(int(key) not in credits, "Duplicate credit ID")
            credits[int(key)] = value
        localized["credits"] = credits
        for name, values in localized.items():
            for key, value in values.items():
                tables.setdefault(name, {}).setdefault(key, [None, None])[lang] = value
    return tables


def event_rows(script):
    label = ""
    for i, raw in enumerate(script.splitlines(), 1):
        fields = raw.split("|")
        # Preserve the appended item table and the blank line without treating them as events.
        if len(fields) != 4:
            check(len(fields) == 3 or not raw, f"Unexpected script row {i}")
            yield i, raw, None, None, None, None, None
            continue
        tag, command, ja, en = fields
        if tag:
            label = tag
        yield i, raw, label, tag, command, ja, en


def messages(rows):
    """Group adjacent language cells. Their pauses and newlines are asynchronous."""
    block = []
    context = ""
    for row in list(rows) + [(None,) * 7]:
        i, raw, label, tag, cmd, ja, en = row
        action = (cmd or "").strip()
        choice = action == "option"
        if block and (action or tag or not (ja or en)):
            yield block[0][0], block[-1][0], block[0][2], context, (
                "choice" if block[0][4].strip() == "option" else "text"
            ), [r[5] for r in block], [r[6] for r in block]
            block = []
        if tag:
            context = ""
        if action and not choice and not action.startswith(";"):
            context = action
        if (choice or not action) and (ja or en):
            block.append(row)
