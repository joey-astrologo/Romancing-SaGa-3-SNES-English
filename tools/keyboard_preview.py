"""Export the opt-in keyboard experiment separately from the Menus preview."""
import argparse
import os
from pathlib import Path
import tempfile

from . import latest, name_entry, regression as r, relocation, shop_prompts
from .remaster import check


def build():
    rom,menus,report,*_ = shop_prompts.build(weapons=True)
    image = name_entry.apply(rom,menus)
    edits = name_entry.edits(rom)
    for span in report["spans"]:
        pos = int(span["offset"],16)
        if pos!=relocation.HEADER:
            edits.append((pos,menus[pos:pos+span["size"]]))
    end = int(report["events"]["401"]["end"],16)-relocation.BUS
    audit = relocation.audit_spans(rom,image,edits,end)
    patch = latest.ips(image,audit["spans"])
    check(latest.apply(rom,patch)==image,"Failed keyboard patch round trip")
    audit.update(ips=r.sha(patch),menus=r.sha(menus))
    return rom,image,audit


def publish(root,build):
    rom,image,audit = build
    check((root/"keyboard.sha256").read_text().strip()==r.sha(image),"Changed keyboard cartridge")
    name_entry.verify(root)
    name_entry.gallery(root)
    dest = latest.DEST.parent/"keyboard-trial"
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        latest.export(rom,image,audit,tmp)
        for src,target in ((latest.ROM,"RS3-English-Keyboard.sfc"),(latest.PATCH,"RS3-JP-v1.1-to-English-Keyboard.ips")):
            os.replace(Path(tmp)/src,dest/target)
    print(dest,flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    result = build()
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="keyboard-check-"))
    print(root,result[2]["sha256"],result[2]["ips"],flush=True)
    if not args.recheck:
        name_entry.replay(root)
        check(build()[1]==result[1],"Keyboard changed during replay")
        (root/"keyboard.sha256").write_text(r.sha(result[1])+"\n")
    publish(root,result)


if __name__=="__main__":
    main()
