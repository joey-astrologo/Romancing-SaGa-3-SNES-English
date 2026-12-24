"""One selector and one proportional font for the room, opening, ride and tavern."""
from dataclasses import dataclass, field

from . import arrival, exchange, font, kitchen, lettering, opening_english, opening_fit, ride, ship, tavern_end
from . import cartridge, finale, latin, name_window, opening, opening_relocation as move, relocation, room, selector
from .remaster import check

# These options also select the matching execution and font read observers.
VARIANTS = {
    "combined": dict(storage=False, directory=False),
    "bold": dict(storage=False, directory=False, face=lettering.BOLD),
    "storage": dict(storage=True, directory=False),
    "directory": dict(storage=False, directory=True),
    "integrated": dict(storage=True, directory=True),
}


@dataclass(frozen=True)
class LetteredPage(opening_english.Page):
    glyphs: dict = field(default_factory=dict,repr=False)

    def ink(self, line):
        return latin.compose(line,self.glyphs)[0] if line else set()


def reletter(page, glyphs):
    # Each boundary repeats one glyph. Keeping each row's block count preserves
    # its byte length, but the individual markers can move within that row.
    tokens = list(page.tokens)
    original = {c:latin.OPENING[c] for c in glyphs}
    def payload(token):
        return 0x50 <= token[0] <= 0x5F and len(token)>1

    cursor = 0
    for line in page.lines:
        if not line or line == opening_fit.SLOT:
            continue
        blocks = (opening_fit.width(line)+15)//16
        while cursor<len(tokens) and not payload(tokens[cursor]):
            cursor += 1
        old = tokens[cursor:cursor+blocks]
        check(old == list(cartridge.encode_blocks(line,blocks,original)), "Changed opening row")
        new = list(cartridge.encode_blocks(line,blocks,glyphs))
        check(len(b"".join(new)) == len(b"".join(old)), "Opening row changed length")
        tokens[cursor:cursor+blocks] = new
        cursor += blocks
    check(not any(map(payload,tokens[cursor:])), "Unmapped opening letters")
    return LetteredPage(page.lines,tuple(tokens),page.start,glyphs)


def menu_lines(lines, glyphs):
    menu = []
    for text,_,_ in lines:
        ink,width = latin.compose(text,glyphs)
        menu.append((text,width,font.tiles(ink,font.PREVIEW_BLOCKS)))
    return menu


def build(rom, layout, study, room_layout, lines, *, storage=False, directory=False, face=None, ride_lines=None, arrival_lines=None, exchange_lines=None, kitchen_lines=None, ship_lines=None, ending_lines=None):
    script, pages, glyphs, upper, final = finale.program(rom, layout, study)
    # Preserve all opening indices. Re-encode the room using the shared table.
    glyphs.update(latin.GLYPHS)
    if face is not None:
        check(glyphs.keys() <= face.keys(), "Incomplete alphabet")
        glyphs = {c:face[c] for c in glyphs}
        changed = tuple(reletter(page, glyphs) for page in pages)
        data = bytearray(script)
        for old, new in zip(pages, changed):
            offset = old.start - move.START
            payload = b"".join(old.tokens)
            check(data.startswith(payload, offset), "Opening page moved")
            data[offset:offset+len(payload)] = b"".join(new.tokens)
        script, pages = bytes(data), changed
    text, records = cartridge.program(room_layout, lines, glyphs)
    room_end = relocation.START + len(text)
    opening_end = move.START + len(script)
    edits = relocation.edits(rom, text)
    extra = relocation.event_edits(rom, opening, move.CODE, move.START, script)
    rows = [(room.EVENT, relocation.START, room_end), (opening.EVENT, move.START, opening_end)]
    check(room_end <= cartridge.LETTERS, "Combined room overlap")
    if not directory:
        fixed = relocation.selector(*rows[0], rows[1])
        check(relocation.CODE+len(fixed) <= relocation.START, "Combined selector overlap")
        edits[1] = (relocation.CODE, fixed)
    edits.append(extra[2])
    if ride_lines is not None:
        check(directory and storage and face == lettering.BOLD, "Expected integrated Bold cartridge")
        glyphs = {**glyphs, **lettering.EXTENDED}
        horse = ride.compile_event(rom, ride_lines, glyphs)
        edits.append((ride.TARGET, horse.data))
        rows.append((ride.EVENT, ride.TARGET, ride.TARGET + len(horse.data)))
    arrival_span = resumes = None
    check(ending_lines is None or ship_lines is not None, "Tavern ending requires the ship")
    check(ship_lines is None or kitchen_lines is not None, "Ship requires kitchen")
    check(kitchen_lines is None or exchange_lines is not None, "Kitchen requires exchange")
    check(exchange_lines is None or arrival_lines is not None, 'Exchange requires arrival')
    if arrival_lines is not None:
        check(ride_lines is not None, "Tavern requires the ride cartridge")
        glyphs.update(lettering.TAVERN)
        scene = arrival.compile_event(rom,arrival_lines,glyphs)
        if exchange_lines is not None:
            glyphs.update(lettering.EXCHANGE)
            scene = exchange.compile_event(rom,scene,exchange_lines,glyphs)
            resumes = scene.resumes
            if ending_lines is None:
                edits.append((exchange.MASKS,scene.masks))
            if kitchen_lines is not None:
                scene = kitchen.compile_event(rom,scene,kitchen_lines,glyphs)
                resumes = scene.kitchen_resumes
                if ship_lines is not None:
                    glyphs.update(lettering.SHIP)
                    scene = ship.compile_event(rom,scene,ship_lines,glyphs)
                    resumes = scene.ship_resumes
                    if ending_lines is None:
                        edits.append((ship.MASKS,scene.ship_masks))
                    else:
                        glyphs.update(lettering.TAVERN_END)
                        scene = tavern_end.compile_event(rom,scene,ending_lines,glyphs)
                        resumes = scene.ending_resumes
                        edits.append((tavern_end.TABLE,scene.table_and_masks))
        check(opening_end <= arrival.TARGET, "Tavern overlaps opening")
        edits.append((arrival.TARGET,scene.data))
        rows.append((0x84A,arrival.TARGET,arrival.TARGET+len(scene.data)))
        last = scene.answer_pause if resumes else scene.wait
        if kitchen_lines is not None:
            last = scene.at(ship.END if ship_lines is not None else kitchen.WALK)
        if ending_lines is not None:
            last = scene.at(tavern_end.END)
        arrival_span = (scene.start & 65535, last & 65535)
    stats = name_window.add_renderer(rom, edits, study, pages[:-2], glyphs, upper, final, combined=True, storage=storage, ride=ride_lines is not None, arrival_span=arrival_span, resumes=resumes)
    if directory:
        # Reserve future widths and the renderer's final word read as well.
        widths = cartridge.FINAL_WIDTHS
        reserved = [(widths, widths+cartridge.FONT_SLOTS+1)] if storage else []
        size = selector.install(rom, edits, rows, reserved=reserved)
    else:
        size = len(fixed)
    image, report = relocation.apply(rom, edits, room_end)
    report["events"] = {
        "401": dict(start=report.pop("start"), end=report.pop("end"), size=len(text)),
        "846": dict(start=f"{relocation.BUS+move.START:06X}", end=f"{relocation.BUS+opening_end:06X}", size=len(script)),
    }
    for event_id,start,end in rows[2:]:
        report["events"][f"{event_id:03X}"] = dict(start=f"{relocation.BUS+start:06X}",
                                                  end=f"{relocation.BUS+end:06X}", size=end-start)
    del report["event"]
    report.update(stats, selector_bytes=size)
    if storage and directory:
        report["font_storage"] = dict(slots=cartridge.FONT_SLOTS,
                                      masks=f"{relocation.BUS+cartridge.TRIAL_MASKS:06X}",
                                      widths=f"{relocation.BUS+cartridge.FINAL_WIDTHS:06X}")
    if directory:
        report["directory"] = selector.verify(rom, image, rows)
    return image, records, pages, report


def pair_keys(cores, seeds):
    from . import core_room, core_opening, storm
    for group,names in (("english",relocation.CASES), ("finale",storm.CASES)):
        for name in names:
            yield "mesen", group+"-"+name
    for core in cores:
        for name in (*seeds, *core_room.ROUTES):
            yield core, "english-"+name
        for name in core_opening.ROUTES:
            yield core, "finale-"+name


def verify_masks(folder, opening_scene, extra=b""):
    """Compare every 64-byte mask read with the independently checked width indices."""
    name, columns = ("blocks.tsv",6) if opening_scene else ("english.tsv",4)
    indices = bytearray()
    for line in (folder/name).read_text().splitlines():
        addresses = line.split()[columns:]
        indices.extend(int(addr,16)-relocation.BUS-cartridge.FINAL_WIDTHS for addr in addresses[::2])
    indices.extend(extra)
    check((folder/"masks.bin").read_bytes() == indices, "Wrong mask sequence")
    return len(indices)


def markers(trial, opening):
    """Ordered block locations for comparing traces when individual letters move."""
    records, pages = trial[1:3]
    if opening:
        for page in pages:
            for pos,token in page.dispatches():
                if 0x50 <= token[0] <= 0x5f:
                    yield pos+relocation.BUS,token[0]
    else:
        for pos,_,ins in records:
            if ins.op == "latin":
                for token in ins.args[:font.PREVIEW_BLOCKS]:
                    yield pos+relocation.BUS,token[0]
                    pos += len(token)


def normalized(rows, trial, opening):
    # Keep every frame and all non-letter instructions, including name lookups.
    blocks = list(markers(trial,opening))
    by_address = {pc:(index,opcode) for index,(pc,opcode) in enumerate(blocks)}
    seen = []
    for frame,kind,value in rows:
        if kind in ("fetch","step"):
            addr,_,arg = value.partition(" ")
            pc = int(addr,16)
            if opening and len(addr)==4:
                pc += 0xFC0000
            if pc in by_address:
                index,opcode = by_address[pc]
                check(arg == (f"{opcode:02X}" if kind=="step" else ""), "Wrong block marker")
                if kind == ("step" if opening else "fetch"):
                    seen.append(index)
                value = f"block {index}"
        yield frame,kind,value
    check(seen==list(range(len(blocks))), "Missing or reordered draws")


def verify_pairs(root, report, read_trace, cores, seeds, variant="combined", *, fonts=None):
    """Require the same gameplay, captures and inputs as each separate build."""
    check((variant == "bold") == (fonts is not None), "Missing or unexpected font comparison")
    pairs = []
    cases = report["cases"]
    for core,label in pair_keys(cores,seeds):
        trial = variant != "combined"
        key = f"{core}-{variant}-{label}"
        ref = core+("-combined-" if trial else "-")+label
        item, base = cases.get(key,{}), cases.get(ref,{})
        group = "combined" if trial else label.split("-",1)[0]
        check(item.get("reference")==ref and item.get("rom")==report[variant]["sha256"]
              and base.get("rom")==report[group]["sha256"]
              and item.get("sram")==base.get("sram") and base.get("comparisons",0)>0
              and item.get("comparisons")==base["comparisons"], f"Missing or mismatched pair {key}")
        a, b = root/ref, root/key
        if core=="mesen":
            before, after = read_trace(a), read_trace(b)
            patterns = ("*.bin","first/*.bin","blocks.tsv","name.tsv")
            if trial:
                scene = label.startswith("finale-")
                count = verify_masks(a,scene)
                check(verify_masks(b,scene) == count, "Changed mask count")
                item["mask_reads"] = count
                if fonts and count:
                    # Both sets of tiles and width reads have been checked against
                    # their own font in run_case. Keep every non-letter dispatch.
                    before = list(normalized(before, fonts[0], scene))
                    after = list(normalized(after, fonts[1], scene))
                    patterns = ("name.tsv",)
            relocation.compare_rows(before, after)
            for pattern in patterns:
                files = {p.relative_to(a) for p in a.glob(pattern) if trial or p.name!="masks.bin"}
                check(files=={p.relative_to(b) for p in b.glob(pattern) if trial or p.name!="masks.bin"}
                      and all((a/p).read_bytes()==(b/p).read_bytes() for p in files),
                      f"Combined tile or name data changed for {key}")
        else:
            for file in (("core.json",) if fonts else ("core.json","observed.json")):
                check((a/file).read_bytes()==(b/file).read_bytes(),f"Combined {file} changed for {key}")
        pairs.append(key)
    return pairs
