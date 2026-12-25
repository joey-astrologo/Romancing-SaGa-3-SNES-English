"""Reconstruct the previous full-memory hash from each new field sample off-console."""
from pathlib import Path
import sys
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from . import sorrel as v, yew_loanne as hall, yew_caldawing as foe
from .remaster import check

r,c,visit=v.r,v.c,v.visit
ROOT=v.ROOT/'memory'
PINS=('c5c6fd7a4b5ab5829e836ef9e96070c164602c37a2eb869af4f1297968977d7a',
      'e150e7efa04e185ee5caf3292f2398c8b04590ae51f9e3c5f8a7a7b49f5f1663')


def glyphs():
    banks=[]
    for folder,pin in zip((c.FINAL/'palace/trial',v.ROOT/'ellen/palace'),PINS):
        raw=(folder/'address.bin').read_bytes()
        start=raw.index(b'RAM:131072:')+11+0x400
        block=raw[start:start+88]
        check(r.sha(block)==pin,'Different strategy glyph data')
        banks.append(block)
    old,new=banks
    indexes=[n for n in range(88) if old[n]!=new[n]]
    check(len(indexes)==56 and min(indexes)==9 and max(indexes)==87,'Different strategy offsets')
    return old,new,indexes


def worker(digest,key):
    original=r.sha
    old,new,indexes=glyphs()
    # The primary recorder still receives the original digest. Only the
    # detached byte string gets the previous glyph data for comparison.
    def observe(data):
        result=original(data)
        if len(data)==131072 and all(data[1024+i]==new[i]for i in indexes):
            copied=bytearray(data)
            for i in indexes:
                copied[1024+i]=old[i]
            out.write(result+' '+original(copied)+'\n')
        return result
    with Path('counterpart.tsv').open('w')as out,patch.object(r,'sha',observe):
        if key=='palace':
            visit.f.worker(digest)
        elif key=='hall':
            hall.worker(digest,forest_taps=foe.PULSES)
        else:
            check(key in hall.EDITS,'Unexpected name')
            hall.worker(digest,v.FINAL/'routes/reunion/trial/entry.bin',key,forest_taps=foe.PULSES)


def record():
    image=v.read()
    def run(key):
        visit.pub.h._capture(ROOT/key,image,v.SHA,key,module='tools.sorrel_memory')
        print(key,(ROOT/key/'counterpart.tsv').stat().st_size,flush=True)
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,('palace','hall',*hall.EDITS)))


if __name__=='__main__':
    if sys.argv[1:]==['--record']:
        record()
    else:
        worker(*sys.argv[1:])


def folders(key):
    if key=='palace':
        return 'palace/trial'
    if key=='hall':
        return 'routes/reunion/trial'
    check(key in hall.EDITS,'Unrecognized name')
    return 'routes/reunion/assisted/'+key


def check_state(before,after):
    old,new,indexes=glyphs()
    mark=b'RAM:131072:'
    start=before.index(mark)+len(mark)+1024
    check(len(before)==len(after)==823407 and start==after.index(mark)+len(mark)+1024,
          'Changed snapshot format')
    expected=bytearray(before)
    for i in indexes:
        check(expected[start+i]==old[i],'Changed original strategy pattern')
        expected[start+i]=new[i]
    check(expected==after,'State changed outside strategy glyphs')


def verify_run(key):
    a,b=[cart.FINAL/folders(key) for cart in (c,v)]
    run=ROOT/key
    for d,digest in ((a,c.SHA),(b,v.SHA),(run,v.SHA)):
        check((d/'sha256.txt').read_text().strip()==digest,'Wrong field replay '+key)
    before,after,repeat=[(d/'field.tsv').read_bytes()for d in (a,b,run)]
    check(after==repeat,'Field replay changed '+key)
    x,y,proof=before.splitlines(),after.splitlines(),(run/'counterpart.tsv').read_bytes().splitlines()
    if key in ('palace','hall'):
        battle=(run/'battle.tsv').read_bytes().splitlines()
        early,proof=proof[:5409],proof[5409:]
        matched={v.split()[0]for v in early}
        check(r.sha(b'\n'.join(early))=='0ebb66c11fc130f7f1a47ae2714793f6733c458c448e439445b910e5205917e4'
              and [line.split()[0] for line in early]==[row.split()[1] for row in battle
                   if row.split()[1] in matched],
              'Changed pre-field samples')
    check(len(x)==len(y)==len(proof)=={'palace':24851,'hall':11734}.get(key,3022),'Incomplete field proof '+key)
    for i,(left,right,row) in enumerate(zip(x,y,proof)):
        src,dst=left.split(),right.split()
        check(len(src)==len(dst)==14 and src[12]!=dst[12] and row.split()==[dst[12],src[12]],
              'Different work RAM on '+key+' at '+str(i))
        src[12]=dst[12]
        check(src==dst,'Different field input, state or party on '+key)
    for p in a.glob('*.bin'):
        check_state(p.read_bytes(),(b/p.name).read_bytes())
        check((b/p.name).read_bytes()==(run/p.name).read_bytes(),'Different field checkpoint')
    return len(x)


def verify():
    return {key:verify_run(key)for key in ('palace','hall',*hall.EDITS)}
