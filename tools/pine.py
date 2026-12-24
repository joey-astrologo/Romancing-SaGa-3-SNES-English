"""Test the settled army orders independently of the battle-item timing experiments."""
from concurrent.futures import ThreadPoolExecutor
from . import cypress, army_orders as army, item_forest as forest
from .remaster import check
join=cypress.join
r=join.r
ROOT=r.WORK/"pine"


def base(expanded):
    parent=join.skills.apply(join.skills.CART.read_bytes())
    # Reproduce the page and stack trials against their pinned inputs.
    source=join.build(expanded)
    field=cypress.field_page
    packet=cypress.packet
    complete=packet.apply(packet.stacks.apply(field.build(field.page.build(source))))
    cart=bytearray(complete)
    check(r.sha(complete)==packet.SHA,"Changed packet trial")
    for pos,data in join.potions.edits(parent):
        check(cart[pos:pos+len(data)]==data,"Overlapping inventory edits")
        cart[pos:pos+len(data)]=parent[pos:pos+len(data)]
    result=join.banner.checksum(cart)
    check(r.sha(result)==forest.BASE,"Unexpected inventory control")
    return result


def build(cart):
    check(r.sha(cart)==forest.BASE,"Wrong Pine base")
    source=join.skills.CART.read_bytes()
    info=army.compile_events(source)
    trial=army.build(source)
    check(r.sha(trial)==army.SETTLED,"Wrong order code")
    claims=[(0x540400,0x540500)]
    for key,record in info.items():
        addr=army.TARGETS[key][2]
        slot=army.directory_trial.TABLE+key*army.event_direct.SLOT.size
        claims.extend([(addr,addr+len(record["data"])),(slot,slot+army.event_direct.SLOT.size)])
    out=bytearray(cart)
    join.juniper_merge.overlay(out,source,trial,claims)
    return join.banner.checksum(out)


SHA="708ef7ecec23d634ee5c574346a451d090a43a58ac0eaa7428a80866173a8f08"


def capture(root,image):
    import shutil
    check(r.sha(image)==SHA,"Unexpected Pine")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    shutil.copytree(army.ROOT/"parent",root/"parent")
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(army.record,root/"settled",image,route,candidate=SHA) for route in ("prep","battle")]
        jobs.extend(pool.submit(forest.capture,root,"forest",image,item,follow=True) for item in range(8))
        for task in jobs:
            task.result()
    army.directory_trial.sweep(root/"settled",image,[],direct=True)
    join.aspen_expansion.marker_probe(root/"settled/markers53",image,arrival=True)


def check_field(root,n,*,candidate=SHA):
    import zlib
    old=forest.ROOT/"follow/control"/str(n)
    new=root/"forest"/str(n)
    frames=forest.EVENTS[n][2]+2570-forest.FIRST+1
    for d,digest in ((old,forest.BASE),(new,candidate)):
        check((d/"image.sha256").read_text().strip()==digest,"Wrong forest image")
    data=zlib.decompress((new/"party.z").read_bytes())
    check(data==zlib.decompress((old/"party.z").read_bytes()) and
          len(data)==frames*(forest.SIZE+4096),"Changed item or roaming enemy state")
    pictures={f"{name}.png" for name in forest.shots(n).values()}|{"roaming.png","later.png"}
    files=pictures|{"core.json"}|{str(t)+".bin" for t in (95,1180,1220,1280,1470)}
    for path in files:
        check((old/path).read_bytes()==(new/path).read_bytes(),"Changed item replay "+str(n)+" "+path)
    return dict(frames=frames,screens=len(pictures),memory=5)


def check_story(root,image):
    check(r.sha(image)==SHA and image==(root/"test.sfc").read_bytes(),"Unexpected Pine")
    info=army.compile_events(join.skills.CART.read_bytes())
    routes={key:army.verify_pair(root,key,info,candidate=SHA) for key in ("battle","prep")}
    return dict(sha256=SHA,routes=routes,routing=army.routing(root/"settled",forest.control(),image,info),
                forest=[check_field(root,n) for n in range(8)])


def main():
    import argparse,json
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    choice=cli.add_mutually_exclusive_group(required=True)
    choice.add_argument("--capture",type=Path)
    choice.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    row,parent,source,_,expanded=join.elm.builds()
    image=build(base(expanded))
    if args.capture:
        capture(root,image)
        join.compatibility(root/"safety",row,parent,image)
    report=check_story(root,image)
    info=army.compile_events(join.skills.CART.read_bytes())
    report["safety"]=join.verify_safety(root/"safety",row,parent,source,expanded,image,candidate=SHA,orders=info)
    (root/"index.html").write_text(army.gallery(root).replace("Khalid’s orders","Pine · Khalid’s orders").replace(
        "<h1>",'<p>Pine · Army orders with the inventory updates. The new combat item labels are excluded.</p><h1>',1))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    print(SHA,report["safety"]["routing"])


if __name__=="__main__":
    main()
