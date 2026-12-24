"""Side by side emulator captures from the combined Larch trial."""
import os
from html import escape
from . import larch as l
from .remaster import check


def render(root,report):
    check(report["sha256"]==report["safety"]["routing"]["sha256"]==report["menus"]["sha256"]==l.FULL,
          "Wrong Larch report")
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Larch · A rumor in the forest</title>
<style>
:root{color-scheme:dark}body{color:#ecf5ec;font:17px/1.55 system-ui;max-width:1110px;margin:auto;padding:4%}
body{background:#111e22}h1,h2{font:clamp(2em,5vw,3em) Georgia;color:#ffdb94;margin:.35em 0}
h1{font-size:clamp(4em,10vw,6em)}h2{padding-top:1em;border-top:1px solid #53716c;margin-top:1.5em}
small,a{color:#98e4cb}a{text-underline-offset:4px}p{max-width:78ch}nav{display:flex;gap:1.2em;flex-wrap:wrap}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:1.4em}
figure{margin:0}figcaption{margin:1em 0 .5em}img{image-rendering:pixelated;width:100%;display:block}
details{padding:1em 0}summary{cursor:pointer;color:#ffda96}code{overflow-wrap:anywhere}
table{border-collapse:collapse}td,th{text-align:right;border-bottom:1px solid #405357;padding:.48em}th:first-child{text-align:left}
</style>
<small>PRIVATE PLAYTEST &nbsp; / &nbsp; SUPER FAMICOM &nbsp; / &nbsp; 8 MiB</small>
<h1>Larch</h1>
<p>Follow Julian and Ellen through the forest, see Katarina greet Mikhail and Khalid, then compare the new battle commands and compact Equipment numbers. All after images are from the combined cartridge. Open a frame for its original size.</p>
<nav><a href="#forest">Forest</a><a href="#palace">Palace</a><a href="#spells">Spells</a><a href="#gear">Equipment</a><a href="#checks">Checks</a></nav>''']
    def link(path):
        check(path.is_file(),str(path))
        return escape(os.path.relpath(path,root),quote=True)
    def pair(a,b,caption,after="Larch"):
        page.append("<section>")
        for p,title in ((a,"Yew"),(b,after)):
            src=link(p)
            page.append(f'<figure><figcaption>{title} · {escape(caption)}</figcaption><a href="{src}"><img loading="lazy" src="{src}" alt="{title} {escape(caption)}"></a></figure>')
        page.append("</section>")
    page.append('<h2 id="forest">A rumor in the forest</h2><p>Julian has three reading stops. Ellen, Sarah and Monika have four. Each keeps the Steam wording and pauses. Khalid still uses Japanese in this build.</p>')
    for h in ("julian","ellen","sarah","monika"):
        if h=="sarah":
            page.append("<details><summary>Sarah and Monika</summary>")
        pair(root/h/"before/page1.png",root/h/"after/page1.png",h.title()+" · first pause")
        count=len(report["heroes"][h]["pages"])
        pair(root/h/"before/page2.png",root/h/f"after/page{count}.png",h.title()+" · final pause")
    page.append(f'</details><p><a href="{link(l.forest.ROOT/"paired/index.html")}">Every pause in the separate forest trial</a></p>')
    page.append('<h2 id="palace">Reunion in Loanne</h2><p>The first greeting runs on a timer. The following eight stops wait for the player. Tests also replayed this scene with 17 edited names.</p>')
    for n in ["milord","page5","page7","page1","page2","page3","page4","page6","page8"]:
        if n=="page1":
            page.append("<details><summary>Six more palace windows</summary>")
        pair(l.palace.ROOT/"evidence/control"/(n+".png"),root/"palace/trial"/(n+".png"),
             "Timed greeting" if n=="milord" else "Pause "+n[-1])
    page.append('</details><h2 id="spells">Six more spell commands</h2><p>We put each spell in Thomas’s first command slot for these tests. The assisted casts use 99 MP and extra enemy HP. Hasten Time also used all six points in a smaller pool. At zero it stayed disabled.</p>')
    from . import yew_magic as m
    for slot,(name,_,_) in m.ROWS.items():
        for scene,file in (("list","command"),("assisted","speech"),("dim","command")):
            sub=f"{scene}/{slot:02x}/{file}.png"
            if scene=="assisted":
                page.append("<details><summary>Cast and disabled command</summary>")
            pair(m.ROOT/"pair/control"/sub,root/"magic"/sub,name)
        page.append("</details>")
    page.append('<h2 id="gear">Equipment and Inventory</h2><p>The seven attributes, two defenses and weapon and school levels use the same 10-pixel digit spacing. The tests cover switching recipients, removing armor and returning to Inventory.</p>')
    menus=l.r.WORK/"larch-menus"
    pair(l.gear.ROOT/"julian/base/13770.png",menus/"julian/trial/13770.png","Thomas’s attributes and levels")
    page.append(f'<p><a href="{link(menus/"index.html")}">Review the other menu captures</a></p>')
    page.append('<h2 id="checks">What changed after the menu closed</h2><p>The first fight, item use and return to the field matched. Later movement varied. These 16 delays per item share a saved emulator state, so the counts describe these replays only. The two sides use the same delay for each pair.</p>')
    page.append('<table><tr><th>Item</th><th>Earlier</th><th>Later</th><th>Same</th><th>Neither</th></tr>')
    names=("Balm","Quality Balm","Supreme Balm","Panacea","Depetrifier","Faerie Stone","Celestial Dust","Everfrost Crystal")
    for title,v in zip((*names,"Total"),[*report["delays"]["items"],report["delays"]["total"]]):
        page.append(f'<tr><th>{title}</th>'+''.join(f'<td>{v[k]}</td>'for k in ("earlier","later","same","neither"))+'</tr>')
    page.append('</table><p>The three emulator cores passed cold boot, save and reload checks. Physical validation of Larch is still pending. Keep your usual saves separate.</p>')
    page.append(f'<p><a href="results.json">Test measurements</a> · <code>{l.FULL}</code></p></html>')
    (root/"index.html").write_text("\n".join(page))
