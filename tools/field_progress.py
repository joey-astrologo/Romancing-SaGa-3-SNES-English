"""Count accepted field work separately from possible Japanese text matches."""
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass,field
import re
import sqlite3

from . import batch, regression
from .remaster import check


@dataclass(frozen=True)
class Coverage:
    records: frozenset
    scripts: frozenset
    # A release can credit multiple scripts together. Keep the group intact
    # so a search hit in a sibling event is never a proven attribution.
    batches: tuple = field(default=(),compare=False,repr=False)

    @classmethod
    def from_tracker(cls, data):
        rows = [row for row in data['events'] if row['translated']]
        return cls(frozenset(),frozenset()).extend(*[
            ((int(row['event'],16),),[item[0] for item in row['translated']]) for row in rows])

    def extend(self, *batches):
        records, scripts = set(self.records), set(self.scripts)
        groups = list(self.batches)
        for events, lines in batches:
            events,lines=frozenset(events),frozenset(lines)
            groups.append((events,lines))
            scripts.update(events)
            records.update(lines)
        return Coverage(frozenset(records), frozenset(scripts),tuple(groups))

    def totals(self):
        return len(self.records), len(self.scripts)


def longer_records(lines):
    """Apply the same English length threshold to every comparison interval."""
    uri = (regression.WORK / 'rs3.sqlite').as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        longer = set()
        for line in lines:
            row = db.execute('SELECT en FROM messages WHERE line=?', (line,)).fetchone()
            check(row and row[0], f'Missing English source for {line}')
            plain = re.sub(r'\[\*[^\]]*\]', ' ', row[0])
            if len(re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)*", plain)) >= 10:
                longer.add(line)
    return longer


def scan():
    uri = (regression.WORK / 'rs3.sqlite').as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        return batch.scan(db, regression.rom_bytes())['records']


def group_candidates(rows, coverage):
    """Set aside unmatched lines in scripts already containing English."""
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        event, line = int(row['event'], 16), row['line']
        if line in coverage.records:
            continue
        if event in coverage.scripts:
            group = 'Partly covered script'
        elif row['issues']:
            group = 'Controls or glyphs'
        elif 'pages' in row['trials'].get('9x3', {}):
            group = 'Fits 9 × 3'
        elif 'pages' in row['trials'].get('14x4', {}):
            group = 'Fits 14 × 4 only'
        else:
            group = 'Needs layout work'
        groups[group][event].append(line)
    return groups


def queue_html(groups, *, dormant=False):
    parts = ['<h2 id="next">Dormant dialogue</h2><p>The three nearby matches below belong to a single '
             'invitation. The original script returns before reaching it. Blackberry preserves that return. '
             '<a href="../../docs/loquat.md">Read the branch analysis</a>.</p>' if dormant else
             '<h2 id="next">Dialogue to investigate</h2><p>These are possible matches with nearby Japanese '
             'text in the original ROM. The Bold checks use two sample windows. Confirm the caller, '
             'actual window and controls before inserting anything. Counts exclude Steam IDs already '
             'in the trial. Separate branches can still need work.</p>']
    for title in ('Fits 9 × 3', 'Fits 14 × 4 only', 'Controls or glyphs',
                  'Needs layout work', 'Partly covered script'):
        events = groups.get(title)
        if not events:
            continue
        count = sum(map(len, events.values()))
        passages='passage' if count==1 else 'passages'
        scripts='script' if len(events)==1 else 'scripts'
        parts.append(f'<details><summary>{title} · {count} {passages} in {len(events)} {scripts}</summary>'
                     '<table><thead><tr><th>Script</th><th>Steam IDs in script order</th></tr></thead><tbody>')
        for event, lines in sorted(events.items(), key=lambda pair: (-len(pair[1]), pair[0])):
            parts.append(f'<tr><th>{event:03X}</th><td>{", ".join(map(str, lines))}</td></tr>')
        parts.append('</tbody></table></details>')
    return ''.join(parts)


@dataclass(frozen=True)
class Milestone:
    name: str
    coverage: Coverage
    gallery: str
    description: str


def dashboard(milestones, audit):
    def summary(item, previous):
        current = item.coverage
        total, count = current.totals()
        lead = f'{total} Steam records · {count} scripts'
        delta = ''
        if previous:
            prior = previous.coverage
            check(prior.records <= current.records and prior.scripts <= current.scripts,
                  'Coverage lost at ' + item.name)
            noun = 'script' if count-len(prior.scripts)==1 else 'scripts'
            delta = (f'Since {previous.name}, the build has gained <b>{total-len(prior.records)} records</b> '
                     f'and English in <b>{count-len(prior.scripts)} more {noun}</b>. ')
            if current == prior:
                delta = f'Field coverage is unchanged since {previous.name}. '
        pair = (f'<a href="../../build/latest-build/RS3-English-{item.name}-ExHiROM.sfc">{item.name} ROM</a> · '
                f'<a href="../../build/latest-build/RS3-JP-v1.1-to-English-{item.name}-ExHiROM.ips">{item.name} IPS</a>')
        if item is milestones[-1]:
            return f'''<h2>Field scripts · Playable {item.name}</h2>
<aside><strong style="font-size:1.75em">{lead}</strong>
<p>{delta}<a href="{item.gallery}">See the new screens</a>.</p><p>{pair}</p></aside>
<p>{item.description}</p>'''
        return f'<p><a href="{item.gallery}">{item.name}</a> · {lead}. {delta}{item.description} {pair}</p>'
    cards = [summary(item, milestones[i-1] if i else None) for i,item in enumerate(milestones)]
    return cards[-1]+'''<details><summary>Earlier playable builds</summary>'''+''.join(reversed(cards[:-1]))+f'''</details>
<p>The last <a href="#story">eight-opening audit</a> reached {audit[2]} scripts with English out of {audit[3]} visited on Cumin.
Later checkpoints and assisted tests stay separate.</p>'''


def original_inventory(scripts):
    """Partition all Rev 1 event slots by original glyphs and ledger membership."""
    from . import event_rebuild, windows
    # The final six symbols here are kana in normal dialogue. Only flag the
    # three-symbol pattern where the slot also agrees with its series offset.
    alphabet = (*range(0x2300, 0x230a), 0x54, 0xc8, 0x5c, 0xc5, 0x52, 0x6c)
    groups = defaultdict(set)
    entries = event_rebuild.extract(regression.rom_bytes(), extended=True)
    check(len(entries) == 3072 and scripts <= set(range(len(entries))), 'Unexpected event IDs')
    for i, entry in enumerate(entries):
        check(entry['id'] == f'{i:03X}' and 'held' not in entry, 'Incomplete original script scan')
        codes = [n for n, *_ in entry.get('ops', ()) if windows.Op(0,n).glyph]
        if not codes:
            key = 'indirect' if i in scripts else 'other'
        elif i in scripts:
            key = 'credited'
        elif i >= 0xb74:
            key = 'helpers'
        elif len(codes) == 3 and all(n in alphabet for n in codes):
            value = sum(alphabet.index(n)*scale for n,scale in zip(codes,(256,16,1)))
            key = 'indexed' if i-value in (0xfa,0x6b7) else 'unconfirmed'
        else:
            key = 'inspect'
        groups[key].add(i)
    return groups


def inventory_panel(milestones):
    latest = milestones[-1]
    groups = original_inventory(latest.coverage.scripts)
    def ids(name):
        return ' '.join(f'{i:03X}' for i in sorted(groups[name])) or 'None'
    numbered, helpers, odd, inspect = (len(groups[k]) for k in ('indexed','helpers','unconfirmed','inspect'))
    remaining = numbered+helpers+odd+inspect
    text = len(groups['credited']) + remaining
    baseline = next(m.coverage for m in milestones if m.name == 'Chamomile')
    direct = set(range(3072))-groups['other']-groups['indirect']
    prior = len(direct-baseline.scripts)
    outside={i for i in direct if i<0xb74}-groups['indexed']-groups['unconfirmed']
    documented=len(outside&latest.coverage.scripts)
    return f"""<h2 id="inventory">What is left in the original event scripts?</h2>
<aside>Of 3,072 event slots, {text:,} contain written characters in the Japanese cartridge.
Of these, <b>{prior:,} at Chamomile and {remaining:,} at {latest.name}</b> have no English entry in the log.</aside>
<p>Outside the numbered entries, irregular triples and helper range, <b>{documented:,} of {len(outside):,} scripts</b>
have at least one English record. Six more have their dialogue inside other scripts. One invitation lies beyond a return in the original and the translation. See the <a href="../../docs/blackberry.md">source and branch checks</a>.</p>
<p>The <a href="../../docs/damson.md">actor audit</a> found four references to numbered entries on one Sinon map.
An assisted replay displayed <a href="../field-audit/f3169b9b/numbers/1513.png">007</a>,
<a href="../field-audit/f3169b9b/numbers/1563.png">008</a> and
<a href="../field-audit/f3169b9b/numbers/1613.png">009</a> twice.
No other numbered or irregular triples were found in the direct actor and script references checked.</p>
<article><table><thead><tr><th>Among the {remaining:,} uncredited slots</th><th>Slots</th><th>What to check</th></tr></thead>
<tbody><tr><th>Numbered series</th><td>{numbered}</td><td>Two slot numbering patterns. Check indirect uses and ordinary access to the Sinon map.</td></tr>
<tr><th>Shared helper range</th><td>{helpers}</td><td>Speaker checks cover the known callers. Watch for dynamic calls in play.</td></tr>
<tr><th>Other three-character entries</th><td>{odd}</td><td>Six share Steam numbering labels. Three have no identified player-facing use.</td></tr>
<tr><th>Other dialogue and fragments</th><td>{inspect}</td><td>Six inline replacements and one dormant invitation.</td></tr></tbody></table></article>
<p><b>One translated passage puts a script in the log.</b> Partly translated scripts, text inserted by commands
and alternate branches still need review. A single helper can serve many speakers.
These counts measure the scope of the search. They do not establish a percentage of completed dialogue.</p>
<details><summary>Review the event IDs</summary><p>Other dialogue and fragments · {ids('inspect')}</p>
<p>Unconfirmed triples · {ids('unconfirmed')}</p><p>Shared range · {ids('helpers')}</p>
<p>Numbered series · {ids('indexed')}</p>
<p>Of the {3072-text:,} slots without written characters, {len(groups['indirect'])} have entries in the English log.
This includes text supplied by other commands.</p></details>"""
