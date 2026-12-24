"""Paired emulator captures for the playable Spruce release."""
from . import regression as r
from .comparison import comparison

GAINS=(
    ("Thomas · WP 11 → 12","10",13121),
    ("Sarah · HP 70 → 71","1",12984),
    ("Whirlwind · Ellen WP 10 → 11","2",12239),
    ("Whirlwind · Thomas HP 75 → 84","2",12286),
    ("Rising Phoenix · Sarah HP 70 → 71","3",13237),
    ("Genbu Stance · Ellen HP 85 → 92","4",13257),
    ("Assisted · Ellen MP 0 → 1","mp",12239),
    ("Assisted · Thomas HP 75 → 84","mp",12286),
)


def gallery(root):
    links=[("ages","Compact ages"),("camp","Julian’s question"),("actors","Faye and Lobo"),
           ("party","Party growth")]
    page,compare=comparison(root,"Spruce","Linden",links,switchable=True)
    page.append('<p>Choose a moment, then switch views to see the same screen before and after the change. '
                'Each pair uses the same inputs in the emulator. <a href="spruce-script.html">Explore script coverage</a></p>')
    compare("ages","Compact ages on both rosters",
            "Each digit now sits in a ten-pixel column. The numerals keep their original shape. "
            "Both sides use Spruce so you can isolate the change in spacing.",
            "Character selection",[(label,f"ages/control/{key}/selection",f"ages/trial/{key}/selection")
            for label,key in (("Julian’s roster","Julian"),("Monika’s roster","Monika"))],
            captions=("Original spacing","Compact spacing"))
    page.append('<p><a href="spruce-digits.html">Inspect the digit grid and zoom in on the numerals</a></p>')
    compare("camp","Can we protect Lady Monika on our own?",
            "Julian’s route takes a different branch from Ellen’s. Monika’s name now starts at the "
            "same horizontal position as the other two lines. Both controller runs reach this shot at frame 27,049.",
            "Controller input",[(label,f"camp/{key}-base/protect",f"camp/{key}/protect")
            for label,key in (("Ordinary","julian"),("Delayed","julian-late"))])
    page.append('<p><a href="camp-spruce-review.html#edited">Inspect the full window with edited names</a></p>')
    compare("actors","Who is attacking?",
            "The lower box identifies Faye during Feint and Lobo during Bite. The English names use "
            "the same lettering as the target menu. Watch how the boxes follow the attackers.",
            "Enemy action",[(label,f"cases/control/10/{tick}",f"cases/trial/10/{tick}")
            for label,tick in (("Faye · Feint",10980),("Lobo · Bite",11112))],
            captions=("Linden","Spruce"))
    compare("party","Party growth after the forest fight",
            "The battle awards the increases shown here. Desert Lance is the opening formation. "
            "The tests change the formation for the next five shots. The last two also change Ellen’s "
            "starting stats and magic usage so the game awards MP. Thomas still gains nine HP afterward.",
            "Character and increase",[(label,f"party/control/{case}/{tick}",f"party/trial/{case}/{tick}")
            for label,case,tick in GAINS],captions=("Linden","Spruce"))
    page.append('<footer><nav><a href="#top">Back to top</a><a href="linden-preview.html">Linden gallery</a>'
                '<a href="birch-number-spacing.html">Original spacing study</a></nav></footer></body></html>')
    (r.WORK/"spruce-preview.html").write_text("\n".join(page)+"\n")
