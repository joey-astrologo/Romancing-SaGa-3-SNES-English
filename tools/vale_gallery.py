"""Side-by-side screenshots from the combined Vale checks."""
from . import regression as r
from .comparison import comparison


def gallery(root):
    page,compare = comparison(root,"Vale","Ridge",(
        ("roster","Choose a hero"),("martial","Martial arts"),("wards","Wards and special skills"),
        ("camp","War camp"),("names","Custom names")))
    def pair(group,label,shot):
        return label,f"{group}/control/{shot}",f"{group}/trial/{shot}"

    heroes = ("Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Monika","Katarina")
    compare("roster","The two opening rosters",
            "Each name and occupation now uses the same Bold lettering as the status screen. "
            "Monika has the longest title. Selecting No on Katarina’s profile brings back the first page. "
            "The page headings, prompts and age suffix are still in Japanese.",
            "Choose a character or return to the first page",
            [pair("creation","Opening","Julian/opening")]+
            [pair("creation",hero,hero+"/selection") for hero in heroes]+
            [pair("creation","After No","decline/roster")])

    def skills(rows):
        return [pair("final",name,str(n)) for n,name in rows]

    compare("martial","Martial arts",
            "The game has descriptions for 15 of the 16 martial arts in this group. "
            "Look in the lower right for the highlighted technique’s help. The test gives Khalid "
            "a temporary skill list so you can see moves from later in the game.",
            "Move the cursor",skills(((165,"Shenlong Firefist"),(151,"Eye Gouge"),(152,"Way of Focus"),
                                       (155,"Giant Swing"),(158,"Niagara Buster"),(159,"Reverse Slam"),
                                       (162,"Meteor Kick"),(164,"Tiger Break"))))
    compare("wards","Wards and special skills",
            "The 29 wards and four special skills have names only. The help box clears when you move to one. "
            "Both versions show an extra mark beside 4 WP on the Everfrost Crystal test page.",
            "Choose a skill",skills(((220,"Net"),(226,"Doppelgangers"),(237,"Shadow Weave"),
                                     (244,"Reaper’s Scythe"),(248,"Skull Splitter"),(148,"Everfrost Crystal"),
                                     (149,"Folk Song"),(167,"Shield Bash"),(168,"Julian Block"))))
    page.append('<p><a href="tech-final.html">Browse all 49 additions and seven earlier skills</a></p>')
    compare("camp","Monika introduces her escort",
            "Read the lower window. The game still supplies the place name at the end of the sentence. "
            "The question above it is still Japanese. The first four comparisons follow controller inputs "
            "from power-on. The last uses a shortcut to the same conversation.",
            "Choose a route",
            [(label,f"camp/{key}-base/sinon",f"camp/{key}/sinon")
             for key,label in (("mikhail","Mikhail"),("julian","Julian"),("julian-late","Julian · delayed"),
                               ("khalid","Khalid"))]+
            [("Room test","camp/default-base/page6","camp/default-trial/page6")])
    compare("names","Eight wide letters",
            "Sarah’s test name fills all eight slots. Follow it from the confirmation screen into dialogue. "
            "Both versions should show the same name with the same spacing.",
            "Choose a screen",[pair("creation","Profile","wide/1370"),pair("creation","Dialogue","wide/2330")])
    page.append('''<footer><nav><a href="camp-vale-review.html">All camp comparisons</a>
<a href="ridge-preview.html">Ridge gallery</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"vale-preview.html").write_text("\n".join(page)+"\n")
