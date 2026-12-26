"""Controller, bitmap, selector and screen comparisons for House Rzhyev."""
import json

from . import foxglove_family_run as u, foxglove_ryblov_check as prior, foxglove_pool as pool
from .fennel_preview import STYLE, pic
from .remaster import check

t, r, ROOT = u.t, u.r, u.ROOT


def probes(root=ROOT, *, record=False):
    return pool.probes(root, t, t.parent, t.parent.fields, u.SHA, record=record)


# Entry, first free tick, original text stop, translated stops, row anchor.
TIMES = {
    '709': (29998, 30220, 30028, (30029,), 135),
    '70A': (30719, 30941, 30753, (30748,), 31),
    '70B': (30771, 30993, 30805, (30811,), 143),
    '70C': (30564, 31222, 30605, (30584, 30819, 31032), 23),
}


def trace(root, key, cart, en, info):
    folder = root / ('trial' if en else 'base') / key
    lo, tape, shots = u.inputs(key, en)
    rows = prior.q.c.wc.kc.read(folder, r.sha(cart), tape, shots, lo)
    if key == 'walk':
        check([rows[i][2] for i in shots] == ['05F', '004', '0DC', '0DA', '0DE', '0E1', '0E1', '0E1']
              and rows[-1][3:5] == ['288', '224'] and rows[-1][11] == '2000', 'Missed Rzhyev house')
        return rows

    before = (folder / f'w{lo}.bin').read_bytes()
    after = (folder / f'w{len(tape)-1}.bin').read_bytes()
    check(r.sha(before) == rows[0][13] and
          before == (folder.parent / 'walk' / f'w{lo}.bin').read_bytes(), 'Different walk checkpoint')
    check(before[0xf000:0xf30a] == after[0xf000:0xf30a]
          and before[0xf30e:0xf500] == after[0xf30e:0xf500], 'Changed inventory or story data')
    start, end, old_wait, waits, y = TIMES[key]
    check(rows[start-lo][1] == key and
          all(int(row[7]) == int(start <= i < end) for i, row in enumerate(rows, lo)),
          'Different address or handoff '+key)
    n = int(key, 16)
    if en:
        pcs = info['waits'][n]
        pages = t.PAGES[t.LINES[n]]
        check(len(pages) == len(shots) == len(waits) == len(pcs), 'Different page count')
        for tick, page in zip(shots, pages):
            prior.ink(folder, tick, [(16, y, page, False)])
    else:
        waits = (old_wait,)
        pcs = (next(b for event, _, _, b in t.f.sfc.event_ranges(r.rom_bytes()) if event == n)+0xc00000,)
    for tick, pc, shot in zip(waits, pcs, shots):
        check(tick <= shot and int(rows[tick-lo-1][5], 16) != pc
              and all(int(row[5], 16) == pc for row in rows[tick-lo:shot-lo+36]),
              'Wrong wait or lost reading time '+key)
    return rows


def compare_frames(root, key):
    from PIL import Image, ImageChops
    _, tape, shots = u.inputs(key, True)
    left, right = (root / side / key for side in ('base', 'trial'))
    if key != 'walk':
        tick = len(tape)-1
        a, b = [(folder / f'w{tick}.bin').read_bytes() for folder in (left, right)]
        check(a[0xd9aa:0xdaea] == b[0xd9aa:0xdaea], 'Different family actor states')
    for tick in ([*shots, len(tape)] if key == 'walk' else [len(tape)]):
        paths = [folder / f't{tick}.png' for folder in (left, right)]
        before, after = [path.read_bytes() for path in paths]
        if key != '70C':
            check(before == after, 'Presentation outside the panel changed '+key)
            continue
        check(r.sha(before).startswith('a980a973756ed3f5') and r.sha(after).startswith('677dd3ea3e19553d'),
              'Different background after Boris')
        with Image.open(paths[0]) as old, Image.open(paths[1]) as new:
            x, y = old.convert('RGB'), new.convert('RGB')
            check(ImageChops.difference(x, y).getbbox() == (250, 20, 256, 31)
                  and sum(a != b for a, b in zip(x.getdata(), y.getdata())) == 16,
                  'Unexpected animated pixels')


def verify(root=ROOT, *, control=None, image=None):
    base = t.parent.read()
    info = t.event(base)
    if control is None:
        control = base
    if image is None:
        image = t.build(base)
        check(r.sha(image) == u.SHA, 'Unexpected family overlay')
    check(all(image[a:a+len(d)] == d and control[a:a+len(d)] == base[a:a+len(d)] for a, d in info['edits']),
          'Different family data')
    seen = set()
    ticks = panels = 0
    for key in u.ALL:
        old = trace(root, key, control, False, info)
        new = trace(root, key, image, True, info)
        prior.q.c.wc.gameplay(old, new)
        if key == 'walk':
            check(old == new, 'Different journey')
            want = set()
        else:
            n = int(key, 16)
            cutoff = TIMES[key][0] - u.MOVES[key][0]
            check(old[:cutoff] == new[:cutoff], 'Different approach '+key)
            want = set(info['paths'][n])
            panels += len(t.PAGES[t.LINES[n]])
        actual = {int(row[5], 16) for row in new} & set(info['marks'])
        check(actual == want, 'Different marker path '+key)
        seen.update(actual)
        ticks += len(new)
        compare_frames(root, key)
    check(seen == set(info['marks']), 'Unseen family text')
    return dict(pairs=len(u.ALL), ticks=ticks, panels=panels, marks=len(seen),
                scripts=len(t.LINES), records=len(t.PAGES))


def gallery(root=ROOT):
    out = [f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ryblov · House Rzhyev</title><style>{STYLE}</style><main>
<small>PIDONA → RYBLOV / Snes9x</small><h1>House Rzhyev</h1>
<p>Katarina travels to Ryblov and enters the family home. The English and Japanese recordings agree
for all 30,720 frames from power-on through the upstairs walk. Each conversation starts from the
corresponding recording’s own checkpoint. All four visits use controller input alone.</p>
<section>''']
    for tick, label in ((27780, 'Ryblov quay'), (28393, 'Into town'), (29322, 'Entrance hall'),
                        (30374, 'Upstairs')):
        out.append(pic(root, root / 'trial/walk' / f't{tick}.png', f'{label} · {tick:,}'))
    out.append('</section>')

    def pair(key, first, last):
        out.append('<section>')
        for side, label, tick in (('base', 'Before', first), ('trial', 'English', last)):
            out.append(pic(root, root / side / key / f't{tick}.png', f'{label} · {tick:,}'))
        out.append('</section>')

    for key, name in zip(u.MOVES, ('Alexei', 'Nikolai', 'Vera', 'Boris')):
        line = t.LINES[int(key, 16)]
        out.append(f'<h2>{name} · {key}</h2><small>Steam {line} · control returns at {TIMES[key][1]:,}</small>')
        if key == '70C':
            out.append('<p>Boris has two additional pauses in Steam. The single Japanese panel appears '
                       'alongside each English page. Both recordings dismiss the message on the same input.</p>')
        before = u.inputs(key, False)[2][0]
        for after in u.inputs(key, True)[2]:
            pair(key, before, after)
    out.append('<h2>After Boris finishes</h2><p>Sixteen background pixels in the upper-right corner '
               'differ in this pair. Katarina and the family are in the same positions. Funds, '
               'party, story flags and time match throughout each visit.</p>')
    pair('70C', 31368, 31368)
    return ''.join(out) + '</main></html>'


def report(root=ROOT):
    results = dict(proof=verify(root), reader=probes(root))
    (root / 'index.html').write_text(gallery(root))
    (root / 'results.json').write_text(json.dumps(results, indent=2)+'\n')
    return results
