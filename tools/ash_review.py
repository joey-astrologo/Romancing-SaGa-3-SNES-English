"""One private index for the combined ROM and open experiments."""
import os
from . import ash
from .remaster import check


def render(root,report,targets):
    check(report["sha256"]==ash.SHA and report["safety"]["routing"]["sha256"]==ash.SHA
          and report["targets"]["sha256"]==ash.SHA,"Mixed Ash gallery")
    lettering(root)
    def path(dest):
        check(dest.is_file(),f"Missing gallery entry {dest}")
        return os.path.relpath(dest,root)
    def pair(title,note,old,new,left="Before",right="Ash"):
        page.append(f"<h3>{title}</h3><p>{note}</p><section>")
        for name,dest in ((left,old),(right,new)):
            link=path(dest)
            page.append(f'<figure><figcaption>{name}</figcaption><a href="{link}"><img loading="lazy" alt="{title} · {name}" src="{link}"></a></figure>')
        page.append("</section>")
    work=ash.r.WORK
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ash · Translation review</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:auto;padding:3vw;max-width:1190px;color:#ebefeb;background:#101d20;font:17px/1.55 system-ui}
h1,h2,h3,summary{color:#ffdda4;line-height:1.14}h1{font:clamp(48px,7vw,86px)/1 Georgia;margin:.25em 0}
h2{margin-top:2em;border-top:1px solid #516163;padding-top:1em;font:38px Georgia}h3{font-size:1.3em;margin:2em 0 .4em}
a{color:#97e0d0;text-underline-offset:.23em}p{max-width:82ch}small{color:#b0dcd5;letter-spacing:.13em}
nav{display:flex;flex-wrap:wrap;gap:1.25em;margin-top:2em}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(422px,100%),1fr));gap:1em}
figure{margin:0}figcaption{margin:.52em 0;color:#bae0d5}img{display:block;width:100%;image-rendering:pixelated}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #425457;text-align:left;padding:.55em .2em;font-variant-numeric:tabular-nums}
summary{cursor:pointer}details{padding:1em 0}code{overflow-wrap:anywhere}
</style><small>ROMANCING SaGa 3 &nbsp; / &nbsp; PRIVATE 8 MiB TRIAL</small><h1>Ash</h1>
<p>Six camp routes, two army battles and four item-use scenarios. Open either image in a pair to inspect the original screen. The standard 4 MiB playtest remains Juniper.</p>
<nav><a href="#names">Live names</a><a href="#campaign">Khalid</a><a href="#party">Party and healing</a><a href="#saves">Save screen</a><a href="#forest">Later encounters</a><a href="#open">Experiments</a></nav>
<h2 id="names">Five pixels around the name</h2>
<p>The three new lines and the earlier Guard order have the same word gap. All six controller routes matched the old party data, story flags, random cursor and inputs over 214,590 frames.</p>
<a href="camp/index.html">All the name comparisons</a> · <a href="camp/widths/index.html">16 assisted widths</a> · <a href="lettering.html">Monika’s letter spacing</a>''']
    pair("Luna and the escort request","The gap after Luna goes from eight pixels to five.",
         ash.party.ROOT/"live/monika/Luna/4206af.png",root/"camp/monika/Luna/4206af.png")
    page.append('<h2 id="campaign">Khalid’s campaign</h2>')
    pair("The army menu","All four choices and cancel returned to their expected screens.",
         ash.pine.ROOT/"parent/battle/orders.png",root/"settled/battle/orders.png")
    page.append('<p><a href="../../pine-radom/index.html">Radom’s report in the earlier Pine trial</a> · <a href="../../../docs/editorial.md">Review Steam line 61940</a></p>')
    pair("At Loanne","The full work RAM matched on all 18,347 sampled frames of both battles. The post-battle line retains the live Baron and Godwin lookups.",
         root/"control/speech1.png",root/"trial/speech1.png")
    pair("The second pause","The two advances still occur on frames 50,554 and 50,909.",
         root/"control/speech2.png",root/"trial/speech2.png")
    page.append('<h2 id="party">The party and the item recipient</h2>')
    pair("Six party members","Compare HP and LP in the left column. The original digit shapes now advance ten pixels.",
         ash.forest_outcome.CONTROL/"0/party.png",root/"forest/0/party.png")
    pair("Using a Twig of Life","The right side uses the same labels and values as Equipment. The left side uses compact figures in both captures.",
         targets/"restore/before/9600.png",targets/"restore/a/9600.png","Ash without the right panel")
    page.append(f'<p><a href="{path(targets/"index.html")}">Inspect all four item tests</a> · <a href="../../pine-party/roster/party/index.html">Earlier LP and name stress tests</a></p>')
    page.append('<h2 id="saves">Save and continue</h2>')
    pair("Katarina’s save preview","An early version showed digits in the two unused name cells. The corrected slot screen matches the original control. Nine writes and 27 reloads passed across three cores.",
         work/"pine-party/safety/saves/elm/slots.png",root/"safety/saves/elm/slots.png","Rejected trial")
    page.append('''<h2 id="forest">What happens after closing the menu</h2>
<p>All eight first battles, item costs, rewards and field returns matched. The tests supply items before combat. The game returns to the field, opens Equipment and Inventory, closes the menu and idles. The table gives the first frame when the next battle loads, if it happens before recording ends.</p>
<table><tr><th>Item</th><th>Control</th><th>Ash</th><th>Roaming changed</th></tr>''')
    for row in report["forest"]["items"]:
        page.append(f'<tr><td>{row["name"]}</td><td>{row["control"]["load"] or "—"}</td><td>{row["trial"]["load"] or "—"}</td><td>{"Yes" if row["roaming"] else "No"}</td></tr>')
    page.append('''</table><p>The sample is too small to estimate the overall encounter rate. The builds use the same randomization code.</p>
<h2 id="open">Separate experiments</h2><p>These comparisons show work that changed later army replays. They are excluded from Ash.</p>
<ul><li><a href="../../combat-next/index.html">Squall and Water of Life</a> with three pixels before the exclamation mark and MP in the meter.</li>
<li><a href="../../item-forest/index.html">Eight English battle item labels</a> in the forest.</li>
<li><a href="../../army-next/evidence/index.html">The second Sitrep</a> and the successful Loanne speech.</li></ul>
<p><a href="results.json">Emulator checks</a> · <a href="../../../docs/ash.md">Notes and limits</a></p>''')
    page.append(f'<small>SHA-256</small><br><code>{ash.SHA}</code></html>')
    (root/"index.html").write_text("".join(page))


def lettering(root):
    """Compare the same spelling in the default and assisted name paths."""
    from itertools import groupby
    from .camp_spaces import names
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Monika · spacing inside the name</title><style>
body{max-width:1100px;margin:auto;padding:3vw;background:#121e22;color:#edf5f0;font:17px/1.5 system-ui}
h1,h2,strong{color:#ffda90}h1{font:clamp(36px,5vw,65px)/1.1 Georgia;margin:0}p{max-width:74ch}
figure{margin:0}figcaption{margin:.7em 0}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:1.2em}
a{color:#a9ece2}img{display:block;width:100%;image-rendering:pixelated}.zoom{aspect-ratio:144/20;overflow:hidden;margin-bottom:10px}
.zoom img{width:177.77778%;transform:translate(-3.125%,-20.089286%)}</style>
<h1>Monika</h1><p>Compare the five spaces <em>inside</em> the name. The space between words is five pixels in both versions. The wider name also starts three pixels farther right in the escort request.</p>
<p>A shows the current default in Sarah’s route. B shows the same spelling entered through the custom name renderer using an assisted replay. The two later lines already use B’s spacing for both names. Open either screenshot to see it at its original size.</p>''']
    for key,title in (("4206af","Escort request"),("420549","Warning about Godwin")):
        page.append(f"<h2>{title}</h2><section>")
        for label,src,expected in (("A · Default",f"camp/sarah/Luna/{key}.png",2),
                                   ("B · Typed",f"camp/widths/Monika-{key}.png",1)):
            points=names.line_mask(root/src,16,47,144)
            xs={x for x,y in points}
            runs=[len(list(group)) for _,group in groupby(i in xs for i in range(min(xs),max(xs)+1))]
            check(runs[:11]==[8,expected,5,expected,5,expected,2,expected,5,expected,5]
                  and runs[11 if key=="4206af" else 13]==5,"Changed letter spacing")
            desc=f"{label} · {expected} px between letters · {sum(runs[:11])} px wide"
            page.append(f'<figure><figcaption><strong>{desc}</strong></figcaption><a href="{src}"><div class=zoom><img alt="" src="{src}"></div><img alt="{desc}" src="{src}"></a></figure>')
        page.append("</section>")
    (root/"lettering.html").write_text("".join(page)+'<p><a href="index.html">Back to Ash</a></p></html>')
