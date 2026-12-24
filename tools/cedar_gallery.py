"""Offline comparisons of the Cedar keyboard, boss battles and camp reward."""
from . import regression as r
from .comparison import comparison


def gallery(root,result):
    page,compare = comparison(root,"Cedar","Grove",(
        ("keyboard","Default names"),("edit","Backspace"),("wide","Eight Ws"),("save","Save and reload"),
        ("bosses","Katarina’s battles"),("camp","Mikhail’s promise"),("checks","Results")),switchable=True)
    page.append('<p>Choose a scene and switch between Before and After for a closer look. The name tests '
                'use a copy of Cedar with just the keyboard and letter changes undone. The battles and '
                'camp compare the previous release, Grove, with Cedar.</p>')

    def pair(label,shot):
        return label,"creation/control/"+shot,"creation/trial/"+shot

    compare("keyboard","The first name you see",
            "Look at the parchment over the left page. Each protagonist now starts with their English name. "
            "Press Start to keep it. The original spelling stays in the game’s eight-byte name record.",
            "Choose a protagonist",
            [pair(hero,hero+"/keyboard") for hero in
             ("Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Monika","Katarina")])
    compare("edit","Changing Julian’s name",
            "B still deletes one original character at a time. After the first press, the remaining Japanese "
            "characters appear. Four presses clear Julian’s name. When typing, the blue letter previews the "
            "current selection. Only the black letters have been entered.",
            "Follow the edit",
            [pair(label,"edit/"+str(t)) for label,t in (
                ("Julian",620),("One deletion",650),("Cleared",770),("Two Ms",950),
                ("Back to one",980),("Confirm",1100))])
    compare("wide","Can you count all eight Ws?",
            "Sarah’s test name fills every slot. In the book, adjacent capital Ws and Ms now have two "
            "clear pixels between them. The letters still occupy fixed cells here. The last screen checks "
            "that the dialogue keeps its existing variable spacing.",
            "Follow Sarah’s name",
            [pair(label,"wide/"+shot) for label,shot in (
                ("Keyboard","1100"),("Stars","stars"),("Weapons","weapons"),("Confirm","1370"),("Dialogue","2330"))])
    compare("save","Two Ms through a restart",
            "This separate Snes9x run names Katarina MM. Watch the letters in the party menu and the first save "
            "slot. After restarting the emulator, the slot still reads MM. Both cartridges wrote identical save data.",
            "Follow the save",
            [pair(label,shot) for label,shot in (
                ("Party","save/menu"),("Slot","save/slots"),("Saved","save/saved"),("Reload","load/load"))])
    compare("bosses","Katarina draws the Dragon Scale Blade",
            "The wider list fits the full weapon name with one pixel to spare. Select Doppelslasher and "
            "watch the target change at the top left. The spoken attack stays in Japanese. In a trial, "
            "a wider bubble delayed the next action by one frame and changed later damage. "
            "These assisted fights give Katarina equipment, stats and a skill for the test only.",
            "Choose a boss and a moment",
            [(boss+" · "+label,f"boss/control/menus{key}/{shot}",f"boss/menus{key}/{shot}")
             for boss,key in (("Gwayne","6E6"),("Abyssal Naga","A16"))
             for label,shot in (("Command","menu"),("Target","target"),("Speech","speech"),
                                ("Defeat","defeat"),("Reply","reply"))])
    compare("camp","Mikhail promises a reward",
            "After Monika introduces her escort, Mikhail thanks the group and promises to reward them in Loanne. "
            "The first sentence follows Steam. The rest is shortened to fit the second pause. "
            "The game still looks up Loanne as it draws the last row.",
            "Compare both pauses on four controller runs",
            [(hero+" · "+label,f"camp/{key}-base/{shot}",f"camp/{key}/{shot}")
             for hero,key in (("Mikhail","mikhail"),("Julian","julian"),("Khalid","khalid"),
                              ("Julian delayed","julian-late"))
             for label,shot in (("Thanks","debt"),("Reward","reward"))])
    bosses,m,s = result["victories"],result["matrix"],result["saves"]
    page.append(f'''<article id="checks"><h2>What stayed the same</h2>
<ul><li>Both victories matched Japanese Rev 1 and Grove across {sum(v["samples"] for v in bosses.values())}
action and HP records. All eight target draws kept their original timing.</li>
<li>All {len(result["combat_files"])} earlier battle actions matched Grove.</li>
<li>In all four camp runs, both waits and both advances stayed on the same frames.</li>
<li>The replay checked {m["markers"]:,} dialogue markers across {m["routes"]} event routes.
It also tested {s["writes"]} writes and {s["reloads"]} reloads across three emulator cores.</li></ul>
<p>This is a partial translation. Business menus and physical hardware still need testing.</p></article>
<footer><nav><a href="camp-cedar-review.html">More camp comparisons</a>
<a href="grove-preview.html">Grove gallery</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"cedar-preview.html").write_text("\n".join(page)+"\n")
