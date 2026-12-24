"""Paired item targeting with high-resolution party figures on both images."""
from concurrent.futures import ThreadPoolExecutor
import struct

from . import item_target as target, party_digits
from .remaster import check

r=target.r
ROOT=r.WORK/"item-target-join"
SHA="5b6124b1efe134b500d01a51476518e237893cacf37fcdb16fba8bd63908170f"
BASE="73cbb573d586cacb6edd9536cb8616b85ffc300d488b148e5e4959b40c3f3ad2"
CART=r.WORK/"ash/base/test.sfc"
PARTY=((0x57f91,0x57f95),(0x5d038,0x5d045),(0x5d06b,0x5d078),(0x5da2b,0x5da30),
       (0x5e7000,0x5ea000),(0x5f0000,0x5ffa00))


def control(image,*,candidate=SHA):
    """Revert just the exact target patch while retaining party names and numbers."""
    check(r.sha(image)==candidate,"Wrong joined item target image")
    pine=party_digits.ROM.read_bytes()
    compact=party_digits.build(pine)
    check(r.sha(compact)==party_digits.SHA and all(compact[a:b]==image[a:b] for a,b in PARTY),
          "Changed party figure code, glyphs or hooks")
    out=bytearray(image)
    for offset,data in target.edits(pine):
        end=offset+len(data)
        check(image[offset:end]==data,"Joined image is missing the expected recipient patch")
        out[offset:end]=pine[offset:end]
    result=target.pine.join.banner.checksum(out)
    if candidate==SHA:
        check(r.sha(result)==BASE,"Wrong isolated control")
    return result


def replay(root,image,*,candidate=SHA):
    base=control(image,candidate=candidate)
    def run(mode):
        for d,cart in zip(target.folders(root,mode),(base,image)):
            target.capture(d,cart)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,("group","normal","restore","switch")))


def mask(data):
    """Decode four eight-pixel tiles as they appear in Mesen's 512x448 capture."""
    check(len(data)==64 and not any(data[1::2]),"Wrong party numeral depth")
    return {(x,2*y+dy) for x in range(32) for y in range(7) for dy in (0,1)
            if data[(x//8)*16+2*(y+1)] & (128>>(x%8))}


def party_screen(folder,image,frame,count):
    vram=(folder/f"{frame}.vram").read_bytes()
    raw=(folder/f"{frame}.bin").read_bytes()
    check(len(vram)==65536 and len(raw)==1280 and raw[0x319]==count,"Changed party size or snapshot")
    shot=target.status_panel.screenshot(folder,str(frame))
    for index in range(count):
        hp,lp,maximum=struct.unpack_from("<HBB",raw,128*index+22)
        lp&=127
        maximum&=127
        first=0xfe+32*index
        pal=0x2000 if lp==maximum else 0x2800 if 4*lp<=maximum else 0x2400
        offset=0xb14e+256*index
        check(struct.unpack_from("<8H",vram,offset)==(0x21a6,0x2000+first,0x2002+first,0x2000,
              pal+0x1a8,pal+first+4,pal+first+6,0x2000),"Changed party digit map or warning colors")
        for start in (offset-128,offset-64):
            check(vram[start+12:start+16]==b"\0 "*2,"Visible name padding overlaps digits")
        y=80+64*index
        for column,tile,n,attr in ((128,first,hp,0x2000),(192,first+4,lp,pal)):
            data=party_digits.tiles(image,n)
            check(vram[16*tile:16*tile+64]==data,"Wrong compact party upload")
            color={0x2000:(8,8,8),0x2400:(0,0,255),0x2800:(255,0,0)}[attr]
            check(party_digits.foreground(shot,column,y,48,color)==mask(data),
                  f"Changed party figure at {frame}, row {index+1}")


def joined_history(mode,folder):
    rows=(folder/"trace.tsv").read_bytes().splitlines(keepends=True)
    data=b"".join(row for row in rows if b"\tpanel\t" not in row)
    if mode in ("group","switch"):
        # With compact left digits this one initial field-menu sample
        # matches the single-member route instead of the two-member one.
        point=b"7891\tstate\t3001 391B 0250 0128 0070 003C 0091 1A01 "
        point+=b"02E9" if mode=="group" else b"02E0"
        point+=b" 30 28 01 00 00\n"
        check(data.count(point)==1,"Unexpected two-member menu timestamp")
        original=data.replace(point,point.replace(b" 28 01 ",b" FF 08 "))
    else:
        original=data
    check(r.sha(original)==target.HISTORY[mode],"Changed inventory control timeline")
    return r.sha(data)


def verify(root,image,*,candidate=SHA):
    prior=control(image,candidate=candidate)
    titles=target.sources(image)
    reports={}
    for mode in target.CASES:
        left,right=target.folders(root,mode)
        history=joined_history(mode,left)
        report=target.verify_pair(mode,left,right,image,titles,base=r.sha(prior),candidate=candidate,history=history)
        count=2 if mode in ("group","switch") else 1
        for folder in (left,right):
            for frame in (8100,9600,10110):
                party_screen(folder,image,frame,count)
        report["party_rows"]=count*6
        if mode=="group":
            report["consecutive_frames"]=target.verify_group(left,right,image,titles)
        reports[mode]=report
    return dict(sha256=candidate,base=r.sha(prior),cases=reports)


def gallery(root,image,*,candidate=SHA):
    report=verify(root,image,candidate=candidate)
    cases=report["cases"]
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Inventory · Party and recipient</title>
<style>
body{background:#101b23;color:#f1f4f3;font:17px/1.5 system-ui;max-width:1120px;margin:auto;padding:2vw}
b,small{color:#f3d384}p{max-width:80ch}h2{margin-bottom:0}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1em}
figure{margin:0;background:#1f313d}figcaption{padding:.5em}
img{display:block;width:100%;height:auto;image-rendering:pixelated}
@media(max-width:660px){section{grid-template-columns:1fr}}
</style><main><h1>Inventory · Party and recipient</h1>
<p>Both builds use the compact party figures on the left. Compare the selected character’s
details on the right. The English version reuses Equipment’s labels and ten-pixel HP, LP, WP and MP
spacing. Weapon levels and the individual stat numbers keep their original spacing.</p>''']
    scenes=(
        ("switch",9450,"Choosing Julian","The second member has 999 HP, 7/10 LP, 1/26 WP and 10/100 MP. These are assisted values for testing width and color."),
        ("switch",9600,"Using Skill Salts","Julian now has 26 WP. Katarina keeps her original point total."),
        ("restore",9150,"Katarina before using a Twig of Life","Low LP appears in red on both sides of the menu. B cancels the first attempt."),
        ("restore",9600,"Katarina after recovery","The second attempt restores 10 LP and 26 WP."),
        ("group",9630,"Barrier Stone during group recovery","The game restores the two recipients in sequence. Screenshot presentation can lag the counters in video memory. The verifier checks every update in video memory."),
        ("normal",9690,"Back in Inventory","One of the original two Skill Salts remains. The Steam description calls skill points SP. The Equipment and recipient panels both say WP."))
    for mode,tick,title,caption in scenes:
        parts.append(f'<h2>{title}</h2><p>{caption}</p><section>')
        for path,tag in zip(target.folders(root,mode),("Japanese details","English details")):
            src=(path/f"{tick}.png").relative_to(root)
            parts.append(f'<figure><figcaption><b>{tag}</b> · frame {tick}</figcaption>'
                         f'<a href="{src}"><img src="{src}" alt="{title} · {tag}"></a></figure>')
        parts.append('</section>')
    parts.append(f'''<p>{sum(v["states"] for v in cases.values()):,} matching samples ·
{sum(v["actors"] for v in cases.values())} matching inventory and party snapshots ·
{sum(v["party_rows"] for v in cases.values())} compact party rows checked ·
{cases["group"]["consecutive_frames"]} consecutive group frames</p>
<small>Mesen · control {report["base"][:8]} · trial {candidate[:8]}</small></main></html>''')
    out=root/"index.html"
    out.write_text("".join(parts),encoding="utf-8")
    return out
