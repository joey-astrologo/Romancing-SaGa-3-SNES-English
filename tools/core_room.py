"""Compare the English room on libretro with reviewed Mesen frames."""
import hashlib

from .remaster import check

CORES = ("bsnes", "bsnes2014_accuracy", "snes9x")
ROUTES = ("wait", "prepare")
SHOTS = ("prompt", "options", "outcome")

# Observed output levels of bsnes 115 at default gamma, indexed by SNES channel.
# The dark half is nonlinear. Reject unmapped levels instead of rounding them.
BSNES = (0, 2, 5, 10, 16, 23, 30, 38, 47, 56, 66, 75, 87, 98, 109, 121,
         132, 140, 148, 156, 165, 173, 181, 189, 198, 206, 214, 222, 231, 239, 247, 255)


def pixels(image, core):
    """Recover the 256x224 picture in five bits per channel, with no masks."""
    check(core in (*CORES, "mesen"), "Unknown room video source")
    wide = core == "bsnes2014_accuracy"
    check(image.size == (512 if wide else 256, 224), "Unexpected room dimensions")
    im = image.convert("RGB")
    if wide:
        # Check both copies before dropping the redundant columns.
        raw = im.tobytes()
        check(all(raw[i::6] == raw[i+3::6] for i in range(3)), "Unequal doubled columns")
        im = im.resize((256, 224), resample=0)  # nearest
    if core == "bsnes":
        levels = [255] * 256
        for i, value in enumerate(BSNES):
            levels[value] = i
        data = im.point(levels * 3).tobytes()
        check(255 not in data, "Unexpected bsnes color curve")
        return data
    # Mesen and Accuracy expand the original channels. Snes9x supplies RGB565.
    return im.point([i >> 3 for i in range(256)] * 3).tobytes()


def fingerprints(folder, core, shots=SHOTS):
    from PIL import Image
    result = {}
    for name in shots:
        with Image.open(folder / (name + ".png")) as image:
            check(image.format == "PNG", "Expected emulator PNG")
            data = pixels(image, core)
            result[name] = "256x224 " + hashlib.sha256(data).hexdigest()
    return result


def verify(report, core, route):
    check(core in CORES and route in ROUTES, "Unknown core replay")
    wait = route == "wait"
    end = 9800 if wait else 9460
    outcome = "9765" if wait else "9415"
    check(report["route"] == route and report["frames"] == end and
          report["captures"] == {"9165": "prompt", "9255": "options", outcome: "outcome"},
          "Incorrect core replay schedule")
    if core == "bsnes":
        check(report["state"] == {}, "Unexpected bsnes state")
        return

    def state(pc, story, count=0, row=0, active=1):
        return dict(event="40D" if story == 3 else "401", pc=pc, active=active,
                    row=row, count=count, story=story)

    # First entry varies by one 30-frame input period. Both runs are inside
    # the map transition at 4060. After the walk, the choice timing is fixed.
    expected = {"4060": state("FA5842", 1), "9165": state("FA5881", 2),
                "9255": state("FA58D0", 2, 2, int(not wait))}
    for frame, pc in zip(("9276", outcome, str(end)), ("FB0A38", "FB0ADB", "FB0AE0")):
        expected[frame] = state(pc, 3, 2) if wait else state("FA58D5", 2, 2, 1, 0)
    check(report["state"].keys() == expected.keys(), "Incomplete room state trace")
    for frame, values in expected.items():
        check(report["state"][frame] == values, f"Incorrect room state on frame {frame}")


def verify_matrix(cases, digest, seeds):
    """Refuse partial matrices, mismatched images and unpaired boot seeds."""
    boots, choices = [], []
    for core in CORES:
        for label in (*seeds, *ROUTES):
            key = core + "-english-" + label
            replay = label in ROUTES
            reference = "mesen-english-" + label if replay else core + "-" + label
            case, original = cases.get(key, {}), cases.get(reference, {})
            check(case.get("reference") == reference and case.get("rom") == digest and
                  case.get("comparisons") == original.get("comparisons") == 3 and
                  case.get("sram") == original.get("sram") == seeds["FF" if replay else label],
                  f"Missing or mismatched English comparison for {key}")
            check(case.get("state_checks") == (6 if replay and core != "bsnes" else 0),
                  f"Wrong state coverage for {key}")
            (choices if replay else boots).append(key)
    return {"boots": boots, "choices": choices}
