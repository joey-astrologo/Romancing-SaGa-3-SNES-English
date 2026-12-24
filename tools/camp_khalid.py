"""Quick Snes9x controller check through Khalid's forest exit."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import os
import sys
from . import field_dialogue as field, regression as r
from .remaster import check


def probe(image):
    with tempfile.TemporaryDirectory(dir=r.WORK) as name:
        folder = Path(name)
        (folder/"test.sfc").write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([sys.executable,"-m","tools.camp_khalid","--worker",str(r.CORES/"snes9x_libretro.dylib")],cwd=folder,
                           env=dict(os.environ,HOME=name,PYTHONPATH=str(r.ROOT)),check=True,
                           stdout=log,timeout=150)
        rows = (folder/"trace.tsv").read_text().splitlines()
        check(rows[0].startswith("5500 ") and rows[-1].startswith("9559 "),"Incomplete exit check")
        return rows[-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image",type=Path,nargs="?")
    parser.add_argument("--worker",type=Path)
    args = parser.parse_args()
    if args.worker:
        field.SHOTS["khalid"] = {9560:"exit"}
        field.worker("khalid",args.worker,{},False)
    else:
        if args.image is None:
            parser.error("Specify an SFC image")
        result = probe(args.image.read_bytes())
        print(result)
        check(result=="9559 84E 250 712 39 FC2418 24B3 1","Khalid missed the forest exit")


if __name__=="__main__":
    main()
