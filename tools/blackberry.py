"""Build and verify the approved private Phase 5 checkpoint."""
from . import bilberry, bilberry_check, checkpoint, loquat_trial as story, loquat_review
from .remaster import check

base, r = story.base, checkpoint.r
ROOT = r.WORK/'blackberry'
LINES = story.LINES


def changes(before, hold=80):
    return story.changes(before,hold) + bilberry.changes(before)


def build(before, hold=80):
    return checkpoint.compose(before,base.SHA,changes(before,hold))


def dreams(before,cart,hold=80):
    # Retain the original Damson controls shared by both experiments.
    root = story.ROOT/r.sha(cart)[:8]/'items'
    controls = story.ROOT/loquat_review.SHA[:8]/'items'
    runner = story.dreams.u
    for mask in runner.ALL:
        if not (root/str(mask)/runner.SIDES[hold]/'sha256.txt').exists():
            runner.record(root,cart,hold,mask)
    return story.dreams.verify(root,hold,control=before,image=cart,relocated=story.inventory(before,cart,hold),
                               control_root=controls)


def diagnostic(before,cart):
    for key in bilberry.CASES:
        bilberry.capture(cart,key)
    return bilberry_check.trials(before,cart)


SHA = 'decd9d7fafe669a68df0338cb7ce60dd8381516642a06942067a2609ad2b506d'


def native_ranges(cart,credited):
    """Account for original glyphs even where the script still starts in its old bank."""
    from . import hibiscus_gates, windows
    audit = story.field_inventory
    entries,forms = audit.town_choices.archive()
    stock = r.rom_bytes()
    missing = credited - audit.spans(cart).keys()
    result = {}
    for i in sorted(missing):
        row = entries[i]
        start = row['start']
        end = start+row['length']
        if i==0x5cc:
            regions = list(story.duke.SITES.values())
            for key,(a,z) in story.duke.SITES.items():
                check(cart[a:a+2]==bytes((0x4e,z-a-4)) and cart[z-2:z]==key.to_bytes(2,'big'),
                      f'Zweig bypass {key:03X}')
        elif i in (0xa77,0xa8f):
            check(cart[start:start+5]==bytes.fromhex('2609724e03'), 'Forge label skip')
            regions = [(start+1,start+8)]
        elif i==0x85d:
            check(cart[start:start+9]==bytes.fromhex('2f085c0aad09772e2e'), 'Sitrep routing')
            regions = [(start+9,end)]
        else:
            hook, = [pc for pc in hibiscus_gates.CALLERS if start<=pc<end]
            check(cart[hook:hook+2]==bytes.fromhex('4f5c'), f'Speaker bypass {i:03X}')
            regions = [(hook,end)]
        pos = start
        used = set()
        count = 0
        for code,args,n in row['ops']:
            op = windows.Op(pos,code,tuple(args),n,extra_format=forms.get(code))
            data = op.encode()
            check(data==stock[pos:pos+len(data)],f'Original record {i:03X}')
            if op.glyph:
                covering = [(a,z) for a,z in regions if a<=pos and pos+len(data)<=z]
                check(len(covering)==1,f'Uncovered source glyph {i:03X} at {pos:06X}')
                used.add(covering[0])
                count += 1
            pos += len(data)
        check(pos==end and len(used)==len(regions),f'Unverified bypass in {i:03X}')
        result[f'{i:03X}'] = dict(glyphs=count,regions=len(used))
    return result


def audit(before,cart):
    import json
    from . import field_matches as matches, field_branches, field_speakers, field_triggers, sloe
    proof = checkpoint.verify(before,base.SHA,changes(before),cart,SHA)
    branch = field_branches.verify(cart)
    commands = {}
    scan = matches.scan
    scan.scan(cart,commands=commands)
    a,z = scan.spans(cart)[bilberry.ID]
    source = bilberry.script(before)
    check(cart[a:z+1]==source.data+b'\0' and set(source.marks)=={p for p,v in commands[bilberry.ID].items() if v},
          'Diagnostic event placement')
    choices = matches.choices(cart,commands)
    check(choices['trial']==0 and choices['original']==556 and
          sum(choices[k] for k in ('selected','name_rows','forge','redirects'))==556,'Unresolved field choice')
    sites = matches.verify(cart,commands)
    rows = sites.pop('rows')
    new = {n for seq in LINES.values() for n in seq}
    # 7818 is the five-byte place name inside the castle greeting, not a separate line.
    exact = {n for n,i,p,k in rows if k=='Loquat'}
    spans = scan.spans(cart)
    for i,(group,_) in story.duke.groups(before,parent=base).items():
        start,stop = spans[i]
        actual = matches.fixed_text(cart[start:stop],commands[i])
        expected = ''.join(row['en'] for row in group)
        check(matches.norm(actual)==matches.norm(expected),f'Tournament wording at {i:03X}')
    check(len(new)==16 and exact=={68005,7818,82471,82473,82475,82537,82555,82743}
          and exact-new=={7818} and (7818,'5CC','3B975B','Loquat') in rows
          and 'of Zweig.' in story.duke.gate.PAGES[82439][0], 'Reconcile new matches')
    ledger = json.loads((matches.ROOT/'damson.json').read_text())
    check(not new.intersection(ledger['records']) and not LINES.keys() & set(ledger['scripts']), 'Repeated credit')
    groups = matches.field_progress.original_inventory(set(ledger['scripts']) | LINES.keys())
    check(groups['inspect']==field_branches.INLINE.keys()|{0x48f},'Unreviewed ordinary field event')
    return dict(build=proof,branches=branch,choices=choices,baseline_matches=sites,
                native=native_ranges(cart,set(ledger['scripts']) | LINES.keys()),
                actors=scan.actor_audit(cart,groups),triggers=field_triggers.verify(cart),
                indirect=field_triggers.indirect(cart,commands),
                scope=field_speakers.coverage(cart),ending=sloe.ending(cart))


def review(cart):
    before = base.read()
    data = audit(before,cart)
    data['tournament'] = story.capture_tournament(before,cart)
    data['inventory'] = dreams(before,cart)
    data['diagnostic_pixels'] = diagnostic(before,cart)
    original = story.ROOT/loquat_review.SHA[:8]/'items/7/base'
    actual = story.ROOT/SHA[:8]/'items/7/slow'
    pairs = story.duke_check.comparisons(before,cart)
    for tick,label in zip((148390,148530,148640,148799,148996),
                          ('A fading dream',*story.items.NAMES,'The Silver Glove stays')):
        after = tick+96 if 148530<=tick<=148799 else tick
        pairs.append((label,original/f't{tick}.png',actual/f't{after}.png'))
    for key,shot,label in [('00','menu1','Debug setting'),('01','menu2','Avoid battles'),
                           ('11','values','Both settings off')]:
        pairs.append((label,bilberry.folder(before,key)/(shot+'.png'),bilberry.folder(cart,key)/(shot+'.png')))
    body="""<aside>Damson on the left · Blackberry on the right. The scenes below include quest spoilers.</aside>
    <h2>Phase 5 · Story and quests</h2>
    <p>The private build now includes 3,022 distinct Steam entries in 1,220 field scripts.
    The known implementation inventory is complete. The next step is a discussion of testing and editing.</p>
    <p>Zweig registration, the tournament announcement and prizes, and Muse’s dream use 16 Steam
    entries across three original events. The original diagnostic screen uses eight SFC-only labels.
    Its controls and access path remain unchanged.</p>
    <p>With identical inputs, the tournament can draw different opponents. Shifting the confirmation
    by a frame also changed the draw on each version. All six draws contained twelve different teams.
    Registration returned at the same time. The prize and story flags matched. The hall and prize
    tests start from assisted states. The round announcement uses a separate hall capture.</p>
    <p>The dream message stays up for 2.7 seconds. In eight inventory combinations the same button
    advanced the final screen. Of the three dream items, only the Silver Glove stayed when present.
    The timing link compares both speeds on the earlier Loquat trial.</p>
    <h2>Coverage checks</h2>
    <p>Blackberry accounts for all 556 original choice sites, including two after an early return.
    We compared 17 queued menu action words and all ten relative random branches with the original.
    Of the 28 distinct destinations, 25 display English and three route the Professor’s encounters.</p>
    <p>The renderer selected 68,201 text markers in 1,274 field scripts and 312 more at six
    special speaker entries. Map and movement checks found no remaining literal Japanese dialogue
    in the original scripts reached from those 44 triggers before a replacement. The eight opening
    samples are historical recordings. A full playthrough and a check for unexpected dynamic calls
    remain for the final testing phase.</p>
    <h2 id="scenes">Scene comparisons</h2>"""
    links = [('Phase 5 inventory',r.ROOT/'docs/blackberry.md'),
             ('Progress',r.WORK/'cumin/progress.html'),
             ('Timing comparison',story.ROOT/loquat_review.SHA[:8]/'items/index.html'),
             ('Opening and quest checks',r.WORK/'damson-scope/index.html'),
             ('Ending',r.WORK/'sloe/index.html'),('Source comparison',r.WORK/'bilberry/index.html')]
    return 'Zweig, Muse and the story inventory',body,pairs,links,data


def publish():
    return checkpoint.publish('Blackberry',ROOT,base,changes,SHA,review)


if __name__=='__main__':
    print(publish())
