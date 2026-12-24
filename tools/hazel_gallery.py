"""Original-size camp and equipment images from the integrated recordings."""
from . import digits_hazel, panel_check, regression as r
from .comparison import comparison


def gallery(root,result):
    page,compare=comparison(root,"Hazel","Alder",
        [("camp","Thomas at camp"),("names","Edited names"),("lp","Equipment LP"),
         ("warnings","Low LP")],switchable=True)
    page.append('<p>Choose a moment, then switch between the two cartridges or keep both visible. '
                '<a href="hazel-script.html">Explore the translated passages</a></p>')
    compare("camp","Our trek to Podorui",
            "The test room redirects a conversation to the war camp. The game takes Thomas’s branch "
            "and supplies both his name and the destination. Watch the lower window scroll before "
            "the party sets out. The final thought was already translated in Alder.",
            "Dialogue",[(title,f"camp/default-base/page{n}",f"camp/default-trial/page{n}")
            for title,n in (("The road ahead",32),("Question",30),("Reassurance",31),
                            ("Scroll",33),("Thanks",34),("Private doubts",35))])
    compare("names","Two calls to Thomas by name",
            "These room tests temporarily supply an edited name. The native eight-character example "
            "starts with the four characters in the default name. It must keep the whole edit.",
            "Name and scene",[(title+" · "+label,f"camp/{key}-base/page{n}",f"camp/{key}-trial/page{n}")
                for key,title in (("latin","Luna"),("wide","Eight W’s"),("renamed","Native"),
                                  ("custom","Long native")) for n,label in ((30,"question"),(34,"thanks"))],
            captions=("Alder","Hazel"))
    page.append('<p><a href="camp-hazel-review.html">Read the exchange in order</a> · '
                '<a href="hazel-camp/spacing.html">Compare the earlier spacing mockups</a></p>')
    for key,title,text,prefix,pairs in (
        ("lp","Current and maximum LP","In the right panel next to HP, look for 10/10. "
         "All six characters begin with that value in this controller replay. The two cartridges "
         "differ only in the LP change. The left roster is unchanged.","lp",digits_hazel.LP),
        ("warnings","Warning colors and wide values","These temporary values test the original "
         "red and blue warnings, leading blanks and the width of two digits. The game still chooses "
         "the color and draws the slash.","lp/assisted",digits_hazel.ASSISTED)):
        rows=[]
        for i,(current,maximum) in enumerate(pairs[:6]):
            name=panel_check.ACTORS[i][0]
            tick=13500+90*i
            rows.append((f"{name} · {current}/{maximum}",f"{prefix}/control/{tick}",f"{prefix}/trial/{tick}"))
        compare(key,title,text,"Party member",rows,captions=("Original LP spacing","Ten-pixel digits"))
    page.append(f'<p><a href="{root.name}/lp/index.html">Zoom in on LP</a></p>'
                '<footer><nav><a href="#top">Back to top</a><a href="alder-preview.html">Alder gallery</a>'
                '</nav></footer></body></html>')
    (r.WORK/"hazel-preview.html").write_text("\n".join(page)+"\n")
