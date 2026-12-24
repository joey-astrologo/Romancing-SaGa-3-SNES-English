"""Read-only Japanese to Steam comparison and preliminary Bold budgets for 855–857."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from . import batch, multibank, name_window, regression as r, selector, sfc, windows
from .remaster import check


# Japanese file offsets, followed by the live call or None.
SPEECH={
    61373:(0x855,0x3C2A96,17,None),
    61383:(0x855,0x3C2AB2,9,0x02),
    61412:(0x856,0x3C2AE6,39,None),
    61425:(0x856,0x3C2B13,10,0x02),
    61436:(0x856,0x3C2B25,5,None),
    61458:(0x857,0x3C2B4E,23,0xFC),
}
# Each entry replaces the indicated dispatch interval only. Preserve each
# wait, live call, scroll in the second half and all window commands.
# None is one skip in the original post-name punctuation slot.
DRAFT={
    61373:((0x3C2A96,0x3C2AA6,("Oh, great. Serves us","right for meddling.")),),
    61383:((0x3C2AB2,0x3C2AB7,("Come on,","")),(0x3C2AB9,0x3C2ABA,(".",))),
    61412:((0x3C2AE6,0x3C2AFB,("I knew it! My life would","change for the better!")),
           (0x3C2AFC,0x3C2B0C,("","I'll show Sis that","I can stand on my own!"))),
    61425:((0x3C2B13,0x3C2B19,("Let's go,","")),(0x3C2B1B,0x3C2B1C,("!",))),
    61436:((0x3C2B25,0x3C2B2A,("Okay, Sis!",)),),
    61458:((0x3C2B4E,0x3C2B61,("I pray fortune smiles","on you in battle,","")),
           (0x3C2B63,0x3C2B64,None)),
}
GATES=(
    (0x852,0x3C2853,0x35,0x858,61120,"mikael","openg20"),
    (0x852,0x3C2858,0x34,0x858,61122,"harid","openg20"),
    (0x853,0x3C2937,0x36,0x857,61219,"monika","openg15"),
    (0x853,0x3C293C,0x30,0x854,61221,"julian","openg12"),
    (0x853,0x3C2941,0x31,0x855,61223,"ellen","openg13"),
    (0x853,0x3C2946,0x32,0x856,61225,"sarah","openg14"),
)


def estimate(ops,start,end,rows,slots):
    """Estimate bytes and dispatches without generating a cartridge or assuming live name raster positions."""
    span=[op for pc,op in ops.items() if start<=pc<end]
    check(span and span[0].pc==start and span[-1].end==end and
          all(op.glyph or op.code==0x24 for op in span),"Budget includes a live control")
    newlines=max(0,len(rows or ())-1)
    check(newlines==sum(op.code==0x24 for op in span)+int(start in (0x3C2AB2,0x3C2B4E)),
          "Unexpected line break")
    packed=[batch.pack(text,slots) for text in rows or () if text]
    blocks=sum((row["pixels"]+15)//16 for row in packed)
    padding=len(span)-blocks-newlines
    check(padding>=0,"Draft exceeds dispatch budget")
    size=sum(len(bytes.fromhex(row["encoded"])) for row in packed)+newlines+3*padding
    return dict(start=f"{start+0xc00000:06X}",rows=rows,dispatches=len(span),blocks=blocks,
                pixels=[row["pixels"] for row in packed],skips=padding,growth=size-(end-start))


def survey(rom,db):
    check(r.sha(rom)==sfc.SHA256,"Expected Japanese Rev 1")
    bounds={n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    reader=windows.Program(rom,bounds)
    reader.analyze(0x852)
    check((0x852,0x3C285F,"call",0x853) in reader.edges,"Wrong nested 853 call")
    commands=dict(db.execute("SELECT line,command FROM events WHERE line BETWEEN 61120 AND 61468"))
    for n,pc,flag,dest,line,actor,label in GATES:
        op=reader.event(n)[pc]
        check(op.code==0x33 and op.args==(flag,0xCC) and (n,pc+3,"jump",dest) in reader.edges
              and commands[line].startswith(f"checkFlag $<f{actor}>$CC")
              and commands[line+1].startswith(f"goto <{label}>"),"Wrong route gate")
    check(commands[61227]==";トーマスの場合" and commands[61125]=="<openg11>","Changed Thomas fallback")
    for slot,raw,word in ((2,"8CA8505050505050","Sarah"),(252,"552129ED50505050","Brother")):
        pos=0x3D1480+8*slot
        check(db.execute("SELECT offset,raw,unity_en FROM slots WHERE category='characters' AND slot=?",
                         (slot,)).fetchone()==(pos,bytes.fromhex(raw),word)
              and rom[pos:pos+8]==bytes.fromhex(raw),"Changed character slot")

    reverse=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    space=sfc.search_space(rom)
    events={}
    for line,(n,a,size,slot) in SPEECH.items():
        lo,hi=bounds[n]
        event=events.setdefault(f"{n:03X}",dict(source_bytes=hi-lo,draft_bytes=hi-lo,blocks=0,lines={}))
        label,ja,en,status,hits=db.execute(
            "SELECT label,ja_cells,en_cells,status,hits FROM messages WHERE line=?",(line,)).fetchone()
        ja,en=map(json.loads,(ja,en))
        data=b"".join(sfc.control(c) or reverse[c] for c in sfc.symbols(ja))
        check(label==f"openg{n-0x855+13}" and status=="unique_candidate" and hits==1 and
              db.execute("SELECT offset,size FROM candidates WHERE line=?",(line,)).fetchall()==[(a,size)]
              and len(data)==size and data==rom[a:a+size] and list(sfc.occurrences(data,space))==[a],
              "Unproven Japanese match")
        ops=reader.event(n)
        span=[op for pc,op in ops.items() if a<=pc<a+size]
        check(lo<=a and a+size<=hi and span[0].pc==a and span[-1].end==a+size,"Split speech")
        lookups=[op for op in span if op.code==0x4A]
        check([op.args for op in lookups]==([(slot,)] if slot is not None else []) and
              [c for c in en if c.startswith("*NPCname")]==([f"*NPCname ${slot:02X}"] if slot is not None else []),
              "Wrong actor")
        (layer,win),=reader.starts[a]
        check(win and (win.col,win.row,win.phase,win.variable)==(0,0,0,False),"Unexpected initial cursor")
        budget=[estimate(ops,x,y,rows,win.width) for x,y,rows in DRAFT[line]]
        event["draft_bytes"]+=sum(part["growth"] for part in budget)
        event["blocks"]+=sum(part["blocks"] for part in budget)
        event["lines"][line]=dict(start=f"{a+0xc00000:06X}",label=label,ja=ja,en=en,
            waits=[f"{op.pc+0xc00000:06X}" for op in span if op.code==0x2C],
            breaks=[f"{op.pc+0xc00000:06X}" for op in span if op.code==0x24],
            lookups=[f"{op.pc+0xc00000:06X}" for op in lookups],layer=layer,window=[win.width,win.height],
            after=f"{ops[a+size].code:02X}",budget=budget)
    en_cells=[line["en"] for event in events.values() for line in event["lines"].values()]
    check(r.sha(json.dumps(en_cells).encode())=="748e8b8284bef2dc2fe2c53468e06c5982f7d0c5eff0d2628e4c093bf90cf8b3",
          "Changed English cells")
    return events


def hazel(image,events):
    """Optional cross-check against the existing Hazel image, without invoking any builder."""
    check(r.sha(image)=="7f8519160b46c53e261a2330c3ee82c51740fded3985702172083ea6f76ad705","Expected Hazel")
    table=multibank.TABLE
    end=table+53*selector.ROW.size
    directory={n:(lo,bank,hi) for n,lo,bank,hi in selector.ROW.iter_unpack(image[table:end])}
    check(directory[0x853]==(0x7414,0xEF,0x7724) and directory[0x5F4]==(0x892C,0xEF,0x899E)
          and not directory.keys() & {0x855,0x856,0x857} and image[end:end+21]==b"\xff"*21,
          "Wrong Hazel directory")
    check(image[0x2D6A81:0x2D6A83]==bytes.fromhex("0853") and
          image[0x2F756C:0x2F7580]==bytes.fromhex("3336CC0857 3330CC0854 3331CC0855 3332CC0856"),
          "Wrong Hazel gates")
    check(image[0x3A5A00:0x3A5A80]==name_window.default_masks("Sarah",batch.FONT) and
          image[0x2D9E00:0x2D9EA0]==name_window.default_masks("Brother.",batch.FONT,3)[:160],
          "Wrong shared masks")
    pos,limit=0x2F899E,0x2F8C40
    check(image[pos:limit]==b"\xff"*(limit-pos),"Occupied script space")
    for event in events.values():
        event["suggested"]=f"{pos+0xc00000:06X}"
        pos+=event["draft_bytes"]
    check(pos<=limit,"Not enough space for draft scripts")
    return limit-pos


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hazel",type=Path)
    args=parser.parse_args()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as source:
        events=survey(r.rom_bytes(),source)
    left=hazel(args.hazel.read_bytes(),events) if args.hazel else None
    print(json.dumps(dict(events=events,remaining=left),ensure_ascii=False,indent=2))
