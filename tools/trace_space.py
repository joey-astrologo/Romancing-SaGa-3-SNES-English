"""Losslessly compact completed local test traces using macOS filesystem compression."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zlib
from .replay_storage import equal

WORK=Path(__file__).resolve().parents[1]/'work'
MIB=1<<20
GIB=1024*MIB
TYPES={'.tsv','.bin','.log'}


def eligible(path,info,minimum,age=120):
    return (path.suffix in TYPES and stat.S_ISREG(info.st_mode) and info.st_nlink==1
            and info.st_uid==os.getuid() and not info.st_flags and info.st_size>=minimum
            and info.st_blocks*512>=info.st_size and time.time()-info.st_mtime>age)


def files(root,minimum):
    with os.scandir(root) as entries:
        for item in entries:
            if item.is_dir(follow_symlinks=False):
                yield from files(item.path,minimum)
            elif item.name.endswith(tuple(TYPES)) and item.is_file(follow_symlinks=False):
                info=item.stat(follow_symlinks=False)
                if info.st_size>=minimum and eligible(Path(item.path),info,minimum):
                    yield Path(item.path)


def stamp(s):
    return (s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_uid,s.st_gid,s.st_nlink)


def compact(path,minimum,age=120):
    src=path.lstat()
    if not eligible(path,src,minimum,age):
        return 0
    with path.open('rb') as f:
        block=f.read(65536)
    if len(zlib.compress(block,1))>=len(block)*0.9:
        return 0
    if shutil.disk_usage(path.parent).free < 4*GIB+3*src.st_size:
        raise RuntimeError('Insufficient temporary space')
    with tempfile.TemporaryDirectory(dir=path.parent,prefix='.compact-') as td:
        out=Path(td)/path.name
        subprocess.run(['/usr/bin/ditto','--hfsCompression',path,out],check=True)
        # Some macOS versions write decmpfs data without its visibility flag.
        if out.stat().st_size==0 and out.stat().st_blocks:
            subprocess.run(['/usr/bin/chflags','compressed',out],check=True)
        if out.stat().st_size!=src.st_size:
            raise ValueError('Unusable compressed copy of '+str(path))
        if out.stat().st_blocks>=src.st_blocks*0.9:
            return 0
        with out.open('rb') as f:
            os.fsync(f.fileno())
        if not equal(path,out):
            raise ValueError('Different contents for '+str(path))
        os.utime(out,ns=(src.st_atime_ns,src.st_mtime_ns))
        dst=out.stat()
        if (stamp(src)[4:]!=stamp(dst)[4:] or dst.st_mtime_ns!=src.st_mtime_ns
                or stamp(path.lstat())!=stamp(src)):
            raise ValueError('File attributes changed for '+str(path))
        os.replace(out,path)
        return (src.st_blocks-dst.st_blocks)*512


def completed(folder):
    """Called only after the recorder has exited. Keep foreign outputs unchanged."""
    import warnings
    if sys.platform!='darwin' or WORK.is_symlink() or WORK not in folder.resolve().parents:
        return 0
    saved=0
    for path in folder.iterdir():
        if path.suffix not in TYPES or not path.is_file() or path.is_symlink():
            continue
        try:
            saved+=compact(path,MIB//4,age=-1)
        except (OSError,subprocess.SubprocessError,ValueError,RuntimeError) as error:
            warnings.warn('Keeping original recording %s (%s)'%(path,error))
    return saved


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',nargs='*',help='Completed output directories relative to work/')
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--minimum-mib',type=float,default=4)
    args=parser.parse_args()
    if sys.platform!='darwin' or WORK.is_symlink() or args.minimum_mib<0.25:
        parser.error('Requires macOS, the local work directory and at least 256 KiB')
    roots=[(WORK/q).resolve() for q in args.folder or ['.']]
    if any(root!=WORK and WORK not in root.parents for root in roots):
        parser.error('Only local work output is eligible')
    minimum=int(args.minimum_mib*MIB)
    start=shutil.disk_usage(WORK).free
    count=total=0
    since=time.monotonic()
    with ThreadPoolExecutor(2) as pool:
        for root in roots:
            if root==WORK:
                dirs=sorted(p for p in root.iterdir() if not p.is_symlink() and p.is_dir())
            else:
                dirs=[root]
            for directory in dirs:
                items=list(files(directory,minimum))
                if args.apply:
                    for saved in pool.map(lambda p:compact(p,minimum),items):
                        total+=saved
                        count+=bool(saved)
                else:
                    total+=sum(p.stat().st_size for p in items)
                    count+=len(items)
                if time.monotonic()-since>30:
                    print(directory.name,count,round(total/GIB,2),'GiB',flush=True)
                    since=time.monotonic()
    end=shutil.disk_usage(WORK).free
    print('Compacted' if args.apply else 'Candidates',count,round(total/GIB,3),'GiB',
          'Free space GiB',round(start/GIB,2),'to',round(end/GIB,2))


if __name__=='__main__':
    main()
