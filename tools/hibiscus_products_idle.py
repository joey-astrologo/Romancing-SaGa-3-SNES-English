"""Independent every-frame WRAM evidence for unchanged purchase visits."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
import zlib
from concurrent.futures import ThreadPoolExecutor
from . import hibiscus_products_check as h
from .remaster import check

dev,t=h.dev,h.run.t
walk=t.t.t.t.walk
ROOT=h.ROOT/'evidence'


def worker(digest,path,settings,opts):
    original=walk.worker
    # Independent deflate windows see each previous 16 KiB strip.
    control=digest==h.m.PARENT
    streams=[zlib.compressobj(1)for _ in range(1 if control else 8)]
    chunks=[bytearray()for _ in streams]
    def sample(*args,before_sample):
        def record(tick,ptr):
            before_sample(tick,ptr)
            for i,stream in enumerate(streams):
                row=ctypes.string_at(ptr+0x1f60,48)if control else ctypes.string_at(ptr+i*16384,16384)
                chunks[i].extend(stream.compress(row))
        original(*args,before_sample=record)
        for i,stream in enumerate(streams):
            Path(f'memory{i}.z').write_bytes(chunks[i]+stream.flush())
    with patch.object(walk,'worker',sample):
        dev.run.worker(digest,path,settings,opts)


if __name__=='__main__':
    worker(*sys.argv[1:])


def capture(folder,cart,case):
    tape,shots=dev.run.plan(case)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as output:
        output.write(tape)
    opts=dict(lo=t.SEAT,state=str(t.STATE.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[t.SEAT,136325,136565,136625,*shots],sha=t.r.sha(tape))
    walk.road.g.h._capture(folder,cart,t.r.sha(cart),str(path.resolve()),json.dumps(opts),
                          json.dumps(case),module='tools.hibiscus_products_idle')


def batch(root,jobs,*,control=False):
    trial=h.m.base.read()if control else h.m.build(h.m.base.read())
    with ThreadPoolExecutor(2)as pool:
        work=[pool.submit(capture,root/name,trial,case)for name,case in jobs]
        for job in work:
            job.result()


def columns(case,name,info,root=h.ROOT,previous=h.m.base.FINAL/'development'):
    old,new=previous/'trial'/name,root/'development/trial'/name
    original,probe=root/'stacks'/name,root/'evidence'/name
    tape,shots=dev.run.plan(case)
    rows,data=h.p.panel.trace(old,h.m.PARENT,tape,shots)
    trial,state=h.p.panel.trace(new,h.m.SHA,tape,shots)
    h.p.panel.trace(original,h.m.PARENT,tape,shots)
    h.p.panel.trace(probe,h.m.SHA,tape,shots)
    for f in ['field.tsv','core.json',*[f't{v}.png'for v in [*shots,len(tape)]]]:
        check((old/f).read_bytes()==(original/f).read_bytes(),'Different original instrumented replay '+name)
        check((new/f).read_bytes()==(probe/f).read_bytes(),'Different instrumented replay '+name)
        if f!='field.tsv':
            check((new/f).read_bytes()==(old/f).read_bytes(),'Different purchase view '+name)
    expected={}
    for i,kind in enumerate(('weapon','armor')):
        lo,hi=info['events'][h.CODE[kind]]
        first=h.NATIVE[kind]
        for j,rel in enumerate((0,5,9,12)):
            expected[136530+5*i+j]=(f'{first+rel:06X}',f'{(first+60)&65535:04X}',
                                      f'{lo+rel:06X}',f'{hi&65535:04X}')
    strips=[memoryview(zlib.decompress((probe/f'memory{i}.z').read_bytes()))for i in range(8)]
    check(all(len(part)==16384*len(rows)for part in strips),'Incomplete WRAM proof')
    previous_stack=zlib.decompress((original/'memory0.z').read_bytes())
    check(len(previous_stack)==48*len(rows),'Incomplete original stack')
    residues=0
    sites=set()
    for j,(a,b)in enumerate(zip(rows,trial)):
        tick=j+t.SEAT
        check(a[:5]+a[7:13]+a[14:]==b[:5]+b[7:13]+b[14:],'Changed purchase columns')
        ram=b''.join(part[j*16384:(j+1)*16384]for part in strips)
        check(t.r.sha(ram)==b[13],'Wrong WRAM evidence')
        if tick in state:
            check(state[tick]==ram,'Wrong sample')
        stack=previous_stack[j*48:j*48+48]
        if tick in expected:
            check(tuple(a[5:7]+b[5:7])==expected[tick] and a[1]==('90C'if tick<136535 else '90D')and
                  a[8]=='1','Unexpected inactive event')
            def cursor(row):
                return int(row[5],16).to_bytes(3,'little')+int(row[6],16).to_bytes(2,'little')
            check(ram[0x78:0x7d]==cursor(b),'Wrong recorded cursor')
            ram=ram[:0x78]+cursor(a)+ram[0x7d:]
        else:
            check(a[5:7]==b[5:7],'Changed unrelated script')
        # Reconstruct the control byte for byte. Only the exact original
        # stack bytes measured on this frame can be used. Both recordings
        # also have to match the earlier independent full-WRAM hashes.
        if ram[0x1f60:0x1f90]!=stack:
            check(tick>=136530,'Changed stack before completion checks')
            sites.update(0x1f60+i for i,v in enumerate(stack)if ram[0x1f60+i]!=v)
            ram=ram[:0x1f60]+stack+ram[0x1f90:]
            residues+=1
        if tick in data:
            check(data[tick]==ram,'Wrong original sample')
        check(t.r.sha(ram)==a[13],f'Unexpected change in {name} at {tick}')
    check(sites<=set(range(0x1f70,0x1f7b)),'Unexpected stack location')
    return dict(name=name,frames=len(rows),moved=len(expected),residues=residues,sites=sorted(sites))


def verify(root=h.ROOT):
    """Historical direct-selector experiment only. The gate uses exact hashes."""
    info=h.m.event(h.m.base.read())
    results=[columns(case,name,info,root)for name,case in dev.cases()]
    summary={k:sum(x[k]for x in results)for k in ('frames','moved','residues')}
    check(summary==dict(frames=90630,moved=424,residues=41216),'Different historical timing')
    return summary
