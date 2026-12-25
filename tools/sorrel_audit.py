"""Classify observed, uncredited scripts using the Japanese instruction decoder."""
from collections import Counter
from contextlib import closing
import json
import sqlite3
from . import sorrel_guest as guest, event_rebuild, windows, sfc
from .fennel_preview import STYLE,pic
from .remaster import check

v,r=guest.v,guest.r
ROOT=r.WORK/'sorrel/audit'
LEDGER=r.WORK/'story-map/sorrel/records.json'
TEXT={'532':31,'533':18,'85D':44,'B74':1,'BE0':4}
TYPES=('Lettering','Calls another script','No lettering or call')


def classify(data,cart,*,digest=v.SHA,expected=(5,19,40),text=TEXT):
    check(data['sha256']==digest==r.sha(cart),'Wrong story trial')
    stock=r.rom_bytes()
    events=event_rebuild.extract(stock,extended=True)
    check(len(data['events'])==len(events)==3072,'Missing scripts')
    found=[]
    for event,row in zip(events,data['events']):
        key=event['id']
        check(key==row['event'],'Event order changed')
        if not row['seen'] or row['translated']:
            continue
        p=event['start']
        end=p+event['length']
        check((p,end)==tuple(int(row[k],16)-0xc00000 for k in ('start','limit')) and
              stock[p:end]==cart[p:end],'Different script '+key)
        codes=[code for code,args,options in event['ops']]
        glyphs=sum(bool(windows.Op(0,a).glyph) for a in codes)
        substitutions=sum(a in (*windows.SUBSTITUTIONS,0x3d) for a in codes)
        calls=codes.count(windows.CALL)
        kind=TYPES[0 if glyphs or substitutions else 1 if calls else 2]
        found.append(dict(event=key,kind=kind,glyphs=glyphs,substitutions=substitutions,
                          calls=calls,seen=row['seen']))
    counts=Counter(row['kind']for row in found)
    check(counts==dict(zip(TYPES,expected)) and
          {row['event']:row['glyphs']for row in found if row['kind']==TYPES[0]}==text,'Changed script coverage')
    return found


def doorman(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,label,ja_cells,en_cells from messages where line in (65659,65686,65700) order by line').fetchall()
        rev=sfc.reverse({bytes.fromhex(k):u for k,u in db.execute('select code,glyph from glyphs')})
    check(r.sha(json.dumps(rows).encode())=='a49095c9ef9fd5ef2d21d1acae81e15598ddd536f0094bb4774026b95f9bf3df',
          'Different doorman wording')
    rev.update({k:bytes.fromhex(val)for k,val in zip('留一番左',('23ac','e5','2222','23ad'))})
    start=0x3b68d1
    lines={}
    for n,label,ja,en in rows:
        cells=[x for x in json.loads(ja) if not x.startswith(';')]
        raw=b''.join(sfc.control(x)or rev[x] for x in sfc.symbols(cells))
        if n==65659:
            check(raw.count(bytes.fromhex('6061'))==1 and
                  cart[0x3cd866:0x3cd871]==bytes.fromhex('41f019f34500012e2e20b7'),'Wrong plural helper')
            raw=raw.replace(bytes.fromhex('6061'),bytes.fromhex('0b74'))
        if n==65700:
            # Steam wraps after the salutation. The SFC continues on that row.
            check(raw.startswith(bytes.fromhex('4a03ed6ae824')),'Different greeting')
            raw=raw[:5]+raw[6:]
        p=cart.index(raw,start,0x3b6947)
        start=p+len(raw)
        check((p<0x3b6924)==(n!=65700) and raw.count(bytes.fromhex('4a03'))==1,'Wrong speaker reference')
        lines[n]=[p,start]
    return lines


def capture():
    d=guest.ROOT/'before'
    ref=v.FINAL/'clue/edit/cold'
    core=json.loads((d/'core.json').read_text())
    trace=(d/'field.tsv').read_bytes()
    check(core['frames']==29157 and len(trace.splitlines())==29157 and
          (ref/'field.tsv').read_bytes().startswith(trace) and
          (ref/'t29157.png').read_bytes()==(d/'t29157.png').read_bytes(),'Changed Pidona route')
    for folder in (d,ref):
        check((folder/'sha256.txt').read_text().strip()==v.SHA,'Wrong Pidona trial')
    for t,pc in [(28480,'FB68EF'),(28590,'FB6902'),(28710,'FB693D')]:
        state=core['state'][str(t)]
        check(state['pc']==pc and state['active']==1 and state['hero']==7,'Different doorman page')
    alt=guest.ROOT/'away'
    away=(alt/'field.tsv').read_bytes()
    states=json.loads((alt/'core.json').read_text())['state']
    check((alt/'sha256.txt').read_text().strip()==v.SHA and
          r.sha(away)=='77cec8a4477d7f22159286f80e362f52fa58efae0500434e64151d877664a18b' and
          away.splitlines()[:28598]==trace.splitlines()[:28598] and
          all((d/f't{t}.png').read_bytes()==(alt/f't{t}.png').read_bytes()for t in guest.SHOTS if t<28599) and
          states['28710']['pc']=='FB691D' and states['28710']['active']==1 and
          states['28900']['pc']=='FB6924' and states['28900']['active']==0 and
          r.sha((alt/'t28710.png').read_bytes())=='faa3e0ee799b86acda26c9afe89cd359ae6519d180c908593e46f502fb6acfb8',
          'Different assisted absence branch')
    return d,alt


def write():
    cart=v.read()
    rows=classify(json.loads(LEDGER.read_text()),cart)
    lines=doorman(cart)
    d,alt=capture()
    ROOT.mkdir(parents=True,exist_ok=True)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Story coverage</title>
<style>{STYLE}table{{width:100%;text-align:left}}td,th{{padding:.35em;border-bottom:1px solid #38565b}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE STUDY / SORREL</small>
<h1>What’s in the 64 remaining scripts?</h1>
<aside>Among 156 scripts reached across the eight openings, 92 have an English entry. We checked the other 64 against the original ROM. Only five contain lettering. Another 19 call other scripts. The remaining 40 have no direct lettering, name substitution or script call.</aside>
<p>These counts describe the instructions inside the visited scripts. Other branches, called scripts, graphics and menus can still show Japanese. Even a script with an English entry can have untranslated branches.</p>
<nav><a href="../../chervil/progress.html">Overall progress</a><a href="../../story-map/sorrel/index.html">Trial tracker</a><a href="records.json">Audit data</a></nav>
<h2>Thomas’s home in Pidona</h2>
<p>Katarina reaches the doorman in a controller replay from power-on. Events 532 and 533 match three Steam records. The first two pictures share line 65659. The last pair shows the two possible answers. The English captions use the default name from the game.</p><section>''']
    for t,title in [(28480,'Ahem... And who might you be?'),(28590,"Oh, you're a friend of Master Thomas, you say?")]:
        page.append(pic(ROOT,d/f't{t}.png',title))
    page.append('</section><h3>Two answers at the same frame</h3><p>The ordinary route reaches line 65700. For line 65686 we changed only the Thomas flag at frame 28599. This assisted route stays out of the coverage totals.</p><section>')
    page.append(pic(ROOT,d/'t28710.png','Normal · Master Thomas is in the room to the far left.'))
    page.append(pic(ROOT,alt/'t28710.png',"Assisted · I'm afraid Master Thomas is away at the moment."))
    page.append('''</section><h2>Three other scripts contain lettering</h2>
<p>85D holds the optional <a href="../../../docs/army-sitrep.md">battle report</a>. An English trial changed soldier positions under a second input sequence. B74 supplies a Japanese plural ending at the door. BE0 is a <a href="../../../docs/parsley-pub.md">pub grammar helper</a> that stays silent on this route.</p>''')
    for kind in TYPES:
        subset=[row for row in rows if row['kind']==kind]
        page.append(f'<details><summary>{kind} · {len(subset)}</summary><table><tr><th>Script</th><th>Glyphs</th><th>Substitutions</th><th>Calls</th><th>First frame per hero</th></tr>')
        for row in subset:
            seen=', '.join(f'{k.title()} {t}'for k,t in row['seen'].items())
            page.append('<tr>'+''.join(f'<td>{row[k]}</td>'for k in ('event','glyphs','substitutions','calls'))+f'<td>{seen}</td></tr>')
        page.append('</table></details>')
    (ROOT/'records.json').write_text(json.dumps(dict(sha256=v.SHA,events=rows,source=lines),indent=2)+'\n')
    (ROOT/'index.html').write_text(''.join(page)+'</main></html>')


if __name__=='__main__':
    write()
