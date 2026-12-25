"""Report separately on the playable trial and the latest emulator evidence."""
import json
import re
from . import cumin as c, project_progress, story_map, sorrel_audit
from .marjoram_progress import counts, STYLE, pic
from .remaster import check

r,root=c.r,c.FINAL
TRACKER=story_map.ROOT/'cumin'
TOTALS=(484,165,96,158)


def audit(data):
    rows=sorrel_audit.classify(data,c.read(),digest=c.SHA,expected=(2,19,41),text={'85D':44,'BE0':4})
    before=json.loads(sorrel_audit.LEDGER.read_text())
    def watched(events):
        return {(e['event'],name)for e in events for name in e['seen']}
    a,b=map(watched,(before['events'],data['events']))
    check(a-b=={('B74','katarina')} and b-a=={(e,'khalid')for e in ('488','48C','491')},'Unexplained route change')
    return rows


def tracker():
    check(json.loads((root/'results.json').read_text())['sha256']==c.SHA,'Wrong comparison')
    for name in ('selector/lookups.tsv','markers53/routes.bin'):
        folders=(root,root/'palace',c.ROOT/'julian',c.ROOT/'home')
        check(len({(d/name).read_bytes() for d in folders})==1 and
              all((d/name).with_name('sha256.txt').read_text().strip()==c.SHA for d in folders),'Mixed routing')
    for name in ('address.bin','field.tsv','battle.tsv','entry.bin'):
        check((root/'palace/trial'/name).read_bytes()==(c.ROOT/'julian/palace'/name).read_bytes(),'Different pub approach')
    check((root/'clue/edit/cold/field.tsv').read_bytes()==(c.ROOT/'home/clue/cold/field.tsv').read_bytes(),
          'Detached doorstep follow-up')
    story_map.write(root,root/'extra',c.SHA,'Cumin',throne=True,audience='cumin',palace=root/'palace')
    data=json.loads((TRACKER/'records.json').read_text())
    rows=audit(data)
    check(counts('cumin')[0]==TOTALS,'Different coverage')
    (TRACKER/'audit.json').write_text(json.dumps(rows,indent=2)+'\n')


def render():
    builds={k:counts(k)for k in ('nutmeg','parsley','rosemary','chervil','sorrel','cumin')}
    proof=json.loads((root/'extended.json').read_text())
    check(proof['sha256']==c.SHA and proof['spells']['summary']['distinct']==42 and
          proof['boot']['saves']['reloads']==27 and sum(row['pairs']for row in proof['exits'].values())==360,
          'Different extended test results')
    check(builds['cumin'][0]==TOTALS and builds['chervil'][0]==(470,160,91,154),'Different coverage totals')
    check(c.v.c.read()==(r.WORK/'chervil-hardware/RS3-Chervil-ExHiROM.sfc').read_bytes(),'Wrong playable build')
    sisters=json.loads((r.WORK/'cumin-sisters/paired/results.json').read_text())
    thomas=json.loads((r.WORK/'cumin-thomas/paired/results.json').read_text())
    check(thomas['parent']==c.SHA and sisters['parent']==thomas['sha256'] and
          len(thomas['cases'])==16 and len(sisters['cases'])==96 and sisters['windows']==672,
          'Missing pub study')
    travel=json.loads((r.WORK/'cumin-travel/final/results.json').read_text())
    check(travel['parent']==sisters['sha256'] and len(travel['voices'])==80 and len(travel['choices'])==34
          and travel['english']==106,'Missing travel study')
    walks=json.loads((r.WORK/'cumin-walk/results.json').read_text())
    check(walks['sha256']==travel['sha256'] and walks['parent']==c.SHA and
          [walks[h]['windows'] for h in ('thomas','sarah','ellen')]==[11,7,9],'Missing controller comparisons')
    from . import caraway_check as commands
    battle=json.loads((commands.root/'results.json').read_text())
    check(battle['parent']==travel['sha256'] and battle['sha256']==commands.q.SHA
          and commands.gallery(battle)==(commands.root/'index.html').read_text(),'Different command report')
    from . import chive_check as bow
    joined=json.loads((bow.root/'results.json').read_text())
    check(bow.gallery(joined)==(bow.root/'index.html').read_text(),'Different bow report')
    from . import mint_check as mint
    menus=json.loads((mint.root/'results.json').read_text())
    check(menus['parent']==joined['sha256'] and mint.gallery(menus)==(mint.root/'index.html').read_text(),
          'Different five-cell bow trial')
    from . import carob_check as pub
    visits=json.loads((pub.ROOT/'results.json').read_text())
    check(visits['parent']==menus['sha256'] and visits['records']==list(pub.c.LINES) and
          pub.gallery(visits)==(pub.ROOT/'index.html').read_text(),'Different Carob trial')
    from . import pepper_check as ellen
    replies=json.loads((ellen.ROOT/'results.json').read_text())
    check(replies['parent']==visits['sha256'] and replies['records']==list(ellen.p.LINES)
          and ellen.gallery(replies)==(ellen.ROOT/'index.html').read_text(),'Different Pepper trial')
    from . import pepper_walk_check as julian
    cold=json.loads((julian.root/'results.json').read_text())
    check(cold['sha256']==replies['sha256'] and julian.gallery(cold)==(julian.root/'index.html').read_text(),
          'Different Julian route evidence')
    change='Since Chervil, the two emulator trials added 14 Steam records across five more scripts. They also cover all eleven first attack awards, four battle growth notices and three enemy names. With the later pub studies, the emulator build now has 511 Steam entries across 177 scripts. That is a gain of 41 entries and 17 scripts since Chervil. Three controller routes reached Julian from power-on. Julian himself recruited Sarah and Ellen in two more. Caraway adds four battle commands in eight positions.'
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Overall progress</title>
<style>{STYLE}
article{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:.5em;border-bottom:1px solid #38565b;text-align:right}}th:first-child{{text-align:left}}
meter{{width:100%;accent-color:#93eac7}}tbody tr:last-child{{color:#ffdaa1}}
</style><main><small>ROMANCING SAGA 3 / PRIVATE TRANSLATION / 25 DECEMBER</small>
<h1>Translation progress</h1>
<nav><a href="../pepper/paired/index.html">Latest dialogue</a><a href="../mint/final/index.html">Latest battle comparison</a><a href="paired/index.html">Cumin in pictures</a><a href="../story-map/cumin/index.html">Explore all scripts</a>
<a href="../chervil/progress.html">Chervil playtest</a><a href="../../docs/hardware-chervil.md">Console checklist</a></nav>
{project_progress.overview(spell_folder='../chervil/cage',changes=change)}
<section>''']
    for path,title in [('julian/trial/walk/page0','Julian at the pub'),('home/trial/ordinary/t28590','The doorman in Pidona'),
                       ('army/trial/luna/new2','An award after victory'),('targets/trial/thomas/Helldiver','Choosing a target')]:
        body.append(pic(c.ROOT,c.ROOT/(path+'.png'),title))
    body.append('''</section><h2 id="story">How far do the openings go?</h2>
<aside>The latest emulator trial has English in <b>96 of 158 scripts</b> reached during the eight opening recordings. The playable Chervil trial has <b>91 of 154</b>. A script can have several branches or no dialogue at all. One English branch counts once even when other branches still need work.</aside>
<p>Each Steam record counts once, even when multiple characters share it. Only controller visits count toward the last column. Temporary party members, forced rewards and changed story flags stay outside the visit totals.</p>
<article><table><thead><tr><th>Build</th><th>Steam records</th><th>Scripts with English</th><th>Reached with English</th></tr></thead><tbody>''')
    for key,((n,s,seen,total),_)in builds.items():
        label={'chervil':' · playable','sorrel':' · emulator','cumin':' · emulator'}.get(key,'')
        body.append(f'<tr><th><a href="../story-map/{key}/index.html">{key.title()}</a>{label}</th><td>{n}</td><td>{s}</td><td>{seen} / {total}</td></tr>')
    body.append('''</tbody></table></article><details><summary>Compare the eight openings</summary>
<article><table><thead><tr><th>Character</th><th>Chervil</th><th>Cumin</th></tr></thead><tbody>''')
    for hero,(n,total) in builds['cumin'][1].items():
        a,b=builds['chervil'][1][hero]
        body.append(f'<tr><th>{hero.title()}</th><td>{a} / {b}</td><td>{n} / {total}</td></tr>')
    body.append('''</tbody></table></article><p>Khalid reaches three more scripts talking to Julian. Katarina skips a Japanese plural ending at Thomas’s house. Thomas passes through the same entrance without speaking to the doorman.</p></details>
<h2>What remains in these recordings?</h2>
<p>We inspected the <a href="../story-map/cumin/audit.json">62 scripts without tracked English</a>. Two contain lettering, 19 contain explicit script calls and 41 have neither. Some of those 41 still choose a branch, as the pub does before Julian speaks. The two are a pub grammar helper and the <a href="../../docs/army-sitrep.md">optional army report</a>. Its translation stays out while we investigate a change in soldier positions. Other branches, menus and graphics can still show Japanese.</p>
<h2>What passed in Cumin</h2>
<p>The <a href="paired/extended.json">extended tests</a> include 27 save reloads, 360 forest exits and all 42 spells. In Sunshine, 36 brightness writes moved within the same blank scanlines. All brightness values matched. See the <a href="../../docs/cumin.md">test notes</a> for the timing and Squall capture comparisons.</p>
<h2 id="next">Next in testing</h2>
<p><a href="../cumin-thomas/paired/index.html">Thomas’s farewell to Julian</a> has a separate emulator comparison with eight names and two reading speeds. <a href="../cumin-sisters/paired/index.html">Sarah and Ellen’s replies</a> passed 96 paired replays with 672 English windows. The <a href="../cumin-travel/final/index.html">two travel replies</a> add eight speaker versions in 114 paired tests. Together these studies cover eleven more Steam records in seven scripts. Before Carob, these studies brought the experimental total to 495 records across 172 scripts. The assisted visits stay outside Cumin’s totals.</p>
<h2>Three new controller routes</h2>
<p><a href="../cumin-walk/index.html">Compare all three visits</a> from power-on. The player types Luna and meets Julian as Thomas, Sarah and Ellen. All 27 English windows match the Bold font. Sarah has one extra advance for “I get it.” All three routes return control on the same frame as Cumin. These experimental recordings are separate from the eight-opening ledger above.</p>
<section>''')
    body.append(pic(c.ROOT,r.WORK/'cumin-walk/thomas/paired/trial/t116566.png','Thomas · controller replay'))
    body.append(pic(c.ROOT,r.WORK/'cumin-walk/sarah/paired/trial/t198028.png','Sarah · controller replay'))
    body.append('</section><section>')
    body.append(pic(c.ROOT,r.WORK/'cumin-walk/ellen/paired/trial/t225784.png','Ellen · controller replay'))
    body.append(pic(c.ROOT,root/'spells/none/speech.png','In battle · Sunshine'))
    body.append('''</section><h2>Caraway · Four battle commands</h2>
<p><a href="../caraway-commands/joined/index.html">See all four commands and the B button checks</a>. Both builds followed the same inputs through 541,143 frames across the three pub visits. The new labels use the approved Bold font. The story total stays at 495 because these four labels are menu entries.</p><section>''')
    for side,caption in [('control','Before · Sarah at the river'),('trial','After · Longbow and Id Break')]:
        body.append(pic(c.ROOT,commands.root/'sarah'/side/'t105841.png',caption))
    body.append('''</section><h2>Caper · Fifth-row shortcuts</h2>
<p><a href="../caper/verified/index.html">Compare both command trials</a>. Defend and Flee now render in English on row five in a separate emulator build. The three full recordings match Caraway. The wider six-command trial passed 29 local screenshot pairs but changes later gameplay on the longer recordings. It remains on hold.</p>
<h2>Chive · Thomas’s bow at the pass</h2>
<p><a href="../chive/paired/index.html">Rapid Volley and Id Break</a> now work together in the last two rows of the existing wide menu. All three power-on replays matched the earlier gameplay records. We also checked the letters in all 20 appearances and both shortcuts on both rows. These two positions leave the story count unchanged.</p><section>''')
    for side,title in [('control','Before · two Japanese commands'),('trial','Chive · four English commands')]:
        body.append(pic(c.ROOT,bow.root/'ellen'/side/f't{bow.play.BOW}.png',title))
    body.append('''</section><h2>Mint · Two bow skill orders</h2>
<p><a href="../mint/final/index.html">All 112 menu appearances</a> now show Rapid Volley and, when learned, Shadow Weave in their original order on the five-cell panels. All three routes agree through Julian’s pub. Ten cancellations restored the correct English row. The shortest four-cell panels remain under review.</p><section>''')
    for h,n,title in [('sarah',23691,'Thomas · Rapid Volley first'),('ellen',20453,'Thomas · Shadow Weave first')]:
        body.append(pic(c.ROOT,mint.root/h/'trial'/f't{n}.png',title))
    body.append('''</section><h2>Carob · Julian visits Sarah</h2>
<p><a href="../carob/paired/index.html">Compare nine names and both choices</a>. The trial reaches 500 records across 174 scripts with five new Steam entries. All 120 assisted comparisons agreed on party state and return to play. The opening ledger stays at 96 of 158.</p><section>''')
    for n,title in [(0,'Sarah asks Julian about his plans'),(2,'Invite Sarah or say goodbye')]:
        body.append(pic(c.ROOT,pub.ROOT/'trial/482/493/JulianA/150/0'/f'page{n}.png',title))
    body.append('''</section><h2>Pepper · Julian visits Ellen</h2>
<p><a href="../pepper/paired/index.html">Compare both answers and the invitation</a>. Eleven more entries bring the latest trial to 511 records across 177 scripts. All 72 pairs preserved the button sequence, party data and return to play. Eighteen earlier Sarah visits matched Carob.</p><section>''')
    for path,title in [('00/page4','Julian explains his decision'),('10/page6','Ellen replies to JulianA')]:
        body.append(pic(c.ROOT,ellen.ROOT/'trial/493'/('stock' if path.startswith('00')else 'JulianA')/'150'/(path+'.png'),title))
    body.append('''</section><h2>Julian returns to Loanne</h2>
<p><a href="../pepper-walk/paired/index.html">Follow Julian from power-on</a>. Both recruitments are now verified with regular controller inputs. The tests checked all 23 dialogue windows and 274,682 frames per build. <a href="../pepper-walk/orders/index.html">Two more recordings</a> confirm how Julian’s answer changes with his first recruit. Julian’s Princess Guard decision still needs English.</p><section>''')
    for hero,n,title in [('sarah',136175,'Sarah · lower window'),('ellen',136647,'Ellen · Julian’s two answers')]:
        body.append(pic(c.ROOT,julian.root/hero/'trial'/f't{n}.png',title))
    body.append('''</section><p>The <a href="../chervil-scene/windows.html">Loanne conversation</a> and <a href="../coriander-battle/layout.html">growth message</a> layouts are still provisional. Remaining work includes other bow and sword commands, surrounding pub conversations, the <a href="../nutmeg-ogre/index.html">Evil Ogre panel</a> and later quest routes.</p>
<nav><a href="../chervil-hardware/RS3-Chervil-ExHiROM.sfc">Play Chervil · 8 MiB</a><a href="../../docs/preview-juniper-events.md">Standard 4 MiB ROM and IPS</a></nav></main></html>''')
    page=''.join(body)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check((f'id="{url[1:]}"' in page if url.startswith('#') else (c.ROOT/url.partition('#')[0]).is_file()),'Broken report link '+url)
    return page


if __name__=='__main__':
    tracker()
    (c.ROOT/'progress.html').write_text(render())
