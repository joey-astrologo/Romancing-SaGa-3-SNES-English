"""Run Japanese Rev 1, English cartridge and comparison tests in isolated emulator sessions."""
import argparse
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import tempfile

from .build import HASHES, ROOT, ROMS, WORK
from .remaster import check
from . import ability, battle, business, cartridge, combined, core_opening, core_room, dialogue, finale, font, name_window, opening, opening_english, opening_fit, opening_relocation, relocation, room, savegame, selector_probe, sfc, sinon, storm, tavern, upper

TEST = ROOT / "tests" / "mesen"
POWER = TEST / "power-on.mss"
POWER_SHA = "f726b8366beca50e892040b89985a0aecf42a3af0c7cae20687458702e0b301d"
MESEN = Path(os.getenv("MESEN_BIN", "/Applications/Mesen.app/Contents/MacOS/Mesen"))
CORES = Path(os.getenv("RS3_CORES", Path.home() / "Library/Application Support/RetroArch/cores"))
LIBRETRO = core_room.CORES
ROUTES = ("julian", "thomas", "mikhail", "khalid", "sarah", "ellen", "monika", "katarina")
FIRST = (0x846, 0x846, 0x844, 0x847, 0x846, 0x846, 0x840, 0x840)
SCREENS = ("logo", "roster", "selection", "name", "star", "profile")
# Remaster line, SFC file offset, span length including pause, and screen region.
DIALOGUE = {
    "julian": (59172, 0x3C1430, 17, (85, 132, 252, 187)),
    "ellen": (59200, 0x3C1484, 24, (4, 132, 172, 187)),
    "sarah": (59209, 0x3C14A7, 25, (20, 27, 188, 83)),
    "thomas": (59222, 0x3C14DA, 31, (85, 27, 252, 83)),
    "name_token": (59231, 0x3C1509, 10, (4, 132, 172, 187)),
    "laughter": (59246, 0x3C152D, 11, (52, 132, 220, 187)),
    "rain": (59256, 0x3C154A, 20, (52, 132, 220, 187)),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rom_bytes(version="japanese"):
    for path in sorted(ROMS.iterdir()):
        if path.suffix.lower() in (".smc", ".sfc") and path.stat().st_size == 4194304:
            image = path.read_bytes()
            if sha(image) == HASHES[version]:
                return image
    raise ValueError(f"{version} ROM missing or modified")


def fills():
    return {**{f"{v:02X}": bytes([v])*8192 for v in (255, 0, 96)},
            "random": random.Random(0x525333).randbytes(8192)}


def screenshot(path, box=None):
    from PIL import Image
    with Image.open(path) as im:
        check(im.format == "PNG", f"Expected PNG at {path}")
        im = im.convert("RGB")
        if path.stem in ("hand_axe", "tomahawk", "remaining", "wolf", "fairy", "throw"):
            check(im.size == (256, 224), "Unexpected battle resolution")
            if path.stem == "throw":
                return "15x15 " + sha(ability.axe_pattern(im))
            # Keep the opaque lettering, shadows and window borders. The glove
            # blinks independently. Check its row when it is visible.
            im = im.crop((0, 0, 256, 68) if path.stem not in ("wolf", "fairy") else (0, 0, 86, 30))
            if im.height == 68:
                row = 36 if path.stem == "hand_axe" else 52
                glove = [y for y in range(30, 67) for x in range(6, 21)
                         if im.getpixel((x, y)) == (247, 247, 214)]
                check(all(row <= y < row+8 for y in glove), "Incorrect command cursor row")
            palette = {(222,222,222): 1, (24,24,24): 2}
            mask = bytes(palette.get(pixel, 0) for pixel in im.getdata())
            check(1 in mask and 2 in mask, "Missing battle menu")
            return f"{im.width}x{im.height} " + sha(mask)
        if path.stem in ("request", "answer", "follow") or path.parent.name == "sinon":
            check(im.size == (256, 224), "Unexpected tavern resolution")
            # Opaque type and speech bubble outlines (including both speaker tails).
            # Flames, actors and scenery remain visible behind the translucent fill.
            palette = {(255,255,255): 1, (255,255,181): 2}
            mask = bytes(palette.get(pixel, 0) for pixel in im.getdata())
            check(1 in mask and 2 in mask, "Missing tavern text or window")
            if path.stem == "1A63":
                # The kitchen window follows Thomas. Check its horizontal
                # range before aligning the complete mask to its left edge.
                left = min(i%256 for i,v in enumerate(mask) if v)
                check(81 <= left <= 85, f"Unexpected kitchen window position {left}")
                mask = mask[left:] + bytes(left)
            return "256x224 " + sha(mask)
        if path.stem in business.SHOTS.values():
            business.mask(im, path.stem)
        if path.name == "star.png":
            check(im.size == (512,448), "Unexpected star selection resolution")
            # Only the walking portrait changes. Keep every label and the hand cursor.
            im.paste((0,0,0), (42,20,86,92))
        if path.name == "options.png":
            # The selected glyphs pulse red. Keep their shape, position and row.
            check(im.size == (256, 224), "Unexpected option screen resolution")
            pixels = im.load()
            colors = set()
            for y in range(96, 128):
                for x in range(16, 160):
                    r, g, b = pixels[x, y]
                    if r == 255 and g == b and g < 255:
                        colors.add(g)
                        pixels[x, y] = (255, 0, 0)
            check(len(colors) == 1, "Missing or inconsistent red option highlight")
        if path.name == "technique.png":
            check(im.size == (512, 448), "Unexpected technique screen resolution")
            # Isolate both help lines from Ellen's animated portrait and flashing name.
            im = im.crop((264, 350, 482, 414))
        elif box:
            check(im.size == (256, 224), f"Unexpected scale at {path}")
            im = im.crop(box)
        check(len(set(im.getdata())) > 1, f"Blank screen at {path}")
        return f"{im.width}x{im.height} " + sha(im.tobytes())


def compare(actual, expected):
    # A few animated backgrounds have two reviewed whole-frame hashes.
    changed = set(actual) ^ set(expected)
    for key in actual.keys() & expected.keys():
        ref = expected[key]
        if actual[key] not in (ref if isinstance(ref, list) else [ref]):
            changed.add(key)
    changed = sorted(changed)
    check(expected and not changed, f"Review missing, extra or changed screens {changed}")


def verify_sinon(folder, rom, scenario, scene=None, keep=False, custom_sarah=False, custom_julian=False):
    hero = scenario.removeprefix("tavern-")
    with closing(sqlite3.connect((WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        _, layout = sinon.reassemble(db,rom)
    rows = (folder/"steps.tsv").read_text().splitlines()
    shots = sinon.verify_trace(rows,rom,layout,hero,scene,keep,custom_sarah,custom_julian)
    check(set(shots) == {p.stem for p in folder.glob("*.png")}, "Wrong Sinon screens")
    pins = json.loads((TEST/"sinon.json").read_text())
    expected = dict(pins["common"])
    expected.update(pins.get(hero+"-default" if keep else hero,{}))
    if scene:
        extra = b""
        if hasattr(scene,"end_delta"):
            scene.verify_windows(folder,shots,rom,hero,keep)
            extra = (scene.extra_indices(hero,keep,custom_julian) if hasattr(scene,"closing_indices")
                     else scene.extra_indices(hero,keep))
            variant = hero if hero in ("thomas","ellen") else "common"
            if keep:
                variant = "thomas-default" if hero=="thomas" else "common"
            expected.update(json.loads((TEST/"exchange.json").read_text())[variant])
        if custom_sarah or hasattr(scene,"kitchen_indices"):
            kitchen_pins = json.loads((TEST/"kitchen.json").read_text())
            if hasattr(scene,"kitchen_indices"):
                expected.update(kitchen_pins["common"])
                if custom_sarah:
                    expected.update(kitchen_pins["custom"])
                scene.verify_kitchen(folder,shots,rom,custom_sarah)
            else:
                expected.update(kitchen_pins["previous-custom"])
        if hasattr(scene,"ship_indices"):
            scene.verify_ship(folder,shots,rom,hero,keep)
            pins = json.loads((TEST/"ship.json").read_text())
            expected.update(pins["common"])
            if hero=="ellen" and not keep:
                expected.update(pins["custom"])
        if hasattr(scene,"closing_indices") or custom_julian:
            pins = json.loads((TEST/"ending.json").read_text())
            if hasattr(scene,"closing_indices"):
                expected.update(pins["common"])
                if custom_julian:
                    expected.update(pins["custom"])
            else:
                expected.update(pins["previous-custom"])
        scene.verify_render(folder,shots,extra)
        expected.update(json.loads((TEST/"arrival.json").read_text()))
    if hero in ("sarah","thomas"):
        expected = {k:v for k,v in expected.items() if k <= "1A63"}
    actual = {name:screenshot(folder/(name+".png")) for name in shots}
    (folder/"observed.json").write_text(json.dumps(actual,indent=2)+"\n")
    compare(actual,expected)


def verify_db(rom):
    with closing(sqlite3.connect((WORK / "rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        ability.verify_db(db)
        business.verify_db(db)
        tavern.verify_db(db)
        for line, offset, size, _ in DIALOGUE.values():
            rows = db.execute("SELECT event_id,offset,size FROM event_matches WHERE line=?", (line,))
            check(rows.fetchall() == [(0x846, offset, size)], f"Alignment changed at line {line}")
        for line, expected in dialogue.SPANS.items():
            rows = db.execute("SELECT event_id,offset,size FROM event_matches WHERE line=?", (line,))
            check(rows.fetchall() == [expected], f"Rebuild or check alignment at line {line}")
        image, layout = opening.reassemble(db, rom)
        image, room_layout = room.reassemble(db, image)
        return image, layout, room_layout


def verify_trace(rows, route, last, rom, screens, scenario="", room_layout=None, english=False, exchange=False,
                 *, relocated=()):
    check(rows and rows[0] == (0, "sram", "8192"), "SRAM not verified before boot")
    check(rows[-1] == (last, "done", str(route)), "Replay stopped early")
    check(all(x[0] <= y[0] for x, y in zip(rows, rows[1:])), "Reversed timestamps")
    check([v for _, k, v in rows if k == "screen"] == list(screens), "Wrong screenshot sequence")
    allowed = {"sram", "event", "fetch", "screen", "done"}
    if scenario == "tomahawk":
        allowed.update({"combat", "load", "skill"})
    elif scenario in tavern.CASES:
        allowed.update({"read", "caller", "gate", "source"})
    elif scenario:
        allowed.update(dialogue.EXTRA)
        if scenario in relocation.CASES:
            allowed.add("adjacent")
        if scenario in room.CASES:
            allowed.update(room.EXTRA)
    elif last == 13600:
        allowed.add("sprites")
    check(all(k in allowed for _, k, _ in rows), "Bad trace")
    bounds = {event: (start, end) for event, _, start, end in sfc.event_ranges(rom)}
    for event,start,end in relocated:
        check(event in bounds and 0<=start<end<=len(rom),"Invalid relocated event")
        bounds[event] = (start,end)
    if english:
        check(scenario in relocation.CASES, "Unexpected English scenario")
        last_pos, last_size, _ = room_layout[-1]
        bounds[room.EVENT] = (room_layout[0][0], last_pos + last_size)
    events = []
    for _, kind, value in rows:
        if kind == "event":
            event, bank, low, high = (int(n, 16) for n in value.split())
            base = (bank - 0xC0) * 65536
            check(bounds[event] == (base+low, base+high), f"Bad event pointer {event:03X}")
            events.append(event)
    if scenario == "tomahawk":
        ability.verify(rows, events, rom)
        return
    if exchange:
        tavern.verify(scenario,rows,rom,controls_only=True)
        return
    if scenario:
        dialogue.verify(scenario, rows, events, rom, room_layout)
        return
    expected = [0x800, FIRST[route]] + ([0x848] if route == 0 else [])
    if route == 2 and last == 6250:
        expected += [0x848, 0x849, 0x845, 0x852]
    if last == 13600:
        expected = list(battle.EVENTS)
        check([(f, v) for f,k,v in rows if k == "sprites"] == [(11072, "4096"), (12752, "4096")],
              "Missing sprite snapshot")
    check(events == expected, f"Expected events {expected}, saw {events}")
    if route != 0 or last == 13600:
        return
    fetches = [(frame, 0x3C0000+int(v, 16)) for frame, k, v in rows if k == "fetch"]
    times = {v: frame for frame, k, v in rows if k == "screen"}
    for name, (line, start, size, _) in DIALOGUE.items():
        end = start + size
        check(rom[end-1] == 0x2C, f"Missing pause at line {line}")
        # The interpreter consumes one or two bytes per glyph or NPC command.
        wanted = []
        pos = start
        while pos < end:
            wanted.append(pos)
            pos += 2 if rom[pos] in (0x20, 0x21, 0x22, 0x23, 0x4A) else 1
        observed = [(f, p) for f, p in fetches if start <= p < end]
        check([p for _, p in observed] == wanted, f"Wrong text reads at line {line}")
        after = [f for f, p in fetches if p == end]
        check(after and observed[-1][0] <= times[name] < after[0], f"{name} outside display pause")


def read_trace(folder):
    lines = (folder/"trace.tsv").read_text().splitlines()
    return [(int(f), k, v) for f,k,v in (line.split("\t") for line in lines)]


def launch_core(folder, rom, emulator, seed, scenario, *, tavern_hold=None):
    """Use a new process and empty home for every boot, save and restart."""
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        private = Path(temp)
        target = private/"test.sfc"
        target.write_bytes(rom)
        (private/"initial.srm").write_bytes(seed)
        cmd = [sys.executable, ROOT/"tools/core_boot.py", CORES/(emulator+"_libretro.dylib"), scenario]
        if tavern_hold is not None:
            check(scenario=="field-julian" and tavern_hold in (5910,5940),"Unexpected tavern schedule")
            cmd.append(str(tavern_hold))
        with (folder/"run.log").open("w") as output:
            result = subprocess.run(cmd, env=dict(os.environ, HOME=temp), cwd=private,
                                    stdout=output, stderr=subprocess.STDOUT, timeout=180)
        check(result.returncode == 0, f"Exit {result.returncode}, see {folder}/run.log")
        check(target.read_bytes() == rom, "Test ROM changed")
        check("complete" in (folder/"run.log").read_text(), "Incomplete libretro run")
        for shot in private.glob("*.png"):
            shot.rename(folder/shot.name)
        (private/"core.json").rename(folder/"core.json")
        if scenario in ("save", "load"):
            (private/"final.srm").rename(folder/"final.srm")


def run_case(root, rom, emulator, label, seed, route, layout, room_layout, preview=None, english_lines=None, fit=None,
             opening_pair=False, page=None, storage=None, ride=False, arrival_scene=None, keep_name=False, custom_sarah=False, custom_julian=False, windows=False, window_trial=None):
    folder = root / f"{emulator}-{label}"
    folder.mkdir()
    options = combined.VARIANTS.get(label.partition("-")[0])
    shared = options is not None
    if shared:
        label = label.split("-",1)[1]
    (folder / "initial.srm").write_bytes(seed)
    core = emulator != "mesen"
    trade = label in business.VERSIONS
    version = business.VERSIONS.get(label, "japanese")
    fight = label == "battle"
    technique = label == "tomahawk"
    moved = label.startswith("moved-")
    english = label.startswith("english-")
    scenario = label.removeprefix("moved-").removeprefix("font-").removeprefix("english-")
    complete = label.startswith("finale-")
    if complete and core:
        name = label.removeprefix("finale-")
        check(name in core_opening.ROUTES and storm.CASES[name] == route, "Bad opening core route")
        launch_core(folder, rom, emulator, seed, name)
        core_opening.verify(json.loads((folder/"core.json").read_text()), emulator, name)
        check({p.stem for p in folder.glob("*.png")} == set(core_opening.SHOTS),
              "Wrong opening capture inventory")
        actual = core_room.fingerprints(folder, emulator, core_opening.SHOTS)
        (folder/"observed.json").write_text(json.dumps(actual, indent=2)+"\n")
        return actual
    upper_case = complete or label.startswith("upper-")
    named = upper_case or label.startswith("named-")
    storm_name = label.split("-",1)[1] if named or label.startswith("storm-") else None
    first = label.startswith("first-") or storm_name is not None
    check(first == bool(page) and not (first and fit), "Wrong opening page configuration")
    if first:
        (folder/"first").mkdir()
    shifted = label.startswith("shift-") or first
    paired = label.startswith("base-") or shifted or opening_pair
    if paired:
        scenario = label.removeprefix("base-").removeprefix("shift-").removeprefix("first-")
        if storm_name:
            scenario = storm.reference(storm_name)
        check(not core and opening_relocation.CASES.get(scenario) == route, "Bad opening trial")
    if fit:
        check(not core and label in ("fit-julian", "fit-renamed"), "Unexpected layout case")
        scenario = label.removeprefix("fit-")
        (folder/"preview").mkdir()
        opening_fit.write_previews(folder, fit)
    if english and core:
        check(scenario in (*fills(), *core_room.ROUTES), "Unknown English core session")
    elif english:
        check(english_lines and not preview and scenario in relocation.CASES, "Bad cartridge test")
    if preview:
        check(scenario in ("wait", "prepare") and label.startswith("font-"), "Invalid preview route")
        (folder/"latin.bin").write_bytes(b"".join(data for _,_,data in preview))
    check(not moved or scenario in relocation.CASES, "Unknown relocation case")
    if scenario not in dialogue.CASES:
        scenario = ""
    last = 13600 if fight else (2170 if route == 0 else 960)
    if scenario:
        last = dialogue.CASES[scenario][1]
    if paired and route == 2:
        last = 6250
    if storm_name:
        last += storm.delay(storm_name)
        if named and route in opening.PARTY:
            last += 60
    if custom_julian:
        check(scenario=="tavern-julian" and complete and not keep_name,"Unexpected Julian route")
        last += 360
    if custom_sarah:
        check(scenario=="tavern-sarah" and complete and not keep_name,"Unexpected Sarah route")
        last += 360
    if keep_name:
        check(scenario in ("tavern-thomas","tavern-ellen") and complete,"Unexpected default-name route")
        last -= 360
    if technique:
        last = ability.LAST
    if core:
        launch_core(folder, rom, emulator, seed, scenario)
        names = core_room.SHOTS if scenario else ("boot_0100", "boot_0400", "boot_1000")
        if scenario:
            core_room.verify(json.loads((folder/"core.json").read_text()), emulator, scenario)
    else:
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            private = Path(temp)
            target = private / f"rs3-{private.name}.sfc"
            target.write_bytes(rom)
            env = dict(os.environ, HOME=temp, RS_OUT=str(folder), RS_ROUTE=str(route), RS_LAST=str(last),
                       RS_BATTLE="1" if fight else "0", RS_DIALOGUE=scenario,
                       RS_TILES=str(TEST/"tiles.lua"), RS_CARTRIDGE=str(TEST/"cartridge.lua"),
                       RS_ENGLISH="1" if english else "0",
                       RS_FONT=str(TEST/"font.lua"), RS_PREVIEW="1" if preview else "0",
                       RS_ABILITY="1" if technique else "0", RS_MOVED="1" if moved else "0")
            env.pop("RS_WINDOWS",None)
            if windows:
                (folder/"window").mkdir()
                env["RS_WINDOWS"] = str(TEST/"windows.lua")
            env.pop("RS_CUSTOM_JULIAN",None)
            if custom_julian:
                env["RS_CUSTOM_JULIAN"]="1"
            env.pop("RS_ENDING",None)
            env.pop("RS_CUSTOM_SARAH",None)
            if custom_sarah:
                env["RS_CUSTOM_SARAH"]="1"
            env.pop("RS_SHIP",None)
            env.pop("RS_KITCHEN",None)
            if hasattr(arrival_scene,"kitchen_indices"):
                from . import kitchen
                env["RS_KITCHEN"]=str(arrival_scene.at(kitchen.WAIT)-kitchen.WAIT)
                if hasattr(arrival_scene,"ship_indices"):
                    from . import ship
                    env["RS_SHIP"]=str(arrival_scene.at(ship.END)-ship.END)
                    if hasattr(arrival_scene,"closing_indices"):
                        env["RS_ENDING"]=str(arrival_scene.tail_delta)
            env.pop("RS_KEEP_NAME", None)
            if keep_name:
                env["RS_KEEP_NAME"] = "1"
            env.pop("RS_EXCHANGE", None)
            if hasattr(arrival_scene,"end_delta"):
                env["RS_EXCHANGE"] = str(arrival_scene.end_delta)
            env.pop("RS_ARRIVAL", None)
            if arrival_scene:
                env["RS_ARRIVAL"] = str(arrival_scene.delta)
            env.pop("RS_SINON", None)
            if scenario in tavern.CASES:
                (folder/"sinon").mkdir()
                if hasattr(arrival_scene,"end_delta"):
                    (folder/"sinon/motion").mkdir()
                env["RS_SINON"] = str(TEST/"sinon.lua")
            env.pop("RS_RIDE", None)
            if ride:
                (folder/"ride").mkdir()
                env["RS_RIDE"] = str(TEST/"ride.lua")
            env["RS_FINALE"] = "1" if complete else "0"
            env["RS_DIRECTORY"] = "1" if shared and options["directory"] else "0"
            env["RS_COMBINED"] = "1" if shared else "0"
            env.pop("RS_STORAGE", None)
            if storage:
                env["RS_STORAGE"] = storage
            env.pop("RS_CLOUDS", None)
            if complete and storm_name in core_opening.ROUTES:
                env["RS_CLOUDS"] = str(core_opening.ROUTES[storm_name][2]+200)
            env["RS_UPPER"] = "1" if upper_case else "0"
            env["RS_NAME_WINDOW"] = "1" if named else "0"
            env.pop("RS_STORM", None)
            if storm_name:
                env["RS_STORM"] = str(storm.delay(storm_name))
            env.pop("RS_FIRST_LINE", None)
            if first:
                env["RS_FIRST_LINE"] = str(TEST/"first_line.lua")
            env.pop("RS_OPENING_MOVE", None)
            if paired:
                env["RS_OPENING_MOVE"] = "shift" if shifted else "base"
            env.pop("RS_BUSINESS", None)
            env.pop("RS_OPENING_FIT", None)
            if fit:
                env["RS_OPENING_FIT"] = str(TEST/"opening_fit.lua")
            if trade:
                env.update(RS_VERSION=version, RS_BUSINESS=str(TEST/"business.lua"))
            if fight or scenario or technique or trade or paired:
                check(sha(POWER.read_bytes()) == POWER_SHA, "Mesen power-on fixture changed")
                env["RS_POWER"] = str(POWER)
            cmd = [MESEN, "--testrunner", "--timeout=270" if technique else "--timeout=150",
                   target, TEST/"opening.lua"]
            with (folder/"run.log").open("w") as output:
                result = subprocess.run(cmd, env=env, cwd=private, stdout=output,
                                        stderr=subprocess.STDOUT, timeout=300 if technique else 180)
            check(result.returncode == 0, f"Exit {result.returncode}, see {folder}/run.log")
            expected_hash = sha(rom) if (window_trial or moved or english or shifted or (ride and shared)) else HASHES[version]
            check(sha(target.read_bytes()) == expected_hash, "Test ROM changed")
        names = SCREENS + (("scene", *DIALOGUE) if route == 0 else ())
        if paired and route == 2:
            names = ("audience",)
        elif fight:
            names = tuple(f"battle_{n}" for n in battle.FRAMES)
        elif technique:
            names = tuple(ability.SHOTS.values())
        elif scenario:
            names = dialogue.CASES[scenario][2]
        rows = read_trace(folder)
        if window_trial:
            check(windows and window_trial["event"]=="840" and window_trial["sha256"]==sha(rom),
                  "Unexpected window trial")
            from .window_check import original_trace
            rows = original_trace(rows,window_trial)
        if scenario in tavern.CASES:
            verify_sinon(folder/"sinon",rom,scenario,arrival_scene,keep_name,custom_sarah,custom_julian)
            if arrival_scene:
                rows = arrival_scene.original_trace(rows)
        if storm_name:
            if named:
                trial = finale if complete else upper if upper_case else name_window
                render = trial.verify_render(folder,page,route,rows,rom,scenario=="renamed" or custom_sarah)
                if complete and storm_name in core_opening.ROUTES:
                    render["first/clouds"] = core_room.fingerprints(folder/"first","mesen",("clouds",))["clouds"]
            else:
                render = storm.verify_render(folder,page,route,rows)
            if route in opening.PARTY:
                if named:
                    for key in ("lead","name"):
                        render["first/"+key+"-upper"] = screenshot(folder/f"first/{key}.png", DIALOGUE["thomas"][3])
                if upper_case:
                    render["first/thomas"] = screenshot(folder/"first/thomas.png", DIALOGUE["thomas"][3])
                render["first/sarah"] = screenshot(folder/"first/together.png", DIALOGUE["sarah"][3])
        elif first:
            render = opening_english.verify_render(folder, page, route, rows)
            rows = opening_english.original_trace(rows, page, rom)
        elif shifted:
            rows = opening_relocation.original_trace(rows)
        if paired and route in opening_relocation.NEIGHBORS:
            opening_relocation.check_neighbor(rows, route)
            rows = [row for row in rows if row[1] != "adjacent"]
        if english:
            cartridge.verify_render(folder, room_layout, english_lines, scenario,
                                    cartridge.FINAL_WIDTHS if shared else cartridge.WIDTHS)
            rows = cartridge.verify_selector(rows)
        elif moved:
            rows = relocation.original_trace(rows)
        elif scenario in ("wait","prepare"):
            font.verify(folder, rom, int(scenario=="prepare"), preview)
        if ride and shared and scenario == "tavern-monika":
            from .ride import original_trace
            check(route == 6 and not first, "Wrong Monika replay")
            rows = original_trace(rows, monika=True)
        if trade:
            names = tuple(business.SHOTS.values())
            business.verify(rows, rom, version)
        elif not storm_name:
            # The storm replay has an extra pause. Compare its complete trace
            # with the verified first-line session after both jobs finish.
            opening.verify_steps(rows, rom, layout, route, scenario == "renamed", last == 960)
            verify_trace([row for row in rows if row[1] != "step"], route, last, rom, names,
                         label if technique else scenario, room_layout, english,hasattr(arrival_scene,"end_delta"))
    check({p.stem for p in folder.glob("*.png")} == set(names), "Capture inventory changed")
    actual = {}
    if fight:
        actual = battle.inspect(folder, rom)
    elif core and scenario:
        actual = core_room.fingerprints(folder, emulator)
    for name in (() if fight or (core and scenario) else names):
        box = DIALOGUE[name][3] if not core and name in DIALOGUE else None
        if name == "scene":
            # The actors can be on different animation frames for different SRAM fills.
            box = (0, 0, 256, 80)
        if scenario in dialogue.NPC:
            box = (52, 108, 220, 164) if scenario == "victory" else (4, 108, 252, 180)
        if name in ("prompt", "options"):
            box = (4, 76, 172, 132)
        actual[name] = screenshot(folder/(name+".png"), box)
    if first:
        actual.update(render)
    if fit:
        actual.update(opening_fit.verify(folder, fit, rom, layout, scenario=="renamed", rows))
    (folder/"observed.json").write_text(json.dumps(actual, indent=2)+"\n")
    return actual


def passed_summary(report):
    return f"PASS {len(report['cases'])} runs, {report['comparisons']} visual comparisons"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--battle", action="store_true", help="check Miss, Stun, Tomahawk and its menu description")
    ap.add_argument("--dialogue", action="store_true", help="check names, room choices, neighbors, tavern and NPC states")
    ap.add_argument("--english", action="store_true", help="include --dialogue and test the temporary English room cartridge")
    ap.add_argument("--font", action="store_true", help="include --dialogue and two isolated English tile previews")
    ap.add_argument("--layout", action="store_true", help="measure and preview the seven opening windows, includes --dialogue")
    ap.add_argument("--combined", action="store_true", help="compare one cartridge with both --finale and --english, including selected core and save tests")
    ap.add_argument("--bold", action="store_true", help="compare the playable Bold font with the original combined cartridge")
    ap.add_argument("--integrated", action="store_true", help="run the table selector and relocated font together against --combined")
    ap.add_argument("--directory", action="store_true", help="test the table-driven event selector against --combined")
    ap.add_argument("--storage", action="store_true", help="test the relocated font against --combined")
    ap.add_argument("--finale", action="store_true", help="test all seven English speeches in 846, includes --upper")
    ap.add_argument("--upper", action="store_true", help="test Sarah and Thomas above the lower dialogue, includes --name-window")
    ap.add_argument("--name-window", action="store_true", help="test both live name pages, includes --storm")
    ap.add_argument("--storm", action="store_true", help="test both pages of Ellen’s storm speech, includes --first-line")
    ap.add_argument("--first-line", action="store_true", help="draw Julian’s first English sentence from ROM, includes --opening-relocation and --layout")
    ap.add_argument("--opening-relocation", action="store_true", help="include --dialogue and move event 846 within bank FC")
    ap.add_argument("--relocation", action="store_true", help="include --dialogue and replay five cases with 401 moved across banks")
    ap.add_argument("--business", action="store_true", help="trace the isolated Pidona acquisition and funding menus")
    ap.add_argument("--references", action="store_true", help="include --business plus the two fan ROM comparisons")
    ap.add_argument("--cores", action="store_true", help="boot three libretro cores, replay choices with --english and both opening name paths with --finale")
    ap.add_argument("--saves", action="store_true", help="include --english --cores and test real saves and fresh restarts")
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args()
    if args.bold or args.storage or args.directory or args.integrated:
        args.combined = True
    if args.combined:
        args.finale = args.english = True
    if args.finale:
        args.upper = True
    if args.upper:
        args.name_window = True
    if args.name_window:
        args.storm = True
    if args.storm:
        args.first_line = True
    if args.first_line:
        args.layout = args.opening_relocation = True
    if args.saves:
        args.english = args.cores = True
    args.dialogue = args.dialogue or args.relocation or args.opening_relocation or args.font or args.english or args.layout
    check(args.jobs > 0, "Need a positive worker count")
    rom = rom_bytes()
    WORK.mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="regression-", dir=WORK))
    print(root, flush=True)
    with (root/"unit.log").open("w") as stream:
        result = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    check(not result.returncode and "skipped" not in (root/"unit.log").read_text(),
          f"Unit suite failed or skipped tests. See {root}/unit.log")
    rom, layout, room_layout = verify_db(rom)
    seeds = fills()
    cases = [("mesen", name, seeds["FF"], i) for i, name in enumerate(ROUTES)]
    cases.extend(("mesen", label, data, 0) for label, data in seeds.items() if label != "FF")
    if args.battle:
        cases.insert(0, ("mesen", "battle", seeds["FF"], 0))
    if args.cores:
        cases.extend((core, label, data, 0) for core in LIBRETRO for label, data in seeds.items())
    refs = json.loads((TEST/"japanese.json").read_text())
    if args.dialogue:
        cases[0:0] = [("mesen", name, seeds["FF"], route)
                      for name, (route, _, _) in dialogue.CASES.items()]
        refs.update(json.loads((TEST/"dialogue.json").read_text()))
    if args.battle:
        cases.insert(0, ("mesen", "tomahawk", seeds["FF"], 0))
        refs["tomahawk"] = json.loads((TEST/"tomahawk.json").read_text())
    images = {"japanese": rom}
    if args.business or args.references:
        refs.update(json.loads((TEST/"business.json").read_text()))
        for label, version in business.VERSIONS.items():
            if version != "japanese":
                if not args.references:
                    continue
                images[version] = rom_bytes(version)
            cases.insert(0, ("mesen", label, seeds["FF"], 0))
    report = {"rom": sfc.SHA256, "cases": {}, "passed": False,
              "room_event": {"id": "401", "instructions": len(room_layout),
                             "bytes": room.END-room.START, "sha256": room.DIGEST},
              "rebuilt_event": {"id": "846", "instructions": len(layout),
                                "bytes": opening.END-opening.START, "sha256": opening.DIGEST}}
    fits = {}
    if args.layout:
        with closing(sqlite3.connect((WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            study = opening_fit.measure(db, rom, layout)
        report["opening_fit"] = study
        pins = json.loads((TEST/"opening-fit.json").read_text())
        for name, route in (("julian", 0), ("renamed", 4)):
            label = "fit-"+name
            fits[label] = opening_fit.previews(study, rom, name == "renamed")
            refs[label] = {**refs[name], **pins[name]}
            cases.append(("mesen", label, seeds["FF"], route))
    core_refs = {}
    preview = None
    if args.font or args.english:
        with closing(sqlite3.connect((WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            preview = font.english(db)
        options = json.loads((TEST/"font.json").read_text())
    if args.english:
        cartridge_rom, english_layout, report["english"] = cartridge.build(rom, room_layout, preview)
        prompt = json.loads((TEST/"cartridge.json").read_text())["prompt"]
        for name in relocation.CASES:
            ref = dict(refs[name])
            if name in ("wait","prepare"):
                ref.update(prompt=prompt, options=options[name])
            refs["english-"+name] = ref
            cases.append(("mesen", "english-"+name, seeds["FF"], 7))
        if args.cores:
            # Preserve the exact Mesen animation phase reviewed for each full frame.
            core_refs.update(json.loads((TEST/"core-room.json").read_text()))
            for core in LIBRETRO:
                cases.extend((core, "english-"+name, data, 0) for name, data in seeds.items())
                cases.extend((core, "english-"+name, seeds["FF"], 7) for name in core_room.ROUTES)
    if args.font:
        report["font_preview"] = {"event": "401", "widths": [w for _,w,_ in preview],
                                  "line_pixels": 16*font.SLOTS, "blocks_per_line": font.PREVIEW_BLOCKS,
                                  "bytes": sum(len(b) for _,_,b in preview), "isolated": True}
        for name in ("wait", "prepare"):
            refs["font-"+name] = dict(refs[name], options=options[name])
            cases.append(("mesen", "font-"+name, seeds["FF"], 7))
    if args.relocation:
        trial, report["relocation"] = relocation.build(rom)
        cases.extend(("mesen", "moved-"+name, seeds["FF"], 7) for name in relocation.CASES)

    paired_labels = set()
    if args.opening_relocation:
        shifted_rom, report["opening_relocation"] = opening_relocation.build(rom)
        audience = json.loads((TEST/"opening-relocation.json").read_text())
        for name, route in opening_relocation.CASES.items():
            base = opening_relocation.reference(name)
            paired_labels.add(base)
            if base != name:
                refs[base] = audience if name == "mikhail" else refs[name]
                cases.append(("mesen", base, seeds["FF"], route))
            refs["shift-"+name] = refs[base]
            cases.append(("mesen", "shift-"+name, seeds["FF"], route))

    if args.first_line:
        first_rom, page, report["first_line"] = opening_english.build(rom, layout, study)
        first_pin = json.loads((TEST/"first-line.json").read_text())
        for name, route in opening_relocation.CASES.items():
            ref = dict(refs[opening_relocation.reference(name)])
            if route in opening.PARTY:
                ref["first/page"] = pins["julian"]["preview/julian"]
            if name == "julian":
                ref.update(first_pin)
            refs["first-"+name] = ref
            cases.append(("mesen", "first-"+name, seeds["FF"], route))

    if args.storm:
        storm_rom, storm_pages, report["storm"] = storm.build(rom, layout, study)
        storm_pins = json.loads((TEST/"storm.json").read_text())
        for name, route in storm.CASES.items():
            ref = dict(refs["first-"+storm.reference(name)])
            if route in opening.PARTY:
                ref["first/storm"] = pins["julian"]["preview/storm"]
                ref["first/ellen"] = ref["first/together"] = pins["julian"]["preview/ellen"]
                ref["first/sarah"] = refs["julian"]["sarah"]
            if storm.reference(name) == "julian":
                ref["ellen"] = storm_pins["ellen"]
            if name in ("fixed","renamed"):
                ref["spoken"] = storm_pins[name]
            refs["storm-"+name] = ref
            cases.append(("mesen", "storm-"+name, seeds["FF"], route))

    if args.name_window:
        named_rom, named_pages, report["name_window"] = name_window.build(rom,layout,study)
        name_pins = json.loads((TEST/"name-window.json").read_text())
        for name, route in storm.CASES.items():
            ref = dict(refs["storm-"+name])
            if route in opening.PARTY:
                ref["first/lead"] = name_pins["lead"]
                ref["first/name"] = name_pins["custom" if name=="renamed" else "default"]
                ref["first/lead-upper"] = ref["first/name-upper"] = refs["julian"]["thomas"]
            if storm.reference(name) == "julian":
                ref["name_token"] = name_pins["name_token"]
            elif name in ("fixed","renamed"):
                ref["spoken"] = name_pins[name]
            refs["named-"+name] = ref
            cases.append(("mesen", "named-"+name, seeds["FF"], route))

    if args.upper:
        upper_rom, upper_pages, report["upper"] = upper.build(rom,layout,study)
        upper_pins = json.loads((TEST/"upper.json").read_text())
        for name,route in storm.CASES.items():
            ref = dict(refs["named-"+name])
            if route in opening.PARTY:
                ref["first/sarah"] = upper_pins["sarah"]
                for key in ("first/thomas","first/lead-upper","first/name-upper"):
                    ref[key] = upper_pins["thomas"]
            if storm.reference(name) == "julian":
                for key in upper.SPEAKERS:
                    ref[key] = upper_pins[key]
            elif name in ("fixed","renamed"):
                ref["spoken"] = upper_pins[name]
            refs["upper-"+name] = ref
            cases.append(("mesen","upper-"+name,seeds["FF"],route))

    if args.finale:
        final_rom, final_pages, report["finale"] = finale.build(rom,layout,study)
        final_pins = json.loads((TEST/"finale.json").read_text())
        core_refs.update(json.loads((TEST/"core-opening.json").read_text()))
        for name,route in storm.CASES.items():
            ref = dict(refs["upper-"+name])
            if route in opening.PARTY:
                for key in finale.KEYS:
                    ref["first/"+key] = pins["julian"]["preview/"+key]
            if storm.reference(name) == "julian":
                ref.update(final_pins)
            if name in core_opening.ROUTES:
                ref["first/clouds"] = core_refs[name]["clouds"]
                if args.cores:
                    cases.extend((core,"finale-"+name,seeds["FF"],route) for core in LIBRETRO)
            refs["finale-"+name] = ref
            cases.append(("mesen","finale-"+name,seeds["FF"],route))

    if args.combined:
        combined_build = combined.build(rom, layout, study, room_layout, preview)
        shared_rom, shared_layout, shared_pages, report["combined"] = combined_build
        cases.extend([(core,"combined-"+label,seed,route) for core,label,seed,route in cases
                      if label.startswith(("english-","finale-"))])
        trials = {}
        for name, options in combined.VARIANTS.items():
            if name == "combined" or not getattr(args, name):
                continue
            trial_build = combined.build(rom, layout, study, room_layout, preview, **options)
            trials[name], records, pages, report[name] = trial_build
            if name == "bold":
                bold = trial_build
                bold_lines = combined.menu_lines(preview, options["face"])
                pins = json.loads((TEST/"bold.json").read_text())
                for route in core_room.ROUTES:
                    refs["bold-english-"+route] = {**refs["english-"+route], **pins[route]}
                for route, hero in storm.CASES.items():
                    if hero in opening.PARTY:
                        refs["bold-finale-"+route] = {**refs["finale-"+route], **pins["pages"],
                                                      **pins.get(storm.reference(route), {})}
                bold_core_refs = {route: {**core_refs[route], **changes}
                                  for route,changes in pins["cores"].items() if route in core_refs}
            else:
                check(records == shared_layout and pages == shared_pages, f"{name} trial changed scripts")
            cases.extend([(core,name+"-"+label,seed,route) for core,label,seed,route in cases
                          if label.startswith(("english-","finale-"))])

            if options["directory"]:
                folder = root if name == "directory" else root/name
                folder.mkdir(exist_ok=True)
                info = report[name]
                info["sweeps"] = selector_probe.run(folder, MESEN, rom, trials[name], info["events"])
                print(f"Mesen verified all 3,072 IDs on {name} with both tables", flush=True)
        if args.directory and args.integrated:
            for kind in ("pilot","stress"):
                log = Path("selector-"+kind)/"lookups.tsv"
                check((root/log).read_bytes() == (root/"integrated"/log).read_bytes(),
                      f"Font placement changed {kind} lookups")

    def image_for(label):
        variant = label.partition("-")[0]
        if variant in combined.VARIANTS and variant != "combined":
            return trials[variant]
        if label.startswith("combined-"):
            return shared_rom
        if label.startswith("finale-"):
            return final_rom
        if label.startswith("upper-"):
            return upper_rom
        if label.startswith("named-"):
            return named_rom
        if label.startswith("storm-"):
            return storm_rom
        if label.startswith("first-"):
            return first_rom
        if label.startswith("shift-"):
            return shifted_rom
        if label.startswith("english-"):
            return cartridge_rom
        if label.startswith("moved-"):
            return trial
        return images[business.VERSIONS.get(label, "japanese")]

    errors = []
    with ThreadPoolExecutor(args.jobs) as pool:
        pending = {}
        for case in cases:
            options = combined.VARIANTS.get(case[1].partition("-")[0])
            shared = options is not None
            label = case[1].split("-",1)[1] if shared else case[1]
            watch = None
            if shared and trials:
                watch = "trial" if options["storage"] else "base"
            english = label.startswith("english-")
            records = (shared_layout if shared else english_layout) if english else room_layout
            playable = case[1].startswith("bold-")
            if playable and english:
                records = bold[1]
            future = pool.submit(run_case, root, image_for(case[1]), *case, layout, records,
                                 preview if label.startswith("font-") else None,
                                 (bold_lines if playable else preview) if english else None,
                                 fits.get(label), label in paired_labels,
                                 (bold[2] if playable else shared_pages if shared else final_pages) if label.startswith("finale-") else
                                 upper_pages if label.startswith("upper-") else
                                 named_pages if label.startswith("named-") else
                                 storm_pages if label.startswith("storm-") else
                                 page if label.startswith("first-") else None, storage=watch)
            pending[future] = case
        for future in as_completed(pending):
            emulator, label, seed, route = pending[future]
            key = f"{emulator}-{label}"
            shared = label.partition("-")[0] in combined.VARIANTS
            if shared:
                variant, label = label.split("-",1)
            item = {"sram": sha(seed)}
            if label in paired_labels:
                item["rom"] = sfc.SHA256
            if label.startswith("finale-"):
                reference = "mesen-"+label if emulator != "mesen" else "mesen-upper-"+label.removeprefix("finale-")
                item.update(rom=report["finale"]["sha256"], reference=reference)
            if label.startswith("upper-"):
                item.update(rom=report["upper"]["sha256"], reference="mesen-named-"+label.removeprefix("upper-"))
            if label.startswith("named-"):
                item.update(rom=report["name_window"]["sha256"], reference="mesen-storm-"+label.removeprefix("named-"))
            if label.startswith("storm-"):
                name = label.removeprefix("storm-")
                item.update(rom=report["storm"]["sha256"], reference="mesen-first-"+storm.reference(name))
            if label.startswith(("shift-", "first-")):
                prefix, name = label.split("-", 1)
                group = "first_line" if prefix == "first" else "opening_relocation"
                item.update(rom=report[group]["sha256"],
                            reference="mesen-" + opening_relocation.reference(name))
            if label in fits:
                item.update(rom=sfc.SHA256, isolated=True, reference="mesen-"+label.removeprefix("fit-"))
            if label.startswith("english-"):
                name = label.removeprefix("english-")
                reference = "mesen-"+name
                if emulator != "mesen":
                    reference = "mesen-"+label if name in core_room.ROUTES else emulator+"-"+name
                item.update(rom=report["english"]["sha256"], reference=reference,
                            isolated=emulator == "mesen" and name not in core_room.ROUTES)
            if label.startswith("font-"):
                item.update(rom=sfc.SHA256, isolated=True, reference="mesen-"+label.removeprefix("font-"))
            if label.startswith("moved-"):
                item["rom"] = report["relocation"]["sha256"]
                item["reference"] = "mesen-" + label.removeprefix("moved-")
            if label in business.VERSIONS:
                item.update(rom=HASHES[business.VERSIONS[label]], isolated=True)
            if shared:
                prefix = "-combined-" if variant!="combined" else "-"
                item.update(rom=report[variant]["sha256"], reference=emulator+prefix+label)
            report["cases"][key] = item
            try:
                actual = future.result()
                if emulator != "mesen":
                    worker = json.loads((root/key/"core.json").read_text())
                    item.update(core=worker["core"], version=worker["version"], frames=worker["frames"],
                                state_checks=len(worker["state"]))
                    if worker["route"]:
                        expected = bold_core_refs if shared and variant == "bold" else core_refs
                        compare(actual, expected[worker["route"]])
                        item["comparisons"] = len(actual)
                        print(f"PASS {key} ({len(actual)} full frames matched Mesen references)", flush=True)
                        continue
                ref = ROUTES[route] if emulator == "mesen" else emulator
                if label == "business-spanish":
                    # Text is garbled in this fixture. Do not endorse it as a visual baseline.
                    item.update(comparisons=0, diagnostic=True)
                    print(f"PASS {key} (state and renderer only, diagnostic images)", flush=True)
                else:
                    if label in refs:
                        ref = label
                    if shared and variant == "bold" and "bold-"+label in refs:
                        ref = "bold-"+label
                    if label.startswith("moved-"):
                        ref = label.removeprefix("moved-")
                    compare(actual, refs[ref])
                    item["comparisons"] = len(actual)
                    print(f"PASS {key} ({len(actual)} screens)", flush=True)
            except Exception as exc:
                errors.append(key)
                item["error"] = str(exc)
                print(f"FAIL {key} {exc}", flush=True)
    if fits and not errors:
        for label in fits:
            key = "mesen-"+label
            # Cold starts can differ by a frame. Check every dispatch and
            # argument in order, with the individual pause bounds checked above.
            def sequence(case):
                return [(k,v) for _,k,v in read_trace(root/case)]
            if sequence(key) != sequence(report["cases"][key]["reference"]):
                errors.append(f"Opening layout changed gameplay for {key}")
            else:
                report["cases"][key]["trace_matched"] = True
    if args.cores and args.english and not errors:
        try:
            matrix = core_room.verify_matrix(report["cases"], report["english"]["sha256"],
                                             {name: sha(data) for name, data in seeds.items()})
            report["english"]["cores"] = matrix
            print(f"English cores matched {len(matrix['boots'])} boots and {len(matrix['choices'])} choices")
        except ValueError as exc:
            errors.append(str(exc))
    if not errors:
        # These four ordinary boots together reach even the commands skipped
        # by Julian's party setup. Count a speech run once, at its first fetch.
        seen = set()
        for route in opening.PARTY:
            path = root / ("mesen-" + ROUTES[route]) / "trace.tsv"
            for row in path.read_text().splitlines():
                _, kind, value = row.split("\t")
                if kind == "step":
                    seen.add(int(value[:6], 16) - 0xC00000)
        reached = sum(offset in seen for offset, _, _ in layout)
        report["rebuilt_event"]["records_reached"] = reached
        if reached != len(layout):
            errors.append("846 instruction coverage")
        print(f"Event 846 reached {reached}/{len(layout)} records across four routes")
        if args.dialogue:
            # Bare event targets are read by the selector without a script fetch.
            seen = set()
            for label in room.CASES:
                path = root / ("mesen-" + label) / "trace.tsv"
                for row in path.read_text().splitlines():
                    _, kind, value = row.split("\t")
                    if kind in ("fetch", "transfer"):
                        seen.add(int(value[:6], 16) - 0xC00000)
            reached = sum(offset in seen for offset, _, _ in room_layout)
            report["room_event"]["records_reached"] = reached
            if reached != len(room_layout):
                errors.append("401 instruction coverage")
            print(f"Event 401 reached {reached}/{len(room_layout)} records across four room cases")
        if args.font:
            matched = []
            for name in ("wait", "prepare"):
                reference = root / ("mesen-"+name)
                test = root / ("mesen-font-"+name)
                if (read_trace(reference) == read_trace(test) and
                        all((test/f).read_bytes() == (reference/f).read_bytes()
                            for f in ("font.tsv", "prompt.bin", "original.bin"))):
                    matched.append(name)
                else:
                    errors.append(f"Font preview changed trace or initial tiles for {name}")
            report["font_preview"]["paired_traces"] = matched
            print(f"Font preview matched {len(matched)}/2 gameplay traces")
        if args.english:
            matched = []
            for label in relocation.CASES:
                try:
                    baseline = read_trace(root / ("mesen-" + label))
                    translated = read_trace(root / ("mesen-english-" + label))
                    cartridge.compare_traces(baseline, translated)
                    matched.append(label)
                except ValueError as exc:
                    errors.append(f"{label} {exc}")
            report["english"]["paired_traces"] = matched
            print(f"English cartridge matched {len(matched)}/{len(relocation.CASES)} gameplay traces")
        if args.opening_relocation:
            try:
                study = opening_relocation.verify_pairs(root, read_trace, layout)
                report["opening_relocation"].update(study)
                print(f"Moved 846 reached {study['records_reached']} records and matched "
                      f"{len(study['paired_traces'])} traces including 845 and 847")
            except ValueError as exc:
                errors.append(f"Opening relocation {exc}")
        if args.first_line:
            try:
                pairs = opening_english.verify_pairs(root, read_trace, page, rom)
                report["first_line"]["pairs"] = pairs
                print(f"First English line matched {len(pairs)} gameplay traces and "
                      f"{sum('pause' in info for info in pairs.values())} preview panels")
            except ValueError as exc:
                errors.append(f"First English line {exc}")
        if args.storm:
            try:
                pairs = storm.verify_pairs(root, read_trace, storm_pages)
                report["storm"]["pairs"] = pairs
                print(f"Storm matched {len(pairs)} traces and {sum(bool(p) for p in pairs.values())} two-page replays")
            except ValueError as exc:
                errors.append(f"Storm {exc}")
        if args.name_window:
            try:
                pairs = name_window.verify_pairs(root, read_trace, named_pages)
                report["name_window"]["pairs"] = pairs
                print(f"Live name matched {len(pairs)} traces and {sum(bool(p) for p in pairs.values())} two-page replays")
            except ValueError as exc:
                errors.append(f"Live name {exc}")
        if args.upper:
            try:
                pairs = upper.verify_pairs(root, read_trace, upper_pages, rom)
                report["upper"]["pairs"] = pairs
                print(f"Upper windows matched {len(pairs)} traces and {sum(bool(p) for p in pairs.values())} paired displays")
            except ValueError as exc:
                errors.append(f"Upper windows {exc}")
        if args.finale:
            try:
                pairs = finale.verify_pairs(root, read_trace, final_pages, rom)
                report["finale"]["pairs"] = pairs
                print(f"Complete opening matched {len(pairs)} traces and {sum(bool(p) for p in pairs.values())} nine-page replays")
                if args.cores:
                    matrix = core_opening.verify_matrix(report["cases"], report["finale"], sha(seeds["FF"]))
                    report["finale"]["cores"] = matrix
                    print(f"English opening matched {len(matrix)} cross-core replays")
            except ValueError as exc:
                errors.append(f"Complete opening {exc}")
        if args.relocation:
            matched = []
            for label in relocation.CASES:
                try:
                    baseline = read_trace(root / ("mesen-" + label))
                    moved = read_trace(root / ("mesen-moved-" + label))
                    relocation.compare_traces(baseline, moved)
                    matched.append(label)
                except ValueError as exc:
                    errors.append(f"{label} {exc}")
            report["relocation"]["paired_traces"] = matched
            print(f"Event 401 matched {len(matched)}/{len(relocation.CASES)} traces after relocation")
    if args.combined and not errors:
        try:
            pairs = combined.verify_pairs(root, report, read_trace, LIBRETRO if args.cores else (), seeds)
            report["combined"]["pairs"] = pairs
            print(f"Combined cartridge matched {len(pairs)} separate replays")
            for name in trials:
                pairs = combined.verify_pairs(root, report, read_trace, LIBRETRO if args.cores else (), seeds, name,
                                              fonts=(combined_build, bold) if name == "bold" else None)
                report[name]["pairs"] = pairs
                print(f"{name} matched {len(pairs)} combined replays")
        except ValueError as exc:
            errors.append(f"Combined cartridge {exc}")
    if args.saves:
        save_refs = json.loads((TEST/"savegame.json").read_text())
        save_images = {"japanese": rom, "english": cartridge_rom}
        if args.combined:
            save_images["combined"] = shared_rom
            save_images.update(trials)
        report["saves"] = savegame.run(root, save_images, save_refs,
                                       launch_core, args.jobs, report["cases"], errors)
    for version in images:
        check(rom_bytes(version) == images[version], f"Source {version} ROM changed")
    report["passed"] = not errors
    report["comparisons"] = sum(case.get("comparisons", 0) for case in report["cases"].values())
    (root/"results.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    check(not errors, f"Failed cases {errors}")
    print(passed_summary(report))


if __name__ == "__main__":
    main()
