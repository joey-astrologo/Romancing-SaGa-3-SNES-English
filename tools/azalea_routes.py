"""Check post-Cumin field changes against a fresh selector and glyph sweep."""
from . import cumin, cumin_thomas, cumin_sisters, cumin_travel, carob, pepper, sumac
from . import lovage, savory, chicory, chicory_run, borage, cress, cress_run
from . import salsify, mallow, clover, poppy, lilac, lotus
from .remaster import check

r = cumin.r
REFERENCE = cumin.FINAL / 'safety/routing'
FILES = {
    'selector/lookups.tsv': 'f1379710095e09cc40810f291fd4d25e61ef3331f62901a923186f515c60f14b',
    'markers/routes.bin': '8adf318daf93dcbf1424a715d5c1537e51adf222735d311a35b4eb707162b902',
    'markers43/routes.bin': 'ce4147d3af7390114b87492ae2250d4d82e75d7636b30ec70e0a5ac67eedf7a0',
    'markers44/routes.bin': '952fe1d89682762a19a5a3422845fa967bfe19737420938361b383e945f757e9',
    'markers53/routes.bin': '557955b922cca4c2e140bdd096aebab7cf7aed5516b12d3b20e029780d48e80b',
}


def additions():
    parents = {cumin_thomas: cumin.read, chicory: chicory_run.parent, cress: cress_run.parent}
    for module in (cumin_thomas, cumin_sisters, cumin_travel, carob, pepper, sumac, lovage,
                   savory, chicory, borage, cress, salsify, mallow, clover, poppy, lilac, lotus):
        parent = parents[module] if module in parents else module.parent
        yield module.event(parent())


def expected(files, batches):
    # Derive changes from the source compilers, independently of the new ROM and emulator.
    lines = files['selector/lookups.tsv'].decode('ascii').splitlines()
    markers = {0x42: bytearray(files['markers/routes.bin']), 0x53: bytearray(files['markers53/routes.bin'])}
    # Mesen records bank 53, one alias range, bank 55 and two more alias ranges.
    markers[0x55] = markers[0x53]
    # Quince sweeps every consumed byte rather than the following cursor.
    extra = 'markers4d/routes.bin'
    if extra in files:
        markers[0x4d] = bytearray(files[extra])
    if 'markers4f/routes.bin' in files:
        markers[0x4f] = bytearray(files['markers4f/routes.bin'])
    if 'markers73/routes.bin' in files:
        markers[0x73] = bytearray(files['markers73/routes.bin'])
    if 'markers75/routes.bin' in files:
        markers[0x75] = bytearray(files['markers75/routes.bin'])
    events = {}
    direct = 0
    for batch in batches:
        # A 4F5C redirect occurs after the native eligibility test. Its entry
        # point must stay in its native bank even though the text uses the 4D glyph map.
        redirects = batch.get('redirected', {})
        check(batch['events'].keys().isdisjoint(redirects), 'Duplicate dispatch')
        spans = {**batch['events'], **redirects}
        for n, (start, end) in spans.items():
            check(n not in events and 0 <= n < len(lines), 'Repeated or invalid script')
            bank = start >> 16
            check(bank in markers and start < end and end >> 16 == bank and
                  all(end <= lo or start >= hi for lo, hi in events.values()), 'Field collision')
            if bank == 0x4f:
                check(0x4f1000 <= start < end <= 0x4fffff, 'Outside the Primula reader')
            if bank == 0x4d:
                check(0x4d5800 <= start < end <= 0x4dffff, 'Outside the Quince reader')
            if bank == 0x55:
                check(0x55b900 <= start < end < 0x55fc3e, 'Outside the high bank 55 reader')
            events[n] = (start, end)
            if n in redirects:
                native = 'FB' if n in (0x452, 0x453) else 'FC'
                check(bank == 0x4d and lines[n].split()[1] == native, 'Invalid native dispatch')
                continue
            direct += 1
            lines[n] = f'{n:03X}\t{bank:02X}\t{start & 65535:04X}\t{end & 65535:04X}\t1'
        for pc in batch['marks']:
            check(any(first <= pc < last for first, last in spans.values()),
                  'Glyph outside the new scripts')
            # The interpreter tests the cursor following the consumed byte.
            bank = pc >> 16
            index = (pc & 65535) + (bank not in (0x42, 0x4d, 0x4f, 0x73, 0x75))
            check(index < (32768 if bank == 0x42 else 65536), 'Marker out of range')
            if bank == 0x55:
                index += 65536 + 32769
            check(markers[bank][index] == ord('0'), 'Glyph collision')
            markers[bank][index] = ord('1')
    result = dict(files)
    if 0x73 in markers:
        result['markers73/routes.bin'] = bytes(markers[0x73])
    if 0x75 in markers:
        result['markers75/routes.bin'] = bytes(markers[0x75])
    if 0x4f in markers:
        result['markers4f/routes.bin'] = bytes(markers[0x4f])
    if extra in files:
        result[extra] = bytes(markers[0x4d])
    return {**result, 'selector/lookups.tsv': ('\n'.join(lines) + '\n').encode('ascii'),
            'markers53/routes.bin': bytes(markers[0x53]), 'markers/routes.bin': bytes(markers[0x42])}, direct


def evidence(root, digest):
    data = {}
    for name in FILES:
        path = root / name
        check((path.parent / 'sha256.txt').read_text().strip() == digest, 'Mixed routing captures')
        data[name] = path.read_bytes()
    return data


def verify(folder, digest, extra=(), *, kitchen=False):
    old = evidence(REFERENCE, cumin.SHA)
    check({name: r.sha(data) for name, data in old.items()} == FILES, 'Changed Cumin routing')
    batches = (*additions(), *extra)
    actual = evidence(folder, digest)
    expanded = {pc for batch in batches for pc in batch['marks'] if pc >> 16 in (0x73,0x75)}
    if any(start >> 16 == 0x73 for batch in batches for start, _ in batch['events'].values()):
        path = folder.parent.parent / 'pool/cpu'
        check((path/'sha256.txt').read_text()==digest,'Wrong bank 73 sweep')
        old['markers73/routes.bin'] = b'0' * 65536
        actual['markers73/routes.bin'] = (path / 'routes.bin').read_bytes()[-65536:]
    upper = [pc for batch in batches for pc in batch['marks'] if pc >> 16 == 0x4f]
    if any(start >> 16 == 0x4f for batch in batches for start, _ in batch['events'].values()):
        from . import primula_check
        probe = folder.parent.parent / 'primula'
        primula_check.probes(probe, digest, upper, expanded=expanded)
        old['markers4f/routes.bin'] = b'0' * 65536
        actual['markers4f/routes.bin'] = (probe / 'routes.bin').read_bytes()[-65536:]
    if any(start >> 16 == 0x4d for batch in batches for start, _ in batch['events'].values()):
        from . import quince_check
        path = folder.parent.parent / 'bank'
        marks = [pc for batch in batches for pc in batch['marks'] if pc >> 16 == 0x4d]
        if kitchen:
            from . import lotan_check
            lotan_check.selector(actual['selector/lookups.tsv'].decode('ascii').splitlines())
            lotan_check.sweeps(path.parent / 'repair/clocks', digest)
        quince_check.probes(path, digest, marks, kitchen=kitchen, upper=upper, expanded=expanded)
        old['markers4d/routes.bin'] = b'0' * 65536
        actual['markers4d/routes.bin'] = (path / 'routes.bin').read_bytes()[-65536:]
    if any(start >> 16 == 0x75 for batch in batches for start, _ in batch['events'].values()):
        from . import cosmos_check
        path = folder.parent.parent / 'cosmos'
        marks = [pc for batch in batches for pc in batch['marks'] if pc >> 16 == 0x75]
        cosmos_check.probes(path, digest, marks, extra=expanded)
        old['markers75/routes.bin'] = b'0' * 65536
        actual['markers75/routes.bin'] = (path / 'routes.bin').read_bytes()[-65536:]
    wanted, added = expected(old, batches)
    for name, data in wanted.items():
        check(actual[name] == data, 'Routing mismatch in ' + name)
    return dict(sha256=digest, scripts=len(actual['selector/lookups.tsv'].splitlines()),
                added=added, probes=sum(len(v) for k, v in actual.items() if k.endswith('.bin')),
                glyphs53=actual['markers53/routes.bin'][:65536].count(b'1'))
