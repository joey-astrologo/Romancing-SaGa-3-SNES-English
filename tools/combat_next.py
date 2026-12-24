"""Private Water of Life command and announcement on Pine with Radom."""
from contextlib import closing
import sqlite3
import struct
import zlib

from . import battle_maple, combat_art as art, combat_mp as mp, pine_radom as parent
from .remaster import check

r=art.r
CART=parent.ROOT/"test.sfc"
ROOT=r.WORK/"combat-next"
CODE=0x5b5300
SHA="eca4a0de55babb40b588142d0c4b5089240bf4941cc01f4b788c7b029b17341c"
# Keep the nonmatching branch timing in the existing command/speech readers.
# BIT #D0B7 tests bits clear in both FD:0308 and FD:2F40 pointers.
# BIT #D031 does the same for 28CE and 2F40. Assembly checks complete IDs.
HOOKS=[
    (0x19fab1,"d0","90"),
    (0x19fab7,"c90803","89b7d0"),
    (0x19fabe,"68a90485","5c00535b"),
    (0x3fe634,"c220a5aa","5c80535b"),
    art.HOOKS[1],
    (0x2a0f86,"c9ce28","8931d0"),
    (0x2a0f8b,"a57ec913","5ce0535b"),
    (0x2a0fdb,"c9ce28","8931d0"),
    (0x2a0fe0,"a59ec93d","5c48535b"),
    (0x19fad4,"c9ce28","8931d0"),
    (0x19fad9,"a57ac913","5c20575b"),
]

def source(image):
    art.source(image)
    for start,stop,digest in battle_maple.ROUTINES:
        check(r.sha(image[start:stop])==digest,"Changed native speech frame or actor lookup")
    mp.terminology()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT s.offset,s.raw,s.decoded,t.ja,t.en FROM slots s JOIN strings t "
                        "ON t.category=s.category AND t.id=s.slot+1 "
                        "WHERE s.category='skills' AND s.slot=192").fetchall()
    check(rows==[(0x3d2f40,image[0x3d2f40:0x3d2f4a],"生命の水","生命の水","Water of Life")],
          "Changed Water of Life record")


def edits(image):
    check(r.sha(image)==parent.SHA,"Expected Pine with Radom")
    source(image)
    code=art.name_entry.assemble("combat_next")
    check(image[CODE:CODE+0x500]==image[CODE-0x400000:CODE-0x400000+0x500],"Expansion space in use")
    cmd=art.battle_brook.tiles("Water of Life",5,False)
    # Preserve the left rail too. The first kanji reaches x30–31.
    speech=bytearray(b"\0\xff"*192)
    for x,y in art.battle_brook.latin.compose("Water of Life",art.battle_brook.batch.FONT)[0]:
        x+=8
        j=y//8*192+x//8*16+y%8*2
        speech[j]|=128>>(x%8)
        speech[j+1]^=128>>(x%8)
    check(len(code)==1206 and not any(code[0x140:0x420]),"Code overlaps tile strips")
    squall=art.name_entry.assemble("combat_art").ljust(0x100,b"\0")+b"".join(art.tiles(3))
    check(image[art.CODE:CODE]==image[art.CODE-0x400000:CODE-0x400000] and len(squall)==768,"Occupied Squall space")
    check(image[mp.POS:mp.POS+16]==mp.JP,"Changed JP")
    chunks=[(art.CODE,squall+code[:0x140]+cmd+speech+code[0x420:]),(mp.POS,mp.MP)]
    for addr,old,new in HOOKS:
        check(image[addr:addr+len(old)//2]==bytes.fromhex(old),f"Changed hook {addr:x}")
        chunks.append((addr,bytes.fromhex(new)))
    return sorted(chunks)


def apply(image):
    cart=bytearray(image)
    for p,b in edits(image):
        cart[p:p+len(b)]=b
    total=sum(cart)&65535
    for p in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,p,total^65535,total)
    check(r.sha(cart)==SHA and sum(cart)&65535==total,"Unexpected Water of Life trial")
    return bytes(cart)


def overlay(image):
    """Apply to a related Pine join after checking every touched source byte."""
    base=CART.read_bytes()
    cart=bytearray(image)
    check(len(cart)==len(base),"Expected an expanded image")
    source(image)
    for pos,data in edits(base):
        check(image[pos:pos+len(data)]==base[pos:pos+len(data)],f"Spell conflict at {pos:06X}")
        cart[pos:pos+len(data)]=data
    return parent.pine.join.banner.checksum(cart)


def replay(root,base,image):
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        art.capture(d,rom)
        art.spell_menu.capture(d/"water",rom,script="combat_next.lua")


def command(before,after,spell):
    # Only the cold Squall capture has a stable backdrop. Compare all opaque
    # cost and lettering pixels on both routes, including the left margin.
    ink,_=art.battle_brook.latin.compose(spell,art.battle_brook.batch.FONT)
    edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    width=64 if spell=="Squall" else 80
    for tone,want in ((222,ink),(24,edge)):
        color=(tone,)*3
        got={(x,y) for x in range(-2,width) for y in range(16)
             if after.getpixel((x+32,y+31))==color}
        check(got==want,f"Changed {spell} letters, outline or rail")
        masks=[{i for i,c in enumerate(im.crop((192,15,240,23)).getdata()) if c==color}
               for im in (before,after)]
        check(masks[0] and masks[0]==masks[1],"Shifted spell cost")
    for tile,im in ((mp.JP,before),(mp.MP,after)):
        for i in range(8):
            for x in range(8):
                if tile[2*i]&(128>>x):
                    tone=24 if tile[2*i+1]&(128>>x) else 222
                    check(im.getpixel((184+x,15+i))==(tone,)*3,"Wrong cost mark")
    return len(ink),len(edge)


def water_bubble(before,after):
    ink,_=art.battle_brook.latin.compose("Water of Life",art.battle_brook.batch.FONT)
    letters={(144+x,151+y) for x,y in ink}
    mark={(218,y) for y in range(151,167) if before.getpixel((204,y))==(24,)*3}
    check(len(mark)==9 and 217-max(x for x,y in letters)==3,"Changed punctuation gap")
    for y in range(151,167):
        for x in range(134,236):
            check(after.getpixel((x,y))==((24,)*3 if (x,y) in letters or (x,y) in mark else (123,107,90)),
                  "Changed spoken Water of Life pixels")
    diff=art.ImageChops.difference(before,after)
    diff.paste(0,(132,146,240,172))
    check(not diff.getbbox(),"Unexpected changes outside speech frame")


def _expected(base,ash):
    if ash:
        from . import ash_spells
        if ash=="items":
            from . import ash_items
            check(r.sha(base)==ash_items.BASE,"Wrong Ash item control")
            image=ash_spells.overlay(base)
            check(r.sha(image)==ash_items.SHA,"Wrong Ash item combination")
            return image
        check(ash is True and r.sha(base)==ash_spells.CONTROL,"Wrong Ash spell control")
        return ash_spells.overlay(base)
    return overlay(base)


def verify(root,base,image,*,ash=False):
    check(image==_expected(base,ash),"Unexpected spell trial")
    a,b=root/"control",root/"trial"
    for d,rom in ((a,base),(b,image)):
        for sub in (d,d/"water"):
            check((sub/"sha256.txt").read_text().strip()==r.sha(rom),"Wrong spell capture")
    art.check_lines(a,b)
    art.check_buffers(a,b,3)
    check(art.bubble(art.picture(a/"11199-label.png"),art.picture(b/"11199-label.png"),3)==181,
          "Incorrect Squall bubble")
    check(command(art.picture(a/"command.png"),art.picture(b/"command.png"),"Squall")==
          (181,158),"Wrong Squall size")
    a,b=a/"water",b/"water"
    # Pin both complete traces. The only differences are glyph count, window
    # size and speech origin. Timings, pointers, actor and MP remain exact.
    for d,digest in ((a,"0b99fb17c8ae03ea4bf32c21ba202bd6f7683e8115598128eb14c0b08b6d7a6c"),
                     (b,"765d3bf68943b4805c9765d3a6e08b756d5ba724388a9f597c3cc69fa79df755")):
        check(r.sha((d/"next.tsv").read_bytes())==digest,"Changed assisted inputs, layout or timing")
        data=(d/"battle.bin").read_bytes()
        check(len(data)==2800*2306 and r.sha(data)==
              "cdf64a95c86652236257a5b49065e15818ab1108f1d7e900b5c99de4f57da6f8",
              "Changed Water of Life combat state")
    clocks=[[(t,pc) for t,pc,_,_ in map(str.split,(d/"clocks.tsv").read_text().splitlines())] for d in (a,b)]
    check(clocks[0]==clocks[1] and ("11559","C2CC1E") in clocks[1] and ("11560","C2CC37") in clocks[1],
          "Announcement crossed a frame")
    # The two command strips include the left edge to clear the native
    # first kanji. The announcement shares the native punctuation renderer.
    for start,end,src,dst,width in (("10571-C2380F","10572-C23817",0x5b5440,0xa30,176),
                                     ("11559-C2CC1A","11559-C2CC1E",0x5b55a0,0x2910,192)):
        buf=bytearray((b/(start+".bin")).read_bytes())
        for row in range(2):
            p=dst+512*row
            buf[p:p+width]=image[src+width*row:src+width*(row+1)]
        check(len(buf)==12288 and buf==(b/(end+".bin")).read_bytes(),"Spell transfer escaped strips")
    # A small change in frame width can change the animation seen behind
    # the transparent row. Check the entire opaque left/right frame instead.
    before,after=[art.picture(d/"command.png") for d in (a,b)]
    for x in (*range(24,30),*range(96,102)):
        for y in range(31,47):
            check(before.getpixel((x,y))==after.getpixel((x if x<30 else x+16,y)),
                  "Changed command frame")
    check(command(before,after,"Water of Life")==
          (302,316),"Wrong Water of Life size")
    water_bubble(art.picture(a/"speech.png"),art.picture(b/"speech.png"))
    return {"sha256":r.sha(image),"spells":2,"battle_frames":5600,"gap":3,"cost":1}


def follow(root,image):
    for n in range(8):
        parent.pine.forest.capture(root,"forest",image,n,follow=True)


def compare_item(a,b,n):
    """Keep the first battle, party, inventory and menu return under strict comparison."""
    f=parent.pine.forest
    spent,cleared,end=f.EVENTS[n]
    check(len(a)==len(b)==f.STRIDE*(end+2571-f.FIRST),"Incomplete forest trace")
    reference=f.check_route(a,n,"control")
    # During the field reload, the game reuses parts of the retired enemy
    # records as graphics staging. Only the measured two-byte differences pass.
    expected={0:[(14324,0x78a,34,65),(14324,0x78b,25,0)],
              6:[(13515,0x5a2,33,255),(13515,0x5a3,28,255)]}.get(n,[])
    changed=[]
    for t in range(f.FIRST,end+1221):
        i=(t-f.FIRST)*f.STRIDE
        left,right=a[i:i+f.SIZE],b[i:i+f.SIZE]
        if left!=right:
            changed.extend((t,j,x,y) for j,(x,y) in enumerate(zip(left,right)) if x!=y)
            check(changed==expected,"Changed first combat, inventory, party, event, RNG or return")
    check(changed==expected and a[:(cleared-f.FIRST+1)*f.STRIDE]==b[:(cleared-f.FIRST+1)*f.STRIDE],
          "Unexpected field transfer or first battle difference")
    first=next((t for t in range(cleared,end+2571)
                if f.sample(a,t,0,f.STRIDE)!=f.sample(b,t,0,f.STRIDE)),None)
    roam=next((t for t in range(end,end+2571)
               if f.sample(a,t,f.SIZE+0xa20,128)!=f.sample(b,t,f.SIZE+0xa20,128)),None)
    load=next((t for t in range(end+1221,end+2571)
               if f.sample(b,t,0x847,4)==bytes((255,8,9,255))),None)
    group=[] if load is None else [int.from_bytes(f.sample(b,load+50,0x514+128*i,2),"little") for i in range(5)]
    return dict(item=n,spent=spent,cleared=cleared,field=end,first=first,roaming=roam,
                next_before=reference["next"],next_after=load,hp_before=reference["hp"],hp_after=list(filter(bool,group)))


def verify_follow(root,image):
    check(r.sha(image)==SHA,"Expected private Water of Life candidate")
    result=[]
    for n in range(8):
        a,b=[d/"forest"/str(n) for d in (parent.ROOT,root)]
        check((a/"image.sha256").read_text().strip()==parent.SHA and
              (b/"image.sha256").read_text().strip()==SHA,"Wrong item replay")
        data=[zlib.decompress((d/"party.z").read_bytes()) for d in (a,b)]
        outcome=compare_item(*data,n)
        outcome["screens_changed"]=[name for name in ("field","back","roaming","later")
                                    if (a/(name+".png")).read_bytes()!=(b/(name+".png")).read_bytes()]
        result.append(outcome)
        for key in ("intro","before","command","target","action","victory","party","gear","bag"):
            name=key+".png"
            check((a/name).read_bytes()==(b/name).read_bytes(),f"Item {n} changed {key}")
    return result


def gallery(root,base,image,*,ash=False):
    info=verify(root,base,image,ash=ash)
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas · Two forest spells</title><style>
body{background:#152230;color:#eff6fc;max-width:1120px;margin:auto;padding:18px;font:17px/1.55 system-ui}
a{color:#cfeaff}h1,h2,h3{color:#ffde9c;line-height:1.2}h3{font-size:1.14rem}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
section{background:#1d3241;padding:0 16px 16px;border-radius:10px}
img{width:100%;image-rendering:pixelated;display:block}
.crop{position:relative;overflow:hidden;margin-bottom:16px;aspect-ratio:128/48}
.crop img{position:absolute;width:200%}
@media(max-width:700px){.grid{grid-template-columns:1fr}}
</style><h1>Thomas · Two forest spells</h1>
<p>Before and after in Mesen. Both spells use their full Steam names and cost one MP. Both use
three empty pixel columns before the game’s exclamation mark. Select an image for the original frame.</p>''']
    for path,name,bubble,desc in (
        ("water/","Water of Life","speech","Assisted command list. The test substitutes this spell for Squall "
          "when the game prepares Thomas’s command. The command and bubble each grow by one cell. "
          "The selected ally starts at full health."),
        ("","Squall","11199-label","Controller input from power-on. The original frame sizes are retained.")):
        html.append(f'<h2>{name}</h2><p>{desc}</p><div class="grid">')
        for file,title,x,y in (("command","Command · 10593",0,12),
                               (bubble,"Announcement · "+("11577" if path else "11199"),120,136)):
            for side,caption in (("control","Before"),("trial","After")):
                src=f"{side}/{path}{file}.png"
                html.append(f'<section><h3>{caption} · {title}</h3><a href="{src}">'
                            f'<div class="crop"><img src="{src}" style="left:{-100*x/128}%;top:{-100*y/48}%" '
                            f'alt="{name} detail"></div><img src="{src}" alt="{name} · {caption}"></a></section>')
        html.append("</div>")
    html.append('''<p>All 5,600 paired combat frames matched the recorded actors, party data and RNG bytes.
The isolated spell test also checks the announcement timing, costs, victory and the left edge of each row.</p>
</html>''')
    (root/"index.html").write_text("\n".join(html)+"\n")
    return info


def bosses(root,base,image):
    """Read the transferred window offsets and reuse the assisted Cedar script."""
    from . import event_direct, post_combat as post
    for key,relative,length in (("A16",0x85,19),("6E6",0x7e,144)):
        for side,rom in (("control",base),("trial",image)):
            table=parent.pine.army.directory_trial.TABLE
            pos=table+int(key,16)*event_direct.SLOT.size
            low,bank,high=event_direct.SLOT.unpack_from(rom,pos)
            start=low+(bank<<16)
            n=start+relative
            payload=rom[n:n+length]
            check(low+relative+length<high and rom[n+length] in (0x2b,0x2c),"Changed pause")
            audit={"events":{key:{"start":f"{start:06X}"}}}
            events={key:{"passages":[dict(line=post.SCENES[key],relative=relative,payload=payload.hex())]}}
            d=root/"bosses"/side
            d.mkdir(exist_ok=True,parents=True)
            post.replay(d,(None,rom,audit,events),key,"menus",cedar=True)
            (d/("menus"+key)/"sha256.txt").write_text(r.sha(rom)+"\n")


def verify_bosses(root,base,image,*,ash=False):
    from . import post_combat as post
    check(image==_expected(base,ash),"Changed boss image")
    results={}
    for key,starts in (("A16",(9486,10312,10955)),("6E6",(8397,9147,10140,10647))):
        a,b=[root/"bosses"/s/("menus"+key) for s in ("control","trial")]
        expected=[f"{t+delay} {pc} 28CE {x} 0006" for t in starts for delay,pc,x in
                  ((0,"C2CC1A","0D13"),(int(key=="A16"),"C2CC1E","0D14"))]
        for d,rom in ((a,base),(b,image)):
            check((d/"sha256.txt").read_text().strip()==r.sha(rom),"Wrong boss image")
            battle_maple.verify_buffers(d)
            check((d/"announcements.tsv").read_text().splitlines()==expected,"Doppelslasher timing")
            rows=[row.split() for row in (d/"trace.tsv").read_text().splitlines()]
            post.verify_setup(rows,key,True)
            post.health(rows,key,True)
        for file in ("trace.tsv","targets.tsv","script.tsv","speech.png","reply.bin"):
            check((a/file).read_bytes()==(b/file).read_bytes(),f"Changed {key} {file}")
        battle_maple.verify_menu(art.picture(a/"menu.png"),art.picture(b/"menu.png"))
        results[key]=len(starts)
    return results
