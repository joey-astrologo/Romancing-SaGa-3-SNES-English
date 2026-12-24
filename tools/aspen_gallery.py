"""Publish the captured Aspen comparisons and an offline camp reader."""
from . import aspen_cases, birch_gallery, camp_aspen, regression as r, reward_aspen
from .comparison import comparison


def gallery(root,result):
    links=[("payments","Victory amounts"),("hp","HP increase"),("camp","Monika"),
           ("drops","Inventory limits"),("forest","Party positions")]
    page,compare=comparison(root,"Aspen","Birch",links,switchable=True)
    page.append('<p>Choose a case, then switch between builds or view them side by side. '
                'Each screenshot is an unmodified emulator capture.</p>')
    compare("payments","The rooftop payout",
            "The battle awards 76 aurums. Aspen draws the digits in the same Bold font as the message. "
            "The other examples change the display after the game has credited the wallet. "
            "Only 1 uses the singular form.",
            "Displayed amount",
            [(str(n),f"rewards/control/{n}/reward",f"rewards/trial/{n}/reward") for n in reward_aspen.AMOUNTS],
            captions=("Birch","Aspen"))
    compare("hp","A real increase in maximum HP",
            "For this assisted test, Katarina starts the victory calculation at 992 HP. "
            "The game raises her maximum to 993 in both builds. The ordinary replay starts at 999 and awards WP.",
            "Gwayne victory",[("HP increase","cases/control/hp/11192","cases/trial/hp/11192")],
            captions=("Birch","Aspen"))
    compare("camp","Monika at the war camp",
            "On Mikhail’s route, the four gaps around Monika’s name now measure 5, 5, 4 and 6 pixels. "
            "Screen 26 has a shorter sentence. The game still looks up the live name at the same time.",
            "Camp reader screen",
            [(f"{number} · {title}",f"camp/mikhail-base/{shot}",f"camp/mikhail/{shot}")
             for number,title,shot,_ in camp_aspen.PANELS])
    page.append('<p><a href="aspen-camp.html">Step through all 31 screens</a> · '
                '<a href="camp-aspen-review.html#edited">Compare edited names</a>. '
                'The original comma still leaves a wide gap after edited names on screens 4 and 10.</p>')
    # Both sides of the following comparisons run Aspen. Each pair changes one test setup.
    page2,pair=comparison(root,"Aspen","Aspen",[])
    start=len(page2)
    pair("drops","When does a drop appear?",
         "Both sides show Aspen after Gwayne falls. A full bag prevents the drop check, even with a matching stack. "
         "With a free slot, a stack of 98 reaches 99. A stack of 99 stays there. "
         "Fish Scale uses a substituted candidate before the game adds it to the bag.",
         "Inventory setup",[(name,"cases/trial/base/11212",f"cases/trial/{case}/11212")
         for case,name in (("full","32 slots full"),("last","One slot free"),("packed","Full with a stack"),
                           ("near","98 scales"),("stack","99 scales"),("fish","Fish Scale"))],
         captions=("Usual Dragon Scale drop","Test setup"))
    pair("forest","Five party layouts",
         "Desert Lance is the original formation. For the other four, the test sets the formation in memory before "
         "combat. The same controller sequence opens Ellen’s menu. All five layouts matched Birch in video and sprite memory.",
         "Compare with Desert Lance",[(name,"cases/trial/10/10680",f"cases/trial/{key}/10680")
         for key,name in aspen_cases.FORMATIONS.items() if key!="10"],captions=("Desert Lance","Test formation"))
    page.extend(page2[start:])
    page.append('<footer><nav><a href="#top">Back to top</a><a href="birch-preview.html">Birch gallery</a>'
                '<a href="birch-number-spacing.html">Planned high-resolution digits</a></nav></footer></body></html>')
    birch_gallery.reader(root,result["sha256"],version="Aspen",
                         highlights={shot:f"Screen {number}" for number,_,shot,_ in camp_aspen.PANELS})
    (r.WORK/"aspen-preview.html").write_text("\n".join(page)+"\n")
