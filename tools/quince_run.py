"""Exercise upper field storage independently of the playable cartridge."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
from . import quince as q, kalmia_probes as k, hibiscus_help_run as help_run
from .remaster import check

r=q.r
ROOT=q.ROOT/'final'
SHA='4c36eec3fc8471981a527ba56d72945331a9101adf4696eb508e51c65e4a9dcc'
TEST='d0d69d3089961e7384b96739df31dd42fb1c107d58d8b0a5eaf50a6f5f5c9f88'


def probe(folder,cart,full=False,*,fixture='quince.lua',story_banks='',timeout=75):
    folder.mkdir(parents=True)
    image=bytearray(cart)
    if full:
        image[q.TABLE:q.TABLE+q.SIZE]=b'\xff'*q.SIZE
    for pc in (0xff00,0x40ff00):
        image[pc:pc+4]=q.h('5c001cc0')
    init=q.h('7818fba97e48abc230a2ff1f9aa25aa5a0a55a4c201c')
    image[0x1c00:0x1c00+len(init)]=init
    image[0x1c20:0x1c26]=q.h('e2205cf71fff')
    # Include the original room dispatch when surveying the full event archive.
    stock=k.cartridge.EXCHANGE_CODE
    if fixture=='field_inventory.lua':
        stock=0x3a5c13
        check(cart[stock:stock+9]==q.h('c2209c3fd35cfc1fff'),'Changed native dispatch')
    for pc in (k.mc.mb.LATIN,stock):
        image[pc:pc+4]=q.h('5c201cc0')
    name=cart.index(q.h('c220e678a58d0a0a0a0a'),0x67a200,0x67a280)
    image[name+2:name+6]=q.h('5c1c5cfa')
    with TemporaryDirectory(dir=folder)as tmp:
        path=Path(tmp)/'test.sfc'
        path.write_bytes(image)
        with (folder/'run.log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner',f'--timeout={timeout}',path,r.TEST/fixture],
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder),RS_STORY_BANKS=story_banks),cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,timeout=timeout+15,check=True)
    (folder/'sha256.txt').write_text(r.sha(cart))


def record():
    parent=q.p.read()
    empty=q.build(parent)
    example,_=q.relocate(parent)
    check(r.sha(empty)==SHA and r.sha(example)==TEST,'Changed bank images')
    ROOT.mkdir(parents=True)
    (ROOT/'test.sfc').write_bytes(empty)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(probe,ROOT/tag,image,tag=='full')for tag,image in
              [('before',parent),('empty',empty),('example',example),('full',empty)]]
        for key,fn in [('yarmouth',q.p.l.kalmia_run.cold),('workshop',q.p.w.record),
                       ('routing',k.record),('edges',k.edges)]:
            jobs.append(pool.submit(fn,ROOT/key,empty))
        for key,route,button in help_run.matrix():
            tape,shots=help_run.plan(route,button,True)
            jobs.append(pool.submit(help_run.t.capture,ROOT/'help'/key,example,tape,shots,route.mode,
                                    probes=(136565,136625)))
        for job in jobs:
            job.result()
