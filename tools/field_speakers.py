"""Check dialogue reached through original speaker commands outside the event table."""
from . import (army_radom, army_next, field_inventory, parsley_dialogue, pidona_home,
               rosemary_cry, hibiscus_gates)
from .remaster import check


def sources():
    gate = parsley_dialogue.speakers(parsley_dialogue.parent.read())
    yield gate['events'], dict(gate['edits']), gate['marks']
    home = pidona_home.event(pidona_home.v.read())
    # 533 uses the normal selector and is covered in field_inventory.scan.
    yield {0x532: home['events'][0x532]}, dict(home['edits']), home['marks']
    inn = rosemary_cry.event(rosemary_cry.z.read())
    yield {0x8f9: (rosemary_cry.START, inn['end'])}, dict(inn['edits']), inn['marks']
    radom = army_radom.compile_event()
    speech = army_next.compile_events()
    yield ({0x85b: (army_radom.START, radom['limit']),
            0x85c: (army_next.SPEECH, speech['speech_end'])},
           {army_radom.START: radom['data'], army_next.SPEECH: speech['speech'],
            0x532c00: army_radom.assemble(radom), 0x533800: army_next.assemble(speech),
            0x532e00: radom['masks'], 0x533a00: speech['masks'],
            0x542247: bytes.fromhex('5c002d53')}, radom['bits'] | speech['bits'])


# The next handler replaces only the final jump on a miss in each older handler.
JUMPS = {0x532c55: 0x533900, 0x532d3d: 0x533800, 0x53383b: 0x536d80,
         0x533978: 0x534600, 0x536de5: 0x53ca00, 0x53ca3f: 0x6b0800,
         0x6b083b: hibiscus_gates.FIRST}


def verify(cart):
    regions = {}
    expected = set()
    for group, edits, marks in sources():
        for i, (lo, hi) in group.items():
            regions[i] = (lo, hi)
            expected.update(pc for pc in marks if lo <= pc < hi)
        for pc, data in edits.items():
            code = bytearray(data)
            for jump, target in JUMPS.items():
                if pc <= jump < pc + len(code):
                    k = jump - pc
                    check(code[k] == 0x5c, 'Changed native speaker fallback')
                    code[k+1:k+4] = target.to_bytes(3, 'little')
            check(cart[pc:pc+len(code)] == code, f'Changed speaker data at {pc:06X}')
    check(all(cart[pc:pc+2] == b'\x4f\x5c' for pc in hibiscus_gates.CALLERS),
          'Missing native speaker command')
    check(not regions.keys() & field_inventory.spans(cart).keys(), 'Unexpected speaker selector')
    hits, count = field_inventory.probe_regions(cart, regions, 'speakers')
    check(hits == expected, 'Native speaker marker discrepancy')
    return dict(candidates=count, marks=len(hits), events={
        f'{i:03X}': sum(lo <= pc < hi for pc in hits)
        for i, (lo, hi) in sorted(regions.items())})


def coverage(cart):
    """Reconcile Damson's opening and quest inventory, including delegated dialogue."""
    import json
    from . import (field_matches, field_progress, field_voices, hibiscus_military,
                   starflower, lunaria, elder, harebell, story_images)
    r = field_inventory.r
    raw = (field_matches.ROOT/'damson.json').read_bytes()
    check(r.sha(raw) == field_matches.LEDGER, 'Wrong Damson ledger')
    credit = set(json.loads(raw)['scripts'])
    groups = field_progress.original_inventory(credit)
    events = json.loads((r.WORK/'story-map/cumin/records.json').read_text())['events']
    entries, forms = field_inventory.town_choices.archive()
    spans = field_inventory.spans(cart)
    commands = {}
    residual, _ = field_inventory.scan(cart, commands=commands)
    def body(i):
        a, b = spans.get(i, (entries[i]['start'], entries[i]['start'] + entries[i]['length']))
        return cart[field_inventory.offset(a):field_inventory.offset(a)+b-a]
    speakers = verify(cart)
    outside = {int(i,16) for i in speakers['events']}
    helpers = {0x85d:0x977, 0xa77:0x972, 0xa8f:0x972}
    check(credit - spans.keys() == outside | helpers.keys(), 'Unaccounted native dialogue')
    for i, target in helpers.items():
        start = 5 if i == 0x85d else 1
        check(body(i)[start:start+2] == target.to_bytes(2,'big') and any(commands[target].values()),
              f'Missing English destination for {i:03X}')
    # Four prologue cards have their own renderer. The cage and awards share their text.
    empty = {i for i in credit & spans.keys() if not any(commands.get(i,{}).values())}
    check(empty == {0x805,0x806,0x807,0x808,0x902,0x930}, 'Changed indirect text cases')
    check(b'\x0b\xc5' in body(0x902) and all(any(commands[i].values()) for i in (0xbc5,0xbc6)),
          'Missing cage replies')
    check(all(body(i).endswith(b'\x32\x09\x30') and any(commands[i].values())
              for i in hibiscus_military.AWARDS), 'Missing award transfer')
    openings = {}
    seen = set()
    for role, hero in enumerate(field_voices.NAMES):
        ids = {int(e['event'],16) for e in events if hero.lower() in e['seen']}
        seen.update(ids)
        silent = ids - credit - groups['other']
        if silent:
            check(silent == {0xbe0} and 0xb33 in ids and
                  not field_voices.spoken(field_voices.decode(entries[0xbe0]['ops'], forms),role,cart),
                  f'Unexpected speech for {hero}')
        openings[hero] = [len(ids),len(ids & credit),len(ids & groups['other']),len(silent)]
    check(len(seen)==158 and len(seen & credit)==97 and seen & residual.keys()=={0x4f6,0x852},
          'Changed opening coverage')
    quests = {}
    for label, ref, ids in [
        ('Matriarch trials', lunaria, [0xad,0xb3,0xb4]),
        ('Trial greeting', story_images.CITRON, [0xae]),
        ('Professor', elder, [*range(0x5ad,0x5b3),*range(0x5b7,0x5bc)]),
        ('Minstrel', harebell, range(0x8c1,0x8cc)),
        ('Army training', starflower, [0xaae,0xaaf]),
        ('Business conversations', starflower, [*range(0x542,0x546),*range(0x725,0x729),*range(0x72c,0x730)]),
        ('Orders and rewards', story_images.LYCHEE, [0xaac,0xadd,0xade,0xadf]),
        ('Fullbright', story_images.KIWI, [0xae0,0xae3]),
        ('Door and key', story_images.FIG, [0xb4e]),
        ('Cage and awards', starflower, [0x902,0xbc5,0xbc6,0x930,*hibiscus_military.AWARDS])]:
        old = ref.read()
        regions = field_inventory.spans(old)
        for i in ids:
            a,b = regions[i]
            start = field_inventory.offset(a)
            check(i in credit and i not in residual and spans[i] == (a,b)
                  and body(i) == old[start:start+b-a], f'Changed quest script {i:03X}')
        quests[label] = [f'{i:03X}' for i in ids]
    source = r.rom_bytes()
    for i in [*range(0xacb,0xadd),0xae1,0xae2,0x5b4,0x5b5,0x5b6,0xaad,0xab0]:
        start = entries[i]['start']
        check(i in groups['other'] and i not in spans and
              body(i) == source[start:start+entries[i]['length']], f'Changed control script {i:03X}')
        if 0xacb <= i < 0xadd:
            check(b'\x0a\xe2\x13' in body(i) and body(i).endswith(b'\x0a\xe1'), 'Trade entry')
    return dict(speakers=speakers,openings=openings,quests=quests)
