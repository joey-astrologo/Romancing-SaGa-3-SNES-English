"""Use copy-on-write for newly recorded, identical palace streams on APFS."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile


def equal(a,b):
    if a.stat().st_size!=b.stat().st_size:
        return False
    with a.open('rb')as right,b.open('rb')as left:
        while data:=right.read(1024*1024):
            if data!=left.read(len(data)):
                return False
        return not left.read(1)


def share(current,reference):
    """Compare completed recordings first. A clone keeps its own independent file."""
    if sys.platform!='darwin' or current.resolve()==reference.resolve():
        return 0
    count=0
    for dest in current.rglob('*.z'):
        src=reference/dest.relative_to(current)
        if not src.is_file() or src.is_symlink() or dest.is_symlink() or not equal(src,dest):
            continue
        with tempfile.TemporaryDirectory(dir=dest.parent)as tmp:
            duplicate=Path(tmp)/dest.name
            copy=subprocess.run(['/bin/cp','-c',src,duplicate],capture_output=True)
            if copy.returncode==0 and equal(duplicate,dest) and not duplicate.samefile(src):
                os.replace(duplicate,dest)
                count+=1
    return count
