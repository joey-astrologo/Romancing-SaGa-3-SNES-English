"""Isolated high-resolution Inventory target panel on Pine."""
import struct
from . import digits_juniper as digits, pine, name_entry, status_panel
from .remaster import check

r=pine.r
ROOT=r.WORK/"item-target"
CODE=0x5df460
LABELS=0x5db000


def layout(image):
    data=bytearray()
    pos=0x3d7750
    while image[pos]!=255:
        x,y,n=image[pos:pos+3]
        data.extend(struct.pack('<HB',0x4800+x+32*y,n))
        pos+=3
        for _ in range(n):
            tile=struct.unpack_from('<H',image,pos)[0]
            data.extend(struct.pack('<HH',0x2000+tile,0x2000+tile+(2 if tile else 0)))
            pos+=2
    data.extend(bytes.fromhex('5e 48 01 00 20 00 20 ff 00'))
    check(len(data)==223 and data[0]==0x91,"Unexpected target layout")
    return bytes(data)


def edits(image):
    check(r.sha(image)==pine.SHA,"Unexpected Pine cartridge")
    sources(image)
    # Move the direct redraw to the same low addresses in bank 5D. Its
    # short JSRs and PHK/PEA return stubs stay local. Skip the profile-only
    # discriminator, install the label packet, then preserve incoming carry.
    body=bytearray(image[0x23f460:0x23f94c])
    for pc,old,new in [(0xf52e,'204af8','2054f8'),(0xf836,'a2000086104c82f8','2080f94c82f8eaea'),
                       (0xf8c0,'28386b','28ea6b')]:
        n=pc-0xf460
        check(body[n:n+len(bytes.fromhex(old))]==bytes.fromhex(old),"Unexpected direct panel code")
        body[n:n+len(bytes.fromhex(old))]=bytes.fromhex(new)
    code=name_entry.assemble('item_target')
    data=digits.labels()+layout(image)
    check(len(code)<0x6a0 and len(data)==1951,"Unexpected panel code or label size")
    for start,end in ((0x5df460,0x5dfff0),(0x5db000,0x5dc000)):
        check(image[start:end]==image[start-0x400000:end-0x400000],"Occupied panel mirror")
    result=[(CODE,bytes(body)),(0x5df950,code),(LABELS,data)]
    for pc,old,new in [(0x5768f,'85a42009d2','2258f95dea'),(0x5777c,'2009d2','20702e'),
                       (0x57842,'64062009d2','2250f95dea'),(0x5788e,'2009d2','20702e')]:
        check(image[pc:pc+len(bytes.fromhex(old))]==bytes.fromhex(old),"Changed target call")
        result.append((pc,bytes.fromhex(new)))
    return sorted(result)


def apply(image):
    out=bytearray(image)
    for pc,data in edits(image):
        out[pc:pc+len(data)]=data
    trial=pine.join.banner.checksum(out)
    check(r.sha(trial)==TRIAL,"Unexpected target build")
    return trial


def capture(folder,image):
    folder.parent.mkdir(parents=True,exist_ok=True)
    pine.join.skills.creation_cedar.capture(folder,image,0,driver="item_target.lua")


TRIAL='fac1c8db95722a5660cc8d0cc4718c2cd349953b9867a7a6b95be14761523c04'
CASES=('normal','restore','switch','group')
# Remaster System entries for character creation and the status page.
SYSTEM=(
    (150,420,"性別","Gender:","Sex"),(151,421,"男","Male","M"),(152,422,"女","Female","F"),
    (153,423,"不明","???","?"),(154,425,"HP","HP:","HP"),(155,426,"LP","LP:","LP"),
    (156,427,"JP","MP:","MP"),(157,428,"WP","SP:","WP"),(158,429,"腕力","STR:","Strength"),
    (159,430,"器用さ","DEX:","Dex"),(160,431,"魔力","MAG:","Magic"),(161,432,"素早さ","SPD:","Agility"),
    (162,433,"体力","STA:","Stamina"),(163,434,"物理防御","DEF:","Phys DEF"),
    (164,435,"魔法防御","MDF:","Mag DEF"),(165,436,"意志力","WIL:","Will"),(166,437,"魅力","CHA:","Charm"))


def sources(image):
    from contextlib import closing
    import sqlite3
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        system=dict((i,(ja.replace("　","").rstrip("："),en.rstrip()))
                    for i,ja,en in db.execute("SELECT id,ja,en FROM strings WHERE category='system' AND ja IS NOT NULL AND en IS NOT NULL"))
        for first,second,ja,en,_ in SYSTEM:
            check(system[first]==system[second]==(ja,en),"Changed remaster stat descriptor")
        titles=status_panel.titles(image)
        records=db.execute("""SELECT s.slot,t.ja,t.en FROM slots s JOIN strings t
                              ON t.category=s.category AND s.slot+1=t.id AND s.archive_ja=t.ja
                              WHERE s.category='titles' ORDER BY s.slot""").fetchall()
        check(tuple(row[2] for row in records)==titles and records[4]==(4,"ロアーヌ貴族","Loanne Noble"),
              "Changed field titles")
    check(image[0x5d2cf:0x5d2d3]==bytes.fromhex("bf16f07e"),"Changed HP field")
    for pos,value in ((0x5d2e8,24),(0x5d30d,25),(0x5d326,26),(0x5d349,27),(0x5d360,28),(0x5d383,29)):
        check(image[pos:pos+4]==bytes((0xbf,value,0xf0,0x7e)),f"Changed points at {pos:06X}")
    return titles


def replay(root,base,image):
    check(apply(base)==image and r.sha(image)==TRIAL,"Expected isolated Pine target panel")
    for variant in CASES:
        for path,cart in zip(folders(root,variant),(base,image)):
            capture(path,cart)


def payload(image,titles,actor):
    title=titles[actor[2]]
    sex={0x80:0,0x40:1}.get(actor[3]&0xc0,2)
    health=int.from_bytes(actor[22:24],"little")
    life,weapon,magic=[tuple(actor[i:i+2]) for i in (24,26,28)]
    head=status_panel.expected_header(title,sex)
    m=digits.wp.tiles(image,magic)
    return (head[:384]+digits.hp.tiles(image,health)+head[512:576]+m[192:]+digits.lp.tiles(image,life)+
            digits.wp.tiles(image,weapon)+m[:192]+digits.labels())


def label_boxes(titles,actor):
    title=titles[actor[2]]
    sex={0x80:"M",0x40:"F"}.get(actor[3]&0xc0,"?")
    yield (17,2,8,title)
    yield (29,2,2,sex)
    for x,y,w,text in status_panel.FIELDS:
        if text in ("Tech","Spell"):
            yield (x+1,y,1,"WP" if text=="Tech" else "MP")
        else:
            yield (x,y,w,text)


def check_panel(image,titles,actor,shot):
    check(shot.size==(512,448),"Unexpected target resolution")
    boxes=[]
    for x,y,w,text in label_boxes(titles,actor):
        box=(x*16,y*16-2,(x+w)*16,y*16+30)
        area=shot.crop(box)
        expected={(i-1,j*2+d) for i,j in status_panel.latin.compose(text,status_panel.batch.FONT)[0]
                  for d in (0,1)}
        actual={(i,j)for i in range(w*16)for j in range(32)if area.getpixel((i,j))==(8,8,8)}
        check(actual==expected,"Unexpected English label "+text)
        boxes.append(box)
    health=int.from_bytes(actor[22:24],"little")
    check(digits.hp.ink(shot)==digits.hp.expected(image,health),"Wrong HP digits")
    boxes.append(digits.hp.BOX)
    for offset,module,field in ((24,digits.lp,digits.lp),(26,digits.wp,digits.wp),(28,digits.wp,digits)):
        values=tuple(actor[offset:offset+2])
        for i,box in enumerate(field.BOXES):
            area=shot.crop(box)
            color=digits.lp.COLORS[0 if i else module._palette(values)]
            shape={(x,2*y+d)for x,y in module.layout(image,values[i],bool(i))for d in (0,1)}
            actual={(x,y) for x in range(area.width) for y in range(32)
                    if area.getpixel((x,y)) in digits.lp.COLORS}
            check(actual==shape and all(area.getpixel(p)==color for p in shape),f"Wrong point digits {offset} {i}")
            boxes.append(box)
    return boxes


HISTORY={
    'normal':'f42dab1be6a85983ec95082d6a4b6d4b3b3f4f19b7856c0a985055f70057fbff',
    'restore':'516005695d70ccd839e1ff70a57e49bdf8aff1794343d406b42f538e36915b79',
    'switch':'25019c3f829ad0afca82f64afce470c43a090b57d20440320e942f249fe8980d',
    'group':'fd928a201fa506438e6c3a52f0254e819d77a23cd64442a8e96a50d8f2c718c6'
}
PANELS=(9120,9150,9180,9420,9450,9480,9510,9540,9570,9600)


def verify_pair(mode,before,after,image,titles,*,base=pine.SHA,candidate=TRIAL,history=None):
    from PIL import ImageChops
    for folder,sha in ((before,base),(after,candidate)):
        check((folder/"image.sha256").read_text().strip()==sha and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Unexpected item target inputs")
        trace=(folder/"trace.tsv").read_bytes().splitlines(keepends=True)
        state=b"".join(line for line in trace if b"\tpanel\t" not in line)
        check(r.sha(state)==(history or HISTORY[mode]),"Changed route, timing or restore effect on "+mode)
    old,new=(r.read_trace(d) for d in (before,after))
    def calls(rows):
        return [(t,v[:6]) for t,k,v in rows if k=="panel" and v[:6] in
                ("C57694","C5777C","C5777F","C57847","C5788E","C57891")]
    check(calls(old)==calls(new),"Changed timing of a target transfer")
    check(len([v for t,k,v in new if k=="panel" and v.startswith("C5777C")])==(32 if mode=="group" else 16),
          "Missing recovery updates")
    for f in range(8100,10441,30):
        raw=(before/f"{f}.bin").read_bytes()
        check(len(raw)==1280 and raw==(after/f"{f}.bin").read_bytes(),"Actor or inventory change")
    for f in (8100,9600,10110):
        original,current=[(d/f"{f}.vram").read_bytes() for d in (before,after)]
        check(len(original)==len(current)==65536,"Truncated video RAM")
        for pos,(a,b) in enumerate(zip(original,current)):
            if a==b:
                continue
            check((f==9600 and 0x2000<=pos<0x2c00) or
                  (f>=9600 and 0x9080<=pos<0x9680 and 34<=pos%64<62),
                  f"Unexpected video RAM difference at {pos:04X}")
        if f==9600:
            raw=(after/"9600.bin").read_bytes()
            actor=raw[128 if mode in ("switch","group") else 0:]
            check(current[0x2000:0x2c00]==payload(image,titles,actor),"Unexpected complete English tile upload")
            digits.lp._lp_map(current[0x9080:0x9200],tuple(actor[24:26]),True)
            for y,vals in ((0,actor[26:28]),(128,actor[28:30])):
                points=current[0x9200+y:0x9280+y]
                digits._mapped(points,42,(0,0x248,0x24c) if y else (0,0x238,0x23c),
                               digits.wp._palette(tuple(vals)))
                digits._mapped(points,48,(0x2e,))
                digits._mapped(points,50,(0x250,0x224,0) if y else (0x240,0x244,0))
    if mode=="switch":
        raw=(after/"9420.bin").read_bytes()
        for f in range(9428,9441):
            check((after/f"{f}.stage").read_bytes()==payload(image,titles,raw[128 if f>=9434 else 0:]),
                  "Incorrect target transition")
    visible=range(9510,9661,30) if mode=="group" else PANELS
    for f in visible:
        raw=(after/f"{f}.bin").read_bytes()
        slot=int((mode=="group" and f>=9600) or (mode=="switch" and f>=9450))
        actor=raw[slot*128:]
        a,b=(status_panel.screenshot(d,str(f)) for d in (before,after))
        boxes=[(x*16,y*16-2,(x+w)*16,y*16+30) for x,y,w,_ in status_panel.FIELDS+((17,2,8,""),(29,2,2,""))]
        boxes.extend((digits.hp.BOX,*digits.lp.BOXES,*digits.wp.BOXES,*digits.BOXES))
        if mode!="group" and (f<=9480 or f==9600):
            check_panel(image,titles,actor,b)
        diff=ImageChops.difference(a,b)
        for box in boxes:
            diff.paste(0,box)
        for j in range(raw[0x319]):
            y=30+64*j
            diff.paste(0,(32,y,112,y+68))
        check(not diff.getbbox(),f"Unexpected neighboring pixels at {f}")
    check((before/"10440.bin").read_bytes()[0x32f]==1,"Item not consumed")
    return dict(states=2641,actors=79,updates=32 if mode=="group" else 16,panels=len(visible))


def native_number(raw,pos,n):
    value=""
    for i in range(n):
        tile=struct.unpack_from("<H",raw,pos+2*i)[0]&1023
        if tile==0 and not value:
            continue
        check(2<=tile<=38 and tile%4==2,"Non-numeric native tile")
        value+=str((tile-2)//4)
    check(bool(value),"Expected a visible value")
    return int(value)


def verify_group(before,after,image,titles):
    raw=(after/"9480.bin").read_bytes()
    for f in range(9490,9677):
        old=(before/f"{f}.map").read_bytes()
        actor=bytearray(raw[128 if f>=9588 else 0:][:128])
        for at,pos,n in ((24,306,2),(26,426,3),(28,554,3)):
            actor[at]=native_number(old,pos,n)
            check(actor[at+1]==native_number(old,pos+2*n+2,n),"Changed point capacity")
        current=(after/f"{f}.live").read_bytes()
        expected=payload(image,titles,actor)
        check(current[:1344]==expected[:1344],f"Dynamic target upload at {f}")
        if f>=9492:
            check(current[1344:]==expected[1344:],f"Static labels at {f}")
        packet=(after/f"{f}.map").read_bytes()
        digits.lp._lp_map(packet,tuple(actor[24:26]),True)
        for at,pos,tiles in ((26,426,(0,0x238,0x23c)),(28,554,(0,0x248,0x24c))):
            digits._mapped(packet,pos,tiles,digits.wp._palette(actor[at:at+2]))
    return 187


def folders(root,mode):
    left,right=("ctrl","trial") if mode=="group" else ("before","a")
    return root/mode/left,root/mode/right


def verify(root=ROOT):
    base=(pine.ROOT/"test.sfc").read_bytes()
    image=apply(base)
    titles=sources(image)
    results={mode:verify_pair(mode,*folders(root,mode),image,titles) for mode in CASES}
    results["group"]["consecutive_frames"]=verify_group(*folders(root,"group"),image,titles)
    return results


def gallery(root=ROOT):
    report=verify(root)
    content=['''<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Inventory target panel</title>
<style>
html{background:#111923;color:#eef4f5;font:16px/1.55 system-ui}
body{max-width:1100px;margin:auto;padding:2vw}b,small,summary{color:#ffda94}p{max-width:84ch}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1em}
figure{margin:0;background:#1e2c37}figcaption,td,th{padding:.5em;text-align:left}
img{display:block;width:100%;height:auto;image-rendering:pixelated}td,th{border-bottom:1px solid #42606a}
</style><main><h1>Inventory · Choose a recipient</h1>
<p>The right panel now uses the labels and ten-pixel HP, LP, WP and MP spacing from Equipment.
Defense, individual stats and weapon levels retain their original digits. The party list at left is
unchanged in this trial. Open any image for its full-size Mesen capture.</p>''']
    scenes=(("restore",9600,"Katarina after using a Twig of Life","Her LP and WP have recovered. HP shows the field maximum."),
            ("restore",9150,"Before recovery","One LP and one WP appear in red. B cancels this selection."),
            ("switch",9450,"Choosing a second recipient","An assisted Julian record exercises 999 HP and a three-digit MP maximum. The item goes to Julian."),
            ("switch",9600,"After selecting Julian","The second member has 26 WP. The first still has one."),
            ("group",9630,"Barrier Stone · second recipient","This group item restores both members. Video RAM checks track all three counters on every recovery frame."),
            ("normal",9690,"Back in Inventory","One of two Skill Salts remains."))
    for mode,frame,heading,detail in scenes:
        content.append(f"<h2>{heading}</h2><p>{detail}</p><section>")
        for tag,path in zip(("Pine · current","English target trial"),folders(root,mode)):
            src=(path/f"{frame}.png").relative_to(root)
            content.append(f'<figure><figcaption><b>{tag}</b> · frame {frame}</figcaption>'
                           f'<a href="{src}"><img src="{src}" alt="{tag} {heading}"></a></figure>')
        content.append("</section>")
    content.append('''<h2>Source wording</h2><p>The prototype reuses the current Equipment wording.
The remaster calls skill points SP. Both Equipment and this panel say WP.
The English title comes directly from the matching Steam title record.</p>
<table><tr><th>Steam system</th><th>Japanese</th><th>Steam English</th><th>Trial</th></tr>''')
    for a,b,ja,en,name in SYSTEM:
        content.append(f'<tr><td>{a} / {b}</td><td>{ja}</td><td>{en}</td><td>{name}</td></tr>')
    content.append(f'''</table><p><small>{sum(v["states"] for v in report.values()):,} matching state samples ·
{sum(v["actors"] for v in report.values())} matching actor and bag snapshots ·
{report["group"]["consecutive_frames"]} consecutive group updates checked · private fac1c8db</small></p></main></html>''')
    path=root/"index.html"
    path.write_text("".join(content),encoding="utf-8")
    return path
