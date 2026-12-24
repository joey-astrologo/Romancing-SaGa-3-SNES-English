"""Private replay of all eight battle items with the Ash spell commands."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from . import ash, ash_spells, cypress, name_entry, tavern_84c_forest as intro
from .remaster import check

r=ash.r
forest=ash.forest_outcome
spells=ash.combat_next
ROOT=ash.ROOT/"itemprobe/bothattacks"
SHA="2c3c6dadf91828431de7a8d61f421ed87467dc00ccb40f8a878dc8ec21e27e44"
BASE="a0005180e69359111643976b0c0be1c177c3bf54eeaaf23098f1558ae08799ba"
REJECTED="54e79ba21b46658e526d80e6943f477d0c49effe2894559d550f7df9967fc83f"
CODE=0x5d4000


def direct(cart):
    original=name_entry.assemble("item_attack")
    code=name_entry.assemble("item_attack",defines=["ATTACK_DIRECT"])
    boundary=CODE+len(original)
    end=CODE+len(code)
    check(len(original)==460 and len(code)==478 and code[:0x180]==original[:0x180] and
          cart[CODE:boundary]==original and cart[boundary:end]==cart[boundary-0x400000:end-0x400000],
          "Changed attack path or occupied mirror")
    check(cart[0x5d0020:0x5d0024]==bytes.fromhex("22205efa"),"Unexpected native draw")
    return CODE,code


def builds():
    party=(ash.party.ROOT/"test.sfc").read_bytes()
    parent,edits=ash.layers(party,items=True)
    check(r.sha(ash_spells.overlay(parent))==REJECTED,"Wrong failed control")
    pc,code=direct(parent)
    out=bytearray(parent)
    out[pc:pc+len(code)]=code
    base=ash.pine.join.banner.checksum(out)
    image=ash_spells.overlay(base)
    check(r.sha(base)==BASE and r.sha(image)==SHA,"Unexpected combined items")
    edits.extend([(pc,code),*ash_spells.edits(spells.CART.read_bytes())])
    forest.check_image(image,SHA,battle_items=True,extra_edits=edits)
    return base,image,edits


def capture(root,base,image):
    check(r.sha(base)==BASE and r.sha(image)==SHA,"Incorrect item images")
    ash.expedition(root,image)
    intro.capture_pair(root/"camp",ash.pine.join.elm.ROM.read_bytes(),image)
    def proof():
        spells.replay(root/"proof",base,image)
        spells.bosses(root/"proof",base,image)
    with ThreadPoolExecutor(2) as pool:
        task=pool.submit(proof)
        for case,idx,script,_ in cypress.battles():
            cypress.join.skills.creation_cedar.capture(root/case,image,idx,driver=script)
        task.result()


def routes(root,image,edits):
    check((root/"test.sfc").read_bytes()==image and r.sha(image)==SHA,"Incorrect joined evidence")
    report=forest.verify(root,image,candidate=SHA,battle_items=True,extra_edits=edits)
    army=ash.army_next.verify_pair(root,candidate=SHA)
    for key in ("trace.tsv","battle.tsv"):
        check((ash.ROOT/"base/trial"/key).read_bytes()==(root/"trial"/key).read_bytes(),
              "Changed Ash army replay")
    opening=intro.verify_pair(root/"camp",ash.pine.join.elm.SHA,SHA)
    return dict(sha256=SHA,forest=report,army=army,opening=opening)


def verify(root,base,image,edits):
    report=routes(root,image,edits)
    report["spells"]=spells.verify(root/"proof",base,image,ash="items")
    report["bosses"]=spells.verify_bosses(root/"proof",base,image,ash="items")
    report["items"]=cypress.verify_battles(root,image,candidate=SHA)
    return report


def gallery(root,report):
    import os
    check(report["sha256"]==SHA and report["spells"]["sha256"]==SHA,"Mismatched combat report")
    pages=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ash · magic and items</title><style>
body{margin:auto;padding:4vw;max-width:1090px;font:17px/1.55 system-ui;color:#ebf5f2;background:#15262a}
h1,h2,h3{color:#ffda94}h1{font:clamp(40px,6vw,74px)/1.05 Georgia;margin:.3em 0}h2{font:34px Georgia;margin:1.5em 0 .4em;border-top:1px solid #46646b;padding-top:.8em}
p{max-width:76ch}a{color:#95ebdd}img{display:block;image-rendering:pixelated;width:100%}figure{margin:0}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:1em}figcaption{margin:.5em 0;color:#d0ecdf}
nav{display:flex;gap:1em;flex-wrap:wrap}code{overflow-wrap:anywhere}</style>
<small>PRIVATE SFC TRIAL &nbsp; / &nbsp; AFTER ASH</small><h1>Magic and items</h1>
<p>Thomas’s two spells and eight English battle item names are running together here. The first fight, damage, inventory, rewards and return matched on all eight item routes. Soldiers also kept their positions through both army battles.</p>
<nav><a href="proof/index.html">Squall and Water of Life</a><a href="report.json">Measurements</a>''']
    def link(path):
        check(path.is_file(),f"Missing review link {path}")
        return os.path.relpath(path,root)
    for row in report["forest"]["items"]:
        pages.append(f'<a href="#i{row["item"]}">{row["name"]}</a>')
    pages.append('''</nav><p>Each item is equipped before combat through an assisted setup. The control uses the same two English spells. The later enemy movement study varies the last press of B after leaving Inventory.</p>''')
    for row in report["forest"]["items"]:
        i=str(row["item"])
        pages.append(f'<h2 id="i{i}">{row["name"]}</h2><p>The item leaves the battle slot at frame {row["spent"]:,}. Field control returns to event B44 at {row["field_return"]:,}.</p>')
        for screen,title in (("command","Command"),("action","In use")):
            pages.append("<section>")
            for folder,label in ((ash_spells.ROOT,"Before"),(root,"After")):
                src=link(folder/"forest"/i/(screen+".png"))
                pages.append(f'<figure><figcaption>{label} · {title}</figcaption><a href="{src}"><img loading="lazy" src="{src}" alt="{row["name"]} · {title} · {label}"></a></figure>')
            pages.append("</section>")
    pages.append(f'<p><code>{SHA}</code></p></html>')
    (root/"index.html").write_text("".join(pages))


def write(root,base,image,extra):
    report=verify(root,base,image,extra)
    spells.gallery(root/"proof",base,image,ash="items")
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    gallery(root,report)
    return report


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=parser.parse_args()
    root=(args.capture or args.recheck).resolve()
    base,image,extra=builds()
    if args.capture:
        capture(root,base,image)
    result=write(root,base,image,extra)
    print(SHA,result["bosses"],result["forest"]["frames"])
