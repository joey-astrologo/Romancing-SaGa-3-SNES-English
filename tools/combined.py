"""One selector and one proportional font for events 401 and 846."""
from . import cartridge, finale, latin, name_window, opening, opening_relocation as move, relocation, room, selector
from .remaster import check

# These options also select the matching execution and font read observers.
VARIANTS = {
    "combined": dict(storage=False, directory=False),
    "storage": dict(storage=True, directory=False),
    "directory": dict(storage=False, directory=True),
    "integrated": dict(storage=True, directory=True),
}


def build(rom, layout, study, room_layout, lines, *, storage=False, directory=False):
    script, pages, glyphs, upper, final = finale.program(rom, layout, study)
    # Preserve all opening indices. Re-encode the room using the shared table.
    glyphs.update(latin.GLYPHS)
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
    stats = name_window.add_renderer(rom, edits, study, pages[:-2], glyphs, upper, final, combined=True, storage=storage)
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


def verify_masks(folder, opening_scene):
    """Compare every 64-byte mask read with the independently checked width indices."""
    name, columns = ("blocks.tsv",6) if opening_scene else ("english.tsv",4)
    indices = bytearray()
    for line in (folder/name).read_text().splitlines():
        addresses = line.split()[columns:]
        indices.extend(int(addr,16)-relocation.BUS-cartridge.FINAL_WIDTHS for addr in addresses[::2])
    check((folder/"masks.bin").read_bytes() == indices, "Wrong mask sequence")
    return len(indices)


def verify_pairs(root, report, read_trace, cores, seeds, variant="combined"):
    """Require the same gameplay, captures and inputs as each separate build."""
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
            relocation.compare_rows(read_trace(a),read_trace(b))
            if trial:
                scene = label.startswith("finale-")
                count = verify_masks(a,scene)
                check(verify_masks(b,scene) == count, "Changed mask count")
                item["mask_reads"] = count
            for pattern in ("*.bin","first/*.bin","blocks.tsv","name.tsv"):
                files = {p.relative_to(a) for p in a.glob(pattern) if trial or p.name!="masks.bin"}
                check(files=={p.relative_to(b) for p in b.glob(pattern) if trial or p.name!="masks.bin"}
                      and all((a/p).read_bytes()==(b/p).read_bytes() for p in files),
                      f"Combined tile or name data changed for {key}")
        else:
            for file in ("core.json","observed.json"):
                check((a/file).read_bytes()==(b/file).read_bytes(),f"Combined {file} changed for {key}")
        pairs.append(key)
    return pairs
