"""Real slot-one saves and restarts after Katarina chooses Prepare."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json

from .combined import VARIANTS
from .core_room import CORES
from .remaster import check

LANGUAGES = ("japanese", "english")
PILOTS = ("ride","arrival","exchange","kitchen","ship","ending","multibank")
BLANK = b"\xff" * 8192
WRITE = {"9415": "before", "9625": "menu", "9740": "slots", "9850": "saved"}
READ = {"295": "load", "680": "restored", "1450": "hall", "1670": "prompt", "1755": "options"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def loads():
    """Both directions locally, and every Japanese writer on every English reader."""
    for reader in CORES:
        for writer in CORES:
            if reader == writer:
                for src in LANGUAGES:
                    for dst in LANGUAGES:
                        yield reader, writer, src, dst
            else:
                yield reader, writer, "japanese", "english"


def combined_loads(build="combined", previous="english"):
    """Check the combined image in both directions on all three cores."""
    for reader in CORES:
        for writer in CORES:
            yield reader, writer, "japanese", build
            yield reader, writer, build, "japanese"
            if reader == writer:
                yield reader, writer, build, build
                yield reader, writer, previous, build
                yield reader, writer, build, previous


def verify_state(worker, core, language, route, *, door=False):
    check(not door or (route == "load" and language == "english"), "Wrong door profile")
    write = route == "save"
    check(route in ("save", "load") and language in LANGUAGES and core in CORES, "Unknown save case")
    check(worker["route"] == route and worker["frames"] == (9980 if write else 1755)
          and worker["captures"] == (WRITE if write else READ), "Wrong save schedule")
    if core == "bsnes":
        check(not worker["state"], "Unexpected bsnes work RAM")
        return

    def state(event, pc, active=0, row=0, count=0):
        return dict(hero=7, hp=145, name="8791a99650505050", actor=12, story=2,
                    event=event, pc=pc, active=active, row=row, count=count)

    english = language == "english"
    if write:
        prepared = state("401", "FA58D5" if english else "FB08F8", 0, 1, 2)
        expected = {"9415": prepared, "9850": prepared}
    else:
        expected = {"680": state("000", "000000"), "1450": state("400", "53C2E2" if door else "FB08B4"),
                    "1670": state("401", "FA5881" if english else "FB08DC", 1),
                    "1755": state("401", "FA58D0" if english else "FB08F3", 1, 0, 2)}
    check(worker["state"].keys() == expected.keys(), "Missing or extra save state samples")
    for frame, values in expected.items():
        check(worker["state"][frame] == values, f"Incorrect Katarina state at frame {frame}")


def verify_bytes(initial, final, route, allowed, samples=None):
    check(len(initial) == len(final) == 8192, "Unexpected SRAM length")
    if route == "save":
        check(initial == BLANK, "Writer requires fresh SRAM")
        check(final != initial and digest(final) in allowed, "Unexpected slot-one save")
        if samples is not None:
            check(samples == {"9740": digest(BLANK), "9850": digest(final)},
                  "Slot changed outside the save action")
    else:
        check(route == "load" and digest(initial) in allowed, "Unverified save source")
        check(final == initial, "Reload modified SRAM")


def verify_screens(folder, captures, refs, language):
    from PIL import Image
    check({p.stem for p in folder.glob("*.png")} == set(captures.values()), "Wrong save captures")
    actual = {}
    for name in captures.values():
        with Image.open(folder/(name+".png")) as im:
            check(im.format == "PNG", "Expected save PNG")
            actual[name] = f"{im.width}x{im.height} " + digest(im.convert("RGB").tobytes())
    (folder/"observed.json").write_text(json.dumps(actual, indent=2)+"\n")
    for name, value in actual.items():
        ref = name+"-"+language[0] if name in ("prompt", "options") else name
        check(value == refs[ref], f"Unexpected save screen {name}")
    return len(actual)


def run(root, images, refs, launch, jobs, cases, errors):
    """Finish each independent writer before launching any consumers of its SRAM."""
    def session(task):
        core, writer, src, dst = task
        source = f"{writer}-save-{src}"
        route = "load" if writer else "save"
        key = f"{core}-load-{writer}-{src}-{dst}" if writer else f"{core}-save-{dst}"
        language = "english" if dst in VARIANTS or dst in PILOTS else dst
        item = dict(rom=digest(images[dst]), language=language, operation=route)
        folder = root/key
        folder.mkdir()
        try:
            if writer:
                check("error" not in cases[source], f"Failed source {source}")
                seed = (root/source/"final.srm").read_bytes()
                check(digest(seed) == cases[source]["final_sram"], "Source SRAM changed")
                item["source"] = source
            else:
                seed = BLANK
            item["sram"] = digest(seed)
            (folder/"initial.srm").write_bytes(seed)
            launch(folder, images[dst], core, seed, route)
            worker = json.loads((folder/"core.json").read_text())
            final = (folder/"final.srm").read_bytes()
            item.update(core=worker["core"], version=worker["version"], frames=worker["frames"],
                        final_sram=digest(final), state_checks=len(worker["state"]))
            verify_state(worker, core, language, route)
            samples = worker["sram"] if not writer and core != "bsnes" else None
            verify_bytes(seed, final, route, refs[writer or core]["save"]["sram"], samples)
            face = "bold" if dst in ("bold", *PILOTS) else language
            item["comparisons"] = verify_screens(folder, worker["captures"], refs[core][route], face)
        except Exception as exc:
            item["error"] = str(exc)
        return key, item

    def batch(pool, tasks):
        keys = []
        for key, item in pool.map(session, tasks):
            cases[key] = item
            keys.append(key)
            if "error" in item:
                errors.append(key)
                print(f"FAIL {key} {item['error']}", flush=True)
            else:
                print(f"PASS {key} ({item['comparisons']} screens)", flush=True)
        return keys

    with ThreadPoolExecutor(jobs) as pool:
        if any(name in images for name in PILOTS):
            # The two Bold builds share the same room pixels and save format.
            new, previous = ("arrival","ride") if "arrival" in images else ("ride","bold")
            if "exchange" in images:
                new, previous = ("kitchen","exchange") if "kitchen" in images else ("exchange","arrival")
            if "ship" in images:
                new, previous = ("ending","ship") if "ending" in images else ("ship","kitchen")
            if "multibank" in images:
                new, previous = "multibank","ending"
            check(set(images) == {"japanese", previous, new}, "Wrong pilot save sources")
            writers = batch(pool, [(c, None, None, lang) for c in CORES for lang in images])
            return {"writes": writers, "reads": batch(pool, combined_loads(new, previous))}
        writes = batch(pool, [(c, None, None, lang) for c in CORES for lang in LANGUAGES])
        extra = {name: batch(pool, [(c, None, None, name) for c in CORES])
                 for name in VARIANTS if name in images}
        result = {"writes": writes, "reads": batch(pool, loads())}
        for name, keys in extra.items():
            previous = "english" if name == "combined" else "combined"
            result[name] = {"writes": keys, "reads": batch(pool, combined_loads(name,previous))}
    return result
