"""Private inventory heading comparisons in the shared 57-cell menu atlas."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import sqlite3
import struct

from PIL import ImageChops

from . import item_help_trial as items, item_help_rows as rows, juniper_merge, tavern_84c
from .remaster import check

r=items.r
ROOT=r.WORK/"elm-banner"
CHOICES={"Inventory":"fb4847272b907b366ec893d3450bb653fbd17fae3c2908844323bc3f639a8b25",
         "Items":"435f7278c211cf27739affe48be21dc6319f70901f87a38be61afd289b002f37"}
OFFSET={"Inventory":16,"Items":25}
SOURCE=0x3df897
BANK=0x5a6000
UPLOAD=0x533d9


def label_refs(image):
    offsets=struct.unpack_from("<24H",image,0x3df800)
    # The original offsets also describe the counts, but a copied
    # three-cell label can start inside another record in the trial.
    counts=[3]*7+[4]*4+[3,3,6]+[3]*7+[1,5]
    counts[3]=image[0x5f5a6]
    return [image[SOURCE+a:SOURCE+a+n] for a,n in zip(offsets,counts)]


def checksum(image):
    total=sum(image)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",image,pos,total^65535,total)
    check(sum(image)&65535==total,"Unexpected expanded checksum")
    return bytes(image)


def build(image,label):
    check(r.sha(image) in (items.DIRECT,rows.SHA) and label in CHOICES,"Unexpected menu parent or label")
    check(image[BANK:BANK+0x240]==image[BANK-0x400000:BANK-0x400000+0x240],"Heading mirror occupied")
    check(image[UPLOAD-7:UPLOAD+4]==bytes.fromhex("a93985062003dee220a901"),"Changed atlas load")
    check(image[0x5f5a4:0x5f5a9]==bytes.fromhex("12010303ff"),"Changed inventory label")
    check(image[0x3df859:0x3df85e]==bytes.fromhex("20d76120be") and
          image[0x3df870:0x3df872]==bytes.fromhex("20d7"),"Missing duplicate kanji")
    refs=label_refs(image)
    check(refs[3]==b"\x26\x27\x28" and refs[4]==refs[7][:3] and refs[9]==bytes.fromhex("3226341a") and
          not any(0x3a in group for group in refs),"Changed first atlas references")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        check(db.execute("SELECT ja,en FROM strings WHERE category='system' AND id=450").fetchone()
              ==("持ち物","Inventory"),"Changed Steam heading")
    code=items.name_entry.assemble("inventory_heading")
    check(0<len(code)<0x100,"Inventory hook overlaps its data")
    cart=bytearray(image)
    cart[BANK:BANK+len(code)]=code
    cart[UPLOAD:UPLOAD+4]=bytes.fromhex("2200605a")
    # Another heading uses 持. Point only that reference to its identical copy.
    cart[SOURCE+30]=0x33
    if label=="Inventory":
        # The next heading already has an exact three-cell copy at the
        # start of group 7. Its freed byte extends group 3 to four cells.
        cart[0x5f5a6]=4
        cart[0x3df808:0x3df80a]=struct.pack("<H",21)
        cart[SOURCE+12]=0x3a
    masks=items.shop_prompts.cell_data(label,5,OFFSET[label])
    check(masks[:32]==bytes(32),"Left edge outside heading")
    data=masks[32:]+masks[:32]
    cart[BANK+0x100:BANK+0x240:2]=data
    cart[BANK+0x101:BANK+0x240:2]=bytes(160)
    result=checksum(cart)
    if r.sha(image)==items.DIRECT:
        check(r.sha(result)==CHOICES[label],"Unknown heading variant")
    return result


def combine(elm,label):
    """Merge only measured menu spans onto the guarded 84C/84D candidate."""
    cart=bytearray(tavern_84c.build_pager(elm))
    variant=build(rows.build(items.direct(elm)),label)
    ranges=[(0x56c6a,0x56c73),(0x5a0000,0x5a5800),(BANK,BANK+0x240),(UPLOAD,UPLOAD+4),
            (0x5f5a4,0x5f5a9),(0x3df808,0x3df80a),(SOURCE+9,SOURCE+14),(SOURCE+30,SOURCE+31)]
    ranges.extend((pos,pos+4) for pos,_,_ in rows.HOOKS)
    juniper_merge.overlay(cart,elm,variant,ranges)
    trial=checksum(cart)
    check(r.sha(trial)==JOINED[label],"Unexpected combined menu layout")
    return trial


def compare(control,trial,parent,image,label,*,expanded=False,full=False):
    add={i:(0x5a0000+p,rows.LINES[i]) for i,(_,p) in rows.INDEX.items()} if expanded else None
    def read(folder,rom):
        return items.inspect(folder,rom,full=full,english=True,skill=True,additional=add)
    old,new=read(control,parent),read(trial,image)
    check(r.read_trace(control)==r.read_trace(trial),"Changed menu timing or item dispatch")
    check(old==new,"Changed item values")
    headings=0
    for key in old:
        check((control/(key+".state")).read_bytes()==(trial/(key+".state")).read_bytes(),
              "Changed menu state on "+key)
        a,b=(items.status_panel.screenshot(folder,key) for folder in (control,trial))
        diff=ImageChops.difference(a,b)
        if key.startswith(("stack","case")) or key=="inventory":
            ink={(x-272,y-14) for x in range(272,352) for y in range(14,46) if b.getpixel((x,y))==(8,8,8)}
            check(ink==items.bold(label,OFFSET[label]),"Incorrect heading on "+key)
            diff.paste(0,(272,14,352,46))
            headings+=1
        if diff.crop((64,32,96,96)).getbbox() and (key.startswith(("stack","case")) or key=="inventory"):
            check(all(r.sha(pic.crop((64,32,96,96)).tobytes())[:16] in items.item_stats_check.PORTRAITS
                      for pic in (a,b)),"Unrecognized portrait")
            diff.paste(0,(64,32,96,96))
        check(not diff.getbbox(),"Changed pixels outside the heading on "+key)
    return dict(label=label,sha256=r.sha(image),screens=len(old),headings=headings)


def verify(root,elm):
    parent=items.direct(elm)
    return [compare(items.ROOT/"direct",root/("final-"+label),parent,build(parent,label),label)
            for label in CHOICES]


JOINED={"Inventory":"799401337d2bdb73ab25411c0abfd3bd0d388a3be027a534c24ec31b21e2dc91",
        "Items":"e39047df042e6d90a45f03843185df14cec458ab4aee655df6c8385496b7820e"}


def menu_return(root,folder,digest):
    """Isolate the residual 84C work bytes from the inventory and its exit."""
    base=r.WORK/"elm-tests/use/return/trial"
    arrival=root/"arrival"
    for path,expected in ((base,items.PARENT),(arrival,tavern_84c.PAGER_TRIAL),(folder,digest)):
        check((path/"sha256.txt").read_text().strip()==expected,"Wrong return ROM")
    log=(base/"trace.tsv").read_bytes().replace(b"84C 42 6000 69A2",b"84C 53 0000 161F")
    check(b"9155\tevent\tB49" in log and log==(arrival/"trace.tsv").read_bytes()==
          (folder/"trace.tsv").read_bytes(),"Changed event timing")
    for filename in ("use.tsv","field.bin","state.bin","15120.png"):
        check((base/filename).read_bytes()==(arrival/filename).read_bytes()==(folder/filename).read_bytes(),
              "Changed return "+filename)
    captures={p.name for p in base.glob("*.ram")}
    check(len(captures)==25 and captures=={p.name for p in folder.glob("*.ram")},"Incomplete WRAM samples")
    for filename in captures:
        a,b,c=[(d/filename).read_bytes() for d in (base,arrival,folder)]
        check(len(a)==len(b)==131072 and b==c,"Menu changed WRAM "+filename)
        changes=b"".join(struct.pack("<IBB",i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y)
        check(len(changes)==93*6 and r.sha(changes)=="2516d5bfa50867c5a71593b6eccbc3f50b904f578c7a31a9d87e6c45000469ad",
              "Changed residual arrival data "+filename)
    return len(captures)


def capture_return(folder,image):
    from . import spell_menu
    spell_menu.capture(folder,image,script="help_return.lua",last=15501,tavern_hold=5850,arrival_hold=8430)


def check_shop(folder):
    """The two legacy folder prefixes identify the first and second English trials."""
    shop=items.shop_prompts
    original=r.WORK/"shops/cold"
    check(json.loads((original/"shop.json").read_text())[0]==r.HASHES["japanese"],
          "Unexpected Japanese shop reference")
    check(json.loads((folder/"shop.json").read_text())==list(JOINED.values()),"Wrong shop trials")
    result={}
    for mode,scenes in shop.SCENES.items():
        left,right=folder/("jp-"+mode),folder/("en-"+mode)
        trace=r.read_trace(original/("jp-"+mode))
        shop.verify_trace(mode,trace)
        for side in (left,right):
            check((side/"initial.srm").read_bytes()==r.fills()["FF"] and r.read_trace(side)==trace,
                  "Different shop selection, reserve slot, timing or payment")
        for _,key in scenes:
            a,b=[items.status_panel.screenshot(d,key) for d in (left,right)]
            check(not ImageChops.difference(a,b).getbbox(),"Heading changed shop "+key)
        result[mode]=len(scenes)
    return result


def capture(root,elm):
    from . import creation_empty,tavern_84c_forest as forest
    root=root.resolve()
    root.mkdir(parents=True)
    parent=items.direct(elm)
    for label in CHOICES:
        items.creation_cedar.capture(root/("final-"+label),build(parent,label),2,driver="item_help_menu.lua")
    joined=root/"join"
    joined.mkdir()
    capture_return(joined/"arrival",tavern_84c.build_pager(elm))
    def run(label):
        trial=combine(elm,label)
        folder=joined/label
        folder.mkdir()
        (folder/"test.sfc").write_bytes(trial)
        items.creation_cedar.capture(folder/"menu",trial,2,driver="item_help_menu.lua")
        items.creation_cedar.capture(folder/"exit",trial,2,driver="item_help_exit.lua")
        capture_return(folder/"return",trial)
        creation_empty.replay(folder/"empty",trial)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,CHOICES))
    for label in CHOICES:
        forest.capture_pair(joined/label/"camp",elm,combine(elm,label))
    (joined/"shop").mkdir()
    items.shop_prompts.capture(joined/"shop",tuple(combine(elm,k) for k in CHOICES),2)


def verify_joined(root,elm):
    from . import creation_empty,tavern_84c_forest as forest
    parent=rows.build(items.direct(elm))
    result={}
    for label,digest in JOINED.items():
        trial=combine(elm,label)
        folder=root/label
        check(r.sha(trial)==digest and (folder/"test.sfc").read_bytes()==trial,"Wrong combined trial")
        item=compare(rows.ROOT/"main",folder/"menu",parent,trial,label,expanded=True)
        item["exit"]=rows.verify_exit_pair(rows.ROOT/"exit-control",folder/"exit",digest)
        item["return_wram"]=menu_return(root,folder/"return",digest)
        item["camp"]=forest.verify_pair(folder/"camp",r.sha(elm),digest)
        item["empty"]=creation_empty.verify(folder/"empty",trial)
        result[label]=item
    return result


def additional(root,row,parent,source,elm,*,record=False):
    from . import aspen_expansion, camp_elm, command_preview, name_entry, player_check, slot_check
    commands=command_preview.builds()[1][1]
    versions=("juniper","elm")
    arrival=tavern_84c.compile_events(elm)
    camp=camp_elm.compile_events(source)
    def run(label):
        folder=root/label
        routing=folder/"routing"
        image=combine(elm,label)
        trial=(row[0],image)
        if record:
            juniper_merge.probe(routing,row,image)
            aspen_expansion.marker_probe(routing/"markers53",image,arrival=True)
            (folder/"names").mkdir()
            name_entry.save_trial(folder/"names",image,english=True)
            slot_check.capture(folder/"saves",parent,trial,2,versions)
            slot_check.mixed(folder,image,commands,versions[1])
            player_check.run(folder,commands,image,field=True,english=True,tavern_hold=5850,arrival=True)
        routes=juniper_merge.verify_routing(routing,row,image,elm=camp,arrival=arrival)
        name_entry.verify_save(folder/"names")
        return dict(routing=routes,saves=slot_check.verify(folder,parent,trial,commands,versions),
                    player=player_check.verify(folder,image,version=versions[1]))
    with ThreadPoolExecutor(2) as pool:
        return dict(zip(CHOICES,pool.map(run,CHOICES)))


def gallery(root,report):
    from html import escape
    import os
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Inside the bag · Private inventory trial</title><style>
body{font:16px/1.55 system-ui;margin:auto;padding:2rem 4%;max-width:1450px;background:#f8f3e8;color:#243b3a}
h1,h2{font:2.5em/1.1 Georgia,serif;margin:.5em 0}h2{font-size:1.65rem}
a{color:#11604a;text-underline-offset:4px}p{max-width:85ch}
section{border-top:1px solid #b0bcac;margin:2rem 0;padding-top:1rem}
article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(350px,100%),1fr));gap:1rem}
figure{margin:0}img{width:100%;image-rendering:pixelated;display:block}figcaption{margin-bottom:.6rem}
small{letter-spacing:.1em;text-transform:uppercase}</style>
<small>Private comparison · After Elm</small><h1>Inside Katarina’s bag</h1>
<p>Compare the earlier Japanese descriptions with two versions of the English heading. The 30 consumable descriptions keep every word from Steam. Six use different line breaks. The longest entries use the native three-row panel and stay visible until you move.</p>
<p><a href="choices.html">Compare the heading up close</a> · <a href="join/results.json">Test results</a></p>''']
    choices=(("Inventory","A · Inventory"),("Items","B · Items"))
    def section(title,paths):
        out.append('<section><h2>'+escape(title)+'</h2><article>')
        for path,caption in paths:
            check(path.is_file(),"Missing preview "+str(path))
            src=escape(os.path.relpath(path,root))
            out.append(f'<figure><figcaption>{escape(caption)}</figcaption><a href="{src}">'
                       f'<img loading="lazy" src="{src}" alt="{escape(title+" · "+caption)}"></a></figure>')
        out.append('</article></section>')
    for key,title in (("case001","Quality Balm"),("case003","Panacea"),("case004","Depetrifier"),
                      ("case005","Faerie Stone"),("case006","Celestial Dust"),("case007","Everfrost Crystal")):
        section(title,[(items.ROOT/"plain"/(key+".png"),"Elm · earlier description")]+
                [(root/"join"/label/"menu"/(key+".png"),caption) for label,caption in choices])
    section("Julian renamed ABC in battle",[(root/"join"/label/"live-field/player.png",caption)
                                            for label,caption in choices])
    section("Shop transactions",[(root/"join/shop"/("jp-"+mode)/(tag+".png"),caption)
                                 for mode,tag,caption in (("buy","bought","Bought · 600 spent"),
                                     ("sell","sold","Sold · 4,999 received"),
                                     ("poor","refused","Insufficient funds · 100 retained"))])
    out.append("<p>These assisted shop visits use the same screens in both heading trials. "
               "The item counts and money changes match the Japanese cartridge.</p>")
    for label,caption in choices:
        proof=report[label]
        out.append(f'<p>{caption} · {proof["headings"]} heading screens · {proof["exit"]:,} menu and field frames'
                   f' · {proof["saves"]["reloads"]} reloads · {proof["player"]["imports"]} name imports</p>')
    (root/"index.html").write_text("".join(out)+"</html>",encoding="utf-8")
    template=r.ROOT/"tools/inventory_heading.html"
    (root/"choices.html").write_text(template.read_text().replace("../item-help/direct",
                                        os.path.relpath(items.ROOT/"direct",root)),encoding="utf-8")


def main():
    import argparse
    from pathlib import Path
    from . import elm_preview
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=parser.parse_args()
    root=(args.capture or args.recheck).resolve()
    row,parent,source,_,elm=elm_preview.builds()
    if args.capture:
        capture(root,elm)
    first=verify(root,elm)
    report=verify_joined(root/"join",elm)
    other=additional(root/"join",row,parent,source,elm,record=bool(args.capture))
    shop=check_shop(root/"join/shop")
    for record in first:
        label=record["label"]
        report[label].update(other[label],isolated=record,shop=shop)
    gallery(root,report)
    (root/"join/results.json").write_text(json.dumps(report,indent=2)+"\n")
    print(root/"index.html")


if __name__=="__main__":
    main()
