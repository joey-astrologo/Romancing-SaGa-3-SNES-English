"""Build a local review from verified Cypress captures, with no embedded game data."""
from pathlib import Path
import os
from . import cypress as c
from .remaster import check


def gallery(root,report):
    check(report["sha256"]==c.SHA,"Unexpected report")
    work=c.r.WORK
    panels=root/"panels"
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Cypress • Private emulator comparison</title>
<style>
*{box-sizing:border-box}body{max-width:1140px;margin:auto;padding:2.5vw;background:#101c1c;color:#ecf2eb;font:17px/1.53 system-ui}
h1,h2,h3{color:#ffe6a9;line-height:1.1}h1{font:clamp(46px,7vw,78px)/1 Georgia;margin:.25em 0}
h2{margin-top:2em}p{max-width:80ch}a{color:#96e2d1;text-underline-offset:.22em}nav{display:flex;flex-wrap:wrap;gap:1.1em}
article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(425px,100%),1fr));gap:1em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated;background:#071012}figcaption{margin:.4em 0}
details{padding:.7em 0;border-bottom:1px solid #4f6964}summary{cursor:pointer;color:#ffe6a9;font-weight:600;font-size:1.2em}
small{font:14px monospace;color:#bdcdc6}strong{color:#ffdf97}h3{margin-top:1.6em}
</style><small>ROMANCING SAGA 3 • 8 MiB • PRIVATE EMULATOR TRIAL</small>
<h1>Cypress</h1>
<p><strong>Research only.</strong> A <a href="../../item-forest/index.html">longer party test</a> found a changed encounter after using an item and closing the inventory. The passing checks below cover the specific routes shown here. Keep using Juniper for playtesting.</p><nav><a href="#items">Battle items</a><a href="#forest">Forest timing</a><a href="#bag">Inventory</a>
<a href="empty/index.html">Name entry</a><a href="fast/index.html">Rapid deletion</a><a href="verified.json">Test results</a></nav>''']
    def href(path):
        check(path.is_file(),"Missing "+str(path))
        return os.path.relpath(path,root)
    def pair(left,right,a="Before",b="Cypress"):
        page.append("<article>")
        for file,title in ((left,a),(right,b)):
            url=href(file)
            page.append(f'<figure><figcaption>{title}</figcaption><a href="{url}"><img src="{url}" alt="{title}"></a></figure>')
        page.append("</article>")
    page.append('''<p>The eight item names now share one build with the shop and inventory changes. The controls on the left are the corresponding earlier trials. Select an image for its original size.</p>
<h2 id="items">Katarina against Gwayne</h2><p>Open an item to compare its command and action. These runs start from reset and supply the item for testing. The checks cover the recorded combat state and the text graphics. Background animation can vary between captures.</p>''')
    rows=c.join.potions.records((panels/"test.sfc").read_bytes())
    for idx,case in enumerate(("balm","quality","supreme","panacea","depetrifier","stone","dust","crystal")):
        frames=report["battles"][case]["panels"]
        old=c.join.potions if case in c.join.potions.CASES else (c.attacks.w if idx<3 else c.attacks)
        action=780 if idx==4 else next(k for k in frames if isinstance(k,str))
        page.append('<details'+(' open' if idx==7 else '')+'><summary>'+rows[idx]["name"]+'</summary>')
        for frame,title in ((240,"Command"),(action,"Action")):
            pair(old.ROOT/"control"/case/f"{frame}.png",panels/case/f"{frame}.png",title+" · Before",title+" · Cypress")
        page.append("</details>")
    page.append('''<h2 id="forest">A timing regression on Khalid’s route</h2>
<p>The first combined test sent ordinary attacks through item code. Khalid’s random sequence diverged on frame 14,862. Julian’s clock differed for one frame. Limiting that code to items restored the recorded state on both routes.</p>''')
    route=Path("7020-300/khalid/camp.png")
    pair(c.ROOT.parent/"camp"/route,root/"camp"/route,"Rejected build · frame 28,600","Cypress · same controller inputs")
    page.append('''<p>Across 40,180 samples, the party, combat records, random sequence and event state agree with the earlier control after accounting for relocated dialogue pointers. All 22 supply grants and 12 screenshots match.</p>
<h2 id="bag">Inventory quantities</h2><p>Compare 97–99 with the single digits directly below. The original digit shapes now have ten pixels between positions. The heading is still a trial.</p>''')
    pair(work/"stack-digits/control/12.png",panels/"counts/12.png","16 pixels per digit","10 pixels per digit")
    pair(panels/"visit/8310.png",panels/"visit/10350.png","Selling · second page","Field inventory · second page")
    links=[("All stack counts","stack-digits/index.html"),("Shop comparisons","shop-join/index.html"),
           ("All 40 catalogs","shop-digits/atlas/index.html"),("Six camp departures","camp-original/index.html"),
           ("Heading choices","elm-banner/choices.html")]
    page.append("<p>"+" · ".join(f'<a href="{href(work/p)}">{label}</a>' for label,p in links)+"</p>")
    page.append('''<h2>Cold starts and saves</h2><p>The three emulator cores passed 12 boot cases, nine writes and 27 reloads, including comparisons of 171 save screens. Console testing remains separate. Juniper is still the standard 4 MiB build.</p></html>''')
    (root/"index.html").write_text("\n".join(page))
