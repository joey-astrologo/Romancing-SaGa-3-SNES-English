"""Count accepted field work separately from possible Japanese text matches."""
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
import sqlite3

from . import batch, regression
from .remaster import check


@dataclass(frozen=True)
class Coverage:
    records: frozenset
    scripts: frozenset

    @classmethod
    def from_tracker(cls, data):
        rows = [row for row in data['events'] if row['translated']]
        return cls(frozenset(item[0] for row in rows for item in row['translated']),
                   frozenset(int(row['event'], 16) for row in rows))

    def extend(self, *batches):
        records, scripts = set(self.records), set(self.scripts)
        for events, lines in batches:
            scripts.update(events)
            records.update(lines)
        return Coverage(frozenset(records), frozenset(scripts))

    def totals(self):
        return len(self.records), len(self.scripts)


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


def queue_html(groups):
    parts = ['<h2 id="next">Dialogue to investigate</h2><p>These are possible matches with nearby Japanese '
             'text in the original ROM. The Bold checks use two sample windows. Confirm the caller, '
             'actual window and controls before inserting anything. Counts exclude Steam IDs already '
             'in the trial. Separate branches can still need work.</p>']
    for title in ('Fits 9 × 3', 'Fits 14 × 4 only', 'Controls or glyphs',
                  'Needs layout work', 'Partly covered script'):
        events = groups.get(title)
        if not events:
            continue
        count = sum(map(len, events.values()))
        parts.append(f'<details><summary>{title} · {count} passages in {len(events)} scripts</summary>'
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
