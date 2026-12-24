"""Self-contained comparison of verified Ridge screenshots."""
from . import regression as r, tech_heading
from .comparison import comparison


def gallery(root):
    page,compare = comparison(root,"Ridge","Summit",(
        ("camp","War camp"),("profiles","Character confirmation"),
        ("headings","Skill categories"),("weapons","Spears and bows")))
    compare("camp","Mikhail’s warning",
            "Mikhail sets out for Loanne, warns Monika about Godwin and asks the party to escort her north. "
            "Watch his final words scroll above the request. Both runs begin at power-on with the same inputs.",
            "Follow the conversation",[
                (label,"camp/mikhail-base/"+shot,"camp/mikhail/"+shot)
                for shot,label in (("departure","Departure"),("warning","Godwin"),("stay","Monika"),
                                   ("request","Escort request"),("following","Podorui"))])
    page.append('<p><a href="camp-north-review.html">Compare all four routes</a></p>')
    heroes = ("Julian","Thomas","Sarah","Ellen","Khalid","Mikhail","Monika","Katarina")
    def pair(group,label,shot):
        return label,f"{group}/control/{shot}",f"{group}/trial/{shot}"
    compare("profiles","Nine more labels on the confirmation screen",
            "Check Tech, Spell and the seven attributes on the right page. The control uses the earlier labels. "
            "The last two views show Sarah with an eight-letter name on this screen and in dialogue.",
            "Choose a protagonist or a name test",
            [pair("creation",hero,hero+"/profile") for hero in heroes]+[
                pair("creation","Eight Ws","wide/1370"),pair("creation","In dialogue","wide/2330")])
    compare("headings","Inside the Skills menu",
            "Khalid opens each category with his starting techniques. Look beside the icon at the top right. "
            "Only the heading changes between versions.",
            "Choose a category",[pair("headings",name,str(i)) for i,name in enumerate(tech_heading.LABELS)])
    compare("weapons","Spear and bow techniques",
            "These menu tests temporarily give Khalid eight techniques per page. The playable build keeps "
            "the party’s usual skills. Paean of Victory has no help text in the original game.",
            "Move the cursor to a technique",
            [pair("skills",label,str(n)) for n,label in (
                (119,"Dual Dragons"),(122,"Triumvirate"),(126,"Paean of Victory"),
                (130,"Shadow Weave"),(137,"Arrow Barrage"),(142,"Millionaire"))])
    page.append('''<footer><nav><a href="tech-next.html">All five test lists</a>
<a href="summit-preview.html">Summit gallery</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"ridge-preview.html").write_text("\n".join(page)+"\n")
