"""Recheck the eight pub voices and the edge of Sarah's manual pause."""
from concurrent.futures import ThreadPoolExecutor
from . import chervil as c,tarragon_checks as t
from .remaster import check

counter=t.counter
ROOT=c.ROOT/'counter'
ENTRY=c.FINAL/'town/pub/cold/entry.bin'


def record():
    trial=c.read()
    def run(key):
        pulse=isinstance(key,int)
        path=ROOT/'edges'/str(key) if pulse else ROOT/key
        counter.pub.h._capture(path,trial,c.SHA,'4'if pulse else key,str(ENTRY.resolve()),
                               str(key)if pulse else '',module='tools.parsley_pub_check')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,(*counter.ROLES,*counter.PULSES)))


def verify():
    reference=t.t.ROOT/'counter/trial'
    check(ENTRY.read_bytes()==(reference/'cold/entry.bin').read_bytes(),'Changed checkpoint outside pub')
    proof=t.pub()
    for key in (*counter.ROLES,*(f'edges/{k}'for k in counter.PULSES)):
        a,b=reference/key,ROOT/key
        paths=t.files(a)
        check(paths==t.files(b)and {'field.tsv','alternate.png','sha256.txt'}<={p.name for p in paths}
              and (b/'sha256.txt').read_text().strip()==c.SHA,'Missing pub replay '+key)
        check(all((a/v).read_bytes()==(b/v).read_bytes()for v in paths if v.name!='sha256.txt'),
              'Different pub dialogue on '+key)
    check((c.ROOT/'members/control/natural/field.tsv').read_bytes()==(reference/'two/field.tsv').read_bytes(),
          'Different path to party menu')
    return dict(roles=len(counter.ROLES),presses=len(counter.PULSES),
                ready=[min(tick for tick,flags in proof['edges'].items()if flags[j])for j in range(2)])


if __name__=='__main__':
    record()
