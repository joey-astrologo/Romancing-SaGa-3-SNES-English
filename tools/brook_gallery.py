"""Local comparisons of the opening, war camp and battle routes."""
from . import regression as r
from .comparison import comparison


def gallery(root,result):
    page,compare = comparison(root,"Brook","Vale",(
        ("roster","Character selection"),("spear","Sweep and Punch"),
        ("camp","War camp"),("swords","Sword tests"),("checks","Test results")),switchable=True)
    page.append('<p>Choose a scene, then switch between Before and After to see it at a larger size. '
                'The roster and battle controls restore only the feature being compared. '
                'The camp comparisons start from Vale.</p>')

    def pair(group,label,shot):
        return label,f"{group}/control/{shot}",f"{group}/trial/{shot}"

    heroes = ("Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Monika","Katarina")
    compare("roster","Choosing a protagonist",
            "The banners and age labels change with the roster. Follow the glove on the right page. "
            "After choosing Male or Female, the instruction changes to Select a character. "
            "Choosing No on Katarina’s profile returns to the opening page.",
            "Choose a page or a protagonist",
            [pair("creation","Opening","Julian/opening"),pair("creation","Second roster","Katarina/choice")]+
            [pair("creation",hero,hero+"/selection") for hero in heroes]+
            [pair("creation","After No","decline/roster")])
    compare("spear","Khalid’s first turn",
            "On Julian’s route, press right from Khamsin for Long Spear and Sweep, or left for Punch. "
            "The game displays Sweep in the command list and again above the battlefield. "
            "Khalid’s name in the upper left is still Japanese. These choices use his starting equipment.",
            "Follow the action",
            [pair("battle",name,shot) for name,shot in (
                ("Spear commands","sweep/command"),("Sweep!","sweep/speech"),
                ("After Sweep","sweep/outcome"),("Punch","punch/command"))])
    compare("camp","Monika brings news of the coup",
            "Monika names Godwin and warns her brother. Mikhail’s question stays on screen as she introduces "
            "her escort from Sinon. The first three rows of his reply are still Japanese. "
            "The two Julian runs use different button timings.",
            "Follow a conversation",
            [(name+" · "+label,f"camp/{key}-base/{shot}",f"camp/{key}/{shot}")
             for name,key in (("Mikhail","mikhail"),("Julian","julian"),("Khalid","khalid"),
                              ("Julian delayed","julian-late"))
             for label,shot in (("News","news"),("Question","question"),("Answer","sinon"))])
    page.append('<p><a href="camp-brook-review.html">Camp windows and assisted room checks</a></p>')
    compare("swords","Four more sword techniques",
            "For these tests the emulator swaps Artful Slash for one technique at a time in battle memory. "
            "The playable cartridge keeps the original starting skills. Check the WP cost at the top right "
            "and the name that appears when Khalid attacks.",
            "Choose a command or an announcement",
            [pair("battle",label+" · "+kind,key+"/"+shot)
             for label,key in (("Cross Slash","cross"),("Riptide","riptide"),("Backstab","backstab"),
                               ("Monsoon Slash","monsoon"))
             for kind,shot in (("Command","command"),("Call","speech"))])
    m,s,c = result["matrix"],result["saves"],result["creation"]
    page.append(f'''<article id="checks"><h2>What the emulator checked</h2>
<ul><li>{c["pages"]} roster comparisons and {c["seeds"]} starting seeds</li>
<li>{result["battle"]["samples"]+result["earlier_battle"]["samples"]:,} combat samples across ten actions</li>
<li>{m["markers"]:,} dialogue markers on {m["routes"]} routes</li>
<li>{s["writes"]} saves and {s["reloads"]} reloads across three cores</li>
<li>{sum(x["screens"] for x in result["skills"].values())} earlier Skills and Spells screens</li></ul>
<p>These comparisons cover specific routes. Physical SNES and FXPak Pro testing is still open.</p></article>
<footer><nav><a href="battle-brook.html">Battle comparisons</a>
<a href="vale-preview.html">Vale gallery</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"brook-preview.html").write_text("\n".join(page)+"\n")
