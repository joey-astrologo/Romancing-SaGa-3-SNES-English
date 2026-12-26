"""Independent full selector and cursor comparison plus an upper-bank stress fixture."""
import os
from pathlib import Path
import subprocess
import tempfile
from . import kalmia as k, aspen_expansion, birch_expansion, cartridge, directory_trial
from . import multibank_check as mc, azalea_routes
from .remaster import check

r=k.r
EDGES=(0xb8ff,0xb900,0xb901,0xb902,0xdc38,0xea6f,0xf158,0xfaef,0xfc3c,0xfc3d,0xfc3e,0xfc3f)
MODES=(0,15,16,256)


def record(root,image):
    root.mkdir(parents=True)
    directory_trial.sweep(root,image,[],direct=True)
    mc.marker_probe(root/'markers',image,None,expanded=True)
    (root/'markers/sha256.txt').write_text(r.sha(image))
    birch_expansion.marker_probe(root/'markers43',image)
    aspen_expansion.marker_probe(root/'markers44',image,overflow=True)
    aspen_expansion.marker_probe(root/'markers53',image,arrival=True)


def edges(root,cart):
    """Mark all in-range probe edges in the fixture, including the formerly empty margins."""
    folder=root.resolve()
    folder.mkdir(parents=True)
    image=bytearray(cart)
    for reset in (0xff00,0x40ff00):
        image[reset:reset+4]=k.h('5c001cc0')
    init=k.h('7818fba97e48abc230a2ff1f9aa25aa5a0a55a4c201c')
    image[0x1c00:0x1c00+len(init)]=init
    image[0x1c20:0x1c26]=k.h('e2205cf71fff')
    for pos in (mc.mb.LATIN,cartridge.EXCHANGE_CODE):
        image[pos:pos+4]=k.h('5c201cc0')
    # As in aspen_expansion, collapse only the inline-name compositor onto the normal English exit.
    start=cart.index(k.h('c220e678a58d0a0a0a0a'),0x67a200,0x67a280)
    image[start+2:start+6]=k.h('5c1c5cfa')
    image[k.TABLE-1:k.TABLE+k.LENGTH+1]=b'\xff'*(k.LENGTH+2)
    with tempfile.TemporaryDirectory(dir=folder)as temp:
        target=Path(temp)/'markers.sfc'
        target.write_bytes(image)
        with (folder/'run.log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=60',target,r.TEST/'kalmia.lua'],
                           cwd=temp,env=dict(os.environ,HOME=temp,RS_OUT=str(folder)),stdout=log,
                           stderr=subprocess.STDOUT,check=True,timeout=70)
    (folder/'sha256.txt').write_text(r.sha(cart))


def check_edges(root,cart):
    check((root/'sha256.txt').read_text().strip()==r.sha(cart),'Wrong edge trial')
    data=(root/'routes.bin').read_bytes()
    check(len(data)==len(EDGES)*len(MODES)*256 and set(data)<={48,49},'Incomplete CPU probe')
    for i,hit in enumerate(data):
        bank,idx=divmod(i,len(EDGES)*len(MODES))
        j,m=divmod(idx,len(MODES))
        if bank==0x55:
            check((hit==49)==(0xb900<=EDGES[j]<0xfc3e and MODES[m]<16),'Wrong 55 edge')
    return len(data)


def expected(files,info):
    """Updated bytes for the ordinary selector and marker sweeps. Preserve every old pool."""
    names=files['selector/lookups.tsv'].decode('ascii').splitlines()
    bitmap=bytearray(files['markers53/routes.bin'])
    for n,(a,b)in info['events'].items():
        check(k.FIRST<=a<b<k.LIMIT,'Wrong 55 event')
        names[n]=f'{n:03X}\t55\t{a&65535:04X}\t{b&65535:04X}\t1'
    for pc in info['marks']:
        index=65536+32769+(pc&65535)+1
        check(k.FIRST<=pc<k.LIMIT and bitmap[index]==48,'Invalid upper marker')
        bitmap[index]=49
    return {**files,'selector/lookups.tsv':('\n'.join(names)+'\n').encode('ascii'),'markers53/routes.bin':bytes(bitmap)}


def verify(root,base,trial):
    check(k.build(base)==trial,'Different source')
    before=azalea_routes.evidence(root/'base',r.sha(base))
    after=azalea_routes.evidence(root/'trial',r.sha(trial))
    want=expected(before,k.event(base))
    for name,data in want.items():
        check(data==after[name],'Unexpected probe result in '+name)
    count=sum(len(v)for key,v in after.items()if key.endswith('.bin'))
    check(len(after['selector/lookups.tsv'].splitlines())==3072 and count==473605,'Partial sweep')
    return count,check_edges(root/'edges',trial)
