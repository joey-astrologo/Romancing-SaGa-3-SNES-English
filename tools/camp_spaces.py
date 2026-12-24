"""Keep five blank pixels between the live camp name and adjacent words."""
from concurrent.futures import ThreadPoolExecutor
from . import camp_original as camp, camp_original_spacing as spacing, pine_party as party
from .remaster import check

r=camp.r
ROOT=r.WORK/"camp-spaces"
names=camp.names
MARKS=((0x4fa,0x500,0x505,0x50a,0x50f),(0x61f,0x624,0x629,0x62e,0x633,0x639))


def blocks(text,start,n):
    points=names.glyphs(text,start)
    # Two bitplanes, 16x16, stored as top/bottom halves of each column.
    data=bytearray(n*64)
    for x,y in points:
        for dx,dy,bits in ((0,0,2),(-1,0,1),(1,0,1),(0,1,1),(0,-1,1)):
            u,v=x+dx,y+dy
            if u<0 and start==-1:
                continue
            check(0<=u<n*16 and 0<=v<16,"Invalid suffix extent")
            at=(u//8)*32+2*v
            data[at]|=128>>(u%8)
            if bits==2:
                data[at+1]|=128>>(u%8)
    return bytes(data)


def edits(image):
    check(r.sha(image)==party.SHA,"Expected party trial")
    code=names.name_entry.assemble("camp_spaces")
    check(len(code)<0x800 and image[0x550000:0x555000]==image[0x150000:0x155000],"Occupied suffix space")
    table=bytearray(0x5000)
    table[:len(code)]=code
    for group in MARKS:
        for index,at in enumerate(group,1):
            check(0x50<=image[0x420000+at]<=0x5f,"Expected original marker")
            table[0x400+at+1]=index
    for i in range(16):
        for start,text in ((0x1000,"further north to"),(0x3000,"I do not wish")):
            pc=start+i*512
            table[pc:pc+512]=blocks(text,i+4,8)
    replacements=[(0x550000,bytes(table))]
    check(image[0x415870:0x415876]==image[0x15870:0x15876],"Occupied marker branch")
    replacements.append((0x415870,bytes.fromhex("5c000255")))
    for start,end in ((0x4f7,0x511),(0x61f,0x63b)):
        off=0x428000+start
        check(image[0x420000+end]==0x24,"Changed suffix terminator")
        check(image[off:off+end-start+1]==image[off-0x400000:off-0x400000+end-start+1],"Occupied suffix")
        replacements.append((off,image[0x420000+start:0x420000+end]+b"\x24"))
    # The default escort name has a four-pixel left inset. Move only
    # its three precomputed cells one pixel left. Keep the following
    # block offsets untouched, since their shifts affect the army replay.
    raw=image[0x2f3a80:0x2f3b40]
    check(r.sha(raw)=="85ffc7488bf10317544f129e7812fe4a29248fb418f4ab2bdbf5e2f83a01bfb1",
          "Wrong escort name")
    shifted=bytearray(192)
    for i in range(32):
        row=int.from_bytes(raw[i::32],"big")
        check(row<1<<47,"Clipped default name")
        shifted[i::32]=(row*2).to_bytes(6,"big")
    replacements.append((0x2f3a80,bytes(shifted)))
    for pc,old,new in ((0x415812,"3027","305c"),
                       (0x455085,"c95308d02da57729ff00","c95208902d5c000055ea")):
        check(image[pc:pc+len(bytes.fromhex(old))]==bytes.fromhex(old),"Changed dispatch")
        replacements.append((pc,bytes.fromhex(new)))
    check(image[0x215d00:0x215dc0]==blocks("Monika.",0,3),"Changed request name")
    replacements.append((0x215d00,blocks("Monika.",-1,3)))
    # Retain the original renderer for all other names. The local copy
    # has identical short branch destinations and never enters Sarah's
    # invitation or the other punctuation handlers.
    clone=bytearray(image[0x6a26f:0x6a33b])
    check(image[0x55a26f:0x55a380]==image[0x15a26f:0x15a380] and
          clone[0x311-0x26f:0x316-0x26f]==bytes.fromhex("5c765ced00"),"Unexpected custom renderer")
    clone[0x311-0x26f:0x316-0x26f]=bytes.fromhex("4c5da3eaea")
    clone.extend(bytes.fromhex("5c000155").ljust(32,b"\0"))
    # Invitation always returns carry clear. Append a comma only on the
    # warning line. Escort goes straight to the normal completion check.
    clone.extend(bytes.fromhex("1860 ad1dd5 29ff7f c9f704 d006 a91c00 4c87a2 4c1ca3"))
    replacements.append((0x55a26f,bytes(clone)))
    return replacements


def build(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    return party.pine.join.banner.checksum(out)


def capture(root,image,pairs=camp.WALKS):
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda p:camp.trial(root,image,*p,candidate=r.sha(image)),pairs))


SHA="b3897f9a5882515213b9161474a17bb360f6c37681ec3729f73e7fefbf96d3c1"


COPIES=(0x4204f7,*(0x420000+pc for group in MARKS for pc in group))


def original_cursors(rows):
    # Each copied address must be read exactly once in order, at depth 0.
    seen=[]
    for line in rows:
        pc=int(line[5],16)
        if 0x428000<=pc<0x430000:
            check(line[1]=="852" and line[11]=="0","Wrong relocated text caller")
            seen.append(pc-0x8000)
            line[5]=f"{pc-0x8000:06X}"
    check(tuple(seen)==COPIES,"Missing or extra copied suffix")
    return rows


def verify(root,image,*,candidate=SHA,controls=None,ellen=None):
    import zlib
    from PIL import Image,ImageChops
    check(r.sha(image)==candidate and (root/"test.sfc").read_bytes()==image,"Unexpected camp trial")
    controls=controls or party.ROOT/"live"
    events=camp.literal.compile_events(r.rom_bytes())
    routes={}
    for hero,text in camp.WALKS:
        old,new=[d/hero/text for d in (controls,root)]
        result,_=camp.verify_one(root,image,hero,text,events[names.OUTCOME[hero]],candidate=candidate,five=True)
        check((old/"sha256.txt").read_text()==party.SHA,"Unrecognized name control")
        trace=(old/"trace.tsv").read_bytes()
        frames=len(trace.splitlines())
        trial=(new/"trace.tsv").read_bytes()
        if hero=="monika":
            rows=original_cursors([line.split()for line in trial.decode().splitlines()])
            trial="".join(" ".join(row)+"\n" for row in rows).encode()
        a,b=[zlib.decompress((d/"states.z").read_bytes())for d in (old,new)]
        check(len(a)==len(b)==frames*1283,"Incomplete state recording")
        if hero=="ellen" and ellen is not None:
            ellen(candidate,text,trace,trial,a,b)
        else:
            check(trace==trial,"Changed camp schedule")
            check(a==b,"Changed party, story flags, RNG or input")
        i=0 if hero!="monika" else 1 if text=="Luna" else 2
        cases={**spacing.ROWS,"420650":spacing.ROWS["4206af"],"420c47":spacing.ROWS["420bde"]}
        screens={f.stem for f in old.glob("*.png")}
        check(cases.keys()<=screens=={f.stem for f in new.glob("*.png")},"Missing comparison")
        for pc in screens:
            left,right=[d/(pc+".png") for d in (old,new)]
            if pc not in cases:
                check(left.read_bytes()==right.read_bytes(),"Unexpected changed screen "+pc)
                continue
            _,y,starts,gaps,_=cases[pc]
            width=128 if pc=="423167" else 208
            first,last=[names.line_mask(path,16,y,width)for path in (left,right)]
            split=starts[i]
            delta=5-gaps[i]
            move_left=i==0 and pc in ("4206af","420650")
            start=split if move_left else split+delta
            expected={(x-1 if move_left and x<split else x if move_left or x<split else x+delta,v)
                      for x,v in first}
            check(spacing.gap(first,split)==gaps[i] and spacing.gap(last,start)==5 and last==expected,
                  "Incorrect name row "+pc)
            diff=ImageChops.difference(*[Image.open(path).convert("RGB")for path in (left,right)])
            if delta:
                diff.paste(0,(16 if move_left else 16+min(split,split+delta)-1,y,16+split if move_left else 16+width,y+16))
            check(not diff.getbbox(),"Unexpected pixels in "+pc)
        routes[hero+"/"+text]=dict(frames=frames,lookups=result["live"],screens=len(screens))
    return dict(sha256=candidate,routes=routes,frames=sum(d["frames"]for d in routes.values()),
                screens=sum(d["screens"]for d in routes.values()))


def gallery(root,report):
    import json,os
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>Camp · the five-pixel word gap</title>
<style>body{max-width:1100px;margin:auto;padding:3vw;background:#141a26;color:#edf3f7;font:17px/1.5 system-ui}
h1,h2,a{color:#ffdb91}h1{font:clamp(38px,6vw,64px)/1.08 Georgia;margin:.35em 0}h2{padding-top:1em;border-top:1px solid #465060}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:1em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}figcaption{margin:.5em 0}
p{max-width:78ch}strong{color:#a4e4cb}</style>
<small>PRIVATE SFC TEST &nbsp; / &nbsp; SNES9X</small><h1>Five pixels around a name</h1>
<p>These are original emulator frames. Compare the letters immediately before and after the name. The right column uses a five-pixel word gap. Punctuation stays attached.</p>
<p>Six controller routes passed with identical input, party data, event timing and random cursor. The <a href="widths/index.html">16 assisted names</a> test every position within a tile. <a href="results.json">Controller results</a></p>''']
    if "transitions" in report:
        page[0]=page[0].replace("Six controller routes passed with identical input, party data, event timing and random cursor.",
                              "All six routes agreed on input and the battle random cursor. Ellen’s two short timing changes are recorded in the main review.")
    for pc,(title,_,_,gaps,fmt) in spacing.ROWS.items():
        page.append(f'<h2>{title}</h2>')
        for i,(hero,text,name) in enumerate(spacing.SAMPLES):
            page.append(f'<h3>{fmt.format(name)} · {"default" if not i else "edited"}</h3><section>')
            for d,label in ((party.ROOT/"live",f"Before · {gaps[i]} pixels"),(root,"After · 5 pixels")):
                path=os.path.relpath(d/hero/text/(pc+".png"),root)
                page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" loading="lazy" alt="{title}, {name}, {label}"></a></figure>')
            page.append("</section>")
    (root/"index.html").write_text("".join(page)+"</html>")


if __name__=="__main__":
    import argparse
    from pathlib import Path
    from . import camp_widths
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    image=build((party.ROOT/"test.sfc").read_bytes())
    if args.capture:
        capture(root,image)
        camp_widths.capture(root/"widths",image,candidate=SHA)
    report=verify(root,image)
    camp_widths.write(root/"widths",image,candidate=SHA,controls=root)
    gallery(root,report)
    print(report)
