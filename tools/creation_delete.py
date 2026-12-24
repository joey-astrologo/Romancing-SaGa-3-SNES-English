"""Materialize the displayed English name on first B. Preserve untouched defaults."""
from concurrent.futures import ThreadPoolExecutor
import struct
from . import creation_back, creation_cedar as cedar, creation_labels as labels, maple_names
from . import name_entry, party_names, regression as r, roster, status_panel
from .remaster import check


def edits(image):
    original=name_entry.assemble("creation_cedar")
    replacement=name_entry.assemble("creation_delete")
    check(image[cedar.CODE:cedar.CODE+len(original)]==original and len(replacement)<=len(original),
          "Unexpected keyboard erase span")
    native=r.rom_bytes()
    # Maple changed the cursor tile at C5:8EEF. Keep the native decrement,
    # blank fill, queue submission and empty-name branch.
    check(image[cedar.ERASE:cedar.ERASE+5]==bytes.fromhex("22 08 ed e6 ea") and
          image[cedar.ERASE+5:0x58F24]==native[cedar.ERASE+5:0x58EEF]+b"\xfa\x03"+native[0x58EF1:0x58F24],
          "Changed keyboard decrement")
    check(image[0x3d1480:0x3d14c0]==native[0x3d1480:0x3d14c0],"Changed actor defaults")
    table=b"".join(name_entry.encode(name.ljust(8)) for name in party_names.NAMES)
    check(len(table)==64 and image[party_names.TABLE:party_names.TABLE+64]==table,
          "Changed English actor table")
    return [(cedar.CODE,replacement.ljust(len(original),b"\xea"))]


def apply(image):
    cart=bytearray(image)
    for pos,data in edits(image):
        cart[pos:pos+len(data)]=data
    total=sum(cart)&65535
    for pos in range(0xffdc,len(cart),0x400000):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    return bytes(cart)


def combine(parent):
    original=name_entry.assemble("creation_cedar")
    image=parent[1]
    result=roster.combine(parent,edits(image)+creation_back.edits(image),lineage="creation_keyboard",
                          replacements={cedar.CODE:r.sha(original)})
    check(result[1]==creation_back.apply(apply(image)),"Inconsistent keyboard fixes")
    return result


def replay(root,image):
    root.mkdir(parents=True,exist_ok=True)
    def run(i):
        cedar.capture(root/labels.ROUTES[i],image,i,driver="creation_delete.lua")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,range(8)))


def verify(root,image):
    for i,name in enumerate(labels.ROUTES[:8]):
        folder=root/name
        check((folder/"image.sha256").read_text().strip()==r.sha(image) and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong creation cartridge or seed")
        trace=r.read_trace(folder)
        actor=labels.ACTORS[i]
        default=image[0x3d1480+8*actor:0x3d1488+8*actor]
        check(trace[0]==(0,"sram","8192") and trace[-1]==(1100,"done","1100") and
              [t for t,k,v in trace if k=="edit"]==list(range(560,1101,30)),"Missing edit observations")
        for t,k,row in trace:
            if k!="edit":
                continue
            text=(name if t<600 else name[:-((t-590)//30)] if t<870 else
                  {890:"A",920:"AA",950:"A",980:"",1010:""}.get(t,"B"))
            raw=default if t<600 else name_entry.encode(text.ljust(8))
            count=len(raw.rstrip(b"\x50"))
            check(row==f"{actor:02X} {count:02X} {raw.hex().upper()}",f"Changed {name} at {t}")
            screen=status_panel.screenshot(folder,str(t))
            next_key="" if t<600 or t>=1050 else "A" if t<990 else "B"
            maple_names.field(screen,112 if t<1050 else 368,46,text,next_key)
    return 8*19


def gallery(root):
    items=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rowan · Name entry</title>
<style>body{background:#101920;color:#ecefe9;max-width:1100px;margin:3em auto;
font:17px/1.45 system-ui;padding:0 1em}h1,h2,a{color:#ffdb97}p{max-width:74ch}
figure{margin:0}figcaption,small{color:#b6d8d1;margin:.5em 0}section{display:grid;
gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}
img{width:100%;image-rendering:pixelated;display:block}summary{cursor:pointer;padding:.6em 0}</style>
<body><small>ROMANCING SaGa 3 · ALIGNED 8 MiB · MESEN</small><h1>Editing a name</h1>
<p>Black letters are part of the name. The blue letter previews the highlighted key.
After six presses Julian is empty. Select any screenshot for the original frame.</p>"""]
    def pair(title,*shots):
        items.append(f"<h2>{title}</h2><section>")
        for path,caption in shots:
            check((root/(path+".png")).is_file(),"Missing screenshot "+path)
            items.append(f'<figure><figcaption>{caption}</figcaption><a href="{path}.png">'
                         f'<img loading="lazy" src="{path}.png" alt="{caption}"></a></figure>')
        items.append("</section>")
    pair("One press of B",("aligned/650","Rowan · partial Japanese name"),
         ("aligned-new/Julian/620","Corrected · Julia"))
    pair("Finishing the edit",("aligned-new/Julian/770","Six presses · empty, previewing A"),
         ("aligned-new/Julian/1100","New name B · confirmed on the profile"))
    for name in ("Julian","Sarah"):
        pair(f"Back to the roster · {name}",*((f"aligned-back/{side}/{name}/back",caption)
             for side,caption in (("control","Before · damaged labels"),("trial","After · labels restored"))))
    items.append("<details><summary>See all eight names after one press and after clearing</summary>")
    for name in labels.ROUTES[:8]:
        pair(name,(f"aligned-new/{name}/620",name[:-1]),
             (f"aligned-new/{name}/{590+30*len(name)}","Empty · previewing A"))
    items.append("</details>")
    pair("Save and reload · Snes9x",("aligned-saves/save/saved","Katarina renamed ABC · slot one"),
         ("aligned-saves/load/load","Continue · fresh emulator process"))
    items.append("</body></html>")
    (root/"index.html").write_text("\n".join(items))


def hardware(root,parent,*,record=False,stage=False):
    """Reproduce the issue, then verify the isolated aligned Rowan corrections."""
    from . import juniper_forest as forest, player_check, rowan_expansion, slot_check
    aligned=rowan_expansion.relocate(parent,align_miss=True)[0]
    base=apply(aligned)
    fixed=creation_back.apply(base)
    digest=r.sha(fixed)
    check(digest=="3aa994d5fd8a7b2f3dc3686868b5a045e8731671669ff95f8f0dc2c37a39f6d6",
          "Unexpected hardware revision")
    if record:
        root.mkdir(parents=True,exist_ok=True)
        cedar.capture(root/"japanese",parent[0],0,driver="creation_delete.lua")
        cedar.capture(root/"aligned",aligned,11)
        replay(root/"aligned-new",fixed)
        creation_back.replay(root/"aligned-back",base,fixed)
        creation_back.snes(root/"aligned-back",base,fixed)
        (root/"aligned-saves").mkdir()
        name_entry.save_trial(root/"aligned-saves",fixed,english=True)
        player_check.battle(root/"abc8",fixed,english=True)
    # Julian has four original cells. Extra B presses must leave the row empty.
    original=parent[0][0x3d1480:0x3d1484]
    for path,image,ticks in ((root/"japanese",parent[0],(590,620,650,680,710,740)),
                             (root/"aligned",aligned,(620,650,710,740,770))):
        check((path/"image.sha256").read_text().strip()==r.sha(image),"Wrong keyboard control")
        states={f:bytes.fromhex(v.split()[-1]) for f,k,v in r.read_trace(path) if k=="edit"}
        for i,t in enumerate(ticks):
            check(states[t]==original[:max(0,4-i)].ljust(8,b"P"),"Changed original delete path")
    verify(root/"aligned-new",fixed)
    creation_back.verify(root/"aligned-back",base,fixed)
    creation_back.verify_snes(root/"aligned-back",base,fixed)
    name_entry.verify_save(root/"aligned-saves")
    player_check.letters(root/"aligned-saves/load/load.png",96,87,"ABC",proportional=True)
    seed=(root/"aligned-saves/save/final.srm").read_bytes()
    for core in r.LIBRETRO:
        folder=root/"aligned-saves"/core
        if record:
            slot_check.launch(folder,fixed,core,seed)
        check((folder/"image.sha256").read_text().strip()==digest and
              (folder/"initial.srm").read_bytes()==seed==(folder/"final.srm").read_bytes(),
              "Changed save on cold reload")
        player_check.letters(folder/"load.png",96,87,"ABC",core,proportional=True)
    player_check.verify_battle(root/"abc8",fixed,field=True,proportional=True,english=True)
    for hero in forest.HOLD:
        old=forest.ROOT/"boots/aligned"/hero
        new=root/"forest/names"/hero
        if record:
            forest.capture(new,fixed,hero,"normal")
        check(forest.read(old,rowan_expansion.ALIGNED,hero,"normal")==
              forest.read(new,digest,hero,"normal"),"Creation fix changed forest state")
        for shot in forest.shots(hero,"normal").values():
            check((old/(shot+".png")).read_bytes()==(new/(shot+".png")).read_bytes(),
                  "Changed forest pixels at "+shot)
    gallery(root)
    if stage:
        target=r.WORK/"rowan-hardware/RS3-Rowan-ExHiROM-Names.sfc"
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            with target.open("xb") as f:
                f.write(fixed)
        check(target.read_bytes()==fixed,"Different file at "+str(target))
    return digest


if __name__=="__main__":
    import argparse
    from pathlib import Path
    from . import rowan_build
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",type=Path,help="Fresh folder for private controller replays")
    parser.add_argument("--stage",action="store_true")
    args=parser.parse_args()
    print(hardware(args.record.resolve() if args.record else r.WORK/"creation-delete",
                   rowan_build.build(),record=bool(args.record),stage=args.stage))
