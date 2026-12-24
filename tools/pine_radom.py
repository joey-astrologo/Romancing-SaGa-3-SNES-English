"""Join the post-battle Radom speech with Pine without relocating combat."""
from . import army_radom as radom, pine
from .remaster import check

r=pine.r
ROOT=r.WORK/"pine-radom"


def build(image):
    check(r.sha(image)==pine.SHA,"Expected Pine")
    parent=pine.army.build(pine.join.skills.CART.read_bytes())
    trial=radom.build(parent)
    check(r.sha(trial)==radom.SHA,"Wrong speech prototype")
    claims=[(0x3c3106,0x3c3108),(0x532800,0x533000),(0x540500,0x540580),
            (0x542112,0x542113),(0x542180,0x542184),(0x542247,0x54224b)]
    out=bytearray(image)
    pine.join.juniper_merge.overlay(out,parent,trial,claims)
    return pine.join.banner.checksum(out)


def capture(root,image):
    import shutil
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    shutil.copytree(radom.ROOT/"evidence/control",root/"control")
    radom.capture(root/"trial",image,candidate=r.sha(image))


SHA="0f394a500f0cc05f84d7519cb62b0659872916cea8d3b611287d93cb335470d5"


def probes(root,image):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(image)==SHA,"Unrecognized joined speech trial")
    with ThreadPoolExecutor(3) as pool:
        tasks=[pool.submit(pine.army.record,root/"settled",image,route,candidate=SHA)
               for route in ("prep","battle")]
        tasks.extend(pool.submit(pine.forest.capture,root,"forest",image,n,follow=True) for n in range(8))
        for task in tasks:
            task.result()
    pine.army.directory_trial.sweep(root,image,[],direct=True)
    pine.join.aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def verify(root,image):
    check(r.sha(image)==SHA and image==(root/"test.sfc").read_bytes(),"Wrong Radom join")
    standalone=radom.ROOT/"evidence"
    stock=pine.join.skills.CART.read_bytes()
    orders=pine.army.build(stock)
    radom.verify(standalone,orders,radom.build(orders))
    for tag,path,ref in (("selector","lookups.tsv",pine.ROOT/"settled"),("markers53","routes.bin",standalone)):
        check((root/tag/"sha256.txt").read_text().strip()==SHA and
              (root/tag/path).read_bytes()==(ref/tag/path).read_bytes(),"Changed dispatch "+tag)
    for route in ("prep","battle"):
        folder=root/"settled"/route
        source=pine.ROOT/"settled"/route
        check((folder/"sha256.txt").read_text()==SHA,"Wrong order cartridge")
        for f in source.iterdir():
            if f.suffix in (".png",".json",".tsv"):
                check(f.read_bytes()==(folder/f.name).read_bytes(),"Earlier order changed "+f.name)
    report=radom.verify_pair(root,candidate=SHA)
    return dict(sha256=SHA,base=pine.SHA,field=report,slots=3072,markers=1270,
                forest=[pine.check_field(root,n,candidate=SHA) for n in range(8)])


def write(root,image):
    import json
    report=verify(root,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(radom.gallery(root).replace("<h1>Radom","<h1>Pine · Radom"))
    return report


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    kind=cli.add_mutually_exclusive_group(required=True)
    kind.add_argument("--capture",type=Path)
    kind.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    image=build(pine.build(pine.base(pine.join.elm.builds()[-1])))
    check(r.sha(image)==SHA,"Changed joined cartridge")
    if args.capture:
        capture(root,image)
        probes(root,image)
    print(write(root,image))
