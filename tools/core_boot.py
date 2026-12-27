"""Isolated libretro boot, opening, room and save replay worker."""
import ctypes as c
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import zlib

U, I, B, P, S, STR = c.c_uint, c.c_int, c.c_bool, c.c_void_p, c.c_size_t, c.c_char_p


class Game(c.Structure):
    _fields_ = [("path", STR), ("data", P), ("size", S), ("meta", STR)]


class Info(c.Structure):
    _fields_ = [("name", STR), ("version", STR), ("extensions", STR),
                ("fullpath", B), ("block_extract", B)]


class AVInfo(c.Structure):
    _fields_ = [("geometry", U * 4), ("aspect", c.c_float),
                ("fps", c.c_double), ("sample_rate", c.c_double)]


def png(path, data, w, h, pitch, fmt):
    """Convert libretro software frames (0RGB1555, XRGB8888 or RGB565)."""
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    buf = bytearray()
    for y in range(h):
        row = memoryview(data)[y*pitch:(y+1)*pitch].cast("I" if fmt == 1 else "H")
        buf.append(0)
        for v in row[:w]:
            if fmt == 1:
                buf.extend(((v >> 16) & 255, (v >> 8) & 255, v & 255))
            else:
                green = 63 if fmt == 2 else 31
                buf.extend((((v >> (11 if fmt == 2 else 10)) & 31)*255//31,
                            ((v >> 5) & green)*255//green, (v & 31)*255//31))
    header = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
                     chunk(b"IDAT", zlib.compress(buf)) + chunk(b"IEND", b""))


SELECT, START, UP, DOWN, LEFT, RIGHT, A = 2, 3, 4, 5, 6, 7, 8  # libretro joypad IDs
SAVE_SHOTS = {9415: "before", 9625: "menu", 9740: "slots", 9850: "saved"}
LOAD_SHOTS = {295: "load", 680: "restored", 1450: "hall", 1670: "prompt", 1755: "options"}

# Mesen pause frames, the name lookup and the 846 -> 848 transfer.
OPENING = {
    "julian": ((1288,1455,1530,1589,1662,1704,1760,1826,1887), 1749, 1942),
    "renamed": ((1619,1785,1830,1889,1962,2004,2036,2096,2127), 2019, 2152),
}
PAGES = ("page","storm","ellen","together","thomas","lead","name","laughter","rain")


def opening_shots(route):
    # Capture the reviewed animation phases. Never search for a matching frame.
    pauses, _, transfer = OPENING[route]
    offsets = (0,7,7,7,4,4,7,4,3) if route == "julian" else (0,2,6,5,3,3,6,2,0)
    return {**{p+d: key for p,d,key in zip(pauses,offsets,PAGES)}, transfer+200: "clouds"}


def opening_samples(route):
    pauses, lookup, transfer = OPENING[route]
    length = 2 if route == "julian" else 8
    return {*pauses, *range(lookup-1,lookup+length+2), transfer-1, transfer, transfer+200}


def opening_button(frame, route):
    """Follow the two nine-page controller schedules in tests/mesen/opening.lua."""
    rename = route == "renamed"
    if 120 <= frame < 300 and frame % 30 < 4:
        return START
    if rename and 300 <= frame < 304:
        return DOWN
    if 330 <= frame < 334:
        return A
    for turn in ((1800, 2010) if rename else (1500, 1740)):
        if turn <= frame < turn + 64:
            return A if frame in (turn, turn+60) else None
    if frame < 540 or frame % 30 >= 4:
        return None
    if rename:
        if 570 <= frame < 960:
            if frame < 600:
                return RIGHT
            if frame < 630:
                return DOWN
            return RIGHT if frame % 60 < 4 else A
        return START if 960 <= frame < 1020 else A
    if frame >= 1200 and frame % 60 >= 4:
        return None
    return START if 600 <= frame < 690 else A


# Controller-only routes through the combined events. The numbers are Steam
# line IDs, paired with frames in the input schedule used by compatibility.lua.
NATURAL = {
    "field-julian": {6118:"60052",6266:"60073",6720:"60177",6778:"60185",6822:"60198",
                     6923:"60214",7978:"60434",8023:"60443",8216:"60487",8791:"60639"},
    "field-khalid": {1950:"59399",2135:"59412",2310:"59425",2370:"59430",2530:"59437",3110:"59526"},
    "field-katarina": {1490:"58427",1770:"58455",10522:"62742"},
}


def natural_shots(route,core):
    # Snes9x reaches 84C one controller period later on both cartridges
    # with this input schedule. Shift captures only, never controller input.
    offset = 30 if route=="field-julian" and core=="snes9x" else 0
    return {tick+offset:line for tick,line in NATURAL[route].items()}


def button(frame, route):
    """Controller 1, following the Katarina schedule in tests/mesen/opening.lua."""
    if not route:
        return None
    if route in OPENING:
        return opening_button(frame, route)
    if route=="equipment" and frame>=7800:
        return {7860:SELECT,7980:A,8070:A}.get(frame-frame%30) if frame%30<4 else None
    if route=="field-katarina":
        return button(frame,"wait")
    if route in NATURAL:
        if frame<300:
            return START if frame>=120 and frame%30<4 else None
        if 330<=frame<334:
            return A
        if route=="field-khalid" and 375<=frame<465 and (frame-375)%30<4:
            return DOWN
        if frame>=540 and frame%30<4:
            return START if 600<=frame<690 else A
        return None
    if route == "save":
        if frame < 9300:
            return button(frame, "prepare")
        for start, key in ((9470, SELECT), (9600, UP), (9650, A), (9770, A)):
            if start <= frame < start+4:
                return key
        return None
    if route == "load":
        if 120 <= frame < 300 and frame % 30 < 4:
            return START
        if 330 <= frame < 334 or 810 <= frame < 1500 and frame % 30 < 4 or 1680 <= frame < 1684:
            return A
        if 720 <= frame < 760:
            return DOWN
        if 1500 <= frame < 1540:
            return UP
        return None
    if frame >= 7800:
        for end, key in ((7824, DOWN), (7930, LEFT), (8100, DOWN), (8224, LEFT), (8300, DOWN)):
            if frame < end:
                return key
        if 9000 <= frame < 9040:
            return UP
        if 9200 <= frame < 9260:
            return DOWN if route == "prepare" and 9220 <= frame < 9224 else None
        return A if frame % 30 < 4 else None
    if 120 <= frame < 300 and frame % 30 < 4:
        return START
    if 300 <= frame < 304 or 375 <= frame < 465 and (frame-375) % 30 < 4:
        return DOWN
    if 330 <= frame < 334:
        return A
    if frame >= 540 and frame % 30 < 4:
        return START if 600 <= frame < 690 else A
    return None


def opening_state(ram):
    def read(offset, size=1):
        return int.from_bytes(c.string_at(ram + offset, size), "little")
    return dict(event=f"{read(0xD51B, 2):03X}", pc=f"{read(0x78, 3):06X}",
                end=f"{read(0x7B, 2):04X}", active=read(0x76), hero=read(0xF000),
                name=c.string_at(ram+0xD56D, 8).hex().upper())


def room_state(ram):
    """Read only the active event, instruction pointer, choice and story state."""
    def read(offset, size=1):
        return int.from_bytes(c.string_at(ram + offset, size), "little")
    return dict(event=f"{read(0xD51B, 2):03X}", pc=f"{read(0x78, 3):06X}",
                active=read(0x76), row=read(0xD3BF), count=read(0xD3C1),
                story=read(0xF4AA) & 15)


def save_state(ram):
    return dict(room_state(ram), hero=c.string_at(ram+0xF000, 1)[0],
                name=c.string_at(ram+0xF300, 8).hex(), actor=c.string_at(ram+0xF485, 1)[0] & 15,
                hp=int.from_bytes(c.string_at(ram+0xF014, 2), "little"))


def run(core, rom, data, route="", *, extra_save_shots=None, tavern_hold=None, extra_frames=None):
    if route not in ("", "wait", "prepare", "save", "load", "ride", "arrival", "exchange", "kitchen", "ship", "ending", "equipment", *OPENING, *NATURAL):
        raise ValueError("Unknown replay route")
    persistence = route in ("save", "load")
    if route=="equipment":
        checkpoints = {8160:"equipped"}
        frames = max(checkpoints)
    elif route in NATURAL:
        checkpoints = natural_shots(route,core.name.split("_libretro")[0])
        samples = set(checkpoints)
        frames = max(samples)
    elif route in ("arrival","exchange","kitchen","ship","ending"):
        checkpoints = {5300:"welcome",5442:"weather",5550:"request"}
        if route in ("exchange","kitchen","ship","ending"):
            checkpoints[5610] = "answer"
        if route in ("kitchen","ship","ending"):
            checkpoints.update({5699:"invite",5724:"meal",5797:"kitchen",5820:"walk"})
        if route in ("ship","ending"):
            checkpoints.update({5980:"ship",6018:"okay",6072:"what",6155:"follow"})
        if route=="ending":
            checkpoints.update({6214:"cargo_invite",6268:"go",6354:"friends",6411:"past",6500:"exit"})
        samples = set(checkpoints)
        frames = max(checkpoints)
    elif route == "ride":
        checkpoints = {3352:"window", 5200:"tavern"}
        samples = {3312, 3313, 3352, 3470, 5191, 5192, 5200}
        frames = max(checkpoints)
    elif route in OPENING:
        checkpoints = opening_shots(route)
        samples = opening_samples(route)
        frames = max(checkpoints)
    else:
        frames = {"": 1000, "wait": 9800, "prepare": 9460, "save": 9980, "load": 1755}[route]
        checkpoints = ({9165: "prompt", 9255: "options", 9765 if route == "wait" else 9415: "outcome"}
                       if route else {f: f"boot_{f:04d}" for f in (100, 400, 1000)})
        if persistence:
            checkpoints = SAVE_SHOTS if route == "save" else LOAD_SHOTS
            if extra_save_shots:
                if route!="save" or min(extra_save_shots)<=frames:
                    raise ValueError("Extra captures must follow the first save")
                checkpoints = {**checkpoints,**extra_save_shots}
                frames = max(checkpoints)
    lib = c.CDLL(str(core))
    directory = os.fsencode(Path.cwd())
    fmt = frame = 0
    capture = None
    callbacks = []

    def register(name, ret, *args):
        def wrap(fn):
            callback = c.CFUNCTYPE(ret, *args)(fn)
            callbacks.append(callback)  # keep pointers alive for the core
            getattr(lib, "retro_set_" + name)(callback)
        return wrap

    @register("environment", B, U, P)
    def environment(cmd, ptr):
        nonlocal fmt
        if cmd in (9, 30, 31):  # system, content and save directories
            c.cast(ptr, c.POINTER(STR))[0] = directory
            return True
        if cmd == 10:  # SET_PIXEL_FORMAT
            fmt = c.cast(ptr, c.POINTER(I))[0]
            return fmt in (0, 1, 2)
        return False  # core defaults for unsupported options

    @register("video_refresh", None, P, U, U, S)
    def video(ptr, w, h, pitch):
        nonlocal capture
        if ptr and (frame in checkpoints or (extra_frames and frame in extra_frames)):
            capture = (c.string_at(ptr, pitch*h), w, h, pitch, fmt)

    @register("input_state", c.c_int16, U, U, U, U)
    def input_state(port, device, idx, key):
        return int(port == 0 and device == 1 and idx == 0 and key == pressed)

    register("input_poll", None)(lambda: None)
    register("audio_sample", None, c.c_int16, c.c_int16)(lambda l, r: None)
    register("audio_sample_batch", S, P, S)(lambda ptr, n: n)
    lib.retro_get_memory_size.restype = S
    lib.retro_get_memory_data.restype = P
    lib.retro_load_game.restype = B
    pressed = None
    info = Info()
    lib.retro_get_system_info(c.byref(info))
    lib.retro_init()
    image = rom.read_bytes()
    bedroom={}
    if route in ('prepare','save','equipment','wait') and route not in NATURAL:
        if __package__:
            from . import fennel_input
        else:
            import fennel_input
        bedroom=fennel_input.presses(image)
    buffer = c.create_string_buffer(image)
    # Standard bsnes manages its own .srm and exposes no libretro SRAM
    # buffer. Give it a private ROM path too, in case it saves beside it.
    disk = core.name == "bsnes_libretro.dylib"
    if disk:
        with rom.with_suffix(".srm").open("xb") as save:
            save.write(data)
    game = Game(os.fsencode(rom), None if info.fullpath else c.addressof(buffer),
                0 if info.fullpath else len(image), None)
    if not lib.retro_load_game(c.byref(game)):
        sys.exit("core rejected ROM")
    lib.retro_get_system_av_info(c.byref(AVInfo()))
    lib.retro_set_controller_port_device(0, 1)
    size = lib.retro_get_memory_size(0)  # RETRO_MEMORY_SAVE_RAM
    ptr = lib.retro_get_memory_data(0)
    if disk:
        print(f"{info.name.decode()} {info.version.decode()} file SRAM", flush=True)
    else:
        if size != len(data) or not ptr:
            sys.exit(f"unexpected SRAM size {size} or missing buffer")
        initial = c.string_at(ptr, size)
        fill = f"{initial[0]:02X}" if initial.count(initial[:1]) == size else "mixed"
        print(f"{info.name.decode()} {info.version.decode()} SRAM {size} initial {fill}", flush=True)
        c.memmove(ptr, data, size)
        if c.string_at(ptr, size) != data:
            sys.exit("SRAM injection failed")
    ram = lib.retro_get_memory_data(2) if route else None  # RETRO_MEMORY_SYSTEM_RAM
    if route and not disk and (not ram or lib.retro_get_memory_size(2) != 131072):
        sys.exit("Missing 128 KiB work RAM")
    if disk and ram:
        sys.exit("Unexpected bsnes work RAM interface")
    report = dict(core=info.name.decode(), version=info.version.decode(), route=route,
                  frames=frames, captures=checkpoints, state={})
    hashes = set()
    for frame in range(1, frames+1):
        capture = None
        pressed = button(frame, "julian" if route in ("ride","arrival","exchange","kitchen","ship","ending") else route)
        pressed=bedroom.get(frame-1,pressed)
        if tavern_hold is not None and tavern_hold<=frame<tavern_hold+60:
            pressed=None
        lib.retro_run()
        if ram and (route in NATURAL or route in OPENING or route in ("ride","arrival","exchange","kitchen","ship","ending")):
            if frame in samples:
                report["state"][frame] = opening_state(ram)
        elif ram and persistence:
            if (route == "save" and frame in (9415, 9850)) or (route == "load" and frame in (680, 1450, 1670, 1755)):
                report["state"][frame] = save_state(ram)
            if route == "save" and (frame in (9740, 9850) or extra_save_shots and frame in extra_save_shots):
                report.setdefault("sram", {})[frame] = hashlib.sha256(c.string_at(ptr, size)).hexdigest()
        elif ram and (frame in checkpoints or frame in (4060, 9276, frames)):
            report["state"][frame] = room_state(ram)
        # A fixture can request repeated screens (e.g. two uses of the
        # same order) in addition to the route's distinct checkpoints.
        if extra_frames and frame in extra_frames:
            if not capture:
                raise ValueError(f"Missing fixture frame {frame}")
            png(Path(extra_frames[frame]), *capture)
        if frame in checkpoints:
            if not capture:
                sys.exit(f"missing video at {frame}")
            path = Path(checkpoints[frame] + ".png")
            png(path, *capture)
            hashes.add(hashlib.sha256(path.read_bytes()).digest())
    if not disk:
        after = c.string_at(ptr, size)
    lib.retro_unload_game()
    lib.retro_deinit()
    if disk:
        after = rom.with_suffix(".srm").read_bytes()
    if len(after) != len(data) or len(hashes) != len(checkpoints):
        raise ValueError("Unexpected SRAM size or repeated boot frame")
    if persistence:
        Path("final.srm").write_bytes(after)
    Path("core.json").write_text(json.dumps(report, indent=2)+"\n")
    print("complete", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path.cwd() / "test.sfc", Path("initial.srm").read_bytes(),
        sys.argv[2] if len(sys.argv) > 2 else "",
        tavern_hold=int(sys.argv[3]) if len(sys.argv)>3 else None)
