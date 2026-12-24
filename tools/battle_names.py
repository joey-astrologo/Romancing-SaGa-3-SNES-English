"""Custom protagonist names in battle headers, on top of the Commands keyboard trial."""
from . import batch, cartridge, name_entry, regression as r
from .remaster import check
import struct


def edits(image):
    code=name_entry.assemble("battle_names")
    check(len(code)<=0x800 and code[0x100]==0xda,"Battle name code overflow")
    for pos,payload in ((cartridge.FINAL_WIDTHS,batch.WIDTHS),(cartridge.TRIAL_MASKS,batch.MASKS)):
        check(image[pos:pos+len(payload)]==payload,"Expected dialogue Bold")
    check(all(image[0x52D00+name_entry.CODES[c]]==batch.CODES[c]
              for c in name_entry.UPPER+name_entry.LOWER),"Expected English keyboard")
    check(image[0x237A5:0x237A9]==bytes.fromhex("22 85 B5 FE") and
          image[0x237CB:0x237CF]==bytes.fromhex("22 DA AA FE"),"Changed battle name calls")
    check(image[0x3FF800:0x3FF800+len(code)]==bytes([255])*len(code),"Occupied battle name storage")
    return [(0x237A5,bytes.fromhex("22 00 F8 FF")),(0x237CB,bytes.fromhex("22 00 F9 FF")),(0x3FF800,code)]


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    total=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,total^65535,total)
    return bytes(out)


CASES = dict(full="Abcdefgh",wide="WWWWWWWW",caps="IIIIIIII",narrow="Iiiiiiii",seam="AAAAAAAA",edge="Zz",single="I")


def capture(root,image,*,state=None,name=None):
    import tempfile
    import os
    import subprocess
    from pathlib import Path
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power-on fixture")
    root.mkdir()
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=root) as private:
        target=Path(private)/"names.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER),RS_BATTLE="1",RS_SYNC_OPENING="1",
                   RS_ABILITY="1",RS_LAST="12365",RS_COMMANDS=str(r.TEST/"battle_techniques.lua"),
                   RS_WINDOWS=str(r.TEST/"battle_names.lua"))
        if state is None:
            script="opening.lua"
            env["RS_NAME_CHECKPOINT"]="1"
        else:
            script="battle_names_case.lua"
            env.update(RS_STATE=str(state),RS_NAME_BYTES=name_entry.encode(name.ljust(8)).hex())
        with (root/"run.log").open("w") as log:
            result=subprocess.run([r.MESEN,"--testrunner","--timeout=220",target,r.TEST/script],
                                  cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
        check(result.returncode==0 and target.read_bytes()==image,f"Name replay failed in {root}")
    (root/"sha256.txt").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    def work(key):
        target=base if key.startswith("before-") or key=="control" else image
        if key in ("control","default"):
            capture(root/key,target)
        else:
            state=root/("control" if key.startswith("before-") else "default")/"battle.mss"
            capture(root/key,target,state=state,name=CASES[key.removeprefix("before-")])
        print(key,flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(work,("default","control")))
        list(pool.map(work,[*CASES,"before-full","before-wide"]))


def layout(text):
    from . import latin
    check(1<=len(text)<=8 and text[0] in name_entry.UPPER and
          all(c in name_entry.UPPER+name_entry.LOWER for c in text),"Invalid English battle name")
    ink,width=latin.compose(text,batch.FONT)
    outline={(x+dx,y+dy) for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    return ink,outline,width,max(3,(width+15)//16)


def staged(original,text):
    check(len(original)==1024,"Incomplete actor staging buffer")
    result=bytearray(original)
    ink,outline,_,cells=layout(text)
    for x,y in ink|outline:
        check(0<=x<16*cells and 0<=y<16,"Clipped name")
        i=64+(x//8)*16+(y//8)*512+(y%8)*2
        bit=128>>(x%8)
        result[i]|=bit
        if (x,y) in outline:
            result[i+1]|=bit
        else:
            result[i+1]&=~bit
    return bytes(result)


def opaque(path):
    from PIL import Image
    with Image.open(path) as frame:
        check(frame.size==(256,224),"Wrong battle resolution")
        im=frame.convert("RGB")
    palette={(222,222,222):1,(24,24,24):2}
    return {(x,y):palette[color] for y in range(98) for x in range(256)
            if (color:=im.getpixel((x,y))) in palette}


def expected_screen(control,text):
    ink,outline,_,cells=layout(text)
    right=32+16*cells
    expected=dict(control)
    for y in range(3,27):
        for x in range(24,118):
            expected.pop((x,y),None)
            if x>=right+6 or 30<=x<right and 7<=y<23:
                continue
            old=x if x<32 else x+96-right if x>=right else 48
            if (old,y) in control:
                expected[x,y]=control[old,y]
    for pixels,color in ((ink,1),(outline,2)):
        for x,y in pixels:
            expected[x+32,y+7]=color
    return expected


def verify_headers(folder,control,text):
    rows=(folder/"headers.tsv").read_text().splitlines()
    refs=(control/"headers.tsv").read_text().splitlines()
    sources=("FD14A0","7EF300","FD1488","FD1490","FD1498","FD14A0","7EF300","FD1488")
    check(len(rows)==len(refs)==24,"Incomplete battle header traces")
    for i,source in enumerate(sources):
        replacement=text if source=="7EF300" else None
        for index,pc in enumerate(("C237A9","C237CB","C237CF")):
            n=3*i+index
            frame,call,ptr,width=refs[n].split()
            check((call,ptr)==(pc,source),"Changed battle actor or draw sequence")
            if replacement:
                cells=layout(replacement)[3]
                # The widest frame takes an extra tick to prepare, but
                # drawing still finishes on the original tick.
                tick=int(frame)+(pc=="C237CB" and cells==5)
                check(rows[n]==f"{tick} {pc} {source} {cells}","Changed player width or completion")
            else:
                check(rows[n]==refs[n],"Changed native actor timing")
        filename=f"{i+1:02d}-c237cf.bin"
        before=(folder/f"{i+1:02d}-c237cb.bin").read_bytes()
        expected=staged(before,replacement) if replacement else (control/filename).read_bytes()
        check((folder/filename).read_bytes()==expected,f"Changed staged name, frame or WP for actor {i+1}")


def verify(root,base,image):
    from . import ability, battle_techniques
    check(image==apply(base),"Mismatched keyboard control")
    control=root/"control"
    screens={key:opaque(control/f"{key}.png") for key in ("longsword","sarah","thomas")}
    costs=("hand_axe","tomahawk","remaining","wolf","fairy","throw","damage")
    reference={key:r.screenshot(control/f"{key}.png") for key in costs}
    for case in ("control","default",*CASES,"before-full","before-wide"):
        folder=root/case
        digest=r.sha(base if case=="control" or case.startswith("before-") else image)
        check((folder/"sha256.txt").read_text().strip()==digest,f"Changed image in {case}")
        rows=r.read_trace(folder)
        check(rows[-1]==(12365,"done","0"),f"Incomplete battle in {case}")
        if case not in ("control","default"):
            encoded=name_entry.encode(CASES[case.removeprefix("before-")].ljust(8))
            check(rows[0]==(10400,"name",encoded.hex()),"Wrong checkpoint name")
        if case.startswith("before-"):
            headers=(folder/"headers.tsv").read_text().splitlines()
            check(headers[3:6]==["10564 C237A9 7EF300 8","10566 C237CB 7EF300 8","10568 C237CF 7EF300 8"],
                  "Changed old custom-name draw")
            check(opaque(folder/"longsword.png")!=screens["longsword"],"Missing old custom header")
            continue
        ability.verify_combat(rows)
        check((folder/"staging.tsv").read_text().splitlines()==battle_techniques.expected_trace(),
              f"Changed command timing in {case}")
        check(battle_techniques.verify_rows(folder)==18,"Changed command staging")
        text=CASES.get(case)
        verify_headers(folder,control,text)
        for key,ref in screens.items():
            expected=expected_screen(ref,text) if text and key=="longsword" else ref
            check(opaque(folder/f"{key}.png")==expected,f"Changed name, border or cost in {case} {key}")
        for key,ref in reference.items():
            check(r.screenshot(folder/f"{key}.png")==ref,f"Changed {key} in {case}")
    return {text:dict(width=layout(text)[2],cells=layout(text)[3]) for text in CASES.values()}


def gallery(root):
    import base64
    html=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Battle names in Bold</title>
<style>body{background:#10191e;color:#eef4ee;font:17px/1.45 system-ui;max-width:1024px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}h2{font-size:1.2em}img{width:100%;image-rendering:pixelated;display:block}
small,figcaption{color:#b9d6ca}figure{margin:0}section{display:grid;gap:12px;grid-template-columns:1fr 1fr}
figcaption{padding-bottom:.4em}@media(max-width:540px){section{grid-template-columns:1fr}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · JULIAN’S FIRST BATTLE</small><h1>Battle names in Bold</h1>
<p>The top left panel now reads the English keyboard’s saved letters. Its frame adjusts to the name.
The command list below and the WP panel on the right keep their positions.</p>
<p>These captures use a test checkpoint. Only the eight player-name bytes were changed before combat.
Use a separate save for the keyboard trial.</p>"""]
    def pair(title,first,second):
        html.append(f"<h2>{title}</h2><section>")
        for file,caption in (first,second):
            data=base64.b64encode((root/(file+".png")).read_bytes()).decode()
            html.append(f'<figure><figcaption>{caption}</figcaption><img alt="{title} · {caption}" '
                        f'src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")

    def example(case):
        name=CASES[case]
        _,_,width,cells=layout(name)
        return case+"/longsword",f"{name} · {width} pixels in {cells} cells"
    for case in ("full","wide"):
        pair(CASES[case],("before-"+case+"/longsword","Previous · Japanese glyph lookup"),example(case))
    pair("Narrow letters",example("caps"),example("narrow"))
    pair("Tile boundaries",example("seam"),example("edge"))
    pair("Default and shortest",("default/longsword","Julian · original Japanese default"),example("single"))
    pair("Ellen’s WP",("full/tomahawk","Tomahawk selected · 1/10"),("full/remaining","Next turn · 1/9"))
    pair("Other party members",("full/sarah","Sarah · original name"),("full/thomas","Thomas · original name"))
    html.append("</body></html>")
    (r.WORK/"battle-names.html").write_text("\n".join(html),encoding="utf-8")


def main():
    import tempfile
    from pathlib import Path
    from . import command_preview
    _,trial=command_preview.builds()
    base=name_entry.apply(*trial[:2])
    image=apply(base)
    root=Path(tempfile.mkdtemp(dir=r.WORK,prefix="battle-names-"))
    print(root,flush=True)
    replay(root,base,image)
    print(verify(root,base,image))
    gallery(root)


if __name__=="__main__":
    main()
