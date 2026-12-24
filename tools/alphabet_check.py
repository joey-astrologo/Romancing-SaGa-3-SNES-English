"""Mesen checks for the expanded Bold font and a timed 14-column speech."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import batch, combined, latin, linked_check, opening_english, regression as r
from . import window_batch, window_check
from .remaster import check


class Masquerade:
    EVENT = 0xAF3
    START,END = 0x3CB381,0x3CB46C
    DIGEST = "5eaefc05cc0b7c975a3641dddb1412661f523d6c6e5bd73f1093c17bc4d2ee5a"
    LINES = ("As you are no doubt aware, the","Masquerade has always been passed down",
             "to the wife of the marquis.")


SAMPLES = {
    "letters": (("ABCDEFGHIJKLM","NOPQRSTUVWXYZ","0123456789"),
                ("abcdefghijklm","nopqrstuvwxyz","Qq Xx Jj Zz Vv")),
    "symbols": (('"Buné" (façade)',"I’m here! Where?", "A: B; C, D. 'E'"),
                ("<Sigh>... ← ・ —","50% ± 1/2 & 3-4","1,204,578,936")),
}


def companies(db):
    rows = db.execute("""SELECT slot,archive_en FROM slots
                         WHERE category='companies' AND status='consistent' ORDER BY slot""")
    return [dict(slot=n,name=name,width=latin.compose(name,batch.FONT)[1]-2) for n,name in rows]


def sampler(rom,pages):
    texts = []
    for lines in pages:
        tokens = []
        for i,line in enumerate(lines):
            if i:
                tokens.append("*newline")
            tokens.extend(line)
        rows = batch.layout(tokens,9,3)["pages"][0]
        check(tuple(row["text"] for row in rows)==lines,"Sample wrapped")
        check(all(row["pixels"]<=128 for row in rows),"Unexpected automatic line break")
        texts.append(b"\x24".join(bytes.fromhex(row["encoded"]) for row in rows))
    blob = b"\x4d"+texts[0]+bytes.fromhex("2C 2A 17 4D 3C 00 13 23")+texts[1]+bytes.fromhex("2C 2A 17 4E")
    return window_check.single_trial(rom,linked_check.Crew,blob,1,len(blob)-4)


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = window_batch.scan(db,rom)
        names = companies(db)
    check(set("".join(line for pages in SAMPLES.values() for lines in pages for line in lines))
          ==set(batch.FONT),"Incomplete alphabet samples")
    builds = {key:sampler(rom,pages) for key,pages in SAMPLES.items()}
    event = report["events"]["AF3"]
    item, = [p for p in event["passages"] if "payload" in p]
    check(item["line"]==32328 and tuple(row["text"] for row in item["rows"])==Masquerade.LINES,
          "Changed Masquerade speech")
    blob = bytes.fromhex(event["copy"])
    payload = bytes.fromhex(item["payload"])
    check(blob==rom[Masquerade.START:0x3CB3BE]+payload+rom[0x3CB3EA:Masquerade.END],
          "Unexpected edits to AF3")
    start = item["relative"]
    builds["english"] = window_check.single_trial(rom,Masquerade,blob,start,start+len(payload))
    builds["japanese"] = rom,dict(sha256=r.sha(rom))
    return builds,names


def capture(root,builds,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(linked_check.replay,root,key,image,fixture="crew" if key in SAMPLES else "masquerade")
                 for key,(image,_) in builds.items()]
        for task in tasks:
            task.result()


def check_page(path,lines,*,wide=False,transparent=False):
    slots = 14 if wide else 9
    page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
    blocks = tuple((latin.compose(line,batch.FONT)[1]+15)//16 for line in lines)
    return opening_english.verify_tiles(path.read_bytes(),page,blocks,slots=slots,
                                        height=4 if wide else 3,transparent=transparent)


def compare_speech(root,image,info):
    """Check the changed dispatches and relocate the two RAM name returns."""
    jp,en = root/"japanese",root/"english"
    old,new = (list(linked_check.records(d)) for d in (jp,en))
    start,limit = (int(info[key],16) for key in ("start","end"))
    first,stop = 0xFCB3BE,0xFCB3EA
    begin,end = start+first-0xFCB381,limit-(0xFCB46C-stop)

    def moved(addr):
        if 0xFCB381<=addr<first:
            return start+addr-0xFCB381
        if stop<=addr<=0xFCB46C:
            return end+addr-stop
        return addr

    check(len(old)==len(new)==202 and old[-1][:2]==(9545,"pop"),"Incomplete AF3 replay")
    pc = begin
    for a,b in zip(old,new):
        check(a[:3]==b[:3] and a[5]==b[5] and a[8:12]==b[8:12],f"Changed AF3 window at {a[0]}")
        check(b[6]==moved(a[6]) and all(b[k]==(limit&65535 if a[k]==0xB46C else a[k]) for k in (4,7)),
              "Changed AF3 script bounds or return pointer")
        if first<=a[3]<stop:
            check(pc==b[3] and pc<end,"Wrong AF3 text address")
            offset = pc-0xC00000
            code = image[offset]
            if code==0x4E:
                check(image[offset:offset+3]==b"\x4e\x01\x50","Wrong AF3 padding")
                pc += 3
            elif code==0x24:
                pc += 1
            else:
                check(0x50<=code<=0x5F,"Wrong AF3 marker")
                pc += 1
                while pc<end and image[pc-0xC00000]>=128:
                    pc += 1
        else:
            check(moved(a[3])==b[3],"Changed surrounding AF3 command")
            if a[3] in (stop,stop+2):
                check(b[12:]==(0x209,14),"Wrong final AF3 cursor")
            else:
                check(a[12:]==b[12:],"Changed surrounding AF3 cursor")
    check(pc==end,"Missing AF3 text")
    for n in (1,3,4,5):
        name = f"page{n}.bin"
        check((jp/name).read_bytes()==(en/name).read_bytes(),"Changed neighboring Japanese page")
    tick = check_page(en/"page2.bin",Masquerade.LINES,wide=True)
    check(tick==8290+12==int.from_bytes((jp/"page2.bin").read_bytes()[:2],"little"),
          "Changed timed speech")
    return tick


def finish(root,builds,names):
    pins = json.loads((r.TEST/"alphabet.json").read_text())
    check(len(names)==159 and max(row["width"] for row in names)<=128,"Company name overflow")
    times = {}
    for case,pages in SAMPLES.items():
        folder = root/case
        times[case] = [check_page(folder/f"page{i}.bin",lines,transparent=i==2)
                       for i,lines in enumerate(pages,1)]
        check(list(linked_check.records(folder))[-1][:2]==(8157,"done"),"Sample failed to close")
    times["speech"] = compare_speech(root,*builds["english"])
    for case,(image,info) in builds.items():
        check(info["sha256"]==r.sha(image)==pins[case]["image"],"Wrong alphabet cartridge")
        check(linked_check.observations(root/case)==pins[case]["replay"],"Changed alphabet replay "+case)
    result = dict(passed=True,glyphs=len(batch.FONT),frames=times,companies=names,
                  trial=builds["english"][1])
    (root/"results.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    return result


def company_preview(names):
    """Draw unoutlined menu ink with twice as many horizontal samples as dialogue."""
    from html import escape
    parts = ['<svg width="0" height="0" aria-hidden="true"><defs>']
    for c,code in batch.CODES.items():
        ink,_ = latin.letter(c,batch.FONT)
        path = "".join(f"M{x} {y}h1v1h-1Z" for x,y in sorted(ink))
        if path:
            parts.append(f'<path id="g{code}" d="{path}"/>')
    parts.append('</defs></svg>')
    parts.append("""<h2>Business name spacing</h2>
<p>These previews show the same Bold pixels at Mode 5 proportions. Each box is 128 horizontal pixels wide.
The menu has no dialogue outline. The original game still displays these names in Japanese.</p>
<details><summary>Browse all aligned names, widest first</summary>
<label>Find a company <input type="search" id="find" placeholder="Name or slot number"></label>
<span id="count" aria-live="polite"></span></details><section id="companies">""")
    for row in sorted(names,key=lambda row:(-row["width"],row["slot"])):
        title = escape(row["name"])
        parts.append(f'<figure data-key="{row["slot"]} {title}"><figcaption>{title} '
                     f'<span>{row["width"]} / 128 px</span></figcaption>'
                     f'<svg viewBox="0 0 128 16" preserveAspectRatio="none" role="img" '
                     f'aria-label="Slot {row["slot"]} · {title}">')
        x = 0
        for c in row["name"]:
            if c!=" ":
                parts.append(f'<use href="#g{batch.CODES[c]}" x="{x}"/>')
            x += batch.WIDTHS[batch.CODES[c]]
        parts.append('</svg></figure>')
    parts.append("""</section>
<script>
const search = document.getElementById('find')
const companies = Array.from(document.querySelectorAll('#companies figure'))
function filterNames() {
    const key = search.value.toLowerCase().trim()
    let matches = 0
    for (const company of companies) {
        company.hidden = !company.dataset.key.toLowerCase().includes(key)
        if (!company.hidden) matches++
    }
    document.getElementById('count').textContent = matches + ' of ' + companies.length
}
search.addEventListener('input',filterNames)
search.closest('details').addEventListener('toggle',function() {
    if (!this.open) { search.value = ''; filterNames() }
})
filterNames()
</script>""")
    return "\n".join(parts)


def gallery(root,names):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bold · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#f5ecdd;margin:auto;max-width:1048px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15;margin:.5em 0}h1{font-size:clamp(34px,6vw,62px)}
h2{margin-top:1.35em}p{max-width:76ch;color:#c9d5d2}small,figcaption,summary{color:#efca83}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{margin-bottom:7px}
summary{cursor:pointer}details{margin:0 0 1.3em}input{font:inherit;padding:.35em;margin:.6em;max-width:65%}
#companies svg{width:100%;aspect-ratio:4/1;display:block;background:#192836;fill:#fff;shape-rendering:crispEdges}
#companies figcaption{display:flex;justify-content:space-between;flex-wrap:wrap}span{color:#b1c4c6}
details:not([open]) + #companies figure:nth-child(n+3){display:none}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; D · BOLD &nbsp; / &nbsp; MESEN</small>
<h1>Bold in dialogue</h1>
<p>The expanded font keeps all 44 pilot characters at their original widths and adds 42 more.
These six screenshots come from temporary cartridges in Katarina’s room. The playable build is unchanged.</p>"""]
    for heading,caption,shots in (
        ("The Masquerade","Steam line 32328 runs on the original event timer. "
         "The middle row uses 222 of 224 pixels and the next word wraps automatically.",
         (("japanese/page2","Japanese · frame 8302"),("english/page2","English · frame 8302"))),
        ("Letters and numbers","The ten digits share a seven-pixel advance so changing a number keeps the columns aligned.",
         (("letters/page1","Capitals and digits"),("letters/page2","Lowercase and mixed pairs"))),
        ("Accents and punctuation","These test strings show the outline over a framed window and directly over scenery.",
         (("symbols/page1","Accents and speech marks"),("symbols/page2","Symbols and amounts")))):
        parts.append(f"<h2>{heading}</h2><p>{caption}</p><section>")
        for path,label in shots:
            png = base64.b64encode((root/(path+".png")).read_bytes()).decode()
            parts.append(f'<figure><figcaption>{label}</figcaption><img alt="{heading} · {label}" '
                         f'src="data:image/png;base64,{png}"></figure>')
        parts.append("</section>")
    parts.append(company_preview(names))
    parts.append("</body></html>")
    (r.WORK/"alphabet-review.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    opts = parser.parse_args()
    check(opts.jobs>0,"Expected a positive job count")
    builds,names = build()
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="alphabet-"))
    print(root,flush=True)
    capture(root,builds,opts.jobs)
    results = finish(root,builds,names)
    gallery(root,names)
    print("PASS",results["glyphs"],"characters",results["frames"],"Open work/alphabet-review.html")


if __name__=="__main__":
    main()
