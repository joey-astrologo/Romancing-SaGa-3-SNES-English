"""Offline review of the source ROM, preserved resources and replay evidence."""
from collections import Counter
from html import escape
import re
from .remaster import check


def address(p):
    return f'{0xc0+(p>>16):02X}:{p&65535:04X}'


def grid(headers,rows):
    def cell(v):
        return '<td>'+escape(str(v))+'</td>'
    return ('<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers.split('|'))+
            '</tr></thead><tbody>'+''.join('<tr>'+''.join(map(cell,row))+'</tr>' for row in rows)+
            '</tbody></table></div>')


def details(title,headers,rows):
    return ('<details><summary>'+title+'</summary><input type="search" placeholder="Filter rows" '
            'aria-label="Filter '+title+'">'+grid(headers,rows)+'</details>')


def shot(src,title):
    return f'<figure><a href="{src}"><img loading="lazy" alt="{title}" src="{src}"></a><figcaption>{title}</figcaption></figure>'


def render(d,folder):
    rows,inv,art = d['rows'],d['inventory'],d['art']
    outside = [x for x in rows if x['zone']=='Outside']
    matches = [x for x in outside if 'native' in x['reason']]
    low = [x for x in outside if 'native' not in x['reason']]
    totals = Counter(x['zone'] for x in rows)
    layouts = d['layouts']
    byname = {v['name']:v['entries'] for v in d['directories']}
    signatures = art['stamps']
    # Guard the prose below against stale measurements when rerunning this study.
    check(not d['mesen']['tournament']['ranks'] and not signatures['rank_copies']
          and all(0x3a6000<=p<0x3a8000 for p,_ in signatures['copies'])
          and not art['battle']['retained_shapes'] and not art['battle']['literal_shapes']
          and art['battle']['approved']==['5D','5F'],'Revisit graphics findings')
    check(not any('SJIS' in x['reason'] for x in rows) and len(matches)==9 and len(low)==1671
          and [(x['start'],hit[1],hit[-1]) for x in layouts for hit in x['hits']]==
              [(0x37b012,1,'いちいち')]*2,'Revisit string search')
    check([x['start'] for x in d['additional'] if not x['duplicate']]==[0x3d01ea,0x3d01f4,0x3d01fe]
          and sum(x['zone']=='Additional formations' for x in d['refs'])==3
          and sum(bool(x['destination']) for x in inv['events'] if x['category'] in ('credited','indirect'))==1210,
          'Revisit record coverage')
    def leads(items):
        for x in items:
            yield (address(x['start']),','.join(x['reason']),x['reading'][:96],x['end']-x['start'],
                   'Same' if x['same'] else 'Changed')
    page = [f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blackberry · Japanese text search</title>
<style>
*{{box-sizing:border-box}} body{{margin:0 auto;background:#f6f4ef;color:#192c34;font:16px/1.55 system-ui,sans-serif;max-width:1060px;padding:24px}}
header{{color:#fff;background:#162f3a;padding:28px;border-radius:14px}}header p{{color:#dae7e4}}header a{{color:#a2edde}}
h1,h2{{line-height:1.17;letter-spacing:-.035em}}h1{{font-size:clamp(30px,5vw,52px);margin:10px 0}}
h2{{margin-top:36px}}p{{max-width:82ch}}small,figcaption{{font-size:14px}}a{{color:#066e67}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr));gap:16px}}
figure,article,details{{margin:0;padding:14px;background:white;border-radius:10px;border:1px solid #dadeda}}
article strong{{display:block;font-size:28px;color:#127069}}section{{margin:16px 0}}figure img{{width:100%;display:block;image-rendering:pixelated}}figcaption{{margin-top:8px}}
summary{{font-weight:bold;cursor:pointer}}details{{margin:10px 0}}input{{padding:8px;margin:10px 0;max-width:100%}}
.scroll{{overflow:auto;max-height:425px}}table{{text-align:left;width:100%;border-collapse:collapse;font-size:14px}}th,td{{padding:6px 9px;border-bottom:1px solid #dde3e1}}th{{position:sticky;top:0;background:#e3eeeb}}td:first-child{{white-space:nowrap;font-variant-numeric:tabular-nums}}
aside{{background:#fff1d8;border-left:4px solid #b78332;padding:14px}}code{{overflow-wrap:anywhere}}footer{{margin-top:32px}}
</style>
<header><small>ROMANCING SAGA 3　 /　 PHASE 7A.2　 /　 BLACKBERRY</small>
<h1>Where Japanese remains</h1>
<p>The search confirmed one hidden Japanese diagnostic panel. No new untranslated line was confirmed in ordinary play. Two leads deserve a targeted check during playtesting.</p>
<a href="#army">Diagnostic</a>　<a href="#follow">Open leads</a>　<a href="#text">Text</a>　<a href="#art">Graphics</a>　<a href="#noise">Raw matches</a></header>
<section><article><strong>4 MiB</strong>Japanese v1.1 scanned at every byte offset</article>
<article><strong>{len(inv['events']):,}</strong>Event slots checked against the installed readers</article>
<article><strong>{len(inv['fixed']):,}</strong>Fixed source slots, including duplicate and empty entries</article></section>
<aside>The patch keeps original data in place and redirects many readers. Finding Japanese bytes alone cannot establish what a player sees. This report leaves the <a href="../blackberry/index.html">8 MiB playtest build</a> unchanged.</aside>
<h2 id="army">A hidden mass combat panel</h2>
<p>Mesen queued the army screen on both cartridges. The retail branch at C3:33F9 skips the panel. For the right image only, a temporary copy changed the branch distance from $38 to $06. The diagnostic then drew the scenario, commander, bit number, command setup and save labels in Japanese.</p>
<section>{shot('blackberry0/screen.png','Blackberry · normal dispatch after assisted entry')}{shot('blackberry1/screen.png','Blackberry · diagnostic forced in a temporary copy')}</section>
<details><summary>Compare the Japanese cartridge and follow both paths</summary><section>
{shot('original0/screen.png','Japanese v1.1 · original branch')}{shot('original1/screen.png','Japanese v1.1 · forced branch')}</section>
<p>The forced screens agree outside the scenario digit. The nearby “Leaderless” message has a separate English replacement. No ordinary route to this panel was found.</p>
{grid('Replay|Observed calls and branches|String pointers',[(v,' → '.join(d['mesen'][v]['path']),', '.join(d['mesen'][v]['draws']) or 'None before map') for v in ('original0','original1','blackberry0','blackberry1')])}</details>
<h2 id="follow">Two leads to revisit</h2>
<h3>1　Rank tiles in the small battle font</h3>
<p>FE:FA00–FBFF contains the characters for positions such as vanguard and captain. A 9,000-frame assisted Zweig run covered the draw, formation, fight, defeat and return to town. The small font reader accessed nearby digits and HP. It never read these 32 rank tiles on this route. A later round or a different mode could still use them.</p>
<section>{shot('ranks.png','Japanese rank glyphs · unchanged in Blackberry')}{shot('play/3000.png','English formation heading')}{shot('play/3600.png','English referee line')}</section>
<details><summary>Follow the tournament route</summary><section>{shot('play/1510.png','Draw')}{shot('play/4200.png','First fight')}{shot('play/5400.png','Back in town')}</section><a href="play/trace.tsv">Read the memory trace</a></details>
<h3>2　Second block of formation names</h3>
<p>FD:0140–027F holds 32 more records after the known formation table. Twenty-nine repeat names in the first table. Three are numbered four-person placeholders. Their use remains unconfirmed. Watch smaller parties and formation changes. The three apparent long reads into this range point inside records and have no verified execution trace.</p>
{details('Inspect all 32 records','Source|Japanese|Matches first block',[(address(x['start']),x['reading'],'Yes' if x['duplicate'] else 'No') for x in d['additional']])}
<h2 id="text">Trace a source record</h2>
<p>The original event scripts were decoded separately from the word search. All 1,220 credited scripts have either an installed selector or a checked native path. That includes scripts which supply context without printing literal text. The earlier <a href="../phase7a/index.html">English comparison</a> still has 126 partial matches and eight control-only records for scene review.</p>''']
    page.append(grid('Original event group|Slots|Evidence',[
        ('Credited with glyphs',inv['counts']['credited'],'1,191 selectors and 10 native paths'),
        ('Credited without literal glyphs',inv['counts']['indirect'],'19 selectors'),
        ('Other original text',inv['counts']['inspect'],'Six inlined callers and one dormant invitation'),
        ('Numbered series',inv['counts']['indexed'],'Index patterns'),
        ('Irregular numbers',inv['counts']['unconfirmed'],'Three-symbol hexadecimal patterns'),
        ('Helper range',inv['counts']['helpers'],'Includes speaker dispatch and diagnostic data'),
        ('Other slots',inv['counts']['other'],'No original literal glyphs, including empty entries')]))
    page.append(details('Look up an event or Steam line','Event|Source|Group|Installed route|Steam records in review',
        [(x['id'],address(x['start']) if x['end']>x['start'] else 'Empty',x['category'],
          f"${x['destination'][0]:06X}" if x['destination'] else 'Checked native' if x['native'] else '—',
          ', '.join(str(n) for n,_ in x['steam'])) for x in inv['events']]))
    page.append('''<p>Steam gives a likely English equivalent. The menu column shows only labels verified by address in 7A. Other readers have separate evidence. For example, slot FF is <a href="../../docs/battle-weapons.md">Khamsin in battle</a>. A blank cell alone does not establish a missing translation.</p>''')
    page.append(details('Search the fixed tables','Source|Table|Slot|Japanese|Steam|Verified menu label',
        [(address(x['start']),x['group'],x['slot'],x['jp'] or '',x['steam'] or x['alternative'] or '',x['label'] or '') for x in inv['fixed']]))
    page.append(details('Nine offset directories','Offset list|Data|Reader group|Slots|Last byte',
        [(address(x['pointer']),address(x['base']),x['name'],len(x['entries']),address(x['entries'][-1]['end']-1)) for x in d['directories']]))
    page.append(details('High-resolution menu strings and immediate calls to C5:DD03','ID|Source|Source reading|Original calls',
        [(f"{x['slot']:02X}",address(x['start']),x['reading'],', '.join(address(p) for p,_ in x['calls']) or 'Check indexed calls') for x in byname['Menu C']]))
    page.append(details('Battle messages','Slot|Source|Purpose',[(x['slot'],address(x['start']),x['purpose']) for x in byname['Battle']]))
    page.append(details('Army messages including test slots','Slot|Source|Japanese|Target or placeholder',
        [(x['slot'],address(x['start']),x['source'],x['target'] or x['group']) for x in byname['Army']]))
    page.append(f'''<h2 id="art">Text drawn as graphics</h2>
<p>The scan compared the original font against every possible starting byte using two tile arrangements. All {len(signatures['copies'])} matches outside the font fell in the FA:6000–7FFF sheet. It includes Japanese names and production roles. The staff sequence selects 63 of 69 rows across 18 cards. See the <a href="../blackberry/ending/index.html">English ending and credits captures</a>.</p>
<section>{shot('staff.png','Original additional font sheet')}{shot('popups.png','Miss, Stun and Blind · Japanese tiles above English, in storage order')}</section>
{details('Staff sequence including six skipped slots','Slot|Source|English card text',[(x['slot'],address(x['start']),' / '.join(x['credit'] or ['Skipped by sequence'])) for x in byname['Staff']])}
<p>Only battle streams 5D and 5F differ, both with the approved English popup graphics. None of the seven original popup shapes survived in the decoded streams. No exact copies of the rank tiles appeared elsewhere in the original ROM.</p>
<p>All 64 packed ranges ended at their expected boundaries. Their {sum(x['layouts'] for x in layouts):,} layouts contain {sum(x['cells'] for x in layouts):,} cells. Two low-byte sequences at F7:B012 spell いちいち under the dialogue encoding. They are repeated indices in a layout.</p>
<details><summary>Inspect the source graphics</summary>
<p>Click a sheet for its full size. The previews use approximate tones. Tile order and in-game palettes can differ.</p>
<ul>''')
    for name,title in [('battle','256 battle streams'),('rectangles','235 large sprites in source rectangles'),
                       ('large','12,543 large sprite tiles'),('maps','11 army maps'),('army','Army graphics'),
                       ('menu','Menu tiles'),('small','Small battle font'),('reset','Reset warning'),('icons','Icons')]:
        page.append(f'<li><a href="{name}.png">{title}</a></li>')
    page.append(f'''</ul></details>
<h2 id="noise">What the raw search found</h2>
<p>{d['glyphs']} glyph mappings and {d['texts']:,} Japanese source rows produced {d['patterns']['native']:,} native patterns and {d['patterns']['SJIS']:,} Shift JIS patterns. No Shift JIS pattern matched. Independent kana and kanji searches also ran without a Steam match requirement.</p>
<p>Overlapping hits merged into {len(rows):,} regions. Outside the classified ranges there were {len(matches)} short source matches and {len(low):,} weaker runs. The short matches look like repeated bytes, numeric data or fragments. None have a corroborating text reader. The weaker runs remain searchable for later investigation.</p>''')
    for title,items in [('Unassigned source matches',matches),('Weaker runs outside classified ranges',low),
                        ('Diagnostic hits and instruction coincidences',[x for x in rows if x['zone'] in ('Army diagnostic','CPU instructions')])]:
        page.append(details(title,'Address|Method|Possible reading|Bytes|Storage',leads(items)))
    page.append(details('All regions by storage area','Area|Merged hits',totals.most_common()))
    page.append(f'''<p>The pointer search tested both byte alignments. It found {len(d['arrays'])} possible offset arrays and {len(d['refs'])} possible long reads or comparisons into native matches. Only the nine recognized FD directories have their actual bases assigned in the array search. A plausible opcode in data does not prove a caller exists.</p>
<aside>Very short strings, unrecognized compression, other fonts, indirect readers and unplayed branches can escape these checks. The automatic search cannot certify every possible screen. See the <a href="../../docs/phase7a2.md">method and follow-up list</a>.</aside>
<footer>Private build <code>{d['blackberry']}</code><br><a href="audit.json">Full measurements</a> · <a href="../cumin/progress.html">Project dashboard</a></footer>
<script>for(const el of document.querySelectorAll('input'))el.addEventListener('input',()=>{{
const term=el.value.toLowerCase();for(const tr of el.parentNode.querySelectorAll('tbody tr'))tr.hidden=!tr.textContent.toLowerCase().includes(term)
}})</script></html>''')
    html = ''.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',html):
        check(f'id="{url[1:]}"' in html if url.startswith('#') else (folder/url).is_file(),'Missing '+url)
    return html
