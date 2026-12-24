"""Side-by-side captures of Alder's camp replies, live HP and skill growth."""
from . import digits_alder, panel_check, regression as r
from .comparison import comparison
from .remaster import check


def gallery(root,result):
    page,compare=comparison(root,"Alder","Spruce",
        [("camp","Julian and Monika"),("hp","Equipment HP"),("forest","Forest victory"),
         ("skills","Skill gains")],switchable=True)
    page.append('<p>Pick a scene, then switch between the two versions or keep both in view. '
                'The screenshots come from the emulators. <a href="alder-script.html">Explore script coverage</a></p>')
    compare("camp","You got me here safely.",
            "Monika trusts Julian to protect her. Her reply uses the name stored by the game. "
            "The first pair of button presses comes at frames 27,100 and 27,144. "
            "The second pair comes ten and eleven frames later. Both ROMs accept each press and "
            "continue on the following frame.",
            "Dialogue and controller schedule",
            [(actor+suffix,f"camp/{key}-base/{shot}",f"camp/{key}/{shot}")
             for key,suffix in (("julian-pulse",""),("julian-slow"," · later input"))
             for actor,shot in (("Monika","name"),("Julian","once"),("Departure","hurry"))])
    page.append('<p><a href="camp-alder-review.html#edited">Compare the default name and four edited names</a></p>')
    compare("hp","Current HP in the equipment panel",
            "Watch the number to the right of HP. Each digit keeps its original shape in a ten-pixel "
            "column. The last selection wraps around to Julian after Khalid’s three-digit value and "
            "Monika’s two-digit value. Both versions use the same cartridge apart from the HP change.",
            "Party member",
            [(f"{panel_check.ACTORS[i][0]} · {digits_alder.HP[i]}"+(" · return" if i==6 else ""),
              f"hp/control/{13500+90*i}",f"hp/trial/{13500+90*i}") for i in (4,0,1,2,3,5,6)],
            captions=("Original spacing","Compact spacing"))
    page.append(f'<p><a href="{root.name}/hp/index.html">Inspect the magnified HP strips</a></p>')
    frame=result["natural_skill"]["frame"]
    compare("forest","Ellen gains an Axe/Club level",
            "This win comes from playing Julian’s opening with a controller. Ellen advances from level 1 "
            "to 2. Both margins measure 36 pixels in Alder. Both versions return to the field on frame 12,582.",
            "Forest encounter",[("Ellen · Axe/Club",f"natural-skill/control/{frame}",f"natural-skill/trial/{frame}")])
    pairs=[]
    for case,entries in result["party_skills"].items():
        for entry in entries:
            moment=f'{case}/{entry["frame"]}'
            pairs.append((f'{entry["actor"]} · {entry["label"]} · {case}',
                          "skills-party/control/"+moment,"skills-party/trial/"+moment))
    check(len(pairs)==26 and len(set(a for _,a,_ in pairs))==26,"Missing party award")
    compare("skills","Skill increases during party victories",
            "These assisted battles exercise five characters in Whirlwind. The tests set up skill use "
            "and growth conditions. The game rolls each award. The left and right margins differ by at most "
            "one pixel in all 26 captures. The final number identifies the test case.",
            "Character and skill",pairs,captions=("Spruce","Alder"))
    page.append('<footer><nav><a href="#top">Back to top</a><a href="spruce-preview.html">Spruce gallery</a>'
                '</nav></footer></body></html>')
    (r.WORK/"alder-preview.html").write_text("\n".join(page)+"\n")
