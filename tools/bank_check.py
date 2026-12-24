"""The bank choice, wallet limit and twelve-row ending in temporary cartridges."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import batch, font, grant_check, latin, linked_check, menu_check, regression as r
from . import return_check, windows, window_batch, window_check
from .remaster import check


class Bank:
    EVENT = 0x8A7
    START,END = 0x3C453B,0x3C459A
    DIGEST = "61ea4c66fb5961cfa77caea1ff9486dd5a976e18175282b642756acbfd978253"


class Ending:
    EVENT = 0xB1B
    START,END = 0x3CC334,0x3CC426
    DIGEST = "419346518ae879e33176faa25b0dfca61c58a59994b0793a038a63cdb07ab0d9"


# Timed adaptation of Steam lines 34163–34194. The fourth row keeps the
# original 39 00 member lookup between the lead-in and the punctuation.
STANZAS = (
    (0x3CC34E,0x3CC373,("At last, beyond the bonds of fate,","our heroes faced Oblivion.")),
    (0x3CC375,0x3CC38A,("They stood firm,","led by ")),
    (0x3CC38C,0x3CC38F,(".",)),
    (0x3CC391,0x3CC3BF,("Though a total eclipse,","winds from the Abyss,",
                         "and a howl from the dark assailed them,")),
    (0x3CC3C1,0x3CC3E4,("our champions did not falter.","With every spell and skill they knew,")),
    (0x3CC3E6,0x3CC40E,("they stood toe-to-toe with destruction,","and in victory creation emerged!")),
    (0x3CC410,0x3CC422,("If only we knew where their path leads...",)),
)


def pack(ops,start,stop,lines,*,ending=False):
    payload = bytearray()
    rows = []
    for i,text in enumerate(lines):
        if ending and text!=".":
            # Keep the 15th block free. Every row break is explicit, and
            # filling the last block of the last row would scroll the screen.
            pad = min((240-batch.width(text))//8,(224-batch.width(text))//4)
            if stop==0x3CC38A:
                pad = (18,15)[i]
            text = " "*pad+text
        row = batch.pack(text,14 if ending else 9)
        rows.append(row)
        payload.extend(bytes.fromhex(row["encoded"]))
        if ending and not (stop==0x3CC422 or stop==0x3CC38A and i==1):
            payload.append(0x24)
    count = sum(start<=pc<stop for pc in ops)
    spare = count-len(list(return_check.dispatches(payload)))
    check(spare>=0,"Drawing budget exceeded at "+hex(start))
    payload.extend(bytes.fromhex("4E 01 50")*spare)
    return dict(offset=f"{start:06X}",stop=f"{stop:06X}",rows=rows,padding=spare,payload=payload.hex())


def build():
    rom = r.rom_bytes()
    ops = windows.decode(rom,Bank.START,Bank.END)
    edits = []
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for line,start,end in ((70516,0x3C4543,0x3C454E),(70520,0x3C4552,0x3C4555),(70522,0x3C4557,0x3C455C)):
            tokens = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=?",(line,)).fetchone()[0])
            text = tokens[0]
            if line==70520:
                check(text=="Withdraw." and batch.width(text)>48,"Review withdrawal wording")
                text = "Yes."
            edits.append(pack(ops,start,end,(text,)))
    blob = window_batch.assemble(rom,ops,edits)
    bank = return_check.trial(rom,Bank,dict(copy=blob.hex(),passages=edits),menu=True)
    ops = windows.decode(rom,Ending.START,Ending.END)
    verse = [pack(ops,a,b,lines,ending=True) for a,b,lines in STANZAS]
    blob = window_batch.assemble(rom,ops,verse)
    ending = return_check.trial(rom,Ending,dict(copy=blob.hex(),passages=verse))
    return rom,{Bank.EVENT:(*bank,edits),Ending.EVENT:(*ending,verse)}


WALLETS = {"take0":(1200,70000),"stay1":(1200,70000),"all0":(1200,3456),
           "edge0":(9999,1),"full0":(10000,12345),"zero0":(0,0)}


def capture(root,rom,trials,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for case in (*WALLETS,"verse","long"):
            n,last = (Bank.EVENT,8200) if case in WALLETS else (Ending.EVENT,9500)
            for lang,image in (("jp",rom),("en",trials[n][0])):
                tasks.append(pool.submit(linked_check.replay,root,lang+"-"+case,image,fixture=case,
                                         return_event=n,bank_last=last))
        for task in tasks:
            task.result()


def check_money(case,trace):
    wallet,savings = WALLETS[case]
    full = wallet>=10000
    cancel = case=="stay1"
    withdraw = 0 if cancel or full else min(10000-wallet,savings)
    final = wallet+withdraw,savings-withdraw
    def values(tag):
        return [v for _,kind,v in trace if kind==tag]
    check(values("limit")==["10000"] and values("wallet")==[f"{wallet} {savings}"],"Wrong wallet input")
    check(values("balance")==[f"{final[0]} {final[1]}"],"Incorrect withdrawal")
    choices = [] if full else [f"0{int(cancel)} 02"]
    check(values("chosen")==values("select")==choices,"Unexpected selection")
    combined = [] if full or cancel else [f"{wallet} {wallet+savings}"]
    check(values("combined")==combined,"Wrong combined funds")
    events = [v[:3] for t,k,v in trace if k=="event" and t>=7861]
    want = ["8A7"]
    if full:
        want.append("8AA")
    elif not cancel and wallet+savings<10000:
        want.append("8A9")
    check(events==want,"Wrong wallet route")
    return list(final)


def verify_wallet(jp,en,case,rom,info,items):
    full = case=="full0"
    last = {"full0":7934,"stay1":8014,"all0":8007,"zero0":8007}.get(case,8004)
    rows,markers,_,_ = return_check.compare_path(jp,en,rom,Bank.EVENT,items,info,Bank.EVENT,
                                                (last,"done"),expect_text=not full)
    check(rows[1][3]==0xFC453F and rows[2][3]==(0xFC45EC if full else 0xFC4542),"Wrong wallet gate")
    check(len(markers)==(0 if full else 13),"Changed menu draw count")
    final = check_money(case,r.read_trace(jp))
    if full:
        check(not any(d.joinpath("menu1.png").exists() for d in (jp,en)),"Unexpected prompt")
        return dict(balance=final)
    stats = window_check.verify_log(jp/"windows.tsv",rom,
                                    {Bank.EVENT:windows.decode(rom,Bank.START,Bank.END)},
                                    overlaps=(0x3C454F,))
    check(stats["draws"]==18 and stats["retries"]==1,"Wrong Japanese bank drawing path")
    pick = int(case[-1])
    grant_check.check_reply(en,1,items[0],0,7888,origin=(64,111))
    menu = menu_check.render(en,[p["rows"][0] for p in items[1:]],pick,7972+24*pick,
                             size=(9,3),origin=(72,119),indent=0)
    return dict(balance=final,menu=menu,original=r.sha((jp/"menu.bin").read_bytes()),
                question=[r.sha((d/"page1.bin").read_bytes()) for d in (jp,en)])


def verse_rows(rom,items,member):
    """Rebuild all twelve rows, including the original 14-pixel name glyphs."""
    for row in (row for item in items for row in item["rows"] if row["text"]!="."):
        ink = latin.compose(row["text"],batch.FONT)[0]
        blocks = (row["pixels"]+15)//16
        if row["text"].endswith("led by "):
            # Stock glyphs resume at phase 14 of the last 16-pixel block.
            for i,code in enumerate(member):
                ink.update((x+blocks*16-2+14*i,y) for x,y in font.glyph(rom,code))
            blocks += (14*len(member)+15)//16
            ink.update((blocks*16+x,y) for x,y in latin.compose(".",batch.FONT)[0])
            blocks += 1
        check(blocks<=14,"Ending row would advance twice")
        yield ink,blocks


def verify_stanza(folder,index,tick,rows):
    """Check the tile map, white letters and outlines through the latest timed line."""
    path = folder/f"verse{index}"
    snapshot = path.with_suffix(".bin").read_bytes()
    check(len(snapshot)==4+12*60*18 and snapshot[:4]==tick.to_bytes(2,"little")+b"\x41\x28",
          "Wrong ending frame or window origin")
    pixels = grant_check.foreground(path.with_suffix(".png"))
    offset = 0
    for i,(ink,blocks) in enumerate(rows):
        visible = {(x,y) for y in range(16) for x in range(240) if pixels[256*(15+16*i+y)+8+x]}
        check(visible==ink,f"Wrong visible ending text on row {i+1}")
        expected = font.tiles(ink,14,limit=14,transparent=True)
        for j in range(56):
            half,x = divmod(j,28)
            pos = 4+18*(60*i+30*half+x)
            check(snapshot[pos+2:pos+18]==expected[j*16:j*16+16],"Changed ending tile")
            if x//2<blocks:
                tile = 0x2400+font.block_tile(offset+x//2)+x%2+16*half
                check(int.from_bytes(snapshot[pos:pos+2],"little")==tile,"Wrong ending tile number")
        offset += blocks


def verify_ending(jp,en,case,rom,info,items):
    member = bytes(range(0x87,0x8F)) if case=="long" else bytes.fromhex("87 91 A9 96")
    extra = len(member)-4
    stats = window_check.verify_log(jp/"windows.tsv",rom,
                                    {Ending.EVENT:windows.decode(rom,Ending.START,Ending.END)})
    check(stats==dict(steps=191+extra,draws=164+extra,entries=1,wraps=1),"Changed stock ending")
    _,markers,names,stock = return_check.compare_path(jp,en,rom,Ending.EVENT,items,info,Ending.EVENT,
                                                      (9166,"done"),name_origin=windows.Window(15,12,6,3,14))
    check(len(names)==stock==len(member) and len(markers)==148,"Wrong ending renderer routes")
    rows = list(verse_rows(rom,items,member))
    check(len(rows)==12,"Incomplete ending")
    waits = [(f,v) for f,k,v in r.read_trace(jp) if k=="verse"]
    timing = [(8072,2),(8228+extra,4),(8400+extra,7),(8563+extra,9),(8728+extra,11),(8875+extra,12)]
    check(waits==[(tick,f"0C0F {min(count,11):02X}") for tick,count in timing],"Ending moved or scrolled")
    for i,(tick,count) in enumerate(timing,1):
        verify_stanza(en,i,tick+20,rows[:count])
    return {d.name:r.sha(b"".join((d/f"verse{i}.bin").read_bytes() for i in range(1,7))) for d in (jp,en)}


def verify(root,rom,trials):
    pins = dict(images={f"{n:03X}":r.sha(image) for n,(image,_,_) in trials.items()},cases={})
    for case in (*WALLETS,"verse","long"):
        jp,en = (root/(lang+"-"+case) for lang in ("jp","en"))
        bank = case in WALLETS
        _,info,items = trials[Bank.EVENT if bank else Ending.EVENT]
        verify_pair = verify_wallet if bank else verify_ending
        result = verify_pair(jp,en,case,rom,info,items)
        check(r.read_trace(jp)[-1][:2]==(8200 if bank else 9500,"done"),"Incomplete "+case)
        pins["cases"][case] = dict(calls=r.sha((jp/"calls.tsv").read_bytes()),
                                   trace=r.sha((jp/"trace.tsv").read_bytes()),result=result)
    return pins


def finish(root,rom,trials):
    actual = verify(root,rom,trials)
    pins = json.loads((r.TEST/"bank.json").read_text())
    check(actual["images"]==pins["images"],"Changed bank or ending trial")
    for case,result in actual["cases"].items():
        check(result==pins["cases"][case],"Changed replay "+case)
    check(actual==pins,"Changed replay set")
    (root/"results.json").write_text(json.dumps(dict(passed=True,**actual),indent=2)+"\n")
    gallery(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=5)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="bank-"))
    print(root,flush=True)
    rom,trials = build()
    capture(root,rom,trials,args.jobs)
    finish(root,rom,trials)
    print("PASS 16 wallet and ending replays. Open work/bank-review.html")


def gallery(root):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Withdraw funds? · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#edf3ec;font:17px/1.5 system-ui;max-width:1044px;margin:3em auto;padding:0 1em}
h1,h2,summary{color:#ffdc97;line-height:1.25}h2{margin:1.2em 0 .3em}p{max-width:76ch}
figcaption,small{color:#b9d6ca}section{display:grid;grid-template-columns:repeat(2,1fr);gap:1em}
figure{margin:.7em 0}img{width:100%;image-rendering:pixelated;display:block;margin-top:.4em}
details{border-top:1px solid #40524f;margin-top:1em;padding:.9em 0}summary{cursor:pointer;font-weight:600}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
td,th{border-bottom:1px solid #40524f;text-align:right;padding:.65em .25em}
td:first-child,th:first-child{text-align:left}th{color:#b9d6ca}
@media(max-width:650px){section{grid-template-columns:1fr}body{margin:1em auto}table{font-size:.82em}}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM</small><h1>Withdraw funds?</h1>
<p>Japanese Rev 1 and a temporary English cartridge, captured in Mesen.
The room fixture opens the bank dialogue on demand. Each pair shows the same frame.</p>"""]

    def pair(case,stem,caption):
        parts.append("<section>")
        for lang,label in (("jp","Japanese original"),("en","English trial")):
            folder = root/(lang+"-"+case)
            png = folder/(stem+".png")
            data = base64.b64encode(png.read_bytes()).decode()
            record = folder/("menu.bin" if stem=="menu1" else stem+".bin")
            tick = int.from_bytes(record.read_bytes()[:2],"little")
            parts.append(f'<figure><figcaption>{label} · frame {tick}</figcaption>'
                         f'<img alt="{label}, {caption}" src="data:image/png;base64,{data}"></figure>')
        parts.append("</section>")

    pair("take0","page1","withdrawal prompt")
    parts.append("""<h2>Confirm the withdrawal</h2>
<p>The Steam label “Withdraw.” needs 52 pixels in Bold. The original three drawing steps
allow 48. This trial uses “Yes.” and keeps the original input timing.</p>""")
    pair("take0","menu1","first option selected")
    parts.append("<details><summary>See the second option highlighted</summary>")
    pair("stay1","menu1","second option selected")
    parts.append("""</details><h2>Where the money goes</h2>
<p>Both games produced these balances. Each pair of numbers shows the wallet first and savings second, in aurum.</p>
<table><thead><tr><th>Case</th><th>Before</th><th>After</th></tr></thead><tbody>""")
    labels = ("Withdraw","Decline","Take all savings","Exactly at limit","Wallet already full","No savings")
    for (case,(wallet,savings)),label in zip(WALLETS.items(),labels):
        a,b = check_money(case,r.read_trace(root/("en-"+case)))
        parts.append(f"<tr><td>{label}</td><td>{wallet:,} / {savings:,}</td><td>{a:,} / {b:,}</td></tr>")
    parts.append("""</tbody></table><details><summary>Ending spoilers · Show the final narration</summary>
<h2>Twelve rows and six pauses</h2>
<p>The English text is a draft adapted to the original timing. The game inserts the lead
character’s Japanese name on the fourth row. Each pair below shows the screen as the lines appear.</p>""")
    for i in range(1,7):
        pair("verse",f"verse{i}",f"ending stage {i} of 6")
    parts.append("<h2>Eight-character name test</h2><p>The longer name adds four drawing steps to both games. The final row stays on screen.</p>")
    pair("long","verse6","ending with a test name")
    parts.append("</details><p>The playable pilot and patch are unchanged.</p></body></html>")
    (r.WORK/"bank-review.html").write_text("\n".join(parts),encoding="utf-8")


if __name__=="__main__":
    main()
