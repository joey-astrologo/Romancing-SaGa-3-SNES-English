"""Sarah and Thomas in the upper dialogue window of opening event 846."""
from dataclasses import replace

from . import cartridge, font, latin, name_window, opening, opening_english as first
from . import opening_fit as fit, opening_relocation as move, relocation, storm
from .remaster import check

SPEAKERS = ("sarah","thomas")
SOURCE = (0x3C14A7,0x3C14DA)
SIZE = (25,31)
WIDTHS = ((135,118),(90,87,107))
BLOCKS = ((9,8,4),(8,8,8))
GROWTH = (61,66)
SHIFT = sum(GROWTH)


def program(rom, layout, study):
    script, pages, glyphs = name_window.program(rom, layout, study)
    speeches = [(pos,size) for pos,size,ins in layout if ins.op=="speech"]
    check(speeches[2:4] == list(zip(SOURCE,SIZE)), "Unexpected upper speech boundaries")
    upper, spans = [], []
    for i,key in enumerate(SPEAKERS):
        window = study["windows"][key]
        check(window["line"] == opening.LINES[2+i] and window["offset"] == f"{SOURCE[i]:06X}"
              and window["original_bytes"] == SIZE[i] and len(window["pages"]) == 1
              and tuple(map(fit.width,window["pages"][0])) == WIDTHS[i], "Unexpected upper layout")
        lines = tuple(window["pages"][0])
        glyphs.update({ch:latin.OPENING[ch] for ch in sorted(set("".join(lines)))})
        # Empty blocks use ordinary draws. Keep every dispatch and pause on
        # the frame occupied by its Japanese counterpart, including newlines.
        tokens = []
        for row,slots in enumerate(BLOCKS[i]):
            # A full row already wrapped. Another newline would scroll Sarah's question.
            if row and BLOCKS[i][row-1] < font.SLOTS:
                tokens.append(b"\x24")
            if row < len(lines):
                count = (WIDTHS[i][row]+15)//16
                tokens.extend(cartridge.encode_blocks(lines[row],count,glyphs))
            else:
                count = 0
            tokens.extend([b"\x50"]*(slots-count))
        tokens.append(b"\x2C")
        data = b"".join(tokens)
        offset = SOURCE[i]-opening.START+first.GROWTH+storm.GROWTH+sum(GROWTH[:i])
        check(script[offset:offset+SIZE[i]] == rom[SOURCE[i]:SOURCE[i]+SIZE[i]] and
              len(data)==SIZE[i]+GROWTH[i], "Wrong upper speech size or location")
        script = script[:offset]+data+script[offset+SIZE[i]:]
        start = move.START+offset
        upper.append(first.Page(lines,tuple(tokens),start))
        spans.append((start&65535,(start+len(data)-1)&65535))
    shifted = tuple(replace(page,start=page.start+SHIFT) for page in pages[3:])
    return script, (*pages[:3],*upper,*shifted), glyphs, spans


def build(rom, layout, study):
    script, pages, glyphs, spans = program(rom,layout,study)
    image, _, report = name_window.cartridge_image(rom,study,script,pages,glyphs,spans)
    report.update(lines=list(opening.LINES[2:4]), widths=[list(w) for w in WIDTHS],
                  speech_bytes=[a+b for a,b in zip(SIZE,GROWTH)])
    return image, pages, report


def verify_render(folder, pages, route, rows, rom, custom, *, tail_reads=(), tail_growth=0):
    reads = [r for page,origin in zip(pages[3:5],(0x2884,0x288C))
             for r in first.block_reads(page,origin,window=64)]
    result = name_window.verify_render(folder,pages,route,rows,rom,custom,
                                       extra_reads=reads,sarah_pause=0xE25B,base=25,
                                       tail_reads=tail_reads,tail_growth=tail_growth)
    if route in move.NEIGHBORS:
        return result
    shots = folder/"first"
    for i,(key,starts,pc) in enumerate((("sarah",(20,29,37),"E25B"),("thomas",(0,8,16),"E2D6"))):
        data = (shots/f"{key}.bin").read_bytes()
        frame = first.verify_tiles(data,pages[3+i],BLOCKS[i],starts=starts)
        check([f for f,k,v in rows if k=="step" and v==f"FC{pc} 2C"] == [frame-7],
              f"Wrong {key} capture frame")
    check((shots/"together.bin").read_bytes()[:2] == (shots/"sarah.bin").read_bytes()[:2],
          "Sarah and Ellen captured on different frames")
    verify_retained(shots)
    return result


def verify_retained(shots):
    thomas = (shots/"thomas.bin").read_bytes()
    for key in ("lead","name"):
        upper = (shots/f"{key}-upper.bin").read_bytes()
        check(upper[:2] == (shots/f"{key}.bin").read_bytes()[:2] and upper[2:] == thomas[2:],
              f"Thomas tile map or patterns changed on {key}")


def dispatch_map(pages, rom):
    return map_speeches(pages[3:5],rom,SOURCE,SIZE,name_window.START-name_window.SOURCE)


def map_speeches(pages, rom, sources, sizes, delta):
    """Map each original speech opcode to one English command on the same frame."""
    targets = {}
    for page,start,size in zip(pages,sources,sizes):
        pc = start
        for pos,token in page.dispatches():
            check(pc < start+size and (token==b"\x2C") == (rom[pc]==0x2C), "Speech pause moved")
            old = pc + delta
            targets[old&65535] = (rom[pc],pos&65535,token[0])
            pc += 2 if 0x20 <= rom[pc] <= 0x23 else 1
        check(pc==start+size, "Wrong speech dispatch count")
    return targets


def expected_trace(before, targets):
    return shifted_trace(before,targets,gap=range(0xE21F,0xE239),tail=range(0xE258,0xE327),growth=GROWTH)


def shifted_trace(before, targets, *, gap, tail, growth):
    """Only pointers in the moved FC script change. Keep WRAM reads untouched."""
    for frame,kind,value in before:
        if kind=="event" and value.startswith("846 "):
            check(value==f"846 FC E060 {tail.stop:04X}","Unexpected reference bounds")
            value = f"846 FC E060 {tail.stop+sum(growth):04X}"
        elif kind in ("step","fetch"):
            addr,sep,args = value.partition(" ")
            if len(addr)==4 or addr.startswith("FC"):
                pc = int(addr[-4:],16)
                if pc in targets:
                    old,pc,marker = targets[pc]
                    if kind=="step":
                        check(args==f"{old:02X}", "Unexpected speech reference opcode")
                        args = f"{marker:02X}"
                elif pc in gap:
                    pc += growth[0]
                elif pc in tail:
                    pc += sum(growth)
                value = addr[:-4]+f"{pc:04X}"+sep+args
        yield frame,kind,value


def compare_traces(name, pages, before, after, rom):
    if not storm.delay(name):
        relocation.compare_rows(before,after)
        return {}
    targets = dispatch_map(pages,rom)
    relocation.compare_rows(list(expected_trace(before,targets)),after)
    steps = [(f,v) for f,k,v in after if k=="step"]
    expected = [f"FC{pc:04X} {marker:02X}" for _,pc,marker in targets.values()]
    check([v for _,v in steps if "FCE206" <= v < "FCE25C" or "FCE276" <= v < "FCE2D7"] == expected,
          "Incomplete upper window dispatches")
    return {"pauses":[f for f,v in steps if v in ("FCE25B 2C","FCE2D6 2C")],
            "handoff":next(f for f,k,v in after if k=="event" and v.startswith("848 ")),
            "dispatches":len(expected)}


def verify_pairs(root, read_trace, pages, rom):
    pairs = {}
    preview = root/"mesen-fit-julian/preview"
    for name in storm.CASES:
        folder = root/("mesen-upper-"+name)
        baseline = root/("mesen-named-"+name)
        pairs[name] = compare_traces(name,pages,read_trace(baseline),read_trace(folder),rom)
        if not pairs[name]:
            continue
        for key,left,ref in (("together",32,"sarah"),("thomas",96,"thomas"),
                             ("lead",96,"thomas"),("name",96,"thomas")):
            actual = first.panel(folder/f"first/{key}.png",left,31)
            check(actual.tobytes()==first.panel(preview/f"{ref}.png",left,31).tobytes(),
                  f"Wrong upper panel during {name} {key}")
            if key!="thomas":
                lower = first.panel(folder/f"first/{key}.png",16)
                check(lower.tobytes()==first.panel(baseline/f"first/{key}.png",16).tobytes(),
                      f"Lower window changed during {name} {key}")
    return pairs
