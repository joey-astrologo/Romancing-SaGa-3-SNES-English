"""Controller-only pub routes with Thomas and Khalid in opposite orders."""
from concurrent.futures import ThreadPoolExecutor
from . import pepper_walk_check as proof
from .remaster import check

w=proof.walk
r=w.r
ROOT=w.ROOT/'orders'
FIRST={'thomas':'d18 l55 u27 r9 w20','khalid':w.TABLE['khalid']}
CROSS={'thomas':'d24 r56 u72 r24 u20 w15','khalid':'d24 l24 d72 l64 u24 r8 w20'}


def route(hero):
    start=w.pub()+w.sisters.moves(FIRST[hero])
    data=start+w.sisters.moves('a3 w147 '*4+'a3 w300')
    approach=data+w.sisters.moves(CROSS[hero])
    keys=approach+w.sisters.moves('a3 w147 '*6+'a3 w300')
    return keys,len(start),len(approach)


def captures(hero):
    keys,a,b=route(hero)
    return [135254,135852,*(a+i*150-15 for i in range(1,5)),a+880,*(b+i*150-15 for i in range(1,7))]


def capture(root,cart,hero):
    keys,a,b=route(hero)
    w.walk.capture(root/hero,cart,keys,captures(hero),checkpoints=[135851,a,b],
                   ram=[a+450,a+880,b+450])


def record(root=ROOT):
    cart=proof.k.p.build(proof.k.p.parent())
    check(r.sha(cart)==proof.SHA,'Changed Pepper')
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root,cart,hero)for hero in FIRST]
        for j in jobs:
            j.result()


TAPES={'thomas':'b82030a43c48df6311724ed2320f6d21c805025b66149aa94282d9b1082b6bc2',
       'khalid':'829f01eb98578409beccd0a5e0a2593ffe1f5b98a682f4a2eb541f4ec5addb47'}
WAITS={'thomas':'FB237E FB2388 FB239D FB23B8 FB2711 FB271B 53E0C1 FB2770 FB2775 FB2785',
       'khalid':'FB2711 FB271B FB2730 FB274B FB237E FB2388 53E1B8 FB23DD FB23E7 FB23F4'}
EVENTS={'thomas':'B68 466 467 B39 B3A B3B 46F 471 490 472 B8E',
        'khalid':'B68 46F 470 B39 B3A B3B 466 468 492 469 B8D'}


def verify(hero):
    from itertools import groupby
    import json
    d=ROOT/hero
    tape,a,b=route(hero)
    meta=json.loads((d/'core.json').read_text())
    check(r.sha(tape)==TAPES[hero]and tape==d.with_suffix('.keys').read_bytes()and
          (d/'sha256.txt').read_text().strip()==proof.SHA and meta['core']=='Snes9x'and
          meta['frames']==len(tape)and meta['captures']=={str(t):f't{t}'for t in (*captures(hero),len(tape))},
          'Incorrect Pepper recording')
    data=(d/'field.tsv').read_bytes().splitlines()
    earlier=(proof.root/'sarah/trial/field.tsv').read_bytes()
    check(r.sha(earlier)==proof.FIELDS['sarah'][1]and data[:135851]==earlier.splitlines()[:135851]and
          len(data)==len(tape)and bytes(int(x.split()[-1])for x in data)==tape,'Different approach')
    start=135851
    rows=[x.decode().split()for x in data[start:]]
    check(all(len(x)==15 and int(x[0])==i and x[2]=='05A'and x[9]=='883'and
              int(x[7])==int(a+2<=i<a+623 or b+2<=i<b+978)for i,x in enumerate(rows,start)),'Changed timing')
    events=[n for n,g in groupby(x[1]for x in rows)]
    check(events==EVENTS[hero].split(),'Different dialogue')
    waits=[*(a+150*i for i in range(1,5)),*(b+150*i for i in range(1,7))]
    for tick,pc in zip(waits,WAITS[hero].split()):
        i=tick-start
        check(rows[i-35][5]==rows[i][5]==rows[i+1][5]==pc!=rows[i+2][5],'Changed prompt')
    tom=hero=='thomas'
    actor,interim,final,reply=(3,'c11a10','c11a00',0x490)if tom else (4,'c111a0','c110a0',0x492)
    for n in (135851,a,a+450,a+880,b,b+450,len(tape)-1):
        ram=(d/f'w{n}.bin').read_bytes()
        expected='c11110'if n<=a+450 else final if n==len(tape)-1 else interim
        check(r.sha(ram)==rows[n-start][13]and r.sha(ram[0xf000:0xf500])==rows[n-start][12]and
              ram[0xf000]==ram[0xf4be]==0 and ram[0xf080]==(actor if n>a+450 else 0)and
              ram[0xf482:0xf485].hex()==expected,'Changed party or flags')
    im=proof.k.k.v.pixels(d/f't{b+435}.png')
    proof.k.k.lettering(im,96 if tom else 48,135 if tom else 39,proof.k.p.c.t.LINES[reply][0])
    return dict(frames=len(tape),first=a,second=b,return1=a+623,return2=b+978,events=events,
                reply=f'{reply:X}',actor=actor,flags=final,fields=r.sha((d/'field.tsv').read_bytes()))


def gallery(results):
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Julian’s travel plans</title>
<style>{proof.k.STYLE}</style><main><small>ROMANCING SAGA 3 / PEPPER / POWER-ON REPLAYS</small>
<h1>Who joined Julian first?</h1>
<p>Julian can recruit Thomas or Khalid first. When he asks the other man, the game skips the second choice and gives Julian the matching reply. Both visits start at power-on. All party changes come from the controller.</p>
<aside>These are Julian’s lines in both recordings. The game also contains versions spoken by other protagonists. The surrounding questions and farewells still need English.</aside>
<nav><a href="../paired/index.html">Sarah and Ellen</a><a href="results.json">Measurements</a></nav>''']
    for title,offset in [('The first invitation',0),('The choice',1),('The new travel plan',2),('The second invitation',3),
                         ('Julian’s reply',4),('The farewell',5)]:
        page.append(f'<h2>{title}</h2><section>')
        for hero in FIRST:
            entry=results[hero]
            a,b=entry['first'],entry['second']
            n=(a+135,a+435,a+585,b+135,b+435,b+885)[offset]
            page.append(proof.k.pic(ROOT,ROOT/hero/f't{n}.png',hero.title()+' first'))
        page.append('</section>')
    page.append('</main></html>')
    return ''.join(page)


def report():
    import json
    results=dict(sha256=proof.SHA,**{hero:verify(hero)for hero in FIRST})
    page=gallery(results)
    (ROOT/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)
    return results


if __name__=='__main__':
    print(report())
