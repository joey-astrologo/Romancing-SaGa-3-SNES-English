"""The complete seven-speech English opening, including laughter and rain."""
import hashlib

from . import cartridge, latin, name_window, opening, opening_english as first, opening_fit as fit
from . import opening_relocation as move, relocation, storm, upper
from .remaster import check

KEYS = ("laughter","rain")
SOURCE = (0x3C152D,0x3C154A)
SIZE = (11,20)
WIDTHS = ((0,93),(118,84))
BLOCKS = ((0,9),(8,7))
GROWTH = (25,50)
TAILS = bytes.fromhex("3C 06 10 A3 4F 30 03 05 4F 30 07 05 4F 30 0C 01")


def program(rom, layout, study):
    script, earlier, glyphs, upper_spans = upper.program(rom,layout,study)
    speeches = [(pos,n) for pos,n,ins in layout if ins.op=="speech"]
    check(speeches[5:] == list(zip(SOURCE,SIZE)), "Unexpected final speech boundaries")
    check(rom[SOURCE[0]-len(TAILS):SOURCE[0]]==TAILS and rom[SOURCE[1]-1]==0x28,
          "Changed laughter tails or rain window")
    pages, spans = [], []
    for i,key in enumerate(KEYS):
        window = study["windows"][key]
        check(window["line"]==opening.LINES[i+5] and window["offset"]==f"{SOURCE[i]:06X}"
              and window["original_bytes"]==SIZE[i] and len(window["pages"])==1
              and tuple(map(fit.width,window["pages"][0]))==WIDTHS[i], "Unexpected final layout")
        lines = tuple(window["pages"][0])
        if i==0:
            check(lines[0]=="" and lines[1].startswith(" "*13), "Changed laughter inset")
        glyphs.update({c:latin.OPENING[c] for c in sorted(set("".join(lines)))})
        tokens = []
        for row,text in enumerate(lines):
            if row:
                tokens.append(b"\x24")
            count = (WIDTHS[i][row]+15)//16
            if count:
                tokens.extend(cartridge.encode_blocks(text,count,glyphs))
            tokens.extend([b"\x50"]*(BLOCKS[i][row]-count))
        tokens.append(b"\x2C")
        data = b"".join(tokens)
        # Both speeches are in the untouched tail of the previous build.
        offset = len(script)-(opening.END-SOURCE[i])
        check(script[offset:offset+SIZE[i]]==rom[SOURCE[i]:SOURCE[i]+SIZE[i]]
              and len(data)==SIZE[i]+GROWTH[i], "Wrong final speech size or location")
        script = script[:offset]+data+script[offset+SIZE[i]:]
        start = move.START+offset
        pages.append(first.Page(lines,tuple(tokens),start))
        spans.append((start&65535,(start+len(data)-1)&65535))
    return script, (*earlier,*pages), glyphs, upper_spans, spans


def build(rom, layout, study):
    script, pages, glyphs, upper_spans, spans = program(rom,layout,study)
    image,_,report = name_window.cartridge_image(rom,study,script,pages[:-2],glyphs,upper_spans,spans)
    report.update(lines=list(opening.LINES),widths=[list(w) for w in WIDTHS],
                  speech_bytes=[a+b for a,b in zip(SIZE,GROWTH)],pages=len(pages))
    return image, pages, report


def verify_render(folder, pages, route, rows, rom, custom):
    reads = [read for page,window in zip(pages[-2:],(64,0))
             for read in first.block_reads(page,0x2A28,window)]
    result = upper.verify_render(folder,pages[:-2],route,rows,rom,custom,
                                 tail_reads=reads,tail_growth=sum(GROWTH))
    if route in move.NEIGHBORS:
        return result
    for i,key in enumerate(KEYS):
        page = pages[7+i]
        data = (folder/f"first/{key}.bin").read_bytes()
        # A leading newline reserves slot zero before the first laugh.
        frame = first.verify_tiles(data,page,BLOCKS[i],starts=(0,1) if i==0 else (0,8))
        pause = relocation.BUS+list(page.dispatches())[-1][0]
        check([f for f,k,v in rows if k=="step" and v==f"{pause:06X} 2C"]==[frame-4],
              f"Wrong {key} capture timing")
        panel = first.panel(folder/f"first/{key}.png",64)
        ink = bytes(p==(255,255,255) for p in panel.getdata())
        result["first/"+key] = "144x48 "+hashlib.sha256(ink).hexdigest()
    return result


def expected_trace(before, targets):
    return upper.shifted_trace(before,targets,gap=range(0xE37A,0xE38C),tail=range(0xE3A0,0xE3A6),growth=GROWTH)


def compare_traces(name, pages, before, after, rom):
    if not storm.delay(name):
        relocation.compare_rows(before,after)
        return {}
    targets = upper.map_speeches(pages[-2:],rom,SOURCE,SIZE,0x3CE36F-SOURCE[0])
    relocation.compare_rows(list(expected_trace(before,targets)),after)
    steps = [(f,v) for f,k,v in after if k=="step"]
    expected = [f"FC{pc:04X} {marker:02X}" for _,pc,marker in targets.values()]
    check([v for _,v in steps if "FCE36F" <= v < "FCE393" or "FCE3A5" <= v < "FCE3EB"] == expected,
          "Incomplete final dispatches")
    pauses = [f for f,v in steps if v.endswith(" 2C")]
    handoff = [f for f,k,v in after if k=="event" and v.startswith("848 ")]
    check(len(pauses)==9 and len(handoff)==1 and steps[-2:]==[(handoff[0],"FCE3EE 32"),(handoff[0],"FCE3EF 848")],
          "Missing opening page or handoff")
    return {"pauses":pauses,"handoff":handoff[0],"dispatches":len(expected)}


def verify_pairs(root, read_trace, pages, rom):
    from PIL import Image
    pairs = {}
    preview = root/"mesen-fit-julian/preview"
    for name in storm.CASES:
        folder = root/("mesen-finale-"+name)
        baseline = root/("mesen-upper-"+name)
        pairs[name] = compare_traces(name,pages,read_trace(baseline),read_trace(folder),rom)
        if not pairs[name]:
            continue
        for key in KEYS:
            # Compare the full panel and the speaker tails above the frame.
            with Image.open(folder/f"first/{key}.png") as actual, Image.open(preview/f"{key}.png") as ref:
                for box in ((64,135,208,183),(52,119,220,135)):
                    check(actual.convert("RGB").crop(box).tobytes()==ref.convert("RGB").crop(box).tobytes(),
                          f"{name} {key} panel or tails changed")
    return pairs
