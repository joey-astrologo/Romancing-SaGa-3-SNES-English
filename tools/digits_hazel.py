"""Ten-pixel equipment LP with a preserved shared profile atlas."""
import struct
from . import digits_alder as hp, regression as r, name_entry, spell_menu
from . import status_panel as panel, direct_panel as switch
from .remaster import check

REPLACEMENTS={
    panel.SHIM:"ee5999dbde1ddc4b94219e87cdf117c6fde66a269f9e76b4d1ce56fdf41f57d3",
    switch.CODE:"46ea1ba41d0062274656a895fe344c4e5f216edbedd0c7b6d9aa57762b1265ee",
    panel.CODE:"a3e2cb5e6d6b4d249e5735b228aacbcb8fe2330b263acef94babd7242e0fb40c",
    panel.DATA:"f2dd60356de26c44428d44498bb5383087ac08e1b9b423a74c5813bb43f061c1",
    panel.LAYOUT:"86528844c237d5fcdb6f314f734ed27724067ad570b57534e5dac8b8e8d5e924",
}
LENGTHS={panel.SHIM:43,switch.CODE:1260,panel.CODE:279,panel.DATA:1216,panel.LAYOUT:113}


def edits(image):
    spans={}
    for pos,n in LENGTHS.items():
        raw=image[pos:pos+n]
        check(r.sha(raw)==REPLACEMENTS[pos],f"Changed LP panel at {pos:06X}")
        spans[pos]=bytearray(raw)
    # Pin shared title/sex lengths, the compact HP renderer and map extension.
    for pos,n,digest in (
            (panel.TABLE,292,"7aaeafd8b663a32bf571b16dd1053db8bddf825a325592591428cec15b6624c3"),
            (0x2a4bbb,69,"b95ffd1ce932bdfb388594d5bfdab42d999fb1dee1e606c4baab3ffd4140951f"),
            (0x2296be,68,"069d459e3633ecbd8deb42f3d8bbd80e90a83fc50a34b4bf6c645b52944317b6"),
            (0x39afb9,68,"41beb911f3ce89d7a4b3cf148e44b567d38f2c957bde54e34ec28bd9a90fe918"),
            (0x3d77c1,16,"fb529c0cfe9df5712d234670afb671b6302a5a8af49cce608d0567c1a196e4f4"),
            (0x5d688,35,"71ebe7013fece09a51f1c2d95106325592256d33674ca90b340796ec23f8b630"),
            (0x5d818,30,"5e6c9db8773f71cb8b13804c8a8f4f36c64306ab815619a5602ec99807085250"),
            (0x5d84e,256,"804552df1500146bfaefdac03955b59131d9e853ad451605bd243debf352ceba"),
            (0x52e45,59,"aae1411230acc7038fd4290cfd1352d753e0675cd8c10171961a8202670257bc"),
            (0x23fa00,59,"d9a884f9e2d09568f8bdf2ed4fb266d5321e74182c5e522721c6bf17ea89453e")):
        check(r.sha(image[pos:pos+n])==digest,"Changed LP caller, palette or map consumer")
    for pos,data in hp.masks(image):
        check(image[pos:pos+len(data)]==data,"Changed HP digit masks")
    code=name_entry.assemble("digits_hazel")
    check(len(code)==312 and code[23:26]==bytes.fromhex("20 f8 f8"),"LP code overflow")
    spans[panel.SHIM][30:36]=bytes.fromhex("22 71 f8 e3 ea ea")
    header=spans[switch.CODE]
    header[0x3e6:0x3ea]=bytes.fromhex("5c 70 76 fd")
    header[0x3f4:0x422]=code[:46]
    data,layout=spans[panel.DATA],spans[panel.LAYOUT]
    packed=bytearray()
    cells={}
    i=k=0
    for x,y,n,_ in panel.FIELDS:
        check(layout[i:i+3]==bytes((x,y,n)),"Unexpected stat layout")
        i+=3
        for _ in range(n):
            cell=bytes(data[k:k+32])
            # Creation reads the original eleven-cell prefix by address.
            if k<352 or cell not in cells:
                cells[cell]=0x238+len(packed)//8
                packed.extend(cell)
            struct.pack_into("<H",layout,i,cells[cell])
            i+=2
            k+=32
    check(len(packed)==992 and packed[:352]==data[:352] and i==112,"Unexpected panel space")
    data[:]=packed+code[48:272]
    check(image[0x3d9dc7:0x3d9df0]==bytes([255])*41,"Occupied LP packet")
    # Fill from the first non-LP cell, leaving $10 at the end of the
    # three initial number records so the ordinary layout appends to them.
    init=spans[panel.CODE]
    init[0xed:0xff]=bytes.fromhex("a2 80 03 a9 00 0c 85 14 a9 e0 03 85 12 a9 90 72 85 75")
    init[0x111:0x113]=bytes.fromhex("ea ea")
    check(all(len(chunk)==LENGTHS[p] for p,chunk in spans.items()),"Changed LP allocation size")
    spans[0x3d9dc8]=code[272:]
    return sorted((p,bytes(chunk)) for p,chunk in spans.items())


def apply(image):
    cart=bytearray(image)
    for pos,data in edits(image):
        cart[pos:pos+len(data)]=data
    total=sum(cart)&65535
    struct.pack_into("<HH",cart,0xffdc,total^65535,total)
    return bytes(cart)


def control(parent,trial):
    cart=bytearray(trial[1])
    for pos,data in edits(parent[1]):
        cart[pos:pos+len(data)]=parent[1][pos:pos+len(data)]
    total=sum(cart)&65535
    struct.pack_into("<HH",cart,0xffdc,total^65535,total)
    check(apply(bytes(cart))==trial[1],"Changed combined LP panel")
    return bytes(cart)


def capture(folder,cart,*,assisted=False):
    script="digits_hazel_assisted.lua" if assisted else "digits_hazel.lua"
    spell_menu.capture(folder,cart,script=script,last=14150)


def replay(root,base,image):
    for name,cart in (("trial",image),("control",base)):
        capture(root/name,cart)
        capture(root/"assisted"/name,cart,assisted=True)

LP=((10,10),)*7
ASSISTED=((0,10),(3,12),(4,12),(5,12),(89,99),(7,7),(0,10))
BOXES=((400,94,432,126),(448,94,480,126))
BACKGROUND=((181,173,148),(173,156,115),(198,198,181))
COLORS=((8,8,8),(0,0,255),(255,0,0))


def layout(image,n,maximum=False,*,compact=True):
    check(isinstance(n,int) and 0<=n<=99,"LP outside two digits")
    ink=set()
    for i,d in enumerate(f"{n:2d}"):
        if d==" ":
            continue
        digit=int(d)
        if compact:
            left=(2 if maximum else 10)+10*i
            shape=hp.glyph(image,digit)
        else:
            left=(3,5,3,3,3,3,3,4,3,3)[digit]+16*i
            shape=hp.ages.glyph(image,digit)
        ink.update((x+left,y) for x,y in shape)
    return ink


def tiles(image,values):
    data=bytearray(256)
    for i,n in enumerate(values):
        for x,y in layout(image,n,bool(i)):
            data[i*128+(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)] |= 128>>(x%8)
    return bytes(data)


def fixture(image):
    """Repoint the existing HP reset loop at the joint HP/LP renderer."""
    cart=bytearray(hp.fixture(image))
    check(cart[0x802e:0x8037]==bytes.fromhex("22 bb 4b ea ea e8 e0 e9 03"),"Changed HP bench")
    cart[0x802e:0x8037]=bytes.fromhex("22 70 76 fd ea e8 e0 00 01")
    total=sum(cart)&65535
    struct.pack_into("<HH",cart,0xffdc,total^65535,total)
    return bytes(cart)


def range_test(root,image):
    spell_menu.capture(root,fixture(image),script="digits_hazel_range.lua",last=250)
    return verify_range(root,image)


def verify_range(root,image):
    check((root/"sha256.txt").read_text().strip()==r.sha(fixture(image)),"Wrong LP fixture")
    records=(root/"tiles.bin").read_bytes()
    check(len(records)==384*256,"Incomplete LP range test")
    for n in range(256):
        values=tuple(min(99,x&127) for x in (n,255-n))
        check(records[384*n:384*n+384]==hp.tiles(image,n)+tiles(image,values),f"Wrong LP mask for {n}")
    return dict(raw_pairs=256,values=100)


def gallery(root,target):
    """Self-contained 512 × 448 Mesen comparisons with 4× crops."""
    import base64
    from . import panel_check
    sections=[]
    for assisted,values in ((False,LP),(True,ASSISTED)):
        path=root/"assisted" if assisted else root
        sections.append('<h2 id="assisted">Assisted low LP and spacing checks</h2>'
                        '<p>These menu captures use temporary LP values to check red and blue warnings, '
                        'one-digit values and the widest numerals. They are display tests.</p>'
                        if assisted else '<h2>Controller-only opening</h2>'
                        '<p>Julian’s party enters Equipment after the forest battle. All six members have 10/10 LP.</p>')
        for i in range(6):
            actor=panel_check.ACTORS[i][0]
            amount=f"{values[i][0]}/{values[i][1]}"
            key=13500+90*i
            views=[]
            for side,caption in (("control","Alder · 16 px"),("trial","Hazel · 10 px")):
                data=base64.b64encode((path/side/f"{key}.png").read_bytes()).decode()
                img=f'<img src="data:image/png;base64,{data}" alt="{actor}, {amount} LP, {caption}">'
                views.append(f'<figure><figcaption>{caption}</figcaption><div aria-hidden="true" class="crop">'
                             f'{img}</div>{img}</figure>')
            sections.append(f'<section><h3>{actor} · {amount} LP <small>Frame {key}</small></h3>'
                            f'<div class="pair">{"".join(views)}</div></section>')
    sha=(root/"trial/sha256.txt").read_text().strip()
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Equipment LP · Hazel</title><style>
body{background:#f5f4ed;color:#16313b;max-width:1056px;padding:18px;margin:auto;font:16px/1.5 system-ui}
header{background:#173b42;color:#fff9f0;padding:20px;border-radius:12px}
header a{color:#ffdb91;text-underline-offset:4px}
h1,h2,h3{font:34px/1.2 Georgia,serif;margin:8px 0}h2{margin-top:32px;font-size:29px}h3{font-size:24px}
p{max-width:72ch}section{border-top:1px solid #b8c8c0;padding:16px 0}
small{font:13px monospace;color:#365f63;white-space:nowrap}figcaption{font-weight:600}
.pair{display:flex;gap:12px;flex-wrap:wrap}figure{flex:1 1 340px;margin:0}
img{display:block;width:100%;image-rendering:pixelated}.crop{aspect-ratio:128/40;position:relative;overflow:hidden;margin:8px 0}
.crop img{position:absolute;width:400%;left:-281.25%;top:-225%}footer{overflow-wrap:anywhere}
</style><header><h1>Equipment LP</h1>
<p>Compare the current and maximum values on the right. The magnified strip above each screen
shows the original slash between the two numbers. The party list on the left stays unchanged.</p>
<a href="#assisted">Jump to the low LP tests</a></header><main>"""+"".join(sections)+
        f'</main><footer>Mesen · 512 × 448 pixels · Hazel SHA-256 <code>{sha}</code></footer></html>')


def _records(folder,cart,*,direct=True):
    from . import panel_check
    check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong LP replay")
    check((folder/"panel.tsv").read_text().splitlines()==panel_check.trace(direct),"Changed LP menu timing")
    expected=["724 number 0000 004B 000F"]
    for i in range(1 if direct else 7):
        frame=13440+90*i+(5 if i else 7)
        expected.extend(f"{frame} read {0xfd77c0+n:06X} {value:02X}" for n,value in enumerate(hp.EXTENSION))
        expected.append(f"{frame} overlay 1000 0C00 00FB")
    check((folder/"hp.tsv").read_text().splitlines()==expected,"Changed LP transfer or profile")
    check(r.read_trace(folder)[-1]==(14150,"done","0"),"Incomplete LP replay")


def _expected_panel(image,title,sex,health,values):
    header=panel.expected_header(title,sex)
    body=bytearray(header[:384]+hp.tiles(image,health)+header[512:]+tiles(image,values))
    known=set()
    for index,(_,_,size,name) in enumerate(panel.FIELDS):
        field=panel.tiles(name,size)
        for k in range(size):
            cell=field[64*k:64*k+64]
            if index<3 or cell not in known:
                body.extend(cell)
                known.add(cell)
    check(len(body)==2880,"Changed number of packed panel cells")
    return bytes(body)+bytes(192)


def _palette(values):
    current,maximum=values
    # C5:D688 does two 8-bit shifts. Preserve the game's wrap on test values above 63.
    return 0 if current==maximum else 2 if (current*4 & 255)<=maximum else 1


def _lp_map(data,values,compact):
    for j,value in enumerate(values):
        palette=0 if j else _palette(values)
        for i,digit in enumerate(f"{value:2d}"):
            for row in (0,1):
                position=306+64*row+6*j+2*i
                tile=0x228+8*j+4*i+2*row if compact else 0 if digit==" " else 2+4*int(digit)+2*row
                expected=0x2000+palette*0x400+tile
                check(struct.unpack_from("<H",data,position)[0]==expected,"Wrong LP map or palette")


def _check_pair(before,after,image,values):
    from PIL import ImageChops
    check(before.size==after.size==(512,448),"Wrong LP resolution")
    for j,(n,box) in enumerate(zip(values,BOXES)):
        color=COLORS[0 if j else _palette(values)]
        marked=set()
        for shot,compact in ((before,False),(after,True)):
            crop=shot.crop(box)
            expected={(x,2*y+d)for x,y in layout(image,n,bool(j),compact=compact) for d in (0,1)}
            for y in range(32):
                for x in range(32):
                    pixel=crop.getpixel((x,y))
                    check(pixel==color if (x,y) in expected else pixel in BACKGROUND,"LP mask, color or background mismatch")
            marked.update(expected)
        a,b=before.crop(box),after.crop(box)
        check(all(a.getpixel((x,y))==b.getpixel((x,y)) for y in range(32) for x in range(32)
                  if (x,y) not in marked),"Changed LP background")
    diff=ImageChops.difference(before,after)
    for box in BOXES:
        diff.paste(0,box)
    for row in range(6):
        top=30+64*row
        diff.paste(0,(32,top,112,top+68))
    check(diff.getbbox() is None,f"Changed LP neighbor at {diff.getbbox()}")


def _animated(folder,index,previous,current):
    # Screenshot presentation can lag the actual VRAM update. Require complete,
    # simultaneous HP and LP transitions and check timing against VRAM separately.
    def strip(shot):
        return shot.crop((272,94,480,126)).tobytes()
    old,new=strip(previous),strip(current)
    start=13440+index*90
    settled=False
    for tick in range(start,start+17):
        row=strip(panel.screenshot(folder,str(tick)))
        check(row==new or (not settled and row==old),f"Partial LP redraw at {tick}")
        settled |= row==new
    check(settled,"Incomplete LP switch")


def _party(left,right,key,*,fallback_switches=0):
    party=(left/f"{key}.bin").read_bytes()
    other=(right/f"{key}.bin").read_bytes()
    check(len(party)==len(other)==1024 and party[:778]==other[:778] and party[782:]==other[782:],
          "Changed LP party data")
    def clock(data):
        h,m,s,f=data[778:782]
        check(max(m,s,f)<60,"Bad play clock")
        return ((h*60+m)*60+s)*60+f
    check(clock(other)-clock(party)==2*fallback_switches,"Changed LP play clock")
    return party


def _verify(root,base,image,values,*,fallback=False):
    from . import field_check,panel_check
    left,right=root/"control",root/"trial"
    if fallback:
        _records(left,base,direct=False)
    else:
        hp._records(left,base,direct=True,compact=True)
    _records(right,image)
    for name in ("trace.tsv","745-post.bin","14140-post.bin"):
        check((left/name).read_bytes()==(right/name).read_bytes(),"Changed LP route "+name)
    titles=panel.titles(image)
    regions=[(x*16,y*16-2,(x+w)*16,y*16+30) for x,y,w,_ in panel.FIELDS]
    for i,(_,title,sex) in enumerate(panel_check.ACTORS):
        key=str(13500+i*90)
        expected=values[i]
        health=hp.HP[i]
        party=_party(left,right,key,fallback_switches=i if fallback else 0)
        offset=128*(i%6)
        check(party[offset+24:offset+26]==bytes(expected)
              and struct.unpack_from("<H",party,offset+22)[0]==health,"Wrong selected actor")
        after=panel.screenshot(right,key)
        before=panel.screenshot(left,key)
        if fallback:
            panel_check.compare_party(left,right,key)
            for part in ("tiles","map","lp"):
                file=f"{key}-{part}.bin"
                check((left/file).read_bytes()==(right/file).read_bytes(),"Changed switch "+file)
        else:
            hp._labels(left,i,titles[title],sex,health,True,True,base)
            _check_pair(before,after,image,expected)
        check(hp.ink(after)==hp.expected(image,health),"Changed compact HP")
        staged=_expected_panel(image,titles[title],sex,health,expected)
        if fallback:
            check((left/f"english{i+1}.bin").read_bytes()==staged,"Changed full redraw")
        if i:
            check((right/f"header{i+1}.bin").read_bytes()==panel.expected_header(titles[title],sex),
                  "Wrong LP title source")
            hp._transition(right,i,previous,after,regions)
            _animated(right,i,previous,after)
        else:
            check((right/"english1.bin").read_bytes()==staged,"Changed initial panel transfer")
        previous=after
        first=13440+i*90
        for tick in (*range(first,first+17),first+60):
            data=(right/f"{tick}-map.bin").read_bytes()
            old=(left/f"{tick}-map.bin").read_bytes()
            if not i and tick<first+9:
                check(data==old,"Early LP menu transfer")
                continue
            source=i-(tick<first+3)
            hp._map(data)
            _lp_map(data,values[source],True)
            check((right/f"{tick}-lp.bin").read_bytes()==tiles(image,values[source]),f"LP upload at {tick}")
            check((right/f"{tick}-tiles.bin").read_bytes()==hp.tiles(image,hp.HP[source]),"Wrong HP upload")
            if not fallback:
                _lp_map(old,values[source],False)
                for row in (0,64):
                    check(data[310+row:312+row]==old[310+row:312+row],"Changed LP slash")
    _party(left,right,14140,fallback_switches=6 if fallback else 0)
    for screen in panel_check.compare_party(left,right,"14140"):
        field_check.lettering(screen,352,350,"Sinon Woodlands",1,10)
        field_check.lettering(screen,288,46,"Equipment",2,4)
    return dict(members=6,switches=6,frames=102,panels=7,wrap=True,native_title_frames=0,
                hp=list(hp.HP),lp=list(values),pitch=10,upload_offset=3,compact_map_reads=17)


def verify(root,base,image):
    check(apply(base)==image,"Unrelated changes in LP comparison")
    return dict(ordinary=_verify(root,base,image,LP),assisted=_verify(root/"assisted",base,image,ASSISTED))


class Switch:
    """Compare the complete overlay path with the accelerated field-only switch."""

    @staticmethod
    def replay(root,base,image):
        for name,cart in (("trial",image),("control",base)):
            capture(root/name,cart)

    @staticmethod
    def verify(root,base,image):
        call=switch.CALL
        check(base[call:call+3]==bytes.fromhex("20 45 2e") and image[call:call+3]==bytes.fromhex("20 70 2e"),
              "Wrong LP switch comparison")
        check(base[:0xffdc]==image[:0xffdc] and base[0xffe0:call]==image[0xffe0:call]
              and base[call+3:]==image[call+3:],"Unexpected LP switch control changes")
        return _verify(root,base,image,LP,fallback=True)
