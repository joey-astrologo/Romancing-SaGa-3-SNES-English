"""Isolated forest spell command, speech and status sprite study."""
from contextlib import closing
import sqlite3
import struct

from PIL import Image, ImageChops
from . import popup_outcomes as sprites, popup_status as cards
from . import battle_brook, name_entry, regression as r, spell_menu, weapon_skill_audit as base
from .remaster import check

ROOT=r.WORK/"combat-art"
CART=base.CART
PARENT=base.PARENT
HOOKS=((0x3fe634,"c220a5aa","5c00505b"),(0x3fee90,"5cdaaafe","5c80505b"))
CODE=0x5b5000
DEFAULT_GAP=3
SIDES={None:"control",3:"trial",1:"tight"}


def tiles(gap=DEFAULT_GAP):
    check(gap in (1,3),"Unreviewed spacing")
    command=battle_brook.tiles("Squall",4,False)
    ink,_=battle_brook.latin.compose("Squall",battle_brook.batch.FONT)
    speech=bytearray(b"\0\xff"*128)
    for x,y in ink:
        x+=15-gap
        i=128*(y//8)+16*(x//8)+2*(y%8)
        mask=128>>(x%8)
        speech[i]|=mask
        speech[i+1]^=mask
    return command[16:144]+command[160:],bytes(speech)


def edits(image,*,gap=DEFAULT_GAP):
    check(r.sha(image)==PARENT,"Expected private Inventory build")
    check(image[0x3d2f36:0x3d2f40]==bytes.fromhex("8e8be5aa505050505050"),"Wrong Squall record")
    check(image[CODE:CODE+0x800]==image[0x1b5000:0x1b5800],"Used mirror")
    command,speech=tiles(gap)
    code=name_entry.assemble("combat_art")
    check(len(code)<=0x100 and len(command)==len(speech)==256,"Unexpected label size")
    chunks=[(CODE,code.ljust(0x100,b"\0")+command+speech)]
    for pos,before,after in HOOKS:
        check(image[pos:pos+4]==bytes.fromhex(before),"Changed prior reader")
        chunks.append((pos,bytes.fromhex(after)))
    return sorted(chunks)


def apply(image,*,gap=DEFAULT_GAP):
    cart=bytearray(image)
    for p,b in edits(image,gap=gap):
        cart[p:p+len(b)]=b
    total=sum(cart)&65535
    for p in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,p,total^65535,total)
    check(r.sha(cart)==TRIAL[gap] and sum(cart)&65535==total,"Unexpected Squall trial")
    return bytes(cart)


def capture(folder,image):
    spell_menu.capture(folder,image,script="combat_art.lua",tavern_hold=5850,last=15101)

TRIAL={3:"559afb09edd44eaf2cbe9c0505c92e2407ba1da75a495be1eecb0afa223beee4",
       1:"5fbc68766b0771fdfec99fe8cf68bd69ab6ac64c1f17052bbab7a203124c29e8"}


def bubble(before,after,gap):
    expected=before.copy()
    ink,width=battle_brook.latin.compose("Squall",battle_brook.batch.FONT)
    letters={(144+15-gap+x,151+y) for x,y in ink}
    mark={(190,y) for y in range(151,167) if before.getpixel((204,y))==(24,)*3}
    check(len(mark)==9 and 189-max(x for x,y in letters)==gap,"Changed exclamation or gap")
    for y in range(151,167):
        for x in range(144,208):
            expected.putpixel((x,y),(24,)*3 if (x,y) in letters|mark else (123,107,90))
    check(expected.tobytes()==after.tobytes(),"Unexpected speech, actor or scene difference")
    return len(letters)


def spacing(root):
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Squall punctuation</title><style>
body{margin:16px auto;max-width:1500px;padding:12px;background:#171927;color:#eee;font:16px/1.5 system-ui}
h1,h2{color:#ffd899}h2{font-size:1.2rem;margin:10px 0}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.crop{width:100%;aspect-ratio:112/48;overflow:hidden;margin:10px 0 18px;position:relative}
.crop img{position:absolute;left:-108.928571%;top:-283.33333%;width:228.571429%;max-width:none}
img{image-rendering:pixelated;width:100%;display:block}a{color:#a8cfe1}
@media(max-width:900px){.grid{grid-template-columns:1fr}section{max-width:580px}}
</style><h1>Squall! · Punctuation spacing</h1>
<p>Three Mesen captures at frame 11199. The gap counts empty pixel columns between the last letter and
the exclamation mark. The tighter option moves the word two pixels to the right. The bubble and
punctuation stay in place between English options.</p>
<p>All three enlargements show the same 112 × 48 area. Select any picture for the original frame.</p>
<div class="grid">''']
    control=root/"paired/control"
    for path,gap,title in (("paired/control",None,"Original Japanese bubble"),
                           ("paired/tight",1,"A · One-pixel gap"),
                           ("paired/trial",3,"B · Three-pixel gap (current)")):
        d=root/path
        check((d/"sha256.txt").read_text().strip()==(TRIAL[gap] if gap else PARENT),"Wrong bubble capture")
        if gap:
            check((d/"combat.bin").read_bytes()==(control/"combat.bin").read_bytes(),"Battle drift")
            with Image.open(control/"11199-label.png") as a,Image.open(d/"11199-label.png") as b:
                bubble(a.convert("RGB"),b.convert("RGB"),gap)
        src=path+"/11199-label.png"
        html.append(f'<section><h2>{title}</h2><a href="{src}"><div class="crop">'
                    f'<img alt="{title}, enlarged" src="{src}"></div><img alt="{title}" src="{src}"></a></section>')
    html.append('</div><p>Both English options use the same Bold letters and the game’s exclamation mark. '
                'All three runs spent 1 MP and matched the sampled combat state.</p></html>')
    (root/"spacing.html").write_text("\n".join(html)+"\n")


def source(image):
    check(spell_menu.NAME==(0x2f36,10,"Squall") and image[0x3e9582]==136
          and struct.unpack_from("<HH",image,0x3d6110)==(0xc68,0xc76)
          and image[0x3d6e68:0x3d6e76]==bytes.fromhex("22 fa c5 20 e1 21 a1 20 f1 7c 21 a0 21 9d"),
          "Changed Squall pointers")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT raw,decoded,archive_ja,archive_en FROM slots "
                        "WHERE category='skills' AND slot=191").fetchall()
    check(rows==[(image[0x3d2f36:0x3d2f40],"スコール","スコール","Squall")],"Ambiguous spell name")
    old=cards.build(r.rom_bytes())
    for start,n in [(0x22f9be,104)]+[(p,size) for p,size,_ in cards.RECORDS]:
        check(image[start:start+n]==old[start:start+n],"Changed popup tiles")
    check(image[0x1bcab:0x1bcaf]==bytes.fromhex("26 28 2a 2c"),"Changed animation")


def replay(root,image):
    """Use a fresh private directory. All runs are serial."""
    source(image)
    for gap,side in SIDES.items():
        d=root/"paired"/side
        rom=image if gap is None else apply(image,gap=gap)
        capture(d,rom)
        capture(d/"ordinary-attack",rom)
        for key in ("ordinary","blind"):
            spell_menu.capture(d/key,rom,script="combat_icons.lua")


def picture(path):
    with Image.open(path) as image:
        check(image.size==(256,224),"Unexpected screenshot dimensions")
        return image.convert("RGB")


def command(before,after):
    box=(32,31,96,47)
    diff=ImageChops.difference(before,after)
    check(diff.getbbox(),"Command unchanged")
    diff.paste(0,box)
    check(not diff.getbbox(),"Changed command outside label")
    ink,_=battle_brook.latin.compose("Squall",battle_brook.batch.FONT)
    edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-set(ink)
    crop=after.crop(box)
    for tone,expected in ((222,set(ink)),(24,edge)):
        check({(i%64,i//64) for i,c in enumerate(crop.getdata()) if c==(tone,)*3}==expected,
              "Incorrect Squall command pixels")
    return len(ink),len(edge)


def check_lines(control,trial):
    lines=(control/"labels.tsv").read_text().splitlines()
    check(len(lines)==183 and r.sha((control/"labels.tsv").read_bytes())==
          "d37296aed02e46bbd4acc140baed0dab0d1ce4c98ab2538ed7808db0ab2499a3","Changed forest labels")
    # Only the native exclamation cursor may change. Its scratch value survives
    # subsequent damage draws until the next fully initialized text operation.
    for i in range(64,86):
        fields=lines[i].split()
        check(fields[3]==("1315" if i==64 else "131D"),"Unexpected cursor origin")
        fields[3]="1313" if i==64 else "131B"
        lines[i]=" ".join(fields)
    check(lines==(trial/"labels.tsv").read_text().splitlines(),"Battle call or cursor drift")
    for name,size in (("trace.tsv",None),("use.tsv",None),("combat.bin",6456800),("state.bin",9135254)):
        data=(control/name).read_bytes()
        check(data and (not size or len(data)==size) and data==(trial/name).read_bytes(),f"Changed {name}")
    log=(trial/"use.tsv").read_text().splitlines()
    check(all(line in log for line in ("10570 battle C2384F FD2F36 6 6 74 88",
                                        "11181 battle C2CC1A FD2F36 5 6 74 88",
                                        "12335 battle C2E09C FD9A5E 5 6 0 0","15100 done")),
          "Unexpected MP or enemy HP")


def check_buffers(control,trial,gap):
    cmd,speech=tiles(gap)
    for key,offset,mask in (("10571-C2380F",0,b""),("10572-C23817",0xa40,cmd),
                            ("11181-C2CC1A",0,b""),("11181-C2CC1E",0x2920,speech)):
        data=bytearray((control/(key+".bin")).read_bytes())
        if mask:
            data[offset:offset+128]=mask[:128]
            data[offset+512:offset+640]=mask[128:]
        check(len(data)==0x3000 and data==(trial/(key+".bin")).read_bytes(),
              f"Unexpected staging buffer {key}")


def attack(control,trial):
    paths=[d/"ordinary-attack" for d in (control,trial)]
    for name,digest in (("labels.tsv","74147692b2e1e2d21b379cae36566e6bf7a24be00118789405ac2af563cd8d25"),
                        ("combat.bin","c6806ccfc62de820311a902a98ab608db8c9e0f8804b3458e946b7e1fe8f48fd")):
        check(all(r.sha((d/name).read_bytes())==digest for d in paths),"Ordinary attack drift")
    for t in range(10900,10960):
        a,b=[(d/f"{t}-oam.bin").read_bytes() for d in paths]
        check(a==b and len(a)==544,f"STUN sprite timing changed at {t}")
        if t==10940:
            check(list(sprites.oam.objects(a))[17:20]==[(17+i,152+i*8,144,102+i*2,58,0) for i in range(3)],
                  "Changed settled STUN")
    a,b=[picture(d/"10940-stun.png") for d in paths]
    check(a.tobytes()==b.tobytes(),"Changed settled STUN pixels")


def icons(control,trial,image,assisted):
    name="blind" if assisted else "ordinary"
    a,b=[d/name for d in (control,trial)]
    log=(a/"icons.tsv").read_text()
    expected=["10400 initial 04 0000"]
    if assisted:
        expected+=["10400 assist 2286 80","10790 write C1BF6C 02"]
        # 10794 has no draw call. OAM retains its previous sprite.
        for t in range(10790,10843):
            if t!=10794:
                expected.append(f"{t} status {((t-10802)//12)%4:02X} 02 8002 0000")
    else:
        expected.append("10790 write C1BF6C 00")
    check(log==(b/"icons.tsv").read_text() and log.splitlines()==expected+["10861 done"],
          f"{name} status flow changed")
    for t in (*range(10580,10598),*range(10790,10861)):
        data=(a/f"{t}.bin").read_bytes()
        check(len(data)==3104 and data==(b/f"{t}.bin").read_bytes(),f"{name} sprite drift at {t}")
        entries=[s for s in sprites.oam.objects(data[:544]) if s[2]<224 and 0x26<=s[3]<=0x2e]
        want=[]
        if 10591<=t<=10597:
            want=[(1,6,32,46,50,0)]
        elif assisted and 10792<=t<=10843:
            tile=0x26+2*(((t-10804)//12)%4)
            want=[(2,162,123,tile,34,0)]
        check(entries==want,f"{name} frame {t} sprite assignment")
        if want:
            check(data[1056:]==image[0x26f200:0x26fa00],"Changed OBJ source")
            if t in (10595,10801,10811,10823,10835):
                pattern={}
                sprites.sprite(data,entries[0],pattern)
                for d in (a,b):
                    frame=picture(d/f"{t}.png")
                    check(len(pattern)==(139 if t==10595 else 40) and
                          all(frame.getpixel(xy)==color for xy,color in pattern.items()),
                          f"Incorrect {name} icon in {d} at {t}")


def verify(root,image):
    source(image)
    check(r.sha(image)==PARENT,"Unexpected Inventory image")
    control=root/"paired/control"
    for gap,side in SIDES.items():
        trial=root/"paired"/side
        for sub in ("","ordinary","ordinary-attack","blind"):
            check((trial/sub/"sha256.txt").read_text().strip()==(TRIAL[gap] if gap else PARENT),
                  f"Wrong {side} cartridge in {sub}")
        if not gap:
            continue
        check_lines(control,trial)
        check_buffers(control,trial,gap)
        check(command(*(picture(d/"command.png") for d in (control,trial)))==(181,158),"Changed command")
        check(bubble(picture(control/"11199-label.png"),picture(trial/"11199-label.png"),gap)==181,
              "Changed speech")
        attack(control,trial)
        for assisted in (False,True):
            icons(control,trial,image,assisted)
    return dict(forest_frames=2800,stun_frames=60,icon_frames=178,spell_mp=1,gaps=[1,3])


def gallery(root,image):
    result=verify(root,image)
    spacing(root)
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Forest battle · Squall and status graphics</title><style>
body{max-width:1060px;background:#131c25;color:#eff8f1;font:17px/1.55 system-ui;margin:auto;padding:16px}
h1,h2,h3{color:#ffdf96;line-height:1.2}h2{margin:36px 0 12px}h3{font-size:1.1rem}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
a{color:#afeaff}img{display:block;image-rendering:pixelated;width:100%}
.crop{overflow:hidden;position:relative;aspect-ratio:5/3;margin-bottom:10px}
.crop img{position:absolute;width:640%}section{background:#1f2d38;padding:0 16px 16px;border-radius:8px}
@media(max-width:700px){.grid{grid-template-columns:1fr}}
</style><h1>Forest battle · Squall and status graphics</h1>
<p>Julian’s opening, recorded in Mesen. Thomas cast Squall under controller input.
All three runs spent one spell point, defeated both enemies and matched the sampled party and battle state.
Select any image for the original frame.</p>
<p><a href="spacing.html">Compare the Japanese bubble and both English punctuation options at equal scale</a></p>
<h2>Thomas’s command and announcement</h2>
<p>The menu keeps the original JP label, cost and cursor. The English spell name follows the remaster.
The exclamation mark comes from the original game.</p><div class="grid">''']
    def shot(title,path,crop=None):
        src=f"paired/{path}.png"
        image=f'<img src="{src}" alt="{title}">'
        zoom=""
        if crop:
            x,y=crop
            zoom=(f'<div class="crop"><img alt="Detail" src="{src}" '
                  f'style="left:{-x*100/40}%;top:{-y*100/24}%"></div>')
        html.append(f'<section><h3>{title}</h3><a href="{src}">{zoom}{image}</a></section>')
    choice=SIDES[DEFAULT_GAP]
    for key,title in (("command","Command · 10593"),("11199-label","Announcement · 11199")):
        shot("Inventory · "+title,"control/"+key)
        shot("Trial · "+title,choice+"/"+key)
    html.append('''</div><h2>Existing STUN and menu pointer</h2>
<p>The ordinary attack branch shows the settled STUN word. Its three bouncing sprites matched across
60 frames. Tile 2E is the white glove at the left of the command row.</p><div class="grid">''')
    shot("STUN · 10940",choice+"/ordinary-attack/10940-stun",(152,136))
    shot("Menu glove · 10595",choice+"/ordinary/10595",(0,28))
    html.append('''</div><h2>Blind animation · assisted</h2>
<p>Only this branch sets a status bit in memory before combat. The game draws glinting glasses
on Khalid. Four sprite IDs form the animation. The already translated BLIND popup is a separate graphic.</p>
<div class="grid">''')
    for t,tile in ((10801,"2C"),(10811,"26"),(10823,"28"),(10835,"2A")):
        shot(f"Tile {tile} · {t}",f"{choice}/blind/{t}",(150,118))
    html.append("</div></html>")
    (root/"index.html").write_text("\n".join(html)+"\n")
    return result
