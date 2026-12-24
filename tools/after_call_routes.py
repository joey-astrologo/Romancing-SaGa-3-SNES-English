"""Check six earlier post-call passages in the longer-dialogue event copies."""
from . import batch, combined, grant_check, linked_check, longer_check, opening_english
from . import regression as r, relocation, windows
from .remaster import check

# Frame, retained event, original return PC and limit, relocated return PC.
RETURNS = {
    "54E": (7928,0x552,0xFB705F,0x7477,0xFCE068),
    "554": (8804,0xBE5,0xFB7674,0x77B2,0xFCE0DE),
    "A22": (8000,0xB4B,0xFC915A,0x929A,0xFCE077),
}

# Steam line, first draw, pause, close, captured page, screen origin.
PAGES = {
    "54E": ((66266,8268,8274,8442,3,120,183),
            (66272,8460,8473,8622,4,120,183),
            (66282,8641,8653,8802,5,88,15),
            (66483,13134,13141,13302,28,96,63)),
    "554": ((66879,9348,9360,9522,10,104,175),),
    "A22": ((44431,8005,8012,8032,1,72,15),),
}


def check_return(calls,frame,retained,resume,limit):
    """A return restores the script address and limit, but leaves the last event ID."""
    matches = [i for i,row in enumerate(calls) if row[:3]==(frame,"pop",retained) and row[5]==1]
    check(len(matches)==1 and matches[0]+1<len(calls),"Missing post-call return")
    index = matches[0]
    check(calls[index][6:8]==(resume,limit),"Changed saved address")
    check(calls[index+1][:6]==(frame+1,"step",retained,resume,limit,0),"Changed resumed script")


def check_page(path,item,tick,left,top):
    lines = tuple(row["text"] for row in item["rows"])
    page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
    blocks = tuple((batch.width(line)+15)//16 for line in lines)
    check(opening_english.verify_tiles(path.read_bytes(),page,blocks)==tick,"Changed reply frame")
    # Some empty window margins lie outside the room viewport. Every letter must fit.
    pixels = grant_check.foreground(path.with_suffix(".png"))
    visible = {(x,y) for y in range(min(48,224-top)) for x in range(min(144,256-left))
               if pixels[(top+y)*256+left+x]}
    ink = {(x,y+16*i) for i,line in enumerate(lines) for x,y in page.ink(line)}
    check(visible==ink,f"Missing or unexpected letters on line {item['line']}")


def verify(root,events):
    """Verify Japanese and English captures under jp54E, en54E and the other event folders."""
    rom = r.rom_bytes()
    results = {}
    for key,pages in PAGES.items():
        event = events[key]
        items = {p["line"]:p for p in event["passages"] if p.get("after_call") and "extra" not in p}
        check(set(items)=={row[0] for row in pages},"Unexpected post-call passages in "+key)
        blob = bytes.fromhex(event["copy"])
        frame,retained,old,limit,new = RETURNS[key]
        results[key] = {}
        for lang in ("jp","en"):
            folder = root/(lang+key)
            calls = list(linked_check.records(folder))
            english = lang=="en"
            resume = new if english else old
            end = (longer_check.START+len(blob))&0xFFFF if english else limit
            check_return(calls,frame,retained,resume,end)
            steps = longer_check.scene_steps(folder,key)
            for line,start,pause,close,index,x,y in pages:
                item = items[line]
                check((item["width"],item["height"])==(9,3),"Changed window size")
                timing = longer_check.scene_page(steps,item,english)
                check(timing==(start,pause,close,f"{retained:03X}"),f"Changed post-call line {line}")
                if not english:
                    first,stop = (int(item[k],16) for k in ("offset","stop"))
                    expected = [(start+i,relocation.BUS+pc,rom[pc])
                                for i,pc in enumerate(windows.decode(rom,first,stop))]
                    check([row[:3] for row in steps if start<=row[0]<pause]==expected,
                          "Changed Japanese text path")
                path = folder/f"page{index}.bin"
                data = path.read_bytes()
                check(len(data)==1946 and int.from_bytes(data[:2],"little")==pause+12
                      and path.with_suffix(".png").is_file(),"Changed post-call capture")
                if english:
                    check_page(path,item,pause+12,x,y)
                    results[key][str(line)] = dict(start=start,jp=pause,en=pause,close=close,
                                                   retained=timing[3],jp_page=path.stem,en_page=path.stem)
    return results
