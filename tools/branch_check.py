"""Verify inline event destinations and the 2,000-aurum counteroffer in Mesen."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import batch, cartridge, combined, latin, lettering, linked_check, opening_english
from . import regression as r, sfc, window_batch, window_check, windows as w
from .remaster import check


class Offer:
    EVENT = 0x045
    START,END = 0x3A197E,0x3A1A6C
    DIGEST = "23cc5d84132616f37edf50e674a9eee2519e9927f65651e741a0dc78f4e3e139"
    TEXT,PAUSE = 0x3A19B4,0x3A19C6
    LINES = ("Then, would","2,000 aurums do it?")
    BLOCKS = (4,7)
    FONT = {**batch.PILOT_FONT,**lettering.OFFER_DIGITS}


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        item, = [row for row in batch.scan(db,rom)["records"] if row["line"]==73950]
        cells, = db.execute("SELECT en_cells FROM messages WHERE line=73950").fetchone()
    check((item["event"],int(item["offset"],16),item["size"])==("045",Offer.TEXT,19)
          and json.loads(cells)==[" ".join(Offer.LINES),"*pause"],"Wrong counteroffer")
    ops = w.decode(rom,Offer.START,Offer.END)
    check(ops[0x3A19B1].successors()==(0x3A19B2,Offer.TEXT) and ops[Offer.PAUSE].code==0x2C,
          "Wrong second menu entry")
    draws = sum(op.glyph for pc,op in ops.items() if Offer.TEXT<=pc<Offer.PAUSE)
    tokens = []
    for line,blocks in zip(Offer.LINES,Offer.BLOCKS):
        check((latin.compose(line,Offer.FONT)[1]+15)//16==blocks,"Wrong offer width")
        if tokens:
            tokens.append(b"\x24")
        tokens.extend(cartridge.encode_blocks(line,blocks,Offer.FONT))
    check(draws-len(tokens)==2,"Wrong offer padding")
    tokens.extend([b"\x4e\x01\x50"]*2)
    payload = b"".join(tokens)
    edit = dict(offset=item["offset"],stop=f"{Offer.PAUSE:06X}",payload=payload.hex())
    blob = window_batch.assemble(rom,ops,[edit])
    check(blob==rom[Offer.START:Offer.TEXT]+payload+rom[Offer.PAUSE:Offer.END],"Changed offer controls")
    first = edit["relative"]
    image,info = window_check.single_trial(rom,Offer,blob,first,first+len(payload),glyphs=Offer.FONT)
    return rom,image,info,tokens


def capture(root,builds,jobs):
    rom,image,_,_ = builds
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(linked_check.replay,root,label,rom,branch=label) for label in ("5","6")]
        for choice in ("accept","raise"):
            for lang,cart in (("jp",rom),("en",image)):
                tasks.append(pool.submit(linked_check.replay,root,lang+"-"+choice,cart,branch=choice))
        for task in tasks:
            task.result()


def menu(path,row):
    """Keep all pixels below the animated room light. Normalize the red pulse."""
    from PIL import Image
    with Image.open(path) as shot:
        check(shot.size==(256,224),"Wrong menu size")
        im = shot.convert("RGB")
    colors = set()
    for y in range(116,156):
        for x in range(70,125):
            red,g,b = im.getpixel((x,y))
            if red==255 and g==b and g<255:
                check(120+16*row<=y<136+16*row,"Wrong menu selection")
                colors.add(g)
                im.putpixel((x,y),(255,0,0))
    check(len(colors)==1,"Missing or inconsistent selection")
    return r.sha(im.crop((0,96,256,224)).tobytes())


def flag_path(folder,program,value):
    """A9 in [6,7] executes EF 2E. Value 5 takes a skip to three glyphs."""
    starts = program.analyze(0x01E,initial={w.State()})
    trace = r.read_trace(folder)
    check([(t,v) for t,k,v in trace if k=="flag"]==[(8162,f"A9 06 0{value}")],"Wrong flag injection")
    rows = [row for row in linked_check.records(folder) if row[2]==0xB75]
    offsets = [0,3,4] if value==6 else [0,5,8,12,13,14,15]
    ops = program.event(0xB75)
    state, = program.entries[0xB75]
    check(len(rows)==len(offsets)+2 and ops[min(ops)].args==(0xA9,0x67),"Wrong flag path")
    for i,offset in enumerate(offsets):
        pc = min(ops)+offset
        op = ops[pc]
        frame,kind,_,addr,limit,depth,saved,end,mode,slot,*data = rows[i]
        check((frame,kind,addr,limit,depth,saved,end)==(8163+i,"step",0xC00000+pc,0xD88D,1,0xFA0E9F,0x0EE8),
              "Wrong inline dispatch or saved pointer")
        check((mode,slot)==(state.preset,64*state.active) and linked_check.slot_matches(state.current,tuple(data)),
              "Wrong inline glyph cursor")
        if op.code in w.GATES:
            low,high = divmod(op.args[1],16)
            choice = int(not low<=value<=high)
            check(program.rom[pc]==0x33 and op.successors()[choice]==min(ops)+offsets[i+1],"Wrong flag target")
        elif op.code!=0x2E:
            check(op.successors()==(min(ops)+offsets[i+1],),"Wrong inline successor")
        state = state.step(program.rom,op)
    pop,resume = rows[-2:]
    check(op.code==0x2E and pop[1]=="pop" and pop[3:8]==rows[-3][3:8] and
          resume[:6]==(pop[0]+1,"step",0xB75,0xFA0E9F,0x0EE8,0),"Wrong return after inline text")
    check((state.active,state.current) in starts[0x3A0E9F] and
          all(linked_check.slot_matches(state.current,row[10:]) for row in (pop,resume)),"Lost caller cursor")
    return resume[0]


def offer_path(program,rows,choices):
    """Follow the Japanese choices from event 045 until control transfers to 046."""
    ops = program.event(Offer.EVENT)
    pc = Offer.START
    states = {w.State()}
    picks = list(choices)
    for i,row in enumerate(rows):
        frame,kind,event,addr,limit,depth,_,_,mode,slot,*data = row
        check(kind=="step" and depth==0,"Unexpected call in bargaining")
        if event==0x046:
            check(not picks and ops[pc].code==w.DEST and ops[pc].args==(event,)
                  and addr==0xFA1A6C,"Unexpected offer destination")
            return i
        check(event==Offer.EVENT and addr==pc+0xC00000 and limit==0x1A6C,"Wrong offer command")
        possible = {s for s in states if (s.preset,s.active*64)==(mode,slot)
                    and linked_check.slot_matches(s.current,tuple(data))}
        check(possible,f"Wrong offer window at {frame}")
        op = ops[pc]
        states = {after for s in possible for after in s.outcomes(program.rom,op)}
        if op.glyph and not data[0]:
            continue  # The implicit window retries its first character.
        if op.code==0x2F:
            check(picks and op.options==2,"Unexpected menu")
            pc = op.successors()[picks.pop(0)]
        else:
            pc, = op.successors()
    raise ValueError("Missing offer transfer")


def compare(root,choice,program,info,tokens):
    jp,en = (root/f"{lang}-{choice}" for lang in ("jp","en"))
    raised = choice=="raise"
    before,after = [list(linked_check.records(d)) for d in (jp,en)]
    check(len(before)==len(after)==(81 if raised else 49),"Incomplete bargaining trace")
    exit_at = offer_path(program,before,[1,0] if raised else [0])
    check(before[exit_at:]==after[exit_at:],"Changed event 046")
    start = int(info["start"],16)
    limit = int(info["end"],16)
    change = limit-start-(Offer.END-Offer.START)
    pos = start+Offer.TEXT-Offer.START
    remaining = list(tokens)
    for a,b in zip(before[:exit_at],after[:exit_at]):
        pc = a[3]-0xC00000
        check(a[:3]==b[:3] and a[5:12]==b[5:12] and b[4]==limit&65535,
              f"Changed offer timing or window at {a[0]}")
        if Offer.TEXT<=pc<Offer.PAUSE:
            check(b[3]==pos and remaining,"Wrong translated dispatch")
            if a[10]:
                pos += len(remaining.pop(0))
        else:
            check(b[3]==start+pc-Offer.START+(change if pc>=Offer.PAUSE else 0),"Wrong relocated destination")
            if pc not in (Offer.PAUSE,Offer.PAUSE+1):
                check(a[12:]==b[12:],"Changed surrounding offer cursor")
    expected = [(8267,"01 02 03E8"),(8587,"00 02 07D0")] if raised else [(8267,"00 02 03E8")]
    for d in (jp,en):
        trace = r.read_trace(d)
        check([(t,v) for t,k,v in trace if k=="choice"]==expected and
              (expected[-1][0],"event","046 FA 1A6C 1AAE") in trace,"Wrong selection or amount")
    for tick,row in ([(8240,1),(8560,0)] if raised else [(8240,0)]):
        name = f"menu{tick}.png"
        check(menu(jp/name,row)==menu(en/name,row),"Changed menu pixels")
    if raised:
        check(not remaining and pos==start+Offer.PAUSE-Offer.START+change,"Incomplete English offer")
        page = combined.LetteredPage(Offer.LINES,(),glyphs=Offer.FONT)
        check(opening_english.verify_tiles((en/"page2.bin").read_bytes(),page,Offer.BLOCKS)==8296,
              "Wrong offer capture frame")
    return expected[-1][0]


def observations(folder):
    result = linked_check.observations(folder)
    result["menus"] = [menu(p,int(folder.name.endswith("raise") and p.stem=="menu8240"))
                       for p in sorted(folder.glob("menu*.png"))]
    return result


def finish(root,rom,image,info,tokens):
    pins = json.loads((r.TEST/"branches.json").read_text())
    check(r.sha(image)==pins["image"]==info["sha256"],"Wrong offer trial")
    program = w.Program(rom,{e:(s,t) for e,_,s,t in sfc.event_ranges(rom)})
    flags = {v:flag_path(root/str(v),program,v) for v in (5,6)}
    exits = {c:compare(root,c,program,info,tokens) for c in ("accept","raise")}
    for case in ("5","6","jp-accept","en-accept","jp-raise","en-raise"):
        check(observations(root/case)==pins[case],"Changed branch reference in "+case)
    result = dict(passed=True,returns=flags,exits=exits,trial=info)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A higher offer · Romancing SaGa 3</title>
<style>
body{margin:auto;max-width:1048px;background:#101819;color:#f5ecdd;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15;margin:.5em 0}h1{font-size:clamp(32px,6vw,60px)}
h2{margin-top:1.4em}p{max-width:74ch;color:#c9d5d2}small,figcaption{color:#efca83}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{margin-bottom:6px}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; MESEN &nbsp; / &nbsp; EVENT 045</small>
<h1>A higher offer</h1>
<p>Turn down 1,000 aurums and the speaker doubles the offer. This temporary cartridge translates
only the counteroffer. Both conversations are triggered from Katarina’s room for testing.
The playable pilot is unchanged.</p>"""]
    pairs = [
        ("Then, would 2,000 aurums do it?",
         "The Steam line uses the same Bold lettering as the pilot, with two new digits. "
         "Both versions pause on frame 8284. The English text fills four blocks on the first row and seven on the second.",
         ("jp-raise/page2","Japanese · frame 8296"),("en-raise/page2","English trial · frame 8296")),
        ("The first decision",
         "The selected answer glows red. The top answer leads to event 046 with 1,000 aurums. "
         "The bottom answer stays in the current event and opens the counteroffer above.",
         ("jp-accept/menu8240","Accept · top row"),("jp-raise/menu8240","Refuse · bottom row")),
        ("Back to the menu",
         "The choices are still in Japanese. After the longer English text, accepting the second offer "
         "still sends 2,000 aurums to event 046 on frame 8587.",
         ("jp-raise/menu8560","After Japanese dialogue"),("en-raise/menu8560","After English dialogue")),
        ("One character or three",
         "A separate Japanese scene changes the first-person pronoun inside a sentence. "
         "Look just after 最初から on the first row. The game keeps the same window open and continues after the chosen word.",
         ("6/page3","私 · one character"),("5/page3","あたし · three characters"))]
    for title,note,*shots in pairs:
        parts.append(f"<h2>{title}</h2><p>{note}</p><section>")
        for path,label in shots:
            data = (root/(path+".png")).read_bytes()
            parts.append(f'<figure><figcaption>{label}</figcaption><img alt="{title} · {label}" '
                         f'src="data:image/png;base64,{base64.b64encode(data).decode()}"></figure>')
        parts.append("</section>")
    parts.append("</body></html>")
    (r.WORK/"branch-review.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    check(opts.jobs>0,"Expected a positive job count")
    builds = build()
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="branch-"))
    print(root,flush=True)
    capture(root,builds,opts.jobs)
    result = finish(root,*builds)
    gallery(root)
    print("PASS",result["returns"],result["exits"],"Open work/branch-review.html")


if __name__=="__main__":
    main()
