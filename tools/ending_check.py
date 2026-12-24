"""Verify both final speeches in Sinon against the ship pilot."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import struct
import tempfile

from . import arrival, arrival_check, combined, core_room, exchange_check, kitchen_check, lettering, ship, ship_check, tavern_end as end
from . import regression as r, relocation, ride, selector_probe
from .remaster import check


def cartridges():
    args,_,old,_,previous = ship_check.cartridges()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        words = end.english(db)
        horse = ride.english(db)
    new = combined.build(*args,storage=True,directory=True,face=lettering.BOLD,ride_lines=horse,
                         arrival_lines=previous.lines,exchange_lines=previous.text,kitchen_lines=previous.words,
                         ship_lines=previous.news,ending_lines=words)
    scene = end.compile_event(args[0],previous,words,{**old[2][0].glyphs,**lettering.TAVERN_END})
    check(new[1:3]==old[1:3] and new[0][arrival.TARGET:arrival.TARGET+len(scene.data)]==scene.data,
          "Wrong ending payload")
    return args,old,new,previous,scene


def run(root,builds,jobs):
    args,_,new,_,_ = builds
    sweeps = selector_probe.run(root,r.MESEN,args[0],new[0],new[3]["events"])
    (root/"sweeps.json").write_text(json.dumps(sweeps,indent=2)+"\n")
    exchange_check.capture(root,builds,jobs,tavern_route="ending")
    exchange_check.saves(root,builds,jobs,("ship","ending"))


CONTINUATION = {
    **ship_check.CONTINUATION,
    "6214":("cargo_invite",end.INVITE,"AC82E59800000000"),
    "6268":("go",end.GO,"AC82E59800000000"),
    "6354":("friends",end.FRIENDS,"A6A982AE00000000"),
    "6411":("past",end.END,"A6A982AE00000000"),
}


def verify_windows(folder,scene,hero,keep,custom,shots):
    from . import font, latin, opening_english, opening_fit, sinon
    masks = (folder/"ending.bin").read_bytes()
    stack = [row.split()[1:5] for row in (folder/"stack.tsv").read_text().splitlines()]
    resumes = [f"{pc+relocation.BUS:06X}" for pc in scene.ending_resumes[-2:]]
    calls = [row for row in stack if row[1] in resumes]
    if hero in ("sarah","thomas"):
        check(not masks and not calls and "1AD3" not in shots,"Kitchen route entered invitation")
        return
    limit = f"{arrival.TARGET+len(scene.data)&65535:04X}"
    check(calls==[["1",resumes[0],limit,"D571"],["1",resumes[1],limit,"D575" if custom else "D571"]],
          "Wrong invitation return or name length")
    check(masks==b"".join(struct.pack("<H",i) for i in range(256 if custom else 512)),"Wrong ending masks")

    def snapshot(key):
        data = (folder/(key+".bin")).read_bytes()
        check(int.from_bytes(data[:2],"little")==shots[key[:4]],"Stale ending window")
        return data
    def window(key,lines,ids,ink=None):
        page = combined.LetteredPage(lines,(),glyphs=lettering.TAVERN_END)
        opening_english.verify_tiles(snapshot(key),page,tuple(map(len,ids)),slots=14,height=4,
                                     tile_ids=ids,name_ink=ink)
    for key in ("1AD3","1AED"):
        check(snapshot(key)[2:]==snapshot("1ABA")[2:],"Lost Ellen's earlier reply")
    for key in ("1B03","1B2F","1B5D"):
        check(snapshot(key+"-lower")[2:]==snapshot("1AED-lower")[2:],"Disturbed invitation")

    # The two windows share one tile pool. Exclude Ellen's old window
    # during the scroll, then reserve the invitation throughout her reply.
    lines = scene.closing
    edited = hero=="ellen" and not keep
    base = 9 if edited else 4
    def split(pool,sizes):
        it = iter(pool)
        return [tuple(next(it) for _ in range(n)) for n in sizes]
    lower = split((*range(base,base+26),*range(base+37,128)),(10,14,13,9,9,12))
    window("1AD3-lower",scene.news[1:3]+lines[:2],lower[:4])
    window("1AED-lower",lines[:4],lower[2:])
    used = {i for row in lower[2:] for i in row}
    used.add(lower[-1][-1]+1)  # Cursor immediately after the lower text.
    if edited:
        used.add(7)
    upper = split((i for i in range(128) if i not in used),(13,12 if custom else 9,4,13,13,11,11))
    ink = set(latin.compose(lines[5],lettering.TAVERN_END)[0])
    if custom:
        rom = r.rom_bytes()
        # The stock font starts two pixels before the next 16-pixel boundary.
        ink.update((62+14*i+x,y) for i,c in enumerate(sinon.CUSTOM_JULIAN) for x,y in font.glyph(rom,c))
    ink.update(((176 if custom else 64)+x,y)
               for x,y in latin.compose("," if custom else lines[6],lettering.TAVERN_END)[0])
    window("1B03",lines[4:5],upper[:1])
    window("1B2F",(lines[4],opening_fit.SLOT,*lines[7:9]),upper[:4],ink)
    window("1B5D",lines[8:],upper[3:])


def compare_steps(before,after,previous,scene):
    old,new = [[row.split() for row in (d/"sinon/steps.tsv").read_text().splitlines()] for d in (before,after)]
    def prefix(rows):
        return rows[:next((i for i,row in enumerate(rows) if row[1]==f"{scene.at(end.START)+relocation.BUS:06X}"),len(rows))]
    check(prefix(old)==prefix(new),"Changed dispatch before invitation")
    def pauses(rows):
        return {fields[0]:int(tick) for tick,kind,*fields in rows if kind=="capture"}
    check(pauses(old)==pauses(new),"Moved pause in Sinon")
    def controls(rows,script):
        fixed = (*end.PAUSES,end.INVITE+1,end.INVITE+3,end.INVITE+4,end.INVITE+5,
                 end.END+1,end.END+2,end.END+3)
        pcs = {f"{script.at(pc)+relocation.BUS:06X}":pc for pc in fixed}
        return [(t,pcs[addr],fields[:3]) for t,addr,*fields in rows if addr in pcs]
    check(controls(old,previous)==controls(new,scene),"Moved ending control or window")
    def lookups(rows,script):
        # English moves the two lookups within their respective pages.
        shift = 0
        for tick,addr,*fields in rows[len(prefix(rows)):]:
            if addr.startswith("FC"):
                pc = int(addr,16)-relocation.BUS
                if pc==script.at(end.LOANNE):
                    shift = 14
                elif pc==script.at(end.JULIAN):
                    shift = 1
                else:
                    continue
                addr = "lookup"
            elif not addr.startswith("7E") and addr not in ("player","table"):
                continue
            yield int(tick)+(shift if script is previous else 0),addr,fields[:3]
    check(list(lookups(old,previous))==list(lookups(new,scene)),"Changed ending name source or timing")
    return pauses(new)


def pair(before,after,hero,previous,scene,keep=False,custom=False):
    expected = json.loads((before/"observed.json").read_text())
    r.compare(json.loads((after/"observed.json").read_text()),expected)
    relocation.compare_rows(previous.original_trace(r.read_trace(before)),scene.original_trace(r.read_trace(after)))
    shots = compare_steps(before,after,previous,scene)
    verify_windows(after/"sinon",scene,hero,keep,custom,shots)
    check((before/"masks.bin").read_bytes()+scene.closing_indices(hero,custom)==(after/"masks.bin").read_bytes(),
          "Changed ending font reads")
    return kitchen_check.motion_case(after,len(expected))


def verify(root,reference,builds):
    _,_,new,previous,scene = builds
    extras = {"default-thomas":"thomas","default-ellen":"ellen","custom-sarah":"sarah"}
    cases = exchange_check.verify_matrix(root,reference,builds,pair,extras)
    for key,hero in {**extras,"custom-julian":"julian"}.items():
        name = "mesen-integrated-"+arrival_check.route(hero)
        cases[key] = pair(root/"before"/name,root/"after"/name,hero,previous,scene,
                          keep=key.startswith("default"),custom=hero=="julian")
    cores = {core:kitchen_check.check_core(root,core,previous,scene,continuation=CONTINUATION,ending=True)
             for core in core_room.CORES}
    return kitchen_check.report_for(root,new,cases,cores)


def gallery(root):
    html,show = arrival_check.gallery_page("Last call in Sinon","Just as friends",
        "Julian invites Ellen to see the cargo. These Mesen screenshots follow all five pauses "
        "at the end of the tavern conversation.")
    julian = root/("mesen-integrated-"+arrival_check.route("julian"))
    original = root/"mesen-tavern-julian"
    html.append("""<h2>Rare cargo in Loanne</h2><p>The bottom window scrolls twice.
Ellen’s “So what?” stays visible above Julian’s invitation.</p><section>""")
    for key,caption in (("1AD3","The cargo"),("1AED","The invitation")):
        show(original,key,caption+" · Japanese")
        show(julian,key,caption+" · English")
    html.append("""</section><h2>Ellen’s answer</h2><p>Her window grows to four rows.
Julian’s invitation stays on screen until she finishes.</p><section>""")
    for key,caption in (("1B03","Going together"),("1B2F","As friends"),("1B5D","Childhood memories")):
        show(julian,key,caption)
    show(root/"after"/julian.name,"1B2F","Same reply · eight-character player name")
    html.append("</section></body></html>")
    (r.WORK/"tavern-end.html").write_text("\n".join(html),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference",type=Path,help="passing tools.ship_check directory")
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    builds = cartridges()
    prior = json.loads((opts.reference/"results.json").read_text())
    check(opts.jobs>0 and prior["passed"] and prior["image"]["sha256"]==builds[1][3]["sha256"],
          "Expected passing ship reference and positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="ending-"))
    print(root,flush=True)
    run(root,builds,opts.jobs)
    report = verify(root,opts.reference,builds)
    gallery(root)
    print(f"PASS {len(report['cases'])} paired cases, three core pairs, "
          f"{len(report['save_cases'])} save sessions and two CPU sweeps. Open work/tavern-end.html")


if __name__ == "__main__":
    main()
