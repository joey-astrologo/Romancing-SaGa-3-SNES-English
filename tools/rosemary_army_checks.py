"""Joined army tests, with each change measured on the same playing routes."""
from concurrent.futures import ThreadPoolExecutor
from . import rosemary as build
from .remaster import check

o=build.orders
m,f=o.m,o.f
ROOT=build.ROOT/'army-joined'


def layers():
    base=build.read('army')
    first=m.apply(base)
    guarded=f.guard(f.apply(first))
    trial=o.apply(guarded)
    formations=o.apply(f.guard(first))
    check(trial==build.read()==f.apply(formations),'Inconsistent menu layers')
    return base,first,guarded,formations,trial


def record():
    base,first,guarded,formations,trial=layers()
    jobs=[(m.capture,'six/control',base),(m.capture,'six/trial',first),
          (m.capture,'orders/guarded',guarded),(m.capture,'orders/ordinary',trial),
          (o.capture,'orders/control',base),(o.capture,'orders/trial',trial),
          (f.capture,'formation/control',formations),(f.capture,'formation/trial',trial)]
    with ThreadPoolExecutor(3)as pool:
        pending=[pool.submit(fn,ROOT/key,cart)for fn,key,cart in jobs]
        for job in pending:
            job.result()
    f.capture(ROOT/'victories',trial,diagnostic=True)


if __name__=='__main__':
    record()


def verify(*,gallery=False):
    import json
    base,first,guarded,formations,trial=layers()
    six=m.verify(ROOT/'six',base,first)
    if gallery:
        m.gallery(ROOT/'six',base,first)
    formation=(f.gallery if gallery else f.verify)(ROOT/'formation',formations,trial)
    orders=o.verify(ROOT/'orders',base,guarded,trial,write=gallery)
    # Every new branch is exercised by a paired replay. Close the two
    # intermediate comparisons, including both native strategy fields.
    before=ROOT/'six/control'
    after=ROOT/'orders/ordinary'
    extra=ROOT/'victories'
    reference=f.ROOT/'orders'
    proof=f.check_cases(reference)
    check((extra/'test.sfc').read_bytes()==trial and
          (extra/'sha256.txt').read_text()==build.SHA,'Wrong victory cartridge')
    def identical(a,b,fields):
        for field in fields:
            check((a/field).read_bytes()==(b/field).read_bytes(),f'Changed {b.name} {field}')
    full=('trace.tsv','battle.tsv','core.json')
    def names(folder):
        return [k+'.png' for k in json.loads((folder/'core.json').read_text())['captures'].values()]
    pictures=names(before)
    identical(reference/'restored',extra,(*full,'formation.z',*names(extra)))
    identical(ROOT/'six/trial',ROOT/'formation/control',('trace.tsv','battle.tsv',*pictures))
    identical(ROOT/'formation/trial',after,('trace.tsv','battle.tsv',*pictures))
    identical(after,extra,('trace.tsv','battle.tsv',*pictures))
    for folder,src,digest in [(build.parent.FINAL,before,build.parent.SHA),(build.FINAL,after,build.SHA)]:
        normal=folder/'routes/trial'
        check((normal/'sha256.txt').read_text().strip()==digest,'Incorrect campaign image')
        identical(src,normal,(*full,*pictures))
        for sub in ('routes/reunion/trial','palace/trial'):
            dest=folder/sub
            check((dest/'sha256.txt').read_text().strip()==digest,'Incorrect return route')
            for key in ('trace.tsv','battle.tsv'):
                check((dest/key).read_bytes().splitlines()==(src/key).read_bytes().splitlines()[:-1],
                      'Changed battle prefix '+sub)
    changed=[int(a.split()[0])for a,b in zip(*[(x/'battle.tsv').read_bytes().splitlines()for x in (before,after)])if a!=b]
    check(changed==sorted(t for x,y in (*m.WINDOWS,*f.CHANGED)for t in range(x,y+1)),'Unexpected changes in army replay')
    return dict(six=six,orders=orders,formation=formation,changes=len(changed),victories=proof)
