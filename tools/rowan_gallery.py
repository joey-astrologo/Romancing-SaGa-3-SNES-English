"""Side-by-side images from the accepted 4 MiB replays."""
from . import digits_rowan, panel_check, regression as r
from .comparison import comparison


def gallery(root,result):
    page,compare=comparison(root,"Rowan","Hazel",
        [("camp","Camp branches"),("names","Names"),("payments","Victory amounts"),
         ("wallet","Full wallet"),("tech","WP"),("ranges","Warnings")],switchable=True)
    page.append('<p>These are emulator captures. Each comparison starts with both versions visible. '
                '<a href="rowan-script.html">Read the source passages</a> · <a href="steam-fidelity/index.html">Check wording against Steam</a></p>')
    compare("camp","Ellen, Sarah and Monika",
            "These room replays set the branch flag at the end of Mikhail’s supply scene. "
            "The game chooses the next script. The controller-only route through Julian’s forest "
            "and camp was checked separately.",
            "Scene",[(name,f"camp/{key}-base/{file}",f"camp/{key}-trial/{file}")
                     for key,file,name in (("ellen","page30","Ellen"),("ellen","page31","Calling Sarah"),
                         ("sarah","page30","Sarah"),("sarah","page31","Standing on my own"),
                         ("sarah","page32","Let’s go"),("sarah","short","Short reply"),
                         ("monika","page30","Monika"))])
    compare("names","Calling Sarah by name",
            "Watch the name and the exclamation point. The last example starts with the two "
            "characters of the default Japanese name. The test supplies the name in memory.",
            "Name",[(title,f"camp/{key}-base/page32",f"camp/{key}-trial/page32")
                    for key,title in (("sarah","Sarah"),("latin","Luna"),("wide","Eight W’s"),
                                      ("renamed","Native edit"),("custom","Eight native characters"))],
            captions=("Hazel","Rowan"))
    page.append('<p><a href="camp-rowan-review.html">Full camp comparisons</a> · '
                '<a href="hazel-preview.html#camp">Thomas and Podorui</a></p>')
    def money(rows):
        return [(name,f"wallet/control/{key}/12455",f"wallet/trial/{key}/12455") for key,name in rows]
    compare("payments","One through four digits",
            "Both versions credit the same amount. Hazel reads from a fixed address, so amounts "
            "other than two digits can display incorrectly. Rowan reads back from the units digit. "
            "These fixtures change the award before the game formats it.",
            "Award",money([("ordinary-1","1"),("ordinary-8","8"),("ordinary","76"),
                           ("ordinary-101","101"),("ordinary-1000","1,000")]),captions=("Hazel","Rowan"))
    compare("wallet","When a reward exceeds 10,000 aurums",
            "With 9,924 on hand, 76 fits exactly. With 9,925, the same reward triggers a warning. "
            "The amount in the message is the award offered. The game retains only what fits.",
            "Starting balance and award",money([("over","9,925 + 76"),("exact","9,924 + 76"),
                ("one-left","9,999 + 76"),("full-1","10,000 + 1"),("full-1000","10,000 + 1,000")]),
            captions=("Hazel","Rowan"))
    page.append(f'<p><a href="{root.name}/wallet/index.html">All 15 wallet cases</a></p>')
    for key,title,prefix,pairs,description in (
        ("tech","Current and maximum WP","tech",digits_rowan.TECH,
         "Cycle through the party after the first forest battle. A one-digit maximum sits close to "
         "the slash. The two gaps in Julian’s 9/9 are five pixels each."),
        ("ranges","Warnings and three-digit values","tech/assisted",digits_rowan.ASSISTED,
         "These temporary values check colors and alignment. WP and MP start four pixels "
         "after the crown. The crown and numbers stay in place.")):
        compare(key,title,description,"Member",[
            (f"{panel_check.ACTORS[i][0]} · {n}/{m}",f"{prefix}/control/{13500+90*i}",
             f"{prefix}/trial/{13500+90*i}") for i,(n,m) in enumerate(pairs[:6])],
            captions=("Original point spacing","Ten-pixel digits"))
    page.append(f'<p><a href="{root.name}/tech/index.html">Zoom in on WP</a> · '
                f'<a href="{root.name}/crowns/index.html">WP and MP comparisons</a></p>'
                '<footer><a href="#top">Back to top</a> · <a href="hazel-preview.html">Hazel gallery</a>'
                '</footer></body></html>')
    (r.WORK/"rowan-preview.html").write_text("\n".join(page)+"\n")
