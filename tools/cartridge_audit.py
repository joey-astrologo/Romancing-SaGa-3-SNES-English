"""Account for active field pools, native redirects and reserved private experiments."""
from collections import Counter
import json
import re
from . import checkpoint, chamomile, event_direct, quince, primula, cosmos, larkspur_pool as pool
from .remaster import check

r = checkpoint.r
# The original dispatch entries stay native for these post-condition calls.
# Cross-checked against Chamomile.fields() at the baseline.
REDIRECTED = {0x90c:(0x4d72d8,0x4d7517), 0x90d:(0x4db050,0x4db384),
              0x959:(0x4deb80,0x4dec65), 0x95b:(0x4dddc0,0x4de087), 0x95c:(0x4de770,0x4de9c2),
              0x95d:(0x4de088,0x4de1f2), 0x95e:(0x4dec66,0x4ded55),
              0x452:(0x4d9d58,0x4d9e04), 0x453:(0x4d9e05,0x4d9e67)}
RESERVED = {'Zweig':(0x752a48,0x752d20),'dream items':(0x75ef58,0x75f8f8),
            'Vanguard ferry':(0x73e4f0,0x73e6d8),'dolphins':(0x73ed50,0x73f018),
            'Faros house':(0x734c58,0x734fc8),'Faros reply':(0x735698,0x735b20)}


def marker_set(first, table):
    return {first+i*8+bit for i,b in enumerate(table) if b for bit in range(8) if b & (1<<bit)}


def survey(cart, reserved=RESERVED):
    stock = r.rom_bytes()
    from . import story_space as space
    space.check_reader(cart)
    directory = list(event_direct.SLOT.iter_unpack(cart[0x410000:0x410000+event_direct.SIZE]))
    check(all(directory[n] == (0,0,0) for n in REDIRECTED),
          'Recheck native redirects')
    regions = space.regions(cart)
    banks=bytes.fromhex('4d4f737561676d717d'+(''.join(space.EXTRA) if space.expanded(cart) else ''))
    refs = [int.from_bytes(m[1],'little') for m in re.finditer(
        rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..['+re.escape(banks)+rb']))',cart,re.S)]
    result = {}
    for mod, parent, fragments in (
        (quince, quince.p, [(quince.TABLE,quince.SIZE)]),
        (primula, primula.j, [(primula.TABLE,primula.SIZE)]),
        (cosmos, cosmos.n, [(cosmos.LOW,4096),(cosmos.HIGH,4096)]),
        (pool, pool.b, [(a,2048) for a in pool.TABLES]),
        *((p,space.PAPAYA if p in space.EXTRA.values() else space.base,[(p.TABLE,p.SIZE)]) for p in regions.values())):
        first, stop = mod.FIRST, mod.STOP
        bank = first >> 16
        masks = b''.join(cart[x:x+n] for x,n in fragments)
        marks = marker_set(first,masks)
        slots = {n:((bank<<16)+lo,(bank<<16)+(hi or 65536))
                 for n,(lo,k,hi) in enumerate(directory) if k==bank}
        if mod is quince:
            slots.update(REDIRECTED)
        spans = sorted(slots.values())
        end = first
        owned = set()
        for a,z in spans:
            check(end <= a < z <= stop,'Overlapping or invalid selector at %06X' % a)
            owned.update(range(a,z))
            end = z
        check(marks <= owned and all(0x50 <= cart[i] <= 0x5f for i in marks),
              'Invalid glyph marker in %02X' % bank)
        # Each bit represents a byte. Never offer a shared bitmap byte, a separator
        # or a partial eight-byte group, even if the area matches the original.
        free = bytearray(len(masks))
        gaps=mod.free(parent.read())
        if bank in space.BANKS or bank in space.EXTRA_BANKS:
            check(all(any(a<=x<y<z for a,z in gaps) and x%8==0 and cart[y]==0
                      for x,y in spans),'Invalid story selector')
        for a,z in gaps:
            for pos in range(a,z,8):
                off = (pos-first)//8
                if not masks[off] and cart[pos:pos+8] == stock[pos-0x400000:pos-0x400000+8]:
                    free[off] = 1
        for a,z in [*((a,z+1) for a,z in spans), *reserved.values(), *((a-8,a+9) for a in refs)]:
            if a < stop and first < z:
                i,j = max(0,(a-first)//8), min(len(free),(z-first+7)//8)
                free[i:j] = bytes(j-i)
        ranges = [(first+m.start()*8, first+m.end()*8) for m in re.finditer(b'\x01{10,}',free)]
        result[f'{bank:02X}'] = dict(scripts=len(slots), used=len(owned), marks=len(marks),
            available=sum(z-a for a,z in ranges), largest=max((z-a for a,z in ranges),default=0),
            occupied={f'{n:03X}':[a,z] for n,(a,z) in slots.items()}, ranges=ranges)
    return result


def paging(cart):
    from . import help_atlas as atlas
    rowan = (r.WORK/'rowan4/test.sfc').read_bytes()
    check(r.sha(rowan)==atlas.rx.PARENT,'Unverified Rowan')
    for a,raw in atlas.parts(rowan):
        if a == 0x456000:
            # Larch shares the help queue with the cost transfer.
            check(raw[0x30a:0x30e]==bytes.fromhex('ad2a37c9'),'Unknown menu queue')
            raw = raw[:0x30a]+bytes.fromhex('5cbafc5d')+raw[0x30e:]
        check(cart[a:a+len(raw)]==raw,'Changed paging data at %06X'%a)
    for a,_,new in atlas.HOOKS:
        check(cart[a:a+len(new)//2]==bytes.fromhex(new),'Changed help hook')
    return dict(Counter(len(masks) for row,masks in atlas.entries(rowan).values()))


def audit():
    cart, report = checkpoint.baseline()
    stock = r.rom_bytes()
    report['help_pages'] = paging(cart)
    report['pools'] = survey(cart)
    report['reserved'] = RESERVED
    report['banks'] = {f'{k:02X}':sum(a!=b for a,b in zip(cart[k<<16:(k+1)<<16],
                       stock[(k-64)<<16:(k-63)<<16])) for k in range(64,128)}
    return report


def publish(folder, data):
    rows = ''.join(f"<tr><th>{k}</th><td>{p['scripts']}</td><td>{p['used']:,}</td>"
                   f"<td>{p['available']:,}</td><td>{p['largest']:,}</td></tr>" for k,p in data['pools'].items())
    total = sum(p['available'] for p in data['pools'].values())
    summary = f"""<aside>Chamomile · The 8 MiB ROM matches the guarded rebuild and the result of applying
    the private IPS to Japanese v1.1. All 86 Bold widths and masks match the cartridge.</aside>
    <h2>Field storage</h2>
    <p>Four field banks have {total:,} candidate bytes left in separate runs. A script and its separator must fit in
    one run. The map excludes live scripts, nine indirect entries, open experiments and possible long references.
    Computed references still require checking at insertion.</p>
    <style>table{{width:100%;border-collapse:collapse}}th,td{{text-align:right;padding:.5em;border-bottom:1px solid #48626a}}</style>
    <div style="overflow:auto"><table><thead><tr><th>Bank</th><th>Scripts</th><th>Script bytes</th>
    <th>Candidate bytes</th><th>Largest run</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p>The linked JSON lists all 64 expansion banks by differences from their original mirrors.
    An unchanged byte may still have an owner. Only the four audited field pools have candidate ranges.</p>
    <h2>Retained emulator evidence</h2><p>These earlier Mesen captures illustrate the two-page help system.
    The live help tables, all 145 entries and their hooks were rechecked on Chamomile, including
    the shared skill-cost dispatch. 61 entries use one page and 84 use two. The page turns after
    120 visible frames. The name comparison includes edited and default names.</p>"""
    info = folder/'cartridge.json'
    info.write_text(json.dumps(data,indent=2)+'\n')
    pairs = [(f'Skills · page {i+1}',*(r.WORK/f'elm-tests/help/{s}/skills/15122-{i}.png'
             for s in ('control','trial')))for i in (0,1)]
    links = [('Cartridge map',info),('Full help comparison',r.WORK/'elm-tests/help/index.html'),
             ('Live names',r.WORK/'juniper-names/cb569a30/spacing.html'),('Ship checks',r.WORK/'chamomile/index.html')]
    (folder/'index.html').write_text(checkpoint.report(folder,'Tools, font and cartridge',summary,pairs,links,data))


if __name__=='__main__':
    report = audit()
    folder = r.WORK/'phase1'
    folder.mkdir(exist_ok=True)
    publish(folder,report)
    for k,d in report['pools'].items():
        print(k,{a:v for a,v in d.items() if a not in ('occupied','ranges')})
