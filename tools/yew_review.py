"""Private comparison report for the Yew build."""
import os
from . import yew as y
from .remaster import check


def render(root,report):
    check(report["sha256"]==report["actions"]["sha256"]==report["safety"]["routing"]["sha256"]==
          report["camp"]["sha256"]==report["forest"]["sha256"]==y.SHA,"Mixed Yew evidence")
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Yew · private playtest</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:auto;max-width:1160px;background:#121e20;color:#eaf1ec;font:17px/1.55 system-ui;padding:3vw}
small{letter-spacing:.13em;color:#b2edcd}h1,h2,h3,summary{color:#ffda92;line-height:1.1}
h1{font:clamp(68px,10vw,106px)/1 Georgia;margin:.15em 0}h2{font:36px/1.1 Georgia;border-top:1px solid #47635c;padding-top:1em;margin-top:2em}
a{color:#a7eddc;text-underline-offset:.25em}p{max-width:80ch}code{overflow-wrap:anywhere}
nav{display:flex;gap:1em;flex-wrap:wrap;padding:1em 0}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(412px,100%),1fr));gap:1em}
figure{margin:0}img{display:block;image-rendering:pixelated;width:100%}figcaption{margin:.6em 0;color:#c3dfd4}
details{margin:1em 0}summary{cursor:pointer}li{margin:.7em 0}</style>
<small>ROMANCING SaGa 3 &nbsp; / &nbsp; PRIVATE 8 MiB TEST</small><h1>Yew</h1>
<p>Five spells, eight battle items and seven compact character attributes. Each comparison keeps the other changes in place where possible. Select a screenshot to see the original emulator frame.</p>
<nav><a href="#magic">Magic</a><a href="#items">Battle items</a><a href="#digits">Inventory</a><a href="#ellen">Ellen’s timing</a><a href="#tests">Checks and limits</a></nav>
<h2 id="magic">Thomas’s spell list</h2>
<p>Wind Dart, Air Slash and Libation join Squall and Water of Life. All five calls leave three pixels before the exclamation mark. Thomas casts Squall through ordinary controller input. The other four use assisted command lists. Party data, target and costs matched across 14,000 paired samples.</p>''']
    def link(path):
        check(path.is_file(),f"Missing Yew gallery file {path}")
        return os.path.relpath(path,root)
    def pair(title,a,b,left="Control",right="Yew"):
        page.append(f'<h3>{title}</h3><section>')
        for path,name in ((a,left),(b,right)):
            href=link(path)
            page.append(f'<figure><figcaption>{name}</figcaption><a href="{href}"><img loading="lazy" alt="{title} · {name}" src="{href}"></a></figure>')
        page.append('</section>')
    pair("Air Slash",*[root/"actions"/s/"b1/speech.png"for s in ("control","trial")])
    page.append('<p><a href="actions/index.html">Inspect all five casts and commands</a></p><h2 id="items">Eight battle items</h2>')
    page.append('<p>These Snes9x captures pair the earlier English spell build with Yew. The game equips each item through a test setup. The first combat result, consumption, rewards and return to the field matched on all eight routes.</p>')
    for row in report["forest"]["items"]:
        i=str(row["item"])
        if i!="6":
            page.append(f'<details><summary>{row["name"]}</summary>')
        for stem,desc in (("command","command"),("action","in use")):
            pair(row["name"]+" · "+desc,*[d/"forest"/i/(stem+".png")for d in (y.items.ash_spells.ROOT,root/"trial")],"Before battle item labels")
        if i!="6":
            page.append('</details>')
    page.append(f'''<p>Enemies can approach at different times after closing the menu. The <a href="{link(y.r.WORK/"ash-roam/index.html")}">earlier paired timing study</a> found mixed results across two sets of button timings. Yew repeated all eight uninterrupted item traces and 104 images from that study’s English build.</p>
<h2 id="digits">Inventory attributes</h2><p>Compare the two-digit Strength and single red Charm figures on the right side of the screen. Both keep the same color and numeric value. The seven attributes now have a ten-pixel pitch.</p>''')
    pair("Changing recipients",*[root/"digits/pairs/switch"/s/"9450.png"for s in ("base","trial")],"Control · 16 pixels","Yew · 10 pixels")
    page.append('''<p><a href="digits/index.html">Inspect all four item uses</a></p><h2 id="ellen">Ellen’s timing</h2>
<p>The forest thought bubble still uses Japanese. With eight W’s as Ellen’s name, the script starts the line two frames later. Both runs finish it and accept A at the same time. The clock catches up before the line starts. This section uses unaltered frames from a repeated power-on run.</p>''')
    for t,msg in ((26649,"Window opens"),(26676,"Final characters"),(26685,"First line complete"),(26730,"Next page")):
        pair(f'{msg} · frame {t:,}',*[root/"transitions/WWWWWWWW"/s/f"extra-{t}.png"for s in ("ash","yew")],"Ash")
    page.append('''<p>72 of 401 video frames differ during the exit, including changes in background animation. With Luna as Ellen’s name the location byte updates one frame sooner during a black transition. All 301 video frames there match.</p>
<h2 id="tests">Checks and limits</h2>
<ul><li>Six camp recordings cover 214,590 frames. All sampled buttons and random cursors agree. <a href="trial/camp/index.html">Compare the camp names</a>.</li>
<li>Both army battles matched the control on 18,347 full work RAM checks. The <a href="../army-sitrep/paired/index.html">second optional Sitrep</a> remains Japanese because the experimental translation can change troop positions after an early press.</li>
<li>The three emulator cores passed 12 cold boots, nine save writes, 27 reloads, six multi-file restarts and six name imports. The expanded ROM still needs physical testing. Keep an independent save.</li></ul>
<p><a href="results.json">Verification data</a> · <a href="../../docs/yew.md">Technical notes and test instructions</a></p>''')
    page.append(f'<small>SHA-256</small><br><code>{y.SHA}</code></html>')
    (root/"index.html").write_text("".join(page))
