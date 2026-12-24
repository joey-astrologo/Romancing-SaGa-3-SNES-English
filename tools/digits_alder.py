"""Fixed ten-pixel HP digits for the field menu's right-hand status panel."""
import struct

from . import digits_spruce as ages, direct_panel as switch, name_entry, regression as r
from . import creation_lower as lower, spell_menu, status_panel as panel
from .remaster import check

REPLACEMENTS={
    lower.TIMING:"6761093de5d907ec1763bd1bf887714e828f1fd20314fd193377d1e92f656816",
    switch.CODE:"de6cf5a3771defa82f14e7d89dbbda475981d134b8fa20dfe74f8d5affb8b397",
    panel.CODE:"3a185b15993c00e6dc44599fb11469fb2a89a629a8860b805349f365b6fa1923",
    panel.LAYOUT:"30f8add9b0682fde92e725f39ce75eaf28667dfdc0c76cc8bd91ded5ee2c2279",
}
LENGTHS={lower.TIMING:16,switch.CODE:1260,panel.CODE:279,panel.LAYOUT:113}
EXTENSION=bytes.fromhex("17 02 02 24 02 24 02 13 06 03 24 02 18 02 1C 02 FF")
POINTERS=0x0CE9BC
LOW,HIGH=0x2F3C3F,0x3D61C0


def glyph(image,n):
    pts=ages.glyph(image,n)
    width=max(x for x,y in pts)+1
    check(width<=8,"Wide HP digit")
    return {(x+(8-width)//2,y) for x,y in pts}


def masks(image):
    check(r.sha(image[ages.DIGITS:ages.DIGITS+640])=="d7ad8394ed50de78b738209650944fcd71b7891edf6665cb22a08b77cfcd4644",
          "Changed HP digit source")
    def rows(n):
        ink=glyph(image,n)
        return bytes(sum(128>>x for x in range(8) if (x,y) in ink) for y in range(3,13))
    data=bytes(10)+b"".join(rows(n) for n in range(10))
    pointers=b"".join((0xc00000+(LOW+10*i if i<6 else HIGH+10*(i-6))).to_bytes(3,"little") for i in range(11))
    return [(POINTERS,pointers),(LOW,data[:60]),(HIGH,data[60:])]


def edits(image):
    spans={}
    for pos,n in LENGTHS.items():
        raw=image[pos:pos+n]
        check(r.sha(raw)==REPLACEMENTS[pos],f"Changed HP panel at {pos:06X}")
        spans[pos]=bytearray(raw)
    # The stack discriminator relies on the field return in C5 and the
    # creation return in E3. Check both callers and the map consumer.
    check(r.sha(image[0x52e45:0x52e80])=="aae1411230acc7038fd4290cfd1352d753e0675cd8c10171961a8202670257bc"
          and r.sha(image[0x23fa00:0x23fa3b])=="d9a884f9e2d09568f8bdf2ed4fb266d5321e74182c5e522721c6bf17ea89453e",
          "Changed HP dispatcher")
    check(r.sha(image[0x5d84e:0x5d94e])=="804552df1500146bfaefdac03955b59131d9e853ad451605bd243debf352ceba",
          "Changed map writer")
    for i in [10*i for i in range(28)]+[280,284,288]:
        n=struct.unpack_from("<H",image,panel.TABLE+i+2)[0]
        check(0<n<=(192 if i<280 else 32),"Title or sex overlaps HP")
    code=name_entry.assemble("digits_alder")
    check(len(code)==273 and code[:4]==bytes.fromhex("22 b0 9c fd"),"Unexpected HP expansion")
    # Keep the horizontal-counter sample stable on the shared profile path.
    spans[lower.TIMING]=struct.pack("<8H",*(v-4 for v in lower.DELAYS))
    spans[switch.CODE][0xce:0xd1]=bytes.fromhex("20 4a f8")
    spans[switch.CODE][0x3de:0x422]=code[:68]
    spans[panel.CODE][0xe9:0xed]=bytes.fromhex("22 3e f8 e3")
    spans[panel.LAYOUT][-1]=EXTENSION[0]
    extra=[(0x3D77C1,EXTENSION[1:]),(0x2A4BBB,code[68:137]),(0x2296BE,code[137:205]),
           (0x39AFB9,code[205:]),*masks(image)]
    for pos,data in extra:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied HP storage at {pos:06X}")
    return sorted([*extra,*[(pos,bytes(data)) for pos,data in spans.items()]])


def apply(image):
    cart=bytearray(image)
    for pos,data in edits(image):
        cart[pos:pos+len(data)]=data
    total=sum(cart)&65535
    struct.pack_into("<HH",cart,0xffdc,total^65535,total)
    return bytes(cart)


def replay(root,base,image):
    for name,cart in (("trial",image),("control",base)):
        spell_menu.capture(root/name,cart,script="digits_alder.lua",last=14150)


BOX=(304,94,352,126)
HP=(75,85,77,75,170,65,75)
BIRCH=("6a2f634770301dee6b22169df8a98ef457f16081648e3412aa6883f931826530",
       "e545169db1ef616412622dbe5a34a5b481076716d1639bfb8f8453b1bfbc14ae")


def layout(image,hp):
    """Tile-space ink, with two blank pixels between full-width digits."""
    check(isinstance(hp,int) and 0<=hp<=999,"HP outside three digits")
    return {(x+10*i,y) for i,n in enumerate(f"{hp:3d}") if n!=" " for x,y in glyph(image,int(n))}


def tiles(image,hp):
    data=bytearray(128)
    for x,y in layout(image,hp):
        data[(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)] |= 128>>(x%8)
    return bytes(data)


def ink(shot):
    check(shot.size==(512,448),"Expected 512 by 448 status screen")
    area=shot.crop(BOX).convert("RGB")
    return {(x,y) for y in range(32) for x in range(48) if area.getpixel((x,y))==(8,8,8)}


def expected(image,hp):
    return {(x+16,2*y+j) for x,y in layout(image,hp) for j in (0,1)}


def check_hp(before,after,*,image=None,hp=None):
    """Identify the original HP by its actual glyphs and check exact pixels."""
    if image is None:
        image=r.rom_bytes()
    left,right=ink(before),ink(after)
    native={frozenset((x+offset,2*y+j) for x,y in ages.glyph(image,n)for j in (0,1)):str(n)
            for n,offset in enumerate((3,5,3,3,3,3,3,4,3,3))}
    native[frozenset()]=" "
    text="".join(native.get(frozenset((x-k,y)for x,y in left if k<=x<k+16),"?")for k in (0,16,32))
    check(text.strip().isdecimal() and text==f"{int(text):3d}","Incorrect native HP")
    value=int(text)
    check(hp is None or value==hp,"Unexpected original HP")
    check(right==expected(image,value),"Incorrect compact HP")
    if value==170:
        check((ages.specimen(left),ages.specimen(right))==BIRCH,"Changed Birch spacing")
    a,b=(s.crop(BOX).convert("RGB") for s in (before,after))
    marked=left|right
    check(all(a.getpixel((x,y))==b.getpixel((x,y))
              for x in range(48) for y in range(32) if (x,y) not in marked),"Changed HP background")
    return value


def control(parent,trial):
    from . import relocation
    changes=[(p,parent[1][p:p+len(data)]) for p,data in edits(parent[1])]
    limit=int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    base=relocation.apply(trial[1],changes,limit)[0]
    check(apply(base)==trial[1],"Missing compact HP on combined cartridge")
    return base


def _records(folder,cart,*,direct,compact):
    from . import panel_check
    check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong HP replay")
    check((folder/"panel.tsv").read_text().splitlines()==panel_check.trace(direct),"Changed switch timing")
    expected_rows=["724 number 0000 004B 000F"]
    for i,hp in enumerate(HP):
        first=13440+90*i
        if direct and i:
            expected_rows.append(f"{first+1} number {128*(i%6):04X} {hp:04X} 000F")
        else:
            data=EXTENSION if compact else b"\xff"
            frame=first+(5 if i else 7)
            expected_rows.extend(f"{frame} read {0xfd77c0+n:06X} {value:02X}" for n,value in enumerate(data))
            expected_rows.append(f"{frame} overlay 1000 0C00 "+("00D6" if compact else "00BC"))
    check((folder/"hp.tsv").read_text().splitlines()==expected_rows,"HP map reader or transfer changed")
    check(r.read_trace(folder)[-1]==(14150,"done","0"),"Incomplete HP replay")


def _labels(folder,index,title,sex,hp,direct,compact,cart):
    from . import latin,batch
    header=panel.expected_header(title,sex)
    check(header[384:512]==bytes(128) and header[576:]==bytes(64),"Occupied HP header")
    if direct and index:
        # E3:F50F is sampled before the HP routine runs.
        name=f"header{index+1}.bin"
        payload=header
    else:
        if compact:
            header=header[:384]+tiles(cart,hp)+header[512:]
        name=f"english{index+1}.bin"
        payload=header+b"".join(panel.tiles(t,n) for _,_,n,t in panel.FIELDS)
    check((folder/name).read_bytes()==payload,f"Changed status buffer {name}")
    key=str(13500+90*index)
    shot=panel.screenshot(folder,key)
    areas=[]
    for x,y,w,text in (*panel.FIELDS,(17,2,8,title),(29,2,2,panel.SEX[sex])):
        left,top=16*x,16*y-2
        actual={(i,j)for i in range(16*w)for j in range(32)if shot.getpixel((left+i,top+j))==(8,8,8)}
        wanted={(i-1,j*2+d) for i,j in latin.compose(text,batch.FONT)[0] for d in (0,1)}
        check(actual==wanted,f"Wrong status label {text} in {key}")
        areas.append((left,top,left+16*w,top+32))
    data=(folder/(key+".bin")).read_bytes()
    check(len(data)==1024 and struct.unpack_from("<H",data,128*(index%6)+0x16)[0]==hp,"Changed actor HP")
    if compact:
        check(ink(shot)==expected(cart,hp),"Wrong settled compact HP")
        check((folder/(key+"-tiles.bin")).read_bytes()==tiles(cart,hp),"Changed HP tiles in VRAM")
        _map((folder/(key+"-map.bin")).read_bytes())
    return shot,areas[:-2]


def _map(raw):
    check(len(raw)==384,"Wrong map length")
    for offset in (0,1):
        check(struct.unpack_from("<HH",raw,46+64*offset)==(0x2224+2*offset,)*2,"Title points into HP")
        check(struct.unpack_from("<HHH",raw,294+64*offset)==tuple(x+2*offset for x in (0x2224,0x2218,0x221C)),
              "Wrong HP tilemap")


def _transition(folder,index,previous,current,regions):
    first=13440+90*index
    header=(272,30,496,62)
    settled=[False,False]
    for tick in range(first,first+17):
        shot=panel.screenshot(folder,str(tick))
        for n,box in enumerate((header,BOX)):
            row,old,new=(s.crop(box).tobytes()for s in (shot,previous,current))
            check(row==new or (row==old and not settled[n]),f"Partial status redraw at {tick}")
            settled[n]|=row==new
        for box in regions:
            check(shot.crop(box).tobytes()==current.crop(box).tobytes(),f"Label flash at {tick}")
        _map((folder/f"{tick}-map.bin").read_bytes())
        source=first+60 if tick>=first+3 else first-30
        check((folder/f"{tick}-tiles.bin").read_bytes()==(folder/f"{source}-tiles.bin").read_bytes(),
              f"Partial HP upload at {tick}")
    check(all(settled),"Incomplete HP switch")


def _compare(root,base,image,*,original):
    from PIL import ImageChops
    from . import field_check,panel_check
    old,new=root/"control",root/"trial"
    _records(old,base,direct=original,compact=not original)
    _records(new,image,direct=True,compact=True)
    for name in ("trace.tsv","745-post.bin","14140-post.bin"):
        check((old/name).read_bytes()==(new/name).read_bytes(),"Changed gameplay or post-menu VRAM in "+name)
    names=panel.titles(image)
    for i,(_,title,sex) in enumerate(panel_check.ACTORS):
        hp=HP[i]
        key=str(13500+i*90)
        a,_=_labels(old,i,names[title],sex,hp,original,not original,base)
        b,areas=_labels(new,i,names[title],sex,hp,True,True,image)
        if original:
            check_hp(a,b,image=image,hp=hp)
            check((old/(key+".bin")).read_bytes()==(new/(key+".bin")).read_bytes(),"Party bytes changed")
            diff=ImageChops.difference(a,b)
            diff.paste(0,BOX)
            for row in range(6):
                top=30+64*row
                diff.paste(0,(32,top,112,top+68))
            check(diff.getbbox() is None,"Changed neighbor at "+key)
            left=bytearray((old/(key+"-map.bin")).read_bytes())
            right=(new/(key+"-map.bin")).read_bytes()
            for at,size in ((46,4),(110,4),(294,6),(358,6)):
                left[at:at+size]=right[at:at+size]
            check(left==right,"Changed neighboring tiles")
        else:
            panel_check.compare_party(old,new,key)
            for part in ("map","tiles"):
                file=f"{key}-{part}.bin"
                check((old/file).read_bytes()==(new/file).read_bytes(),"Wrong switch VRAM in "+file)
        if i:
            _transition(new,i,previous,b,areas)
        previous=b
    for screen in panel_check.compare_party(old,new,"14140"):
        field_check.lettering(screen,352,350,"Sinon Woodlands",1,10)
        field_check.lettering(screen,288,46,"Equipment",2,4)
    return dict(members=6,switches=6,frames=102,panels=7,wrap=True,native_title_frames=0,
                hp=list(HP),pitch=10,upload_offset=3,compact_map_reads=17)


def verify(root,base,image):
    check(apply(base)==image,"Unrelated changes in HP comparison")
    return _compare(root,base,image,original=True)


class Switch:
    """The same compact field, with native redraw versus direct switch."""
    replay=staticmethod(replay)

    @staticmethod
    def verify(root,base,image):
        call=switch.CALL
        check(base[call:call+3]==bytes.fromhex("20 45 2e") and image[call:call+3]==bytes.fromhex("20 70 2e"),
              "Wrong actor switch comparison")
        check(base[:0xffdc]==image[:0xffdc] and base[0xffe0:call]==image[0xffe0:call]
              and base[call+3:]==image[call+3:],"Unexpected switch control changes")
        return _compare(root,base,image,original=False)


def fixture(image):
    """Temporary reset vector for an exhaustive CPU test of the HP renderer."""
    cart=bytearray(image)
    code=name_entry.assemble("digits_alder_fixture")
    check(len(code)==58 and code[46:51]==bytes.fromhex("22 bb 4b ea ea"),"Changed fixture stop address")
    cart[0x8000:0x8000+len(code)]=code
    cart[0xfffc:0xfffe]=bytes.fromhex("00 80")
    checksum=sum(cart)&65535
    struct.pack_into("<HH",cart,0xffdc,checksum^65535,checksum)
    return bytes(cart)


def range_test(root,image):
    spell_menu.capture(root,fixture(image),script="digits_alder_fixture.lua",last=250)
    return verify_range(root,image)


def verify_range(root,image):
    check((root/"sha256.txt").read_text().strip()==r.sha(fixture(image)),"Changed HP fixture")
    records=(root/"tiles.bin").read_bytes()
    check(len(records)==128*1001,"Incomplete numeric renderer test")
    for n in range(1001):
        check(records[n*128:n*128+128]==tiles(image,min(n,999)),f"CPU HP mismatch for {n}")
    return dict(values=1000,overflow=1)


def gallery(root,target):
    """Standalone paired menu screenshots and a magnified HP strip."""
    import base64
    from . import panel_check
    sections=[]
    links=[]
    for i in (4,0,1,2,3,5):
        actor=panel_check.ACTORS[i][0]
        number=HP[i]
        frame=13500+i*90
        links.append(f'<a href="#{actor}">{actor} · {number}</a>')
        sections.append(f'<section id="{actor}"><h2>{actor} · {number} HP <small>Frame {frame}</small></h2><div class="pair">')
        for side,caption in (("control","Original · 16 px"),("trial","Compact · 10 px")):
            data=base64.b64encode((root/side/f"{frame}.png").read_bytes()).decode()
            img=f'<img src="data:image/png;base64,{data}" alt="{actor} with {number} HP, {caption}">'
            sections.append(f'<figure class="{side}"><figcaption>{caption}</figcaption>'
                            f'<div class="crop" aria-hidden="true">{img}<i></i></div>{img}</figure>')
        sections.append('</div></section>')
    sha=(root/"trial/sha256.txt").read_text().strip()
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Alder · Equipment HP</title>
<style>
body{font:16px/1.5 system-ui;background:#f5f4ed;color:#16313b;max-width:1056px;margin:auto;padding:20px}
header{background:#183c42;color:#fffcf1;padding:24px;border-radius:12px}
h1,h2{font:34px/1.2 Georgia,serif;margin:6px 0}h2{font-size:25px;margin-top:30px}
strong{font:600 13px monospace;color:#efce7f;letter-spacing:.1em}
small{font:13px monospace;color:#335f66;white-space:nowrap}
p{max-width:80ch;margin-bottom:0}
nav,.pair{display:flex;gap:12px;flex-wrap:wrap}
nav{align-items:center;padding-top:16px}a{color:#00655c;text-underline-offset:4px}
label{font-weight:600;display:block;margin-top:16px}input{accent-color:#147568}
figure{margin:0;flex:1 1 340px}figcaption{font-weight:600;padding:8px 0}
img{display:block;width:100%;image-rendering:pixelated}
.crop{position:relative;overflow:hidden;aspect-ratio:128/40;margin-bottom:8px}
.crop img{width:400%;position:absolute;left:-206.25%;top:-225%}
#grid:checked~main i{display:flex}
i{display:none;position:absolute;top:10%;height:80%;border:1px solid #007960;box-sizing:border-box}
i::before,i::after{content:"";width:33.33%;border-right:1px dashed #007960}
.control i{left:31.25%;width:37.5%}.trial i{left:42.96875%;width:23.4375%}
footer{margin-top:30px;border-top:1px solid #abbcb4;padding:12px 0;overflow-wrap:anywhere}
</style><header><strong>ROMANCING SAGA 3 · ALDER · F02</strong><h1>HP in the equipment panel</h1>
<p>Compare the number between HP and LP on the right. The upper crop magnifies the same screenshot four times.
The original numeral shapes and the party list on the left are unchanged.</p></header>
<nav>"""+"".join(links)+"""</nav>
<input type="checkbox" id="grid"><label for="grid" style="display:inline-block">Show digit cells</label>
<main>"""+"".join(sections)+f"""</main><footer>Mesen · 512 × 448 pixels · Trial SHA-256 <code>{sha}</code></footer></html>""")


def timing(root,base,image):
    """Run the isolated Spruce comparison sequentially, including downstream RNG."""
    from . import creation_labels as prompt, creation_profile, player_check
    root.mkdir(parents=True)
    for i,key in enumerate((*prompt.ROUTES,"wide")):
        for label,cart in (("original",base),("profiles",image)):
            ages.capture(root/label/key,cart,i)
        if i<8:
            creation_profile.seed(root/"profiles"/key,image,i)
    player_check.battle(root/"abc",image,field=True)
    prompt.snes9x(root,base,image)
    return verify_timing(root/"original",root/"profiles",root,root/"profiles",base,image)


def verify_timing(reference,profiles,core,seeds,base,image):
    """Check setup, clock samples, the first encounter and later field events."""
    import json
    from . import creation_cedar, creation_labels as prompt, creation_profile, player_check
    delta=0
    for i,key in enumerate((*prompt.ROUTES,"wide")):
        old,new=reference/key,profiles/key
        for folder,cart in ((old,base),(new,image)):
            check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Wrong creation trial")
        if key=="wide":
            creation_cedar.verify_wide(old,new,ages.check_wide)
            continue
        a,b=r.read_trace(old),r.read_trace(new)
        check(len(a)==len(b) and b[-1]==(850,"done","850"),"Incomplete setup")
        for before,after in zip(a,b):
            if before==after:
                continue
            frame,tag,value=before
            check((frame,tag) in ((727,"clock"),(728,"clock")) and before[:2]==after[:2]
                  and value.split()[0]==after[2].split()[0],"Different scene or event")
            delta=max(delta,abs(int(value.split()[1])-int(after[2].split()[1])))
        check(delta<=22,"Confirmation delay changed")
        for name in ("profile.bin","profile.png","buffer.bin"):
            check((old/name).read_bytes()==(new/name).read_bytes(),"Changed setup "+name)
        if i<8:
            record=json.loads((seeds/key/"snes9x.json").read_text())
            check(record["sha256"]==r.sha(image) and record["state"]=={
                "850":{"hero":prompt.ACTORS[i],"seed":creation_profile.SEEDS[i]}},"Changed Snes9x seed")
            check([v for _,k,v in b if k=="seed"]==["4F"],"Changed Mesen seed")
        else:
            from PIL import ImageChops
            from . import creation_grove
            for name in ("no","roster"):
                check((old/(name+".bin")).read_bytes()==(new/(name+".bin")).read_bytes(),"Changed decline "+name)
                before,after=(panel.screenshot(folder,name) for folder in (old,new))
                diff=ImageChops.difference(before,after)
                creation_grove.check_pose(before,after,diff,prompt.ACTORS[i],name)
                check(diff.getbbox() is None,"Changed decline "+name)
    check((core/"before/tavern.png").read_bytes()==(core/"after/tavern.png").read_bytes(),"Changed ride")
    for name in ("before","after"):
        check((core/name/"khalid.txt").read_text().strip()=="9559 84E 250 712 39 FC2418 24B3 1",
              "Khalid exit changed")
    battle=player_check.verify_battle(core/"abc",image,field=True,english_headers=True,proportional=True)
    return dict(heroes=8,seeds=8,clock_delta=delta,decline=True,wide=True,exit=9559,battle=battle)
