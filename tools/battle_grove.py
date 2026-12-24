"""Bold battle headers for unmodified protagonist and party names."""
import struct

from . import battle_names, name_entry, party_names, regression as r
from .remaster import check

NAMES=party_names.NAMES
REPLACEMENTS={}
CODE=0x1890C0
TABLE=0x1891C0
TILES=0x189200
MORE=0x19ED40
HOOK=0x237CB


def pack(image):
    check(r.sha(image[0x3D1480:0x3D14C0])=="1ab1166bb4c3005f7ee649aff0125e9d087e2965e6b7160bfb180f457e81b222",
          "Changed default actor records")
    index=bytearray()
    tiles=(bytearray(),bytearray())
    for actor,text in enumerate(NAMES):
        count=len(party_names.defaults(image,actor).rstrip(b"P"))
        check(battle_names.layout(text)[2]<=16*count,"Actor wider than the native frame")
        # Keep the native left edge. The Japanese glyph outline can
        # extend into the edge tile, so redraw that tile as well.
        n=count*32+16
        data=tiles[actor>=6]
        base=MORE if actor>=6 else TILES
        index.extend(struct.pack("<BBHHH",count,0xC0+(base>>16),n-2,(base&65535)+len(data)+2*n-2,0))
        blank=b"\0\x55\0\xaa"*256
        out=battle_names.staged(blank,text)
        for pos in (64,576):
            data.extend(bytes.fromhex("fc85fc86")*4+out[pos:pos+n-16])
    return bytes(index),bytes(tiles[0]),bytes(tiles[1])


def edits(image):
    old=name_entry.assemble("battle_names")
    check(image[0x3FF800:0x3FF800+len(old)]==old and image[0x237A5:0x237A9]==bytes.fromhex("22 00 f8 ff"),
          "Changed custom name renderer")
    code=name_entry.assemble("battle_grove")
    index,data,more=pack(image)
    check(len(code)<=TABLE-CODE and len(data)==1536 and len(index)==64 and len(more)==512,"Grove storage overflow")
    spans=[(CODE,code),(TABLE,index),(TILES,data),(MORE,more)]
    for p,v in spans:
        check(image[p:p+len(v)]==b"\xff"*len(v),"Occupied Grove storage")
    check(image[HOOK:HOOK+4]==bytes.fromhex("22 00 f9 ff"),"Changed draw call")
    return [(HOOK,bytes.fromhex("22 c0 90 d8")),*spans]


def apply(image):
    out=bytearray(image)
    for p,v in edits(image):
        out[p:p+len(v)]=v
    crc=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,crc^65535,crc)
    return bytes(out)


CUSTOM=("wide","narrow")
MEMBERS=(4,0,1,2,3,4,0,1)
SOURCES=("FD14A0","7EF300","FD1488","FD1490","FD1498","FD14A0","7EF300","FD1488")


def cases(image):
    return {**{NAMES[i]:(i,party_names.defaults(image,i)) for i in (5,6,7)},
            "other":(0,party_names.defaults(image,5))}


def capture_short(folder,image,state,actor,raw):
    import os
    from pathlib import Path
    import subprocess
    import tempfile
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"header.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_STATE=str(state.resolve()),
                   RS_NAME_BYTES=raw.hex(),RS_ACTOR=str(actor),
                   RS_COMMANDS=str(r.TEST/"battle_techniques.lua"),RS_WINDOWS=str(r.TEST/"battle_names.lua"))
        with (folder/"run.log").open("w") as log:
            run=subprocess.run([r.MESEN,"--testrunner","--timeout=75",target,r.TEST/"battle_grove.lua"],
                               env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=90)
        check(run.returncode==0 and target.read_bytes()==image,"Header replay failed")
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    def side(name,cart):
        path=root/name
        path.mkdir(parents=True)
        battle_names.capture(path/"default",cart)
        state=path/"default"/"battle.mss"
        for case in CUSTOM:
            battle_names.capture(path/case,cart,state=state,name=battle_names.CASES[case])
        for case,(actor,raw) in cases(cart).items():
            capture_short(path/case,cart,state,actor,raw)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(side,name,cart) for name,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


def check_screen(control,trial,key,text,image):
    # The scenery moves under the translucent checkerboard. Keep every
    # opaque pixel, including the old frame, weapon panel and WP display.
    expected=battle_names.opaque(control/f"{key}.png")
    if text:
        count=len(party_names.defaults(image,NAMES.index(text)).rstrip(b"P"))
        ink,outline,_,_=battle_names.layout(text)
        for x in range(30,32+16*count):
            for y in range(7,23):
                expected.pop((x,y),None)
        for pixels,color in ((ink,1),(outline,2)):
            for x,y in pixels:
                expected[x+32,y+7]=color
    actual=battle_names.opaque(trial/f"{key}.png")
    if key=="khamsin":
        # Mesen can sample the lower rows before their upload completes
        # at 10503. Only accept a fully empty block or the exact control
        # pattern, and still verify every staged command row.
        for screen in (expected,actual):
            block=bytes(screen.pop((x,y),0) for y in range(55,98) for x in range(256))
            check(not any(block) or r.sha(block)[:24]=="411776f8fa43e64c4c916dda",
                  "Changed Khamsin lower rows")
    check(actual==expected,f"Changed actor, frame or WP on {trial}/{key}")


def verify(root,base,image):
    from . import ability, battle_techniques
    check(apply(base)==image,"Expected only Grove actor header edits")
    result=dict(headers=0,screens=0,commands=0,combat=0)
    extra=cases(base)
    for case in ("default",*CUSTOM,*extra):
        control,trial=(root/side/case for side in ("control","trial"))
        for folder,cart in ((control,base),(trial,image)):
            check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong actor cartridge")
        a,b=(r.read_trace(folder) for folder in (control,trial))
        check(a==b,f"Changed {case} combat trace")
        if case in extra:
            actor,raw=extra[case]
            check(a==[(tick,"actor",f"{actor} {actor} {raw.hex()}") for tick in (10401,10600)],
                  "Wrong test actor or altered name")
            lead=None if case=="other" else NAMES[actor]
            panels=2
        else:
            check(a[-1]==(12365,"done","0"),f"Incomplete first battle on {case}")
            if case in CUSTOM:
                encoded=name_entry.encode(battle_names.CASES[case].ljust(8))
                check(a[0]==(10400,"name",encoded.hex()),"Unexpected custom name")
            ability.verify_combat(b)
            result["combat"]+=len(ability.COMBAT)
            lead=None if case in CUSTOM else NAMES[0]
            panels=8
        headers=(control/"headers.tsv").read_text().splitlines()
        check(headers==(trial/"headers.tsv").read_text().splitlines() and len(headers)==3*panels,
              f"Changed header timing on {case}")
        for i,actor in enumerate(MEMBERS[:panels],1):
            text=NAMES[actor] if actor else lead
            for j,pc in enumerate(("C237A9","C237CB","C237CF")):
                _,call,source,width=headers[3*i-3+j].split()
                check((call,source)==(pc,SOURCES[i-1]),f"Changed header call on {case}/{i}")
                if text:
                    count=len(party_names.defaults(base,NAMES.index(text)).rstrip(b"P"))
                    check(int(width)==count,"Changed frame width")
            before=f"{i:02d}-c237cb.bin"
            after=f"{i:02d}-c237cf.bin"
            buf=(control/before).read_bytes()
            check(len(buf)==1024 and buf==(trial/before).read_bytes(),"Changed actor staging input")
            expected=battle_names.staged(buf,text) if text else (control/after).read_bytes()
            check((trial/after).read_bytes()==expected,f"Changed name or frame tiles on {case}/{i}")
            result["headers"]+=1
        shots=[("khamsin",NAMES[4]),("longsword",lead)]
        if panels==8:
            shots.extend((("hand_axe",NAMES[1]),("tomahawk",NAMES[1]),("sarah",NAMES[2]),
                          ("thomas",NAMES[3]),("remaining",NAMES[1])))
        for key,text in shots:
            check_screen(control,trial,key,text,base)
            result["screens"]+=1
        expected=battle_techniques.expected_trace()[:18 if panels==2 else 54]
        for folder in (control,trial):
            check((folder/"staging.tsv").read_text().splitlines()==expected,"Changed command timings")
        for i in range(1,len(expected)//3+1):
            path=f"{i:02d}-c23817.bin"
            check((control/path).read_bytes()==(trial/path).read_bytes(),"Changed weapon or skill row")
            result["commands"]+=1
    return result


def gallery(root,target):
    from base64 import b64encode
    html=['<!doctype html><meta charset=utf-8><title>Battle names · Grove</title>',
          '<style>body{background:#192536;color:#eff5ff;font:16px/1.5 system-ui;max-width:1040px;margin:auto}'
          'section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}h2{color:#ffe197}'
          'img{display:block;width:100%;image-rendering:pixelated}summary{cursor:pointer}'
          '.header{aspect-ratio:256/28;object-fit:cover;object-position:top}figcaption{padding:.3em 0}</style>',
          '<h1>Names in the battle command header</h1>',
          '<p>The first five comparisons follow Julian’s opening encounter with the starting party. '
          'The name panel keeps its original size, including Sarah’s two-cell frame.</p>']

    def pair(case,key,title):
        html.append(f'<h2>{title}</h2><section>')
        for side,caption in (("control","Control"),("trial","Grove")):
            data=b64encode((root/side/case/f"{key}.png").read_bytes()).decode()
            img=f'<img alt="{title}, {caption}" src="data:image/png;base64,{data}">'
            html.append(f'<figure><figcaption>{caption}</figcaption>')
            html.append(img.replace("<img ",'<img class="header" ' if key=="khamsin" else '<img '))
            html.append('</figure>')
        html.append('</section>')

    pair("default","khamsin","Khalid · top panel")
    for i,key in ((0,"longsword"),(1,"hand_axe"),(2,"sarah"),(3,"thomas")):
        pair("default",key,NAMES[i])
    html.append('<h2>Additional default names</h2><p>These three tests temporarily change the player '
                'and battle actor IDs together with the eight name bytes in the same encounter.</p>')
    for name in NAMES[5:]:
        pair(name,"longsword",name)
    html.append('<h2>Custom names and mismatches</h2><p>The English keyboard examples should match '
                'their controls. The last case gives Julian the original Japanese bytes for Mikhail. '
                'It stays in Japanese because the actor ID and default name differ.</p>')
    for key in CUSTOM:
        pair(key,"longsword",battle_names.CASES[key])
    pair("other","longsword","Different actor’s original name")
    target.write_text("".join(html))
