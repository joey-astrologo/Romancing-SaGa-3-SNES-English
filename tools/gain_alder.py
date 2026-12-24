"""Use the battle window's starting tile for skill level messages."""
import struct
from . import gain_linden as solo, name_entry, party_names, regression as r
from .remaster import check

REPLACEMENTS = {
    0x3FFA8F:"c59d17d46921e6dafd4eb9f51c4f3284addd62fba18375d161929c12262235b3",
    0x2FFF86:"f144d43c315be40934c4579be530848270a31d67779d8c973b0847429110a5cf",
    0xFF0D:"1cfbb480bf8fb4950f71d309a987ef19a14229d905531ab4d7a7a573e46337a8",
}


# The native window begins at 7 * (column & ~1) - 8. Correct the
# tile-aligned pen with that horizontal position and the bubble's width.
# Columns 15 and 18 keep the solo Lunar and Bow anchors.
COLUMN = (-2,-2,4,4,2,1,0,0,3,-2,4)
WIDTH = {11:-2,10:-1,8:0,7:-3}


def edits(image):
    entry,draw,ink = (image[pos:pos+n] for pos,n in ((0xFF0D,163),(0x3FFA8F,113),(0x2FFF86,122)))
    for p,data in ((0xFF0D,entry),(0x3FFA8F,draw),(0x2FFF86,ink)):
        check(r.sha(data)==REPLACEMENTS[p],"Changed Linden skill handler")
    check(r.sha(image[0x2CDF7:0x2CE54])=="c8540d063fa868d6f8c75648258eed8f36490a65960e1f94b5451d235a927c7e"
          and r.sha(image[0x17E5E3:0x17E607])=="5e223244ecd7199ece2566e7b54a9f6941bbbb5ac5d592cb512a37351c1859f2",
          "Changed native skill coordinates")
    for start,limit,digest in solo.SOURCES[1:]:
        check(r.sha(image[start:limit])==digest,"Changed skill gain source")
    for addr,blob in ((0x3D9808,struct.pack("<11H",*solo.POINTERS)),
                      (0x3A5A80,solo.batch.WIDTHS),(0x2DD000,solo.batch.MASKS)):
        check(image[addr:addr+len(blob)]==blob,"Changed skill gain alphabet or source")
    code = name_entry.assemble("gain_alder")
    check(not any(code[61:0x13D]) and len(code)<=0x13D+119,"Alder handler overflow")
    table = bytearray(entry[119:])
    for i,n in enumerate(solo.CELLS):
        index = table[4*i+3]
        addr = (0x3DED91 if index<128 else 0x3A5F93)+index%128
        text = bytes(solo.batch.CODES[ch] for ch in solo.LABELS[i]+" Up!")+b"\xff"
        check(image[addr:addr+len(text)]==text,"Changed skill gain label")
        table[4*i+2] += 128+WIDTH[n]-solo.GEOMETRY[n][1]//2
    # DP +3 now holds an absolute pen. Keep only the +2 scanline offset.
    ink = ink.replace(bytes.fromhex("09 02 9c"),bytes.fromhex("09 02 00"))
    check(ink[-11:]==bytes(11),"Occupied column table")
    ink = ink[:-11]+bytes(128+x for x in COLUMN)
    return [(0xFF0D,code[0x13D:].ljust(119,b"\0")+table),
            (0x2FFF86,ink),(0x3FFA8F,draw[:52]+code[:61])]


def apply(image):
    out = bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)] = data
    total = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,total^65535,total)
    return bytes(out)


# (battle slot, return frame + 7). The five party slots
# use the field IDs in PARTY order. The final case keeps the forest rating.
PARTY = (4,0,1,2,3)
ACTORS = tuple(party_names.NAMES[actor] for actor in PARTY)
CASES = {
    "0": ((1,12240),(4,12286)),
    "1": ((1,12240),(4,12287)),
    "2": ((1,12238),(2,12286),(4,12347)),
    "3": ((1,12239),(3,12287)),
    "4": ((1,12240),(4,12287)),
    "5": ((1,12240),(4,12287)),
    "6": ((1,12240),(4,12287)),
    "7": ((1,12240),(4,12287)),
    "8": ((1,12240),(4,12287)),
    "9": ((1,12239),(3,12287)),
    "10": ((1,12240),(4,12285)),
    "forest": ((1,12240),),
    "khalid": ((0,12240),(3,12286)),
}


def skill(case,slot):
    start = {"forest":"10","khalid":"1"}.get(case,case)
    return (int(start)+slot)%11


def replay(root,parent,trial_image,checkpoint=None):
    from . import aspen_cases
    root = root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    if checkpoint is None:
        aspen_cases.checkpoints(root,parent)
        checkpoint = root
    checkpoint = checkpoint.resolve()
    aspen_cases.run(root/"save",parent[1],"gain_alder.lua",RS_CASE="save",
                    RS_STATE=str(checkpoint/"forest/start.mss"))
    for side,image in (("control",parent[1]),("trial",trial_image)):
        for case in CASES:
            aspen_cases.run(root/side/case,image,"gain_alder.lua",RS_CASE=case,
                            RS_STATE=str(root/"save/victory.mss"))
        for case in map(str,range(11)):
            aspen_cases.run(root/"solo"/side/case,image,"gain_alder_solo.lua",RS_CASE=case,RS_TEST=str(r.TEST),
                            RS_STATE=str(checkpoint/"menus6E6/start.mss"))
    return verify(root,parent[1],trial_image)


def setup(case,original,field):
    party = bytearray(original)
    players = bytearray(field)
    check(len(party)==0x500 and party[0x280::128]==bytes(PARTY)
          and party[0x32]==2 and len(players)==0x46A and players[0x322]==2,
          "Wrong forest setup")
    if case!="forest":
        party[0x32] = 30
    for slot,who in enumerate(PARTY):
        a = 0x280+slot*128
        i = skill(case,slot)
        for data,offset in ((party,a),(players,who*128)):
            data[offset+0x16:offset+0x18] = (999).to_bytes(2,"little")
            data[offset+0x1B] = data[offset+0x1D] = 250
            data[offset+0x25+i] = 1
        party[a+0x34:a+0x36] = (0x8000>>i).to_bytes(2,"little")
    if case=="khalid":
        party[0x2A5] = players[0x225] = 1
        party[0x2B5] = 0xC0
    return party,players


def events(d,case):
    party,field = setup(case,(d/"original.bin").read_bytes(),(d/"original-field.bin").read_bytes())
    check(party==(d/"setup.bin").read_bytes() and party[0x280:]==(d/"party.bin").read_bytes()
          and field==(d/"setup-field.bin").read_bytes(),"Changed skill test setup")
    before,after = ((d/file).read_bytes() for file in ("players.bin","end.bin"))
    check(len(before)==len(after)==0x46A and field[:640]==before[:640],"Changed pre-award field records")
    rows = [l.split() for l in (d/"trace.tsv").read_text().splitlines()]
    rolls = [l.split() for l in (d/"rng.tsv").read_text().splitlines()]
    check(rows[0][0]=="11864" and rows[-1][1]=="000001" and rolls[-1][1]=="C2E09C",
          "Incomplete forest replay")
    check([row[0] for row in rows if row[1]=="C2DB7C" and row[11:13]==["0","0"]]==["12193"],
          "Missing victory")
    check([int(row[2],16) for row in rolls if row[1]=="C2DBE6"]==list(range(0x2280,0x2500,128)),
          "Missing party growth check")
    earned = []
    for slot,who in enumerate(PARTY):
        pos = 0x2280+128*slot
        i = skill(case,slot)
        rates = (d/f"rates-{pos:04X}.bin").read_bytes()
        dual = case=="khalid" and slot==0
        candidates = (0,i) if dual else (i,)
        check(len(rates)==17 and all(v==0 for j,v in enumerate(rates[:11]) if j not in candidates),
              "Additional skill candidates")
        draws = [row for row in rolls if row[1]=="C2DD82" and int(row[2],16)==pos]
        used = sum(0x8000>>j for j in candidates)
        check(len(draws)==len(candidates) and all(int(row[6],16)==used for row in draws),
              "Wrong skill draw")
        if dual:
            check(int(draws[0][4],16)+1>=rates[0],"Unexpected first skill roll")
        won = int(draws[-1][4],16)+1<rates[i]
        offset = who*128+0x25
        expected = bytearray(before[offset:offset+11])
        if won:
            earned.append(slot)
            expected[i] += 1
        check(after[offset:offset+11]==expected,"Wrong committed skill growth")
    expected_slots = [slot for slot,_ in CASES[case]]
    check(earned==expected_slots and [int(row[2],16) for row in rolls if row[1]=="C2DD92"]==
          [0x2280+slot*128 for slot in expected_slots],"Unexpected party growth")
    calls = [l for l in rows if l[1] in ("C2CE26","C2CE3B","C2CE3F")]
    check(len(calls)==3*len(earned),"Unexpected number of skill windows")
    results = []
    for j,(slot,tick) in enumerate(CASES[case]):
        i = skill(case,slot)
        prefix,start,end = calls[j*3:j*3+3]
        window = int(start[4],16)
        check([row[1] for row in (prefix,start,end)]==["C2CE26","C2CE3B","C2CE3F"] and
              prefix[3]==f"FD9A{solo.POINTERS[i]:02X}" and start[2:8]==end[2:8] and
              start[2]==f"{0x2280+slot*128:04X}" and start[3]=="FD9A5E" and
              start[6:8]==[f"{solo.CELLS[i]:04X}",f"{i:02X}"] and int(end[0])+7==tick,
              "Wrong skill window or timing")
        results.append((slot,i,window,int(start[0]),tick))
    return results


def pixels(a,b,image,slot,i,window,start,tick,*,centered=True):
    from PIL import Image,ImageChops
    label,_,span,_ = solo.layout(str(i))
    row,col = divmod(window,256)
    tile = struct.unpack_from("<H",image,0x17E5E3+(col&0xFE))[0]
    x0,y0 = tile//2,8*row-1
    ink,width = solo.latin.compose(label,solo.batch.FONT)
    dx = COLUMN[col-10]+WIDTH[solo.CELLS[i]] if centered else 0
    left = (span-width)//2+dx
    strips = solo.reward_willow.text_strips(label,span,left,speech=True)
    check((a/f"{start}-pre.bin").read_bytes()==(b/f"{start}-pre.bin").read_bytes(),
          "Changed native skill prefix")
    for name,base,size in (("gain",0x200,16384),("vram",0x4000,65536),("oam",None,544)):
        first,second = ((p/f"{tick}-{name}.bin").read_bytes() for p in (a,b))
        check(len(first)==len(second)==size,"Incomplete skill "+name)
        expected = bytearray(first)
        if base is not None:
            for j,strip in enumerate(strips):
                pos = base+512*(row+j)+tile
                expected[pos:pos+len(strip)] = strip
        check(expected==second,"Changed skill "+name+" "+label+" at "+str(tick))
    with Image.open(a/f"{tick}.png") as orig, Image.open(b/f"{tick}.png") as current:
        old,new = orig.convert("RGB"),current.convert("RGB")
    check(old.size==new.size==(256,224),"Unexpected skill frame size")
    background = (123,107,90)
    for y in range(16):
        for x in range(span):
            color = (24,)*3 if (x-left,y) in ink else background
            check(new.getpixel((x0+x,y0+y))==color,"Clipped skill gain "+label)
    diff = ImageChops.difference(old,new)
    check(diff.getbbox() is not None,"Missing skill change")
    diff.paste(0,(x0,y0,x0+span,y0+16))
    check(diff.getbbox() is None,"Changed scene outside "+label)
    start_x,end_x = x0,x0+span
    while start_x>0 and new.getpixel((start_x-1,y0))==background:
        start_x -= 1
    while end_x<256 and new.getpixel((end_x,y0))==background:
        end_x += 1
    margins = (x0+left-start_x,end_x-x0-left-width)
    check(min(margins)>=(11 if centered else 7) and
          abs(margins[0]-margins[1])<=(1 if centered else 9),"Unexpected skill spacing")
    return dict(label=label,actor=ACTORS[slot],frame=tick,width=width,x=x0+left,y=y0,
                left=margins[0],right=margins[1],assisted=True,shift=dx)


def pair(root,base,image,files):
    a,b = root
    for folder,rom in ((a,base),(b,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(rom),"Wrong skill cartridge")
    for name in files:
        check((a/name).read_bytes()==(b/name).read_bytes(),"Changed "+str(b/name))
    return a,b


def verify(root,base,image,*,centered=True):
    from PIL import Image
    check((root/"save/image.sha256").read_text().strip()==r.sha(base),"Wrong forest control")
    rows = [l.split() for l in (root/"save/trace.tsv").read_text().splitlines()]
    check(rows[-1][:2]==["11864","00FF07"] and rows[-1][11:13]==["0","0"],
          "Wrong growth checkpoint")
    results = {}
    for case in CASES:
        files = ("trace.tsv","rng.tsv","original.bin","original-field.bin","setup.bin",
                 "setup-field.bin","party.bin","players.bin","positions.bin","end.bin",
                 *(f"rates-{p:04X}.bin" for p in range(0x2280,0x2500,128)))
        a,b = pair((root/"control"/case,root/"trial"/case),base,image,files)
        results[case] = [pixels(a,b,image,*ev,centered=centered) for ev in events(b,case)]
    for case in map(str,range(11)):
        files = ("trace.tsv","rng.tsv","before.bin","after.bin","original.bin","setup.bin","rates.bin",
                 "end.bin","video.bin","oam.bin")
        a,b = pair((root/"solo/control"/case,root/"solo/trial"/case),base,image,files)
        solo.verify_event(b,case)
        pcs = [row.split()[0] for row in (b/"rng.tsv").read_text().splitlines()]
        check(pcs==["C2DBE6","C2DD82","C2DD92","C2CE3B","C2CE3F","C2E09C","C2CEE6","C2CEEA"],
              "Missing solo skill draws")
        with Image.open(a/"gain.png") as first,Image.open(b/"gain.png") as second:
            check(first.size==second.size==(256,224) and first.convert("RGB").tobytes()==
                  second.convert("RGB").tobytes(),"Changed solo screenshot "+case)
    return results


def alignment(root,results,target,previous=None):
    """Show the two real captures that had the largest opposing offsets."""
    from html import escape
    from os.path import relpath
    from PIL import Image,ImageChops
    previous = previous or r.WORK/"gain-alder/test"
    target.parent.mkdir(parents=True,exist_ok=True)
    sections = []
    for case,index in (("2",1),("10",0)):
        row = results[case][index]
        actor,label = escape(row["actor"]),escape(row["label"])
        dx = row["shift"]
        old,new = (folder/"trial"/case/f"{row['frame']}.png" for folder in (previous,root))
        check((old.parent/"image.sha256").read_text().strip()==
              "49db8516b49a97bc8203bbd1a938f867ca597d3c891f42353f0d473b983d130c",
              "Wrong earlier placement trial")
        with Image.open(old) as original, Image.open(new) as centered:
            a,b = original.convert("RGB"),centered.convert("RGB")
        x,y,width = row["x"],row["y"],row["width"]
        before = (x-dx,y,x-dx+width,y+16)
        after = (x,y,x+width,y+16)
        check(a.crop(before).tobytes()==b.crop(after).tobytes(),"Changed shifted ink")
        a.paste(0,before)
        b.paste(0,after)
        a.paste(0,after)
        b.paste(0,before)
        check(ImageChops.difference(a,b).getbbox() is None,"Changed scene around shift")
        figures = []
        for path,name,offset in ((old,"First trial",-dx),(new,"Centered trial",0)):
            src = escape(relpath(path,target.parent),quote=True)
            figures.append(f"""<figure><figcaption>{name}</figcaption>
<a href="{src}"><img src="{src}" alt="{actor}, {label}"></a>
<p>Left gap {row['left']+offset} px · Right gap {row['right']-offset} px</p></figure>""")
        sections.append(f"""<section><h2>{actor} · {label}</h2>
<p>Moved {abs(dx)} pixels {'left' if dx<0 else 'right'} · Frame {row['frame']}</p>
<div class="pair">{''.join(figures)}</div></section>""")
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Alder skill alignment</title>
<style>
*{box-sizing:border-box}body{background:#111918;color:#f8f6ea;margin:0 auto;padding:2rem 1rem;
font:17px/1.5 system-ui;max-width:1072px}h1,h2{line-height:1.2;margin:.5rem 0}
p{margin:.3rem 0 1rem;color:#c6d7cd}a{color:#9cdbcf}.pair{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
section{border-top:1px solid #4c645d;margin-top:2rem;padding-top:1.2rem}
figure{margin:0}figcaption{font-weight:650;color:#ffda85;margin-bottom:.4rem}
img{display:block;width:100%;image-rendering:pixelated}
@media(max-width:740px){.pair{grid-template-columns:1fr}}
</style><main><h1>Party skill alignment</h1>
<p>These assisted Whirlwind replays show the two largest shifts toward center.
Both columns show actual emulator captures. Select an image to see its original PNG.</p>
<p>Gaps run from the text width to the inner edge of the plain fill, measured in original screen pixels.</p>
"""+''.join(sections)+"</main></html>\n",encoding="utf-8")
    return target
