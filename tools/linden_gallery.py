"""Offline comparison of the verified Linden replays."""
from . import gain_linden, regression as r
from .comparison import comparison


def gallery(root):
    links=[("forest","Forest actions"),("gains","Skill increases"),("camp","Camp supplies"),
           ("costs","Skill costs")]
    page,compare=comparison(root,"Linden","Aspen",links,switchable=True)
    page.append('<p>Select a scene to see the same moment in both builds. Choose Before or After '
                'to inspect a single screenshot at a larger size.</p>')
    compare("forest","Opening forest battle",
            "Watch the top panel. Bite gains eight pixels and Shadow Weave expands to the left. "
            "The target labels below are still Japanese. The first three shots use Desert Lance. "
            "The other four use the same inputs after the test changes the formation before combat.",
            "Action and formation",
            [(label,f"cases/control/{case}/{tick}",f"cases/trial/{case}/{tick}") for label,case,tick in (
                ("Feint","10",10980),("Bite","10",11112),("Shadow Weave","10",11340),
                ("Knee Split · Whirlwind","2",11340),("Knee Split · Genbu Stance","4",11340),
                ("Shadow Weave · Wedge","1",11340),("Shadow Weave · Rising Phoenix","3",11340))],
            captions=("Aspen","Linden"))
    compare("gains","Katarina’s victory over Gwayne",
            "For each skill, the test starts Katarina at level 1 and marks the skill as used. "
            "The game raises it to level 2 and selects the message. In the last pair, "
            "the game raises maximum MP from 0 to 1. That message already appeared in English.",
            "Skill or stat",
            [(label,f"gains/control/{key}/gain",f"gains/trial/{key}/gain")
             for key,label in zip(gain_linden.CASES,(*gain_linden.LABELS,"MP"))],
            captions=("Aspen","Linden"))
    compare("camp","Gear for Julian’s party",
            "Mikhail leaves supplies and asks the party to equip them. Both shots come from ordinary "
            "controller input on Julian’s route. The following exchange still draws Monika’s live name.",
            "Moment at the camp",
            [(label,f"camp/julian-base/{shot}",f"camp/julian/{shot}")
             for label,shot in (("Supplies","supplies"),("Next exchange","61192"))],
            captions=("Aspen","Linden"))
    page.append('<p><a href="camp-linden-review.html#edited">Compare the default and edited names</a></p>'
                '<article id="costs"><h2>What produced ジ4 in the skill menu?</h2>'
                '<p>Inserting certain skills into Khalid’s list leaves a screen coordinate in the cost field. '
                'The first row displays ジ4 and the next displays 14. Restoring his usual skills clears both. '
                'The Japanese cartridge behaves the same way.</p>'
                '<a href="linden-skills.html">Inspect all seven skill lists</a></article>'
                '<footer><nav><a href="#top">Back to top</a><a href="aspen-preview.html">Aspen gallery</a>'
                '<a href="birch-number-spacing.html">Planned high-resolution digits</a></nav></footer></body></html>')
    (r.WORK/"linden-preview.html").write_text("\n".join(page)+"\n")
