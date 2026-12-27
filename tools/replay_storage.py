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


def clone_equal(source,target):
    """Share blocks only between complete, byte-identical test artifacts on APFS."""
    import ctypes
    from .trace_space import stamp
    original=target.lstat()
    prior=source.lstat()
    if (original.st_size!=prior.st_size or original.st_ino==prior.st_ino or
            stamp(original)[4:]!=stamp(prior)[4:] or original.st_dev!=prior.st_dev):
        return False
    libc=ctypes.CDLL(None,use_errno=True)
    for path in (source,target):
        if path.is_symlink() or not path.is_file():
            return False
        names=ctypes.create_string_buffer(2048)
        size=libc.listxattr(os.fsencode(path),names,len(names),0)
        if size<0 or set(names.raw[:size].split(b'\0'))-{b'',b'com.apple.provenance'}:
            return False
    if not equal(source,target):
        return False
    with tempfile.TemporaryDirectory(dir=target.parent,prefix='.share-') as tmp:
        clone=Path(tmp)/target.name
        if libc.clonefile(os.fsencode(source),os.fsencode(clone),0)!=0:
            raise OSError(ctypes.get_errno(),'APFS clone failed')
        os.utime(clone,ns=(original.st_atime_ns,original.st_mtime_ns))
        if (clone.samefile(source) or not equal(clone,target)
                or stamp(clone.stat())[4:]!=stamp(original)[4:]
                or clone.stat().st_mtime_ns!=original.st_mtime_ns
                or stamp(target.lstat())!=stamp(original) or stamp(source.lstat())!=stamp(prior)):
            raise ValueError('Unverified replay copy '+str(target))
        os.replace(clone,target)
    return True


def duplicates(work,apply=False):
    """Find identical large replay files. A matching size alone never authorizes a clone."""
    import shutil
    from .trace_space import GIB,MIB,WORK
    if sys.platform!='darwin' or work.is_symlink() or (work.resolve()!=WORK and WORK not in work.resolve().parents):
        raise ValueError('Expected a local macOS work directory')
    def walk(root):
        with os.scandir(root) as items:
            for item in items:
                if item.is_dir(follow_symlinks=False):
                    yield from walk(item.path)
                elif (item.name.endswith('.z') or item.name=='test.sfc') and item.is_file(follow_symlinks=False):
                    info=item.stat(follow_symlinks=False)
                    if (info.st_size>=MIB and info.st_nlink==1 and not info.st_flags and
                            info.st_uid==os.getuid()):
                        yield info.st_size,Path(item.path)
    free=shutil.disk_usage(work).free
    groups={}
    for n,p in walk(work):
        groups.setdefault((n,p.suffix),[]).append(p)
    count=total=0
    for (size,ext),paths in sorted(groups.items(),reverse=True):
        if len(paths)<2:
            continue
        if ext=='.sfc':
            import hashlib
            by_hash={}
            for p in paths:
                by_hash.setdefault(hashlib.sha256(p.read_bytes()).digest(),[]).append(p)
            matches=by_hash.values()
        else:
            matches=[paths]
        for group in matches:
            for p in group[1:]:
                if (clone_equal if apply else equal)(group[0],p):
                    count+=1
                    total+=size
                    if count%500==0:
                        print(count,'matches. Free GiB',round(shutil.disk_usage(work).free/GIB,2),flush=True)
    print('Matched' if not apply else 'Cloned',count,round(total/GIB,2),'logical GiB. Free GiB',
          round(free/GIB,2),'to',round(shutil.disk_usage(work).free/GIB,2))
    return count


if __name__=='__main__':
    import argparse
    from .trace_space import WORK
    parser=argparse.ArgumentParser(description='Share identical archived emulator data on APFS')
    parser.add_argument('--apply',action='store_true')
    duplicates(WORK,parser.parse_args().apply)
