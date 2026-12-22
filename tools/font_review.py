"""Capture the same two pilot scenes in four fonts without changing the export."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass, field
import json
import sqlite3
import tempfile
from pathlib import Path

from . import cartridge, combined, finale, font, latin, lettering, name_window
from . import opening_english, opening_fit, regression as r, relocation
from .remaster import check

ROUTES = {"finale-julian":0, "finale-renamed":4, "english-wait":7, "english-prepare":7}


@dataclass(frozen=True)
class ReviewPage(opening_english.Page):
    glyphs: dict = field(default_factory=dict,repr=False)

    def ink(self, line):
        return latin.compose(line,self.glyphs)[0] if line else set()


def source():
    rom, layout, room = r.verify_db(r.rom_bytes())
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        study = opening_fit.measure(db,rom,layout)
        lines = font.english(db)
    image, records, pages, info = combined.build(rom,layout,study,room,lines,**combined.VARIANTS["integrated"])
    _,_,order,_,_ = finale.program(rom,layout,study)
    order.update(latin.GLYPHS)
    return image,layout,room,lines,records,pages,tuple(order)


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
    return ReviewPage(page.lines,tuple(tokens),page.start,glyphs)


def build(src, face):
    image,_,room,lines,original,pages,order = src
    check(set(face)==set(order),"Incomplete alphabet")
    glyphs = {c:face[c] for c in order}
    widths,masks = cartridge.alphabet(glyphs)
    edits = [(cartridge.FINAL_WIDTHS,widths),(cartridge.TRIAL_MASKS,masks),
             (cartridge.LETTERS,name_window.default_masks("Sarah",glyphs))]
    changed = tuple(reletter(p,glyphs) for p in pages)
    for page in changed:
        edits.append((page.start,b"".join(page.tokens)))
    menu = []
    for text,_,_ in lines:
        ink,width = latin.compose(text,glyphs)
        menu.append((text,width,font.tiles(ink,font.PREVIEW_BLOCKS)))
    text,records = cartridge.program(room,menu,glyphs)
    check([(p,n,i.op) for p,n,i in records]==[(p,n,i.op) for p,n,i in original],
          "Room command moved")
    edits.append((relocation.START,text))
    trial,stats = relocation.apply(image,edits,relocation.START+len(text))
    if face==latin.OPENING:
        check(trial==image,"Pilot changed during repacking")
    return trial,records,changed,menu,stats


def run(root, src, trial, label):
    image, records, pages, menu, _ = trial
    opening = label.startswith("finale-")
    case = "integrated-"+label
    actual = r.run_case(root,image,"mesen",case,r.fills()["FF"],ROUTES[label],src[1],
                        src[2] if opening else records,english_lines=None if opening else menu,
                        page=pages if opening else None,storage="trial")
    folder = root/("mesen-"+case)
    masks = combined.verify_masks(folder,opening)
    print(f"{root.name} {label} {len(actual)} checks, {masks} glyph reads",flush=True)
    return folder


def capture(jobs=6):
    src = source()
    root = Path(tempfile.mkdtemp(prefix="font-review-",dir=r.WORK))
    print(root,flush=True)
    trials = {name:build(src,face) for name,face in lettering.FACES.items()}
    futures = {}
    with ThreadPoolExecutor(jobs) as pool:
        for name,trial in trials.items():
            (root/name).mkdir()
            for label in ROUTES:
                futures[name,label] = pool.submit(run,root/name,src,trial,label)
    paths = {key:f.result() for key,f in futures.items()}
    return root,trials,paths


def markers(trial, opening):
    """Ordered block locations for comparing traces when individual letters move."""
    _,records,pages,_,_ = trial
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


def verify(root,trials,paths):
    report = {}
    for name,trial in trials.items():
        _,_,pages,menu,stats = trial
        cases = {}
        for label in ROUTES:
            opening = label.startswith("finale-")
            folder = paths[name,label]
            base = paths["Pilot",label]
            rows = r.read_trace(folder)
            relocation.compare_rows(list(normalized(r.read_trace(base),trials["Pilot"],opening)),
                                    list(normalized(rows,trial,opening)))
            if opening:
                check((folder/"name.tsv").read_bytes()==(base/"name.tsv").read_bytes(),
                      "Changed name lookup")
            count = combined.verify_masks(folder,opening)
            check(count == (422 if opening else 85), "Changed glyph read count")
            cases[label] = dict(trace_rows=len(rows),mask_reads=count)
        report[name] = dict(sha256=stats["sha256"],checksum=stats["checksum"],cases=cases,
                            opening=[[latin.compose(t.replace(opening_fit.SLOT,"Sarah"),page.glyphs)[1]
                                      if t else 0 for t in page.lines] for page in pages],
                            menu=[width for _,width,_ in menu])
    check(len({data["sha256"] for data in report.values()})==len(lettering.FACES), "Duplicate builds")
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


# Native Mesen frame with a 176 x 68 focus area. All 256 x 224 pixels are embedded.
SCENES = (
    ("Katarina · Continue preparations", "english-prepare/options",0,69,
     "Compare the capital W, the dots over the i’s and the selected line in red."),
    ("Katarina · Wait", "english-wait/options",0,69,
     "The selection moves up a row. Check the W and the spacing in “outcome”."),
    ("Katarina · The question", "english-wait/prompt",0,69,
     "Look at the N, the lowercase w and the comma in the opening question."),
    ("Julian · First line", "finale-julian/first/page",80,124,
     "Compare the l and i in “like” and the exclamation mark in “clear!”"),
    ("Ellen · The storm", "finale-julian/first/storm",0,124,
     "Check the apostrophes, hyphen and period in Ellen’s reply."),
    ("Ellen · The reply", "finale-julian/first/ellen",0,124,
     "Check the lowercase g and the space between lines in a full window."),
    ("Sarah · Overlapping windows", "finale-julian/first/together",16,20,
     "Look at “why” and “lightning”. Switch to a full frame to see both speakers."),
    ("Thomas · Three lines", "finale-julian/first/thomas",80,20,
     "The last line is the tightest fit. Compare the repeated letters in “little puppies”."),
    ("Ellen · Name lead-in", "finale-julian/first/lead",0,124,
     "Look at the capital I and the two l’s in “called”."),
    ("Sarah · Default name", "finale-julian/first/name",0,124,
     "The default name uses two 16×16 blocks. Check how it sits above the next line."),
    ("Sarah · Custom name", "finale-renamed/first/name",0,124,
     "The original name entry system supplies eight Japanese characters. Compare the two rows."),
    ("Group · Laughter", "finale-julian/first/laughter",48,124,
     "Check the centered laughter and the exclamation mark."),
    ("Julian · Rain", "finale-julian/first/rain",48,124,
     "Look at the apostrophe in “Let’s” and the repeated i’s in “raining”."),
)


def gallery(paths, target):
    import base64
    from PIL import Image
    scenes = []
    for title,location,x,y,note in SCENES:
        route,filename = location.split("/",1)
        images = []
        for face in lettering.FACES:
            path = paths[face,route]/(filename+".png")
            with Image.open(path) as im:
                check(im.size==(256,224) and im.format=="PNG","Invalid review image")
                im.load()
            images.append(base64.b64encode(path.read_bytes()).decode("ascii"))
        check(len(set(images))==len(images),"Duplicate font captures")
        scenes.append(dict(title=title,x=x,y=y,note=note,images=images))
    template = Path(__file__).with_suffix(".html").read_text()
    payload = json.dumps(dict(faces=list(lettering.FACES),scenes=scenes),ensure_ascii=False)
    html = template.replace("/*REVIEW_DATA*/",payload)
    tmp = target.with_suffix(".tmp")
    tmp.write_text(html)
    tmp.replace(target)


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--jobs",type=int,default=6)
    args = ap.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    root,trials,paths = capture(args.jobs)
    verify(root,trials,paths)
    target = r.WORK/"font-review.html"
    gallery(paths,target)
    print(target)


if __name__ == "__main__":
    main()
