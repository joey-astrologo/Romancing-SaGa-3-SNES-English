"""Private MP tile for the spell cost in Thomas's battle command."""
from contextlib import closing
import sqlite3
import struct
from . import combat_art as art, regression as r, spell_menu
from .remaster import check

POS=0x3ef9c0
JP=bytes.fromhex("0000 3f11 3f15 3f11 ff57 fc14 fcfc 0000")
MP=bytes.fromhex("0000 ff51 ff15 ff11 ff57 fc54 fcfc 0000")
ROOT=art.ROOT/"mp"
DIGEST={
    art.TRIAL[1]:"80e937a00f946a58bd31afd63bf921133008ad24fefe6c853bc400d5768cb312",
    art.TRIAL[3]:"acff2660acd82f742cd349cea404f2ac4db7986d925093a19a0f52f8a313cd08",
}


def terminology():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT id,ja,en FROM strings WHERE category='system' AND ja='JP' ORDER BY id").fetchall()
    check(rows==[(i,"JP","MP") for i in (382,483,523,553)],"Changed Steam cost labels")
    return rows


def apply(image):
    check(r.sha(image) in art.TRIAL.values(),"Expected Squall trial")
    check(image[POS:POS+16]==JP,"Changed native JP")
    rom=bytearray(image)
    rom[POS:POS+16]=MP
    total=sum(rom)&65535
    for p in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",rom,p,total^65535,total)
    check(r.sha(rom)==DIGEST[r.sha(image)],"Unexpected MP trial digest")
    return bytes(rom)


def replay(root,image):
    """Replay both cartridges in fresh paths, then measure tile reads from checkpoints."""
    for side,rom in (("control",image),("trial",apply(image))):
        d=root/side
        art.capture(d,rom)
        spell_menu.capture(d/"cost",rom,script="combat_mp.lua")


def cost_frame(before,after):
    expected=before.copy()
    for row,(old,new) in enumerate(zip(JP[::2],MP[::2])):
        for col in range(8):
            point=(184+col,15+row)
            bit=128>>col
            if old&bit:
                check(before.getpixel(point)==((24 if JP[row*2+1]&bit else 222),)*3,
                      "Changed JP source pixel")
            if new&bit:
                expected.putpixel(point,((24 if MP[row*2+1]&bit else 222),)*3)
    check(expected.tobytes()==after.tobytes(),"Unexpected MP or shifted cost")
    return sum(a!=b for a,b in zip(before.getdata(),after.getdata()))


def verify(root,image,*,control=None):
    terminology()
    a=control or root/"control"
    b=root/"trial"
    for d,rom in ((a,image),(b,apply(image))):
        for sub in (d,d/"cost"):
            check((sub/"sha256.txt").read_text().strip()==r.sha(rom),"Changed MP trial")
        lines=[]
        for t,address in ((10444,0xfef8c0),(10534,0xfef8c0),(10574,0xfef9c0)):
            for i in range(16):
                pc="FEABD6" if i%2 else "FEABCF"
                at=address+i
                lines.append(f"{t} {pc} {at:06X} {rom[at-0xc00000]:02X}")
        check((d/"cost/cost.tsv").read_text().splitlines()==lines,"Changed WP or MP access")
    for name in ("labels.tsv","trace.tsv","use.tsv","combat.bin","state.bin"):
        check((a/name).read_bytes()==(b/name).read_bytes(),f"Battle drift in {name}")
    check((b/"combat.bin").stat().st_size==6456800 and (b/"state.bin").stat().st_size==9135254
          and "11181 battle C2CC1A FD2F36 5 6 74 88" in (b/"use.tsv").read_text().splitlines(),
          "Unexpected battle sample")
    for kind,pos,size in (("wram",0x8770,131072),("vram",0x4570,65536)):
        for t in (10455,10593):
            old,new=[(d/f"cost/{t}-{kind}.bin").read_bytes() for d in (a,b)]
            expected=bytearray(old)
            if t==10593:
                for line in range(8):
                    i=pos+line*2
                    mask=MP[line*2]
                    expected[i]=mask
                    expected[i+1]=(old[i+1]&~mask)|MP[line*2+1]
            check(new==expected and len(new)==size,f"Changed {kind} outside tile")
    # Check the settled cold capture in full. Checkpoint screenshots can catch
    # another phase of the moving background beneath the transparent panel.
    check(art.picture(a/"11199-label.png").tobytes()==art.picture(b/"11199-label.png").tobytes(),
          "Changed announcement")
    check(cost_frame(art.picture(a/"command.png"),art.picture(b/"command.png"))==7,"Cost mark size")
    for t in (10455,10593):
        for d in (a,b):
            reference=art.picture((a/"cost/10455.png") if t==10455 else d/"command.png")
            frame=art.picture(d/f"cost/{t}.png")
            for color in ((222,)*3,(24,)*3):
                masks=[{i for i,p in enumerate(im.crop((184,15,240,23)).getdata()) if p==color}
                       for im in (reference,frame)]
                check(masks[0] and masks[0]==masks[1],"Changed cost or number placement")
    return {"rom_bytes":5,"pixels":7,"spell_cost":1,"available":6,"after":5}


def gallery(root,image,*,control=None):
    import os
    result=verify(root,image,control=control)
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Spell cost · JP and MP</title>
<style>
body{background:#152231;color:#f7f5ed;font:17px/1.55 system-ui;max-width:1100px;margin:auto;padding:18px}
h1,h2{color:#ffe0ac;line-height:1.25}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}
section{background:#1e3142;padding:0 14px 14px;border-radius:9px}img{width:100%;image-rendering:pixelated;display:block}
.crop{position:relative;width:100%;aspect-ratio:96/32;overflow:hidden;margin-bottom:20px}
.crop img{width:266.66666667%;position:absolute;left:-166.66666667%;top:0}
@media(max-width:700px){.grid{grid-template-columns:1fr}}
</style><h1>Spell cost · JP and MP</h1>
<p>Thomas selects Squall in the forest. These Mesen captures show the same frame and zoom.
Only seven pixels change. The P, slash and numbers stay in place. Select a picture for the full frame.</p>
<div class="grid">''']
    for d,title in ((control or root/"control","Original · JP"),(root/"trial","Steam terminology · MP")):
        src=os.path.relpath(d/"command.png",root)
        html.append(f'<section><h2>{title}</h2><a href="{src}"><div class="crop"><img src="{src}" '
                    f'alt="Enlarged {title}"></div><img src="{src}" alt="{title}"></a></section>')
    html.append('''</div><h2>Cost and battle outcome</h2>
<p>Thomas spends 1 point and has 5 left in both runs. Every sampled battle record matches.
The earlier WP display also matches pixel for pixel.</p>
<div class="grid"><section><h2>WP · unchanged</h2><img src="trial/cost/10455.png" alt="Sarah’s WP"></section>
<section><h2>Cast · unchanged</h2><img src="trial/11199-label.png" alt="Thomas casts Squall"></section></div></html>''')
    (root/"index.html").write_text("\n".join(html)+"\n")
    return result
