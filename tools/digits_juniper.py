"""Ten-pixel Equipment MP using Rowan's existing renderer and menu tiles."""
import struct
from . import digits_rowan as wp, juniper_columns, regression as r, rowan_crowns
from . import name_entry, spell_menu, status_panel as panel, direct_panel as switch
from .remaster import check

hp,lp=wp.hp,wp.lp
CODE=juniper_columns.CODE
LENGTHS={**lp.LENGTHS,0x2158c4:58,0x23fce1:26,0x12ffde:34,0x3d9dc8:40,0x3d77c1:16}
REPLACEMENTS={
    0x2158c4:"1ea77bd8052b89e90a4b3143bcbaa9bc2d8b9a0c8fe4d1910e1b98b4b28b5909",
    0x23fce1:"b34dbb34b366cc68c0688cf2217f08ce4b5264dee776c885585eca789a7a2d1f",
    0x12ffde:"d464b34779beb5783027b4a6ac44ef10339aff225258cbc1b02256c86700536b",
    panel.SHIM:"c22a068a97654c55115aade906a39ff72b46fdef9b640b9c01a2921520ee22e2",
    switch.CODE:"8146f0c328b54f99ace7cbb8ee1ee91d2bc9df0b2c489f240aab42c8bea0985d",
    panel.CODE:"c80a7ac70e5878ae12ffc3059bb11dd0578fb0e5ee8e0399dbbfa72599937487",
    panel.DATA:"d3f841666bf34c99a016f97744027ec2d55a289783e8283402477734a575b88e",
    panel.LAYOUT:"ee952d4e8183ba1541114464fd286537d494752bdb44616245c1b2adbce3f3b9",
    0x3d9dc8:"d4bb1f62bc30cab6f61fbd89d364227c403785d2b681745f8ea64342cc2a22ee",
    0x3d77c1:"fb529c0cfe9df5712d234670afb671b6302a5a8af49cce608d0567c1a196e4f4",
}
EXTENSION=bytes.fromhex("17 02 02 00 00 00 00 13 06 03 00 00 18 02 1C 02 FF")
BOXES=((336,158,384,190),(400,158,448,190))
MP=((0,0),(0,0),(0,0),(6,6),(0,0),(0,0),(0,0))
ASSISTED=wp.ASSISTED


def edits(image):
    check(rowan_crowns.active(image),"Expected WP and MP")
    wp.rowan_hp.verify(image)
    # E1:58F8 returns to our scheduler instead of tail-calling HP.
    # The only caller entering this WP path must be the field renderer.
    check(image.count(bytes.fromhex("22 c1 5d e1"))==1 and
          bytes.fromhex("5c c1 5d e1") not in image,"Changed WP caller")
    spans={}
    for pos,size in LENGTHS.items():
        source=image[pos:pos+size]
        check(r.sha(source)==REPLACEMENTS[pos],f"Wrong MP span at {pos:06x}")
        spans[pos]=bytearray(source)
    for p,n,digest in (
            (0x215dc1,62,"62716e4f2c278c518e7f4bdf60ccf95f5c3c28c561f410e9c4f5edfd0ca9a46d"),
            (0x3d77d2,42,"a0857e412615000d19beb20c58a4f40bdd72842dc9b47f7362ed0315fa33e42d"),
            (0x0ce9de,22,"9d5c59f014c51be97d6e5e35fb5767dec169574473b42a6170356cd1fa3eb93a"),
            (0x5d688,80,"0fcd2b37aaf96d1a4788c55f4ef803535122e3f748be1c39d6abe4c9626ab4eb"),
            (0x5d818,310,"449040b7526929fc9375dd30c27d79cdca702792e7a0569230fabd8f156160c5"),
            (panel.TABLE,292,"7aaeafd8b663a32bf571b16dd1053db8bddf825a325592591428cec15b6624c3"),
            (0x39afb9,68,"41beb911f3ce89d7a4b3cf148e44b567d38f2c957bde54e34ec28bd9a90fe918")):
        check(r.sha(image[p:p+n])==digest,"Changed MP dependency")
    for p,data in hp.masks(image):
        check(image[p:p+len(data)]==data,"Unexpected MP numeral source")

    # The profile reads eleven cells directly. Keep that prefix untouched.
    # Skip both blanks on upload. The WP and MP abbreviations need only
    # the first of their two original cells, freeing space for the helper.
    data=spans[panel.DATA]
    cells=[data[i:i+32] for i in range(0,992,32)]
    blanks={i for i,cell in enumerate(cells) if not any(cell)}
    check(blanks=={7,10,12,14},"Changed equipment blanks")
    order=[i for i in range(31) if i not in blanks]
    layout=spans[panel.LAYOUT]
    k=0
    for x,y,width,_ in panel.FIELDS:
        check(layout[k:k+3]==bytes((x,y,width)),"Wrong equipment map")
        k+=3
        for _ in range(width):
            tile=struct.unpack_from("<H",layout,k)[0]
            index=(tile-0x248)//4+(tile>=0x270)
            check(index<31 and tile>=0x248 and tile%4==0,"Bad equipment tile")
            struct.pack_into("<H",layout,k,0 if index in blanks else 0x254+4*order.index(index))
            k+=2
    check(k==112 and layout[k]==EXTENSION[0],"Unexpected title extension")
    spans[0x3d77c1][:]=EXTENSION[1:]
    code=name_entry.assemble("digits_juniper")
    check(len(code)==359 and image[CODE:CODE+320]==bytes([255])*320,"Occupied MP code")
    data[352:928]=b"".join(cells[i] for i in order if i>=11)
    data[928:992]=code[320:].ljust(64,b"\x00")
    data[992:996]=bytes.fromhex("22 08 d1 c1")
    spans[panel.CODE][0xed:0x102]=bytes.fromhex("a2 40 05 a9 00 07 85 14 a9 e0 00 85 12 a9 90 72 85 75 20 30 76")
    spans[panel.SHIM][30:39]=bytes.fromhex("22 a8 d1 c1 ea ea ea ea ea")
    # Skip the native MP writer in direct field switches only.
    spans[switch.CODE][0x3f5:0x3f7]=bytes.fromhex("40 05")
    spans[switch.CODE][0x409:0x40b]=bytes.fromhex("e5 f5")
    spans[0x2158c4][-4:]=bytes.fromhex("6b ea ea ea")
    spans[0x23fce1][-8:]=bytes.fromhex("5c 48 d1 c1 ea ea ea ea")
    for pos,start in ((0x3d9dc8,3),(0x12ffde,3),(0x12ffde,26)):
        check(spans[pos][start:start+4]==bytes.fromhex("24 22 26 22"),"Wrong prior numeric blank")
        spans[pos][start:start+4]=bytes.fromhex("00 20 00 20")
    check(all(len(block)==LENGTHS[p] for p,block in spans.items()),"Resized MP spans")
    spans[CODE]=code[:320]
    return sorted((p,bytes(block)) for p,block in spans.items())


def apply(image):
    return wp._patch(image,edits(image))


def control(parent,trial):
    image=parent[1]
    chunks=[(p,image[p:p+len(block)]) for p,block in edits(image)]
    old=wp._patch(trial[1],chunks)
    check(apply(old)==trial[1],"Wrong MP comparison")
    return old


def packet(life,weapon,magic):
    """Actual number queue while the first destination still holds FF."""
    data=bytearray()
    def add(dest,tiles,palette=0):
        data.extend(struct.pack("<HB",dest,len(tiles)))
        for tile in tiles:
            attr=0x2000+palette*1024
            data.extend(struct.pack("<HH",attr+tile,attr+tile+(2 if tile else 0)))
    add(0x48ff,[0,0x218,0x21c])
    add(0x48d9,[0x228,0x22c],lp._palette(life))
    add(0x48dc,[0x230,0x234])
    add(0x4915,[0,0x238,0x23c],wp._palette(weapon))
    add(0x4919,[0x240,0x244,0])
    add(0x4955,[0,0x248,0x24c],wp._palette(magic))
    add(0x4959,[0x250,0x224,0])
    return bytes(data)+b"\xff\x00"


def range_test(root,image):
    spell_menu.capture(root,lp.fixture(image),script="digits_juniper_range.lua",last=250)
    return verify_range(root,image)


def verify_range(root,image):
    check((root/"sha256.txt").read_text().strip()==r.sha(lp.fixture(image)),"Wrong MP bench")
    records=(root/"tiles.bin").read_bytes()
    check(len(records)==995*256,"Incomplete MP test")
    for n in range(256):
        pair=(n,255-n)
        life=tuple(min(99,v&127) for v in pair)
        wanted=(hp.tiles(image,n)+lp.tiles(image,life)+wp.tiles(image,pair[::-1])+
                wp.tiles(image,pair)+packet(pair,pair[::-1],pair))
        check(records[995*n:995*n+995]==wanted,f"MP range mismatch at {pair}")
    return dict(pairs=256,values=256)


def capture(folder,image,*,assisted=False):
    name="digits_juniper_assisted.lua" if assisted else "digits_juniper.lua"
    spell_menu.capture(folder,image,script=name,last=14150)


def replay(root,base,image):
    for name,cart in (("trial",image),("control",base)):
        capture(root/name,cart)
        capture(root/"assisted"/name,cart,assisted=True)


def labels():
    """Compact only ink-bearing cells. Preserve the first occurrence order."""
    pieces=[]
    for x,y,n,text in panel.FIELDS:
        if text in rowan_crowns.OLD:
            text=rowan_crowns.WORDS[rowan_crowns.OLD.index(text)]
        field=panel.tiles(text,n)
        for i in range(n):
            cell=field[i*64:i*64+64]
            if any(cell) and cell not in pieces:
                pieces.append(cell)
    check(len(pieces)==27,"Changed MP label area")
    return b"".join(pieces)


def _panel(image,title,sex,health,weapon,magic):
    head=panel.expected_header(title,sex)
    check(head[384:512]==bytes(128) and head[576:]==bytes(64),"Title or sex overlaps a number")
    m=wp.tiles(image,magic)
    return (head[:384]+hp.tiles(image,health)+head[512:576]+m[192:]+lp.tiles(image,(10,10))+
            wp.tiles(image,weapon)+m[:192]+labels())


def _pixels(before,after,image,values):
    from PIL import ImageChops
    check(before.size==after.size==(512,448),"Wrong MP resolution")
    diff=ImageChops.difference(before,after)
    for j,(n,box) in enumerate(zip(values,BOXES)):
        color=lp.COLORS[0 if j else wp._palette(values)]
        union=set()
        left,right=before.crop(box),after.crop(box)
        for crop,compact in ((left,False),(right,True)):
            expected={(x,2*y+dy)for x,y in wp.layout(image,n,bool(j),compact=compact) for dy in (0,1)}
            actual={(x,y)for x in range(48)for y in range(32) if crop.getpixel((x,y)) in lp.COLORS}
            check(actual==expected and all(crop.getpixel(p)==color for p in actual),"Wrong MP ink or palette")
            union.update(actual)
        check(all(left.getpixel((x,y))==right.getpixel((x,y))
                  for x in range(48)for y in range(32) if (x,y) not in union),"Wrong MP background")
        diff.paste(0,box)
    for i in range(6):
        y=30+64*i
        diff.paste(0,(32,y,112,y+68))
    check(diff.getbbox() is None,f"MP changed adjacent pixels at {diff.getbbox()}")


def prior_panel(base,image,actor):
    """The subsequent Skills or Spells draw inherits 1,280 bytes after the header."""
    from . import menu_residue
    weapon,magic={"Khalid":((26,26),(0,0)),"Thomas":((11,11),(6,6))}[actor]
    _,old=menu_residue.hazel_to_rowan(base,base,actor)
    new=lp.tiles(image,(10,10))+wp.tiles(image,weapon)+wp.tiles(image,magic)[:192]+labels()
    return old,new[:1280]


def _records(folder,cart,*,direct):
    from . import panel_check
    check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong MP replay")
    check((folder/"panel.tsv").read_text().splitlines()==panel_check.trace(direct),"Changed MP timing")
    expected=["724 number 0000 004B 000F"]
    for i in range(1 if direct else 7):
        tick=13440+i*90+(7 if not i else 5)
        expected.extend(f"{tick} read {0xfd77c0+n:06X} {v:02X}" for n,v in enumerate(EXTENSION))
        expected.append(f"{tick} overlay 1000 0C00 013E")
    check((folder/"hp.tsv").read_text().splitlines()==expected,"Changed MP map or profile dispatch")
    check(r.read_trace(folder)[-1]==(14150,"done","0"),"Incomplete MP replay")


def _mapped(raw,pos,tiles,palette=0):
    for half in (0,1):
        wanted=tuple(0x2000+palette*1024+tile+(2*half if tile else 0) for tile in tiles)
        check(struct.unpack_from(f"<{len(tiles)}H",raw,pos+64*half)==wanted,"Wrong MP map or palette")


def _map(raw,points,weapon,magic):
    check(len(raw)==384 and len(points)==256,"Changed MP map size")
    _mapped(raw,34,(0x200,0x204,0x208,0x20c,0x210,0x214,0,0))
    _mapped(raw,52,(0x270,0x274,0,0x220,0))
    _mapped(raw,162,(0x254,0x258,0x25c,0x260))
    _mapped(raw,176,(0x264,0x268,0x26c,0))
    _mapped(raw,294,(0,0x218,0x21c))
    lp._lp_map(raw,(10,10),True)
    for offset,pair in ((0,weapon),(128,magic)):
        _mapped(points,offset+36,(0,0x27c if offset else 0x278,0))
        _mapped(points,offset+42,(0,0x248,0x24c) if offset else (0,0x238,0x23c),wp._palette(pair))
        _mapped(points,offset+48,(0x2e,))
        _mapped(points,offset+50,(0x250,0x224,0) if offset else (0x240,0x244,0))


def _transition(folder,index,previous,current):
    first=13440+90*index
    regions=[(x*16,y*16-2,(x+w)*16,y*16+30) for x,y,w,text in panel.FIELDS if text!="Spell"]
    zones=((272,30,496,62),(272,94,480,126),(336,126,448,158),(336,158,448,190),wp.CROWN_BOX)
    settled=[False]*len(zones)
    for tick in range(first,first+17):
        screen=panel.screenshot(folder,str(tick))
        for n,box in enumerate(zones):
            row,old,new=(s.crop(box).tobytes()for s in (screen,previous,current))
            check(row==new or (not settled[n] and row==old),f"Partial MP switch at {tick}")
            settled[n]|=row==new
        for box in regions:
            check(screen.crop(box).tobytes()==current.crop(box).tobytes(),f"Changed MP neighbor at {tick}")
    check(all(settled),"Unfinished MP switch")


def _verify(root,base,image,values,*,fallback=False):
    from . import panel_check,field_check
    left,right=root/"control",root/"trial"
    if fallback:
        _records(left,base,direct=False)
    else:
        wp._records(left,base,direct=True)
    _records(right,image,direct=True)
    for name in ("trace.tsv","745-post.bin","14140-post.bin"):
        check((left/name).read_bytes()==(right/name).read_bytes(),"Changed MP route "+name)
    titles=panel.titles(image)
    stats=labels()
    for i,(_,title,sex) in enumerate(panel_check.ACTORS):
        first=13440+90*i
        key=str(first+60)
        party=lp._party(left,right,key,fallback_switches=i if fallback else 0)
        offset=128*(i%6)
        check(party[offset+22:offset+30]==struct.pack("<H6B",hp.HP[i],10,10,*wp.TECH[i],*values[i]),
              "Wrong MP actor or points")
        before,after=[panel.screenshot(folder,key) for folder in (left,right)]
        expected=rowan_crowns.study.ROWS["short"][1] if values==ASSISTED and i in (2,5) else wp.ABBREVIATED[0]
        check(wp._crown(before)==wp._crown(after)==expected,
              "Changed WP/MP label or crown")
        if fallback:
            panel_check.compare_party(left,right,key)
            for suffix in ("map","tiles","lp","tech","techmap","mp","tail","stats"):
                name=f"{key}-{suffix}.bin"
                check((left/name).read_bytes()==(right/name).read_bytes(),"Changed MP switch "+name)
        else:
            _pixels(before,after,image,values[i])
        check(hp.ink(after)==hp.expected(image,hp.HP[i]),"Changed HP")
        wanted=_panel(image,titles[title],sex,hp.HP[i],wp.TECH[i],values[i])
        if fallback:
            check((left/f"english{i+1}.bin").read_bytes()==wanted,"Wrong MP full redraw")
        if not i:
            check((right/"english1.bin").read_bytes()==wanted,"Wrong MP initial draw")
        else:
            check((right/f"header{i+1}.bin").read_bytes()==panel.expected_header(titles[title],sex),
                  "Unexpected MP switch header")
            _transition(right,i,previous,after)
        previous=after
        for tick in (*range(first,first+17),first+60):
            def get(folder,suffix):
                return (folder/f"{tick}-{suffix}.bin").read_bytes()
            if not i and tick<first+9:
                for suffix in ("map","tiles","lp","tech","techmap","mp","tail","stats"):
                    check(get(left,suffix)==get(right,suffix),f"Early MP upload at {tick}")
                continue
            source=i-(tick<first+3)
            _map(get(right,"map"),get(right,"techmap"),wp.TECH[source],values[source])
            check(get(right,"mp")+get(right,"tail")==wp.tiles(image,values[source]),f"MP transfer at {tick}")
            check(get(right,"stats")==stats and get(right,"tech")==wp.tiles(image,wp.TECH[source])
                  and get(right,"tiles")==hp.tiles(image,hp.HP[source])
                  and get(right,"lp")==lp.tiles(image,(10,10)),f"Changed stat transfer at {tick}")
            if not fallback:
                wp._cell_map(get(left,"techmap"),wp.TECH[source],True)
                wp._cell_map(get(left,"techmap")[128:],values[source],False)
    lp._party(left,right,14140,fallback_switches=6 if fallback else 0)
    for screen in panel_check.compare_party(left,right,"14140"):
        field_check.lettering(screen,352,350,"Sinon Woodlands",1,10)
        field_check.lettering(screen,288,46,"Equipment",2,4)
    return dict(members=6,switches=6,frames=102,panels=7,wrap=True,native_title_frames=0,
                mp=list(values),pitch=10,upload_offset=3,compact_map_reads=17)


def verify(root,base,image):
    check(apply(base)==image,"Different MP comparison")
    return dict(ordinary=_verify(root,base,image,MP),assisted=_verify(root/"assisted",base,image,ASSISTED))


class Switch:
    @staticmethod
    def replay(root,base,image):
        for name,cart in (("trial",image),("control",base)):
            capture(root/name,cart)

    @staticmethod
    def verify(root,base,image):
        call=switch.CALL
        check(base[call:call+3]==bytes.fromhex("20 45 2e") and image[call:call+3]==bytes.fromhex("20 70 2e"),
              "Wrong MP switch comparison")
        check(base[:0xffdc]==image[:0xffdc] and base[0xffe0:call]==image[0xffe0:call]
              and base[call+3:]==image[call+3:],"Unexpected MP switch control changes")
        return _verify(root,base,image,MP,fallback=True)


# Two six-cell titles and a third actor with the unspecified sex marker.
PORTRAITS=(3,10,14)


def _portrait(folder,image,room,case):
    import os
    from pathlib import Path
    import tempfile
    import subprocess
    check((room.parent/"image.sha256").read_text().strip()==r.sha(image),"Wrong portrait checkpoint")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"portrait.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_PANEL_TITLE=str(case),RS_PANEL_STATE=str(room.resolve()),
                   RS_BUSINESS=str(r.TEST/"digits_juniper_portraits.lua"),RS_DIRECT=str(r.TEST/"status_panel.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=120",target,r.TEST/"status_panel_case.lua"],
                           cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=130,check=True)
        check(target.read_bytes()==image,"Changed portrait cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def portraits(root,base,image):
    check(apply(base)==image,"Wrong MP portrait pair")
    for variant,cart in (("trial",image),("control",base)):
        side=root/variant
        rowan_crowns.study.capture(side/"opening",cart,255,255)
        for title in PORTRAITS:
            _portrait(side/str(title),cart,side/"opening/room.mss",title)


def _portrait_trace(folder,size):
    trace=[]
    for f,k,v in r.read_trace(folder):
        if k=="overlay":
            number,offset,count,length=v.split()
            check((offset,count,length)==("1000","0C00",size),"Changed portrait overlay")
            v=number
        trace.append((f,k,v))
    return trace


def verify_portraits(root,base,image):
    from PIL import ImageChops
    check(apply(base)==image,"Different portrait comparison")
    titles=panel.titles(image)
    for case in (None,*PORTRAITS):
        key=str(case) if case is not None else "opening"
        a,b=root/"control"/key,root/"trial"/key
        for path,cart in ((a,base),(b,image)):
            check((path/"image.sha256").read_text().strip()==r.sha(cart),"Wrong portrait image")
            check(not (path/"labels.bin").exists(),"Unexpected portrait mockup")
        left=_portrait_trace(a,"0119")
        right=_portrait_trace(b,"013E")
        check(left==right,"Changed portrait timing")
        if case is None:
            check(right[-1]==(8350,"done","8350") and (8230,"screen","again") in right,
                  "Missing portrait return")
        else:
            check(right[0]==(7800,"fixture",key) and right[-1]==(8055,"done","8055"),"Wrong title fixture")
        check((8050,"screen","panel") in right and (7987,"overlay","1") in right,"Missed portrait draw")
        for i,name in enumerate(("panel","again") if case is None else ("panel",),1):
            char=(a/(name+".bin")).read_bytes()
            check(len(char)==256 and char==(b/(name+".bin")).read_bytes(),"Changed portrait actor")
            title,sex=(4,1) if case is None else (case,case%3)
            check(char[0]==7 and char[2]==title and char[3]>>6==(2,1,0)[sex],"Wrong actor, title or sex")
            weapon,magic=((255,255),(0,0)) if i==1 and case is None else ((0,0),(255,255))
            check(char[22:30]==bytes((145,0,10,10,*weapon,*magic)),"Wrong portrait display values")
            target=_panel(image,titles[title],sex,145,weapon,magic)
            check((b/f"english{i}.bin").read_bytes()==target,"Changed portrait transfer")
            old=wp._panel(base,titles[title],sex,145,weapon)
            check((a/f"english{i}.bin").read_bytes()==old,"Changed old portrait transfer")
            before,after=[panel.screenshot(path,name) for path in (a,b)]
            _pixels(before,after,image,magic)
            check(wp._crown(after)==rowan_crowns.study.ROWS["short"][int(bool(magic[0]))],
                  "Changed crown in high-value portrait")
            for x,width,text in ((272,128,titles[title]),(464,32,panel.SEX[sex])):
                expected={(x+i-1,30+2*j+k)for i,j in panel.latin.compose(text,panel.batch.FONT)[0] for k in (0,1)}
                actual={(i,j)for i in range(x,x+width) for j in range(30,62)
                        if after.getpixel((i,j))==lp.COLORS[0]}
                check(actual==expected,"MP overwrote "+text)
        for screen in (("profile","menu","back","equipment") if case is None else ("menu",)):
            check((a/(screen+".bin")).read_bytes()==(b/(screen+".bin")).read_bytes(),"Changed neighboring party")
            diff=ImageChops.difference(*(panel.screenshot(p,screen) for p in (a,b)))
            diff.paste(0,(32,30,112,98))
            check(not diff.getbbox(),"Changed neighboring screen "+screen)
    return dict(titles=4,sex=list(panel.SEX),screens=5,actors=1)


def gallery(root,target,*,portraits=None):
    """Paired MP captures with aligned enlargements and the original PNGs."""
    import base64
    from . import panel_check
    sections=[]
    def pair(title,a,b):
        views=[]
        for path,caption in ((a,"Rowan spacing · 16 px"),(b,"Juniper spacing · 10 px")):
            src=base64.b64encode(path.read_bytes()).decode()
            img=f'<img src="data:image/png;base64,{src}" alt="{title}, {caption}">'
            views.append(f'<figure><figcaption>{caption}</figcaption><div class="crop">{img}</div>'
                         f'<details><summary>Full screen</summary>{img}</details></figure>')
        sections.append(f'<section><h3>{title}</h3><div class="grid">{"".join(views)}</div></section>')
    for assisted,values,order in ((False,MP,(3,0,1,2,4,5)),(True,ASSISTED,(5,2,0,1,3,4))):
        path=root/"assisted" if assisted else root
        sections.append('<h2 id="assisted">Assisted readings</h2><p>Only these six readings use temporary MP '
                        'on the forest route. They exercise both warning colors and the byte limit.</p>'
                        if assisted else '<h2>Controller-only opening</h2><p>Thomas starts at 6/6. The other '
                        'five party members have 0/0. Open either full screen to inspect the surrounding panel.</p>')
        for i in order:
            actor=panel_check.ACTORS[i][0]
            n,m=values[i]
            name=f"{13500+90*i}.png"
            pair(f"{actor} · {n}/{m}",path/"control"/name,path/"trial"/name)
    if portraits is not None:
        sections.append('<h2 id="portraits">Crown and title checks</h2><p>Katarina’s temporary points '
                        'force both crown positions. The final three comparisons also change her title and '
                        'sex marker in memory. Open a full screen to see the title and marker.</p>')
        for title,key in (("WP crown · 0/0 MP","opening/panel"),("MP crown · 255/255 MP","opening/again"),
                          ("Marquis’s Sister · M","3/panel"),("Masked Crusader · F","10/panel"),
                          ("Vagabond · ?","14/panel")):
            pair(title,portraits/"control"/(key+".png"),portraits/"trial"/(key+".png"))
    digest=(root/"trial/sha256.txt").read_text().strip()
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Equipment MP · Juniper</title>
<style>body{max-width:1120px;margin:auto;padding:16px;background:#f5f4ed;color:#16313b;font:16px/1.5 system-ui}
header{padding:20px;background:#183c42;color:#fff9f0;border-radius:12px}header a{color:#ffe096}
h1,h2,h3{font:34px/1.2 Georgia,serif;margin:6px 0}h2{font-size:28px;margin-top:32px}h3{font-size:23px}
p{max-width:78ch}section{border-top:1px solid #b7c7bc;padding:14px 0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0}figcaption{font-weight:650}
summary{cursor:pointer;color:#00655c;margin:5px 0}img{width:100%;height:auto;image-rendering:pixelated;display:block}
.crop{position:relative;aspect-ratio:192/68;overflow:hidden}
.crop img{position:absolute;width:266.666667%;left:-137.5%;top:-182.352941%}
footer{margin-top:25px;overflow-wrap:anywhere}@media(max-width:680px){.grid{grid-template-columns:1fr}}</style>
<header><h1>Equipment MP</h1><p>MP now uses the same ten-pixel spacing as WP. On Thomas’s 6/6,
each side of the slash has five blank pixels. The labels and crown stay in place.</p>
<a href="#assisted">See warnings and three-digit values</a></header><main>"""+
        "".join(sections)+f'</main><footer>Juniper SHA-256 <code>{digest}</code></footer></html>')
