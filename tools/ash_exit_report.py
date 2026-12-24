"""Show absolute menu-to-contact times and censored exits for each schedule."""
from pathlib import Path
from . import ash_roam as a
from .remaster import check

ROOT=a.ROOT.parent
r=a.r
NAMES=("Balm","Quality Balm","Supreme Balm","Panacea","Depetrifier","Faerie Stone","Celestial Dust","Everfrost Crystal")


def extra(root,split):
    cases={}
    for i in (3,4):
        x,y=[a.samples(root,i,key,count=120,split=split)for key in a.CARTS]
        cases[i]=[a.pair(old,new)for old,new in zip(x,y)]
    return cases


def verify(root):
    regular=a.verify(root/"exits")
    wide=extra(root/"long",False)
    both=extra(root/"split",True)
    for i in (3,4):
        check(regular[i]==wide[i][:16],"Delay repeat failed")
        check(wide[i][::11][:10]==both[i][:10],"Repeated control presses disagree")
    return {"First 16 exits":regular,"120 last presses":wide,"120 pairs of presses":both}


def gallery(root,groups):
    import json,os
    result={}
    def metric(x):
        return "—" if x is None else str(x)
    page=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>After the menu · encounter timing</title>
<style>
body{max-width:1020px;margin:auto;padding:3vw;color:#f0f6ef;background:#142029;font:17px/1.55 system-ui}
h1,h2,h3{color:#ffda99}h1{font:clamp(36px,6vw,66px)/1.1 Georgia;margin:.2em 0}
h2{border-top:1px solid #667684;margin-top:2em;padding-top:1em}p{max-width:80ch}small,a{color:#a8eddb}table{border-collapse:collapse;width:100%;text-align:right;font-variant-numeric:tabular-nums}th,td{padding:.45em .55em;border-bottom:1px solid #37505d}th:first-child,td:first-child{text-align:left}section{overflow:auto}summary{cursor:pointer;color:#a8eddb;margin:1em 0}
i{display:inline-block;height:7px;background:#a8eddb;vertical-align:middle;margin-right:.5em}i.old{background:#ffda99}td[data-time]{min-width:180px}
</style><small>PRIVATE SFC TRIAL &nbsp; / &nbsp; SIXTEEN COLD BOOTS PER FULL SET OF EIGHT ITEMS</small>
<h1>After the menu closes</h1>
<p>Do the eight English item labels change when a roaming enemy reaches Julian? Both cartridges have the same spell names. Each pair starts from each game’s own Inventory menu after the first victory. The controller presses B for four frames to return to the map, then waits.</p>
<p>Each observation lasts 1,491 frames from the final press. An earlier contact counts even when the other game is still waiting at the cutoff. A dash means no contact by then. “Same” counts identical contact times. “Neither” means both were still waiting. The trials reuse starting states, so the rows are related and cannot establish the encounter rate across the game.</p>
<p><a href="results.json">Measurements</a>''']
    link=os.path.relpath(a.items.ROOT/"index.html",root)
    page.append(f' · <a href="{link}">Spell and item gallery</a></p>')
    for title,records in groups.items():
        split=title.startswith("120 pairs")
        page.append(f'<h2>{title}</h2>')
        if split:
            page.append('<p>Delay the earlier B press by 0–77 frames in steps of seven. Then vary the interval to the final B press by 0–99 frames in steps of eleven.</p>')
        elif title.startswith("120"):
            page.append('<p>Each possible delay from 0 to 119 frames was tested on the two items with the largest changes in the first set. This repeats their first 16 timings.</p>')
        else:
            page.append('<p>Each possible delay from 0 to 15 frames was tested. Zero delay matches the original uninterrupted recording on both cartridges.</p>')
        page.append('<section><table><tr><th>Item</th><th>Pairs</th><th>Before</th><th>After</th><th>Earlier</th><th>Later</th><th>Same</th><th>Neither</th></tr>')
        rows={}
        for i,rec in records.items():
            rows[NAMES[i]]=a.counts(rec)
        if len(records)==8:
            rows["All eight"]=a.counts([p for rec in records.values()for p in rec])
        for name,counts in rows.items():
            page.append(f'<tr><td>{name}</td>'+''.join(f'<td>{counts[k]}</td>'for k in ('pairs','before','after','earlier','later','same','neither'))+'</tr>')
        page.append('</table></section>')
        result[title]=dict(summary=rows,contacts=records)
        for i,pairs in records.items():
            page.append(f'<details><summary>{NAMES[i]} · contact frames from the final press</summary><section><table><tr><th>Earlier B delay</th><th>Extra wait</th><th>Before</th><th>After</th></tr>')
            for (first,last),(before,after) in zip(a.schedule(len(pairs),split),pairs):
                page.append(f'<tr><td>{first}</td><td>{last-first}</td>')
                for style,x in (('old',before),('new',after)):
                    w=0 if x is None else x*70/a.SPAN
                    page.append(f'<td data-time><i class="{style}" style="width:{w:.1f}%"></i>{metric(x)}</td>')
                page.append('</tr>')
            page.append('</table></section></details>')
    (root/"results.json").write_text(json.dumps(dict(before=a.CARTS["before"][1],after=a.CARTS["after"][1],
                                                    window=a.SPAN,groups=result),indent=2)+"\n")
    (root/"index.html").write_text("".join(page)+"</html>")
    return result


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--recheck",type=Path)
    mode.add_argument("--capture",type=Path)
    args=cli.parse_args()
    folder=(args.capture or args.recheck).resolve()
    if args.capture:
        for name,count,split in (("exits",16,False),("long",120,False),("split",120,True)):
            for i in (range(8) if count==16 else (3,4)):
                for side in a.CARTS:
                    a.capture(folder/name,(side,i),count=count,split=split)
    print([v["summary"]for v in gallery(folder,verify(folder)).values()])
