"""Compact Equipment Tech points. Preserve Hazel's shared profile source."""
import struct
from . import digits_hazel as lp, digits_alder as hp, name_entry, profile_guard, regression as r
from . import direct_panel as switch, status_panel as panel, spell_menu, rowan_hp
from .remaster import check

REPLACEMENTS={
    switch.CODE:"bdfd865fe004b2d945f7a030ba22456f53df79c542aaf81d5c2ae06e851d8efa",
    panel.CODE:"d1058d7cd2923ee69369abbf06838dc66fc1c290bf4a4e9da3684768f65e32e0",
    panel.DATA:"b5c9498a24e2c59401e44239e56f964f5675204a1d16bb56d8be3ce5c122bef3",
    panel.LAYOUT:"b281b74724fd0c4d8d8598f21e819f4c7afdf25bc639fcc1cb94020a2c3e6bc0",
}
SLOTS=((0x215dc1,62),(0x2158c4,58),(0x23fce1,26),(0x12ffde,34),(0x3d77d2,42),(0x0ce9de,22))
TECH=((9,9),(9,10),(3,3),(11,11),(26,26),(0,0),(9,9))
ASSISTED=((0,9),(2,10),(9,99),(10,100),(99,199),(255,255),(0,9))
BOXES=((336,126,384,158),(400,126,448,158))


def edits(image):
    profile_guard.sources(image)
    if image[rowan_hp.CALLER+54:rowan_hp.CALLER+58]==rowan_hp.AFTER:
        rowan_hp.verify(image)
    else:
        rowan_hp.check_original(image)
    spans={}
    for pos,digest in REPLACEMENTS.items():
        raw=image[pos:pos+lp.LENGTHS[pos]]
        check(r.sha(raw)==digest,f"Changed Tech panel {pos:06x}")
        spans[pos]=bytearray(raw)
    for pos,n,digest in (
            (0x5d688,80,"0fcd2b37aaf96d1a4788c55f4ef803535122e3f748be1c39d6abe4c9626ab4eb"),
            (0x5d818,310,"449040b7526929fc9375dd30c27d79cdca702792e7a0569230fabd8f156160c5"),
            (0x3d9dc8,40,"d4bb1f62bc30cab6f61fbd89d364227c403785d2b681745f8ea64342cc2a22ee"),
            (0x3d77c1,16,"fb529c0cfe9df5712d234670afb671b6302a5a8af49cce608d0567c1a196e4f4"),
            (0x23fa00,59,"d9a884f9e2d09568f8bdf2ed4fb266d5321e74182c5e522721c6bf17ea89453e"),
            (0x39afb9,68,"41beb911f3ce89d7a4b3cf148e44b567d38f2c957bde54e34ec28bd9a90fe918")):
        check(r.sha(image[pos:pos+n])==digest,"Changed Tech dependencies")
    for pos,data in hp.masks(image):
        check(image[pos:pos+len(data)]==data,"Changed Tech numerals")
    labels=spans[panel.DATA]
    check(labels[224:256]==labels[320:352]==bytes(32),"Nonempty shared blank")
    layout=spans[panel.LAYOUT]
    i=0
    for x,y,width,text in panel.FIELDS:
        check(layout[i:i+3]==bytes((x,y,width)),"Changed stat placement")
        i+=3
        for _ in range(width):
            old=struct.unpack_from("<H",layout,i)[0]
            check(0x238<=old<=0x2b0 and old%4==0,"Bad stat cell")
            cell=(old-0x238)//4
            compact=7 if cell==10 else cell-(cell>10)
            struct.pack_into("<H",layout,i,0x248+4*compact)
            i+=2
    # The initial overlay carries 4 additional cells ahead of the labels.
    # Its first chunk ends after 10 cells. The second starts at cell 11.
    init=spans[panel.CODE]
    init[0xed:0x102]=bytes.fromhex("a2 80 04 a9 00 07 85 14 a9 40 01 85 12 a9 90 72 85 75 20 d2 77")
    direct=spans[switch.CODE]
    direct[0x3f5:0x3f7]=bytes.fromhex("80 04")
    direct[0x409:0x40b]=bytes.fromhex("ab f5")
    # The existing HP call now stages Tech masks first. Restore X and Y
    # before dispatching both original palette routines.
    labels[0x3e0:0x3e4]=bytes.fromhex("22 c1 5d e1")
    labels[0x41d:0x429]=bytes.fromhex("7a fa 22 e1 fc e3 6b ea ea ea ea ea")
    check(all(len(data)==lp.LENGTHS[p] for p,data in spans.items()),"Resized Tech replacements")
    code=name_entry.assemble("digits_rowan")
    check(len(code)==342 and code[116:122]==bytes.fromhex("fa 68 5c bb 4b ea"),"Tech code size")
    for i,(p,n) in enumerate(SLOTS):
        check(image[p-1:p+n]==b"\xff"*(n+1) and not any(code[64*i+n:64*(i+1)]),
              f"Occupied Tech slot or code overflow {p:06x}")
        spans[p]=code[64*i:64*i+n]
    return sorted((p,bytes(chunk)) for p,chunk in spans.items())


def _patch(image,changes):
    result=bytearray(image)
    for p,data in changes:
        result[p:p+len(data)]=data
    checksum=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,checksum^65535,checksum)
    profile_guard.sources(result)
    return bytes(result)


def apply(image):
    return _patch(image,edits(image))


def control(parent,trial):
    data=parent[1]
    old=_patch(trial[1],[(p,data[p:p+len(chunk)]) for p,chunk in edits(data)])
    _comparison(old,trial[1])
    return old


def _comparison(base,image):
    from . import rowan_crowns
    digits=apply(base)
    if rowan_crowns.active(image):
        digits=rowan_crowns.apply(digits)
    check(digits==image,"Different Tech comparison")


def capture(folder,image,*,assisted=False):
    name="digits_rowan_assisted.lua" if assisted else "digits_rowan.lua"
    spell_menu.capture(folder,image,script=name,last=14150)


def replay(root,base,image):
    for name,cart in (("trial",image),("control",base)):
        capture(root/name,cart)
        capture(root/"assisted"/name,cart,assisted=True)


def layout(image,n,maximum=False,*,compact=True):
    check(isinstance(n,int) and 0<=n<=255,"Tech byte outside range")
    if compact:
        left=(0 if n>=100 else -8 if n>=10 else -18) if maximum else 16
        return {(x+left,y) for x,y in hp.layout(image,n)}
    points=set()
    for j,c in enumerate(f"{n:3d}"):
        if c!=" ":
            digit=int(c)
            offset=(3,5,3,3,3,3,3,4,3,3)[digit]+16*j
            points.update((x+offset,y) for x,y in hp.ages.glyph(image,digit))
    return points


def tiles(image,values):
    data=bytearray(256)
    for j,value in enumerate(values):
        for x,y in layout(image,value,bool(j)):
            x-=0 if j else 16
            data[j*128+(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)] |= 128>>(x%8)
    return bytes(data)


def _palette(values):
    current,maximum=values
    return 0 if current==maximum else 2 if 4*current<=maximum else 1


def _cell_map(raw,values,compact):
    for j,value in enumerate(values):
        attr=0x2000+(0 if j else _palette(values)*0x400)
        for i,digit in enumerate(f"{value:3d}"):
            for row in (0,1):
                pos=42+8*j+2*i+64*row
                if compact:
                    tile=((0x224,0x238,0x23c),(0x240,0x244,0x224))[j][i]+2*row
                else:
                    tile=0 if digit==" " else 2+4*int(digit)+2*row
                check(struct.unpack_from("<H",raw,pos)[0]==attr+tile,"Wrong Tech map or palette")


def range_test(root,image):
    spell_menu.capture(root,lp.fixture(image),script="digits_rowan_range.lua",last=250)
    return verify_range(root,image)


def verify_range(root,image):
    check((root/"sha256.txt").read_text().strip()==r.sha(lp.fixture(image)),"Wrong Tech bench")
    records=(root/"tiles.bin").read_bytes()
    check(len(records)==670*256,"Incomplete Tech range")
    for i in range(256):
        record=records[670*i:670*i+670]
        pair=(i,255-i)
        wanted=hp.tiles(image,i)+lp.tiles(image,tuple(min(99,n&127) for n in pair))+tiles(image,pair)
        check(record[:640]==wanted,f"Tech mask mismatch for {pair}")
        raw=bytearray(128)
        for k in (0,1):
            for row in (0,1):
                for col in range(3):
                    off=640+15*k+3+4*col+2*row
                    pos=42+8*k+64*row+2*col
                    raw[pos:pos+2]=record[off:off+2]
        _cell_map(raw,pair,True)
    return dict(raw_pairs=256,values=256)


def profiles(root,reference,base,image):
    for i,key in enumerate((*hp.ages.prompt.ROUTES,"wide")):
        hp.ages.capture(root/"trial"/key,image,i)
    return profile_guard.compare(reference,root,base,image)


def _records(folder,cart,*,direct):
    from . import panel_check
    check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong Tech replay")
    check((folder/"panel.tsv").read_text().splitlines()==panel_check.trace(direct),"Changed Tech timing")
    expected=["724 number 0000 004B 000F"]
    for i in range(1 if direct else 7):
        tick=13440+i*90+(7 if not i else 5)
        expected.extend(f"{tick} read {0xfd77c0+n:06X} {v:02X}" for n,v in enumerate(hp.EXTENSION))
        expected.append(f"{tick} overlay 1000 0C00 0119")
    check((folder/"hp.tsv").read_text().splitlines()==expected,"Changed Tech map or profile dispatch")
    check(r.read_trace(folder)[-1]==(14150,"done","0"),"Incomplete Tech replay")


def _panel(image,title,sex,health,values):
    from . import rowan_crowns
    atlas=lp._expected_panel(image,title,sex,health,(10,10))
    check(atlas[1344:1408]==atlas[1536:1600]==bytes(64),"Unexpected Tech blank")
    data=atlas[:896]+tiles(image,values)+atlas[896:1536]+atlas[1600:2880]
    if rowan_crowns.active(image):
        check(data[1792:2048]==rowan_crowns.labels(rowan_crowns.OLD),"Unexpected old WP and MP cells")
        return data[:1792]+rowan_crowns.labels()+data[2048:]
    return data


def _pixels(before,after,image,values,*,crowned=None):
    from PIL import ImageChops
    check(before.size==after.size==(512,448),"Bad Tech resolution")
    for j,(n,box) in enumerate(zip(values,BOXES)):
        color=lp.COLORS[0 if j else _palette(values)]
        marked=set()
        for screen,compact in ((before,False),(after,True)):
            crop=screen.crop(box)
            expected={(x,2*y+dy)for x,y in layout(image,n,bool(j),compact=compact) for dy in (0,1)}
            actual={(x,y)for x in range(48)for y in range(32) if crop.getpixel((x,y)) in lp.COLORS}
            check(actual==expected and all(crop.getpixel(p)==color for p in actual),"Tech mask or color")
            marked.update(expected)
        a,b=before.crop(box),after.crop(box)
        check(all(a.getpixel((x,y))==b.getpixel((x,y)) for x in range(48) for y in range(32)
                  if (x,y) not in marked),"Changed Tech background")
    diff=ImageChops.difference(before,after)
    if crowned is not None:
        check(_crown(before)==CROWN[crowned] and _crown(after)==ABBREVIATED[crowned],
              "Wrong WP or MP placement")
        diff.paste(0,CROWN_BOX)
    for box in BOXES:
        diff.paste(0,box)
    for row in range(6):
        top=30+64*row
        diff.paste(0,(32,top,112,top+68))
    check(diff.getbbox() is None,f"Changed adjacent pixels at {diff.getbbox()}")


# Both rows together, without and with the WP crown. Pin Hazel's
# original overlap and the approved layout from the independent study.
CROWN_BOX=(264,126,336,190)
CROWN=("4b6d78509410c044388aa4cf52d520a4b89a08f6565c6d0573cfb28a2883d3b2",
       "61370493ec06238cedcb8d3f5f6802fec797b26ffbe77c1d4a891f2751296c04")
ABBREVIATED=("8de536513f44f40fa4d3fa609314dfa6c9b062bef92ea7630799b37dcfc8319f",
             "7950c6c5345cedcca719410a8565cce866a2ffc103017458b060c5f1fcc04fe3")


def _crown(shot):
    return r.sha(shot.crop(CROWN_BOX).tobytes())


def _animated(folder,index,previous,current):
    # The game updates both numbers together. A complete frame can be
    # presented later than the VRAM commit by the screenshot thread.
    def pair(shot):
        return shot.crop((336,126,448,158)).tobytes()
    old,new=pair(previous),pair(current)
    first=13440+90*index
    settled=changed=False
    for n in range(first,first+17):
        shot=panel.screenshot(folder,str(n))
        crown=_crown(shot)
        check(crown==_crown(current) or (crown==_crown(previous) and not changed),"Partial Tech crown")
        changed|=crown==_crown(current)
        actual=pair(shot)
        check(actual==new or (actual==old and not settled),f"Partial Tech draw at {n}")
        settled|=actual==new
    check(settled and changed,"Tech switch did not settle")


def _verify(root,base,image,values,*,fallback=False):
    from . import field_check, panel_check, rowan_crowns
    moved=rowan_crowns.active(image)
    left,right=root/"control",root/"trial"
    if fallback:
        _records(left,base,direct=False)
    else:
        lp._records(left,base)
    _records(right,image,direct=True)
    for name in ("trace.tsv","745-post.bin","14140-post.bin"):
        check((left/name).read_bytes()==(right/name).read_bytes(),"Changed Tech route "+name)
    titles=panel.titles(image)
    regions=[(x*16,y*16-2,(x+w)*16,y*16+30) for x,y,w,text in panel.FIELDS if text!="Tech"]
    for i,(_,title,sex) in enumerate(panel_check.ACTORS):
        first=13440+90*i
        key=str(first+60)
        pair=values[i]
        party=lp._party(left,right,key,fallback_switches=i if fallback else 0)
        offset=128*(i%6)
        check(party[offset+22:offset+28]==struct.pack("<H4B",hp.HP[i],10,10,*pair),"Wrong actor for Tech")
        before,after=(panel.screenshot(folder,key) for folder in (left,right))
        crowned=values==ASSISTED and i in (2,4,5)
        expected=(ABBREVIATED if moved else CROWN)[crowned]
        check(_crown(before)==(expected if fallback else CROWN[crowned]) and _crown(after)==expected,
              "Changed WP or MP label or crown")
        if fallback:
            panel_check.compare_party(left,right,key)
            for suffix in ("map","tiles","lp","tech","techmap"):
                name=f"{key}-{suffix}.bin"
                check((left/name).read_bytes()==(right/name).read_bytes(),"Changed switch "+name)
        else:
            _pixels(before,after,image,pair,crowned=crowned if moved else None)
        check(hp.ink(after)==hp.expected(image,hp.HP[i]),"Changed HP")
        staged=_panel(image,titles[title],sex,hp.HP[i],pair)
        if fallback:
            check((left/f"english{i+1}.bin").read_bytes()==staged,"Wrong Tech fallback")
        if not i:
            check((right/"english1.bin").read_bytes()==staged,"Wrong initial Tech packet")
        else:
            check((right/f"header{i+1}.bin").read_bytes()==panel.expected_header(titles[title],sex),
                  "Unexpected Tech switch header")
            hp._transition(right,i,previous,after,regions)
            lp._animated(right,i,previous,after)
            _animated(right,i,previous,after)
        previous=after
        for tick in (*range(first,first+17),first+60):
            raw=(right/f"{tick}-techmap.bin").read_bytes()
            old=(left/f"{tick}-techmap.bin").read_bytes()
            if not i and tick<first+9:
                check(raw==old,"Unexpected early Tech transfer")
                continue
            source=i-(tick<first+3)
            data=(right/f"{tick}-map.bin").read_bytes()
            hp._map(data)
            lp._lp_map(data,(10,10),True)
            _cell_map(raw,values[source],True)
            for row in (0,1):
                cells=(0x2270+8*row,0x2274+8*row,0x2264)
                if moved:
                    cells=cells[-1:]+cells[:2]
                for half in (0,1):
                    pos=36+128*row+64*half
                    check(struct.unpack_from("<3H",raw,pos)==tuple(c+2*half for c in cells),
                          f"Wrong WP/MP label map at {tick}")
            check((right/f"{tick}-tech.bin").read_bytes()==tiles(image,values[source]),f"Tech DMA at {tick}")
            check((right/f"{tick}-tiles.bin").read_bytes()==hp.tiles(image,hp.HP[source]),"Changed HP upload")
            check((right/f"{tick}-lp.bin").read_bytes()==lp.tiles(image,(10,10)),"Changed LP upload")
            if not fallback:
                _cell_map(old,values[source],False)
                for row in (0,64):
                    check(raw[48+row:50+row]==old[48+row:50+row],"Changed Tech slash")
    lp._party(left,right,14140,fallback_switches=6 if fallback else 0)
    for screen in panel_check.compare_party(left,right,"14140"):
        field_check.lettering(screen,352,350,"Sinon Woodlands",1,10)
        field_check.lettering(screen,288,46,"Equipment",2,4)
    return dict(members=6,switches=6,frames=102,panels=7,wrap=True,native_title_frames=0,
                tech=list(values),pitch=10,upload_offset=3,compact_map_reads=17)


def verify(root,base,image):
    _comparison(base,image)
    return dict(ordinary=_verify(root,base,image,TECH),assisted=_verify(root/"assisted",base,image,ASSISTED))


class Switch:
    @staticmethod
    def replay(root,base,image):
        for name,cart in (("trial",image),("control",base)):
            capture(root/name,cart)

    @staticmethod
    def verify(root,base,image):
        call=switch.CALL
        check(base[call:call+3]==bytes.fromhex("20 45 2e") and image[call:call+3]==bytes.fromhex("20 70 2e"),
              "Wrong Tech switch comparison")
        check(base[:0xffdc]==image[:0xffdc] and base[0xffe0:call]==image[0xffe0:call]
              and base[call+3:]==image[call+3:],"Unexpected Tech switch control changes")
        return _verify(root,base,image,TECH,fallback=True)


def gallery(root,target):
    """Self-contained Mesen pairs with a 4× enlargement of each Tech row."""
    import base64
    from . import panel_check
    sections=[]
    moved=_crown(panel.screenshot(root/"trial","13500"))==ABBREVIATED[0]
    message=("The crown clears WP on Sarah, Khalid and Monika in the new version."
             if moved else "The original crown covers part of Tech on Sarah, Khalid and Monika in both versions.")
    for assisted,values in ((False,TECH),(True,ASSISTED)):
        path=root/"assisted" if assisted else root
        sections.append('<h2 id="assisted">Assisted display checks</h2>'
                        '<p>Only these screenshots use edited points. The game uses red and blue '
                        f'for low or reduced points. {message}</p>'
                        if assisted else '<h2>Controller-only opening</h2>'
                        '<p>These six readings come from the forest battle and the Equipment menu.</p>')
        for i in range(6):
            actor=panel_check.ACTORS[i][0]
            amount=f"{values[i][0]}/{values[i][1]}"
            key=13500+90*i
            title=f"{actor} · {amount}" + (" · Crown" if assisted and i in (2,4,5) else "")
            views=[]
            for side,caption in (("control","Hazel spacing · 16 px"),("trial","Rowan spacing · 10 px")):
                data=base64.b64encode((path/side/f"{key}.png").read_bytes()).decode()
                img=f'<img src="data:image/png;base64,{data}" alt="{actor}, {amount} Tech, {caption}">'
                views.append(f'<figure><figcaption>{caption}</figcaption><div aria-hidden="true" class="crop">'
                             f'{img}</div>{img}</figure>')
            sections.append(f'<section><h3>{title} <small>Frame {key}</small></h3>'
                            f'<div class="pair">{"".join(views)}</div></section>')
    sha=(root/"trial/sha256.txt").read_text().strip()
    heading="Equipment WP and MP" if moved else "Equipment Tech points"
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Equipment Tech points · Rowan</title><style>
body{background:#f5f4ed;color:#16313b;max-width:1056px;padding:18px;margin:auto;font:16px/1.5 system-ui}
header{background:#173b42;color:#fff9f0;padding:20px;border-radius:12px}
header a{color:#ffdb91;text-underline-offset:4px}
h1,h2,h3{font:34px/1.2 Georgia,serif;margin:8px 0}h2{margin-top:32px;font-size:29px}h3{font-size:24px}
p{max-width:72ch}section{border-top:1px solid #b8c8c0;padding:16px 0}
small{font:13px monospace;color:#365f63;white-space:nowrap}figcaption{font-weight:600}
.pair{display:flex;gap:12px;flex-wrap:wrap}figure{flex:1 1 340px;margin:0}
img{display:block;width:100%;image-rendering:pixelated}.crop{aspect-ratio:192/40;position:relative;overflow:hidden;margin:8px 0}
.crop img{position:absolute;width:266.6667%;left:-137.5%;top:-305%}footer{overflow-wrap:anywhere}
</style><header><h1>"""+heading+"""</h1>
<p>The current and maximum weapon points now sit close to the original slash. Julian’s 9/9 and Khalid’s 26/26 both leave
five blank pixels on each side. Each strip enlarges the same live frame shown below it.</p>
<a href="#assisted">See warnings, crowns and three-digit values</a></header><main>"""+"".join(sections)+
        f'</main><footer>Mesen · 512 × 448 pixels · Rowan SHA-256 <code>{sha}</code></footer></html>')
