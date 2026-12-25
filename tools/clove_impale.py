"""Keep the original fast fallback for Thomas's Scratch and 2CE8 calls."""
from . import nutmeg as n
from .remaster import check

r=n.r
ROOT=r.WORK/'clove-forest'
h=bytes.fromhex


def edits(rom):
    # Move the split down to Impale. Both original bow checks return to
    # Cinnamon's code and all misses below 3274 take the original branches.
    # In the upper range, the second split retains Sylvan Dart and Feint.
    # Peck checks X before drawing. Other sources still reach the native path.
    sites=[
        (0x3a5e5b,'5033','7432'),
        (0x3a5e6d,'00','d8'),
        (0x5e62df,'60ac','1062'),
        (0x5e6c10,'4c00a03c023c','4c60ac4c00a0'),
        (0x5e6c8b,'8d','87')]
    changes=[]
    for p,old,new in sites:
        check(rom[p:p+len(h(old))]==h(old),f'Changed entry at {p:06x}')
        changes.append((p,h(new)))
    assemble=n.battle.a.b.birch.name_entry.assemble
    native=r.rom_bytes()
    for p,script,old,size in [(0x5ea000,'redwood_actions',112,114),(0x5eac60,'cinnamon_impale',134,139)]:
        code=assemble(script,defines=('CLOVE',))
        check(len(code)==size and rom[p:p+old]==assemble(script) and
              rom[p+old:p+size]==native[p+old-0x400000:p+size-0x400000],
              'Changed timing routine or occupied tail')
        changes.append((p,code))
    return changes


def aligned(rom):
    return n.s.redwood.yew.join(rom,rom,edits(rom))


def snow(rom):
    updated=aligned(rom)
    code=n.battle.a.b.birch.name_entry.assemble('redwood_actions',defines=('CLOVE','SNOW'))
    check(len(code)==119 and updated[0x5ea072:0x5ea077]==r.rom_bytes()[0x1ea072:0x1ea077],
          'Unexpected space after Peck')
    return n.s.redwood.yew.join(updated,updated,[(0x5ea000,code)])


def peck_probe(path,rom,script='redwood_reject.lua'):
    path.mkdir(parents=True)
    (path/'test.sfc').write_bytes(rom)
    n.battle._mesen(path,rom,script)
    return [int(row.split()[12]) for row in (path/'defend/turn.tsv').read_text().splitlines()]


def record_peck():
    from . import clove as c
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(peck_probe,ROOT/name,c.read(root=c.FINAL),script)
              for name,script in [('valid','redwood_actions.lua'),('confirm','redwood_reject.lua')]]
        for job in jobs:
            job.result()


def peck():
    from . import clove as c
    result={}
    for key,baseline in [('valid','oldpeck'),('confirm','original')]:
        a,b=ROOT/baseline,ROOT/key
        for path,digest in [(a,c.SHA),(b,c.RESTORED)]:
            check(r.sha((path/'test.sfc').read_bytes())==digest and
                  (path/'defend/sha256.txt').read_text().strip()==digest,'Wrong Peck ROM')
        check((a/'start.mss').read_bytes()==(b/'start.mss').read_bytes() and
              len((a/'defend/turn.tsv').read_text().splitlines())==9,'Incomplete Peck probe')
        def files(d):
            return {p.name for p in (d/'defend').iterdir() if p.suffix in ('.bin','.dp','.tsv','.srm')}
        names=files(a)
        check({'turn.tsv','state.bin','layer.tsv','video.bin'}<=names==files(b),'Incomplete Peck data')
        for file in sorted(names):
            old=bytearray((a/'defend'/file).read_bytes())
            if key=='valid' and file in ('1-C2CC7C.dp','1-C2CCA4.dp'):
                # The two NOPs shift the saved interrupted PC by two bytes.
                check(len(old)==256 and old[250:253]==h('32a05e'),'Unexpected prior Peck PC')
                for path,pc in ((a,0x5ea032),(b,0x5ea034)):
                    check((path/'test.sfc').read_bytes()[pc-1:pc+5]==h('cad0fde6aae6'),
                          'Peck return is outside the counter loop')
                old[250]=0x34
            check(old==(b/'defend'/file).read_bytes(),'Changed '+file)
        for file in ('91.png','92.png','93.png'):
            check((a/'defend'/file).read_bytes()==(b/'defend'/file).read_bytes(),'Changed '+file)
        result[key]=len(names)
    return result
