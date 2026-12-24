"""Embedded comparisons of Grove's setup, first encounter and war camp."""
from . import regression as r
from .comparison import comparison


def gallery(root,result):
    page,compare = comparison(root,"Grove","Brook",(
        ("setup","Character setup"),("party","Party names"),("targets","Ellen’s turn"),
        ("camp","Mikhail’s reply"),("names","Name tests"),("effects","Battle effects"),
        ("bosses","Bosses"),("checks","Results")),switchable=True)
    page.append('<p>Pick a scene, then choose Before or After for a larger view. The setup and name controls restore '
                'just the feature shown. The camp scenes compare Brook with Grove.</p>')

    def pair(group,label,shot):
        return label,f"{group}/control/{shot}",f"{group}/trial/{shot}"

    heroes = ("Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Monika","Katarina")
    compare("setup","Stars and signature weapons",
            "Follow the glove in the setup book. The active choice turns blue. The right page adds "
            "the selected star when you move to weapons. The last three comparisons show Julian "
            "changing his selections, including the option to start without a signature weapon.",
            "Choose a protagonist and page",
            [pair("creation",hero+" · "+label,hero+"/"+shot) for hero in heroes
             for label,shot in (("Star","stars"),("Weapon","weapons"))]+
            [pair("creation",label,"cycle/"+shot) for label,shot in
             (("Athena","stars1"),("Martial Skill","weapons7"),("None","weaponsNone"))])
    compare("party","Whose turn is it?",
            "Look at the name above the command list in Julian’s first battle. Sarah has the narrowest "
            "frame in this party. The last scene returns to Ellen after she spends one WP.",
            "Follow the party",
            [pair("actors",label,"default/"+shot) for label,shot in (
                ("Khalid","khamsin"),("Julian","longsword"),("Ellen","hand_axe"),("Sarah","sarah"),
                ("Thomas","thomas"),("Ellen · next turn","remaining"))])
    compare("targets","Ellen chooses a target",
            "Ellen selects Tomahawk. Watch the glove move from Lobo to Faye and the name change at the "
            "top left. The last two scenes show the same attack and 81 damage on both cartridges. "
            "These are the first two enemy labels covered by this change.",
            "Follow the attack",
            [pair("targets",label,shot) for label,shot in (
                ("Lobo","wolf"),("Faye","fairy"),("Tomahawk!","call"),("81 damage","damage"))])
    compare("camp","Mikhail thanks Monika",
            "Mikhail reacts to Godwin’s rebellion, thanks his sister and asks about her escort. "
            "The reply is shortened to fit the three original pauses. Watch the last two lines "
            "scroll into place before Monika introduces her companions.",
            "Follow the three pauses and Monika’s answer",
            [(hero+" · "+label,f"camp/{key}-base/{shot}",f"camp/{key}/{shot}")
             for hero,key in (("Mikhail","mikhail"),("Julian","julian"),("Khalid","khalid"),
                              ("Julian delayed","julian-late"))
             for label,shot in (("Rebellion","power"),("Warning","risk"),("Thanks","question"),("Escort","sinon"))])
    compare("names","How custom names fit",
            "The book keeps the previous fixed spacing for typed names. Eight capital Ws fit but touch. "
            "Compare the confirmation page, dialogue and battle header. Only the battle tests set names in memory. "
            "Mikhail, Monika and Katarina also use temporary actor changes in this encounter.",
            "Choose a name test",
            [pair("creation","Eight Ws · "+label,"wide/"+shot) for label,shot in
             (("setup","stars"),("confirmation","1370"),("dialogue","2330"))]+
            [pair("actors",label,key+"/longsword") for label,key in (
                ("Eight Ws · battle","wide"),("Iiiiiiii","narrow"),("Mikhail","Mikhail"),
                ("Monika","Monika"),("Katarina","Katarina"))])
    compare("effects","Earlier battle graphics on Grove",
            "The left side here is the original Japanese cartridge. A separate route checks Stun and Miss. "
            "Blind uses an emulator test that queues Eye Gouge. Each word lasts 31 hardware frames. "
            "These effects were already translated in Brook.",
            "Choose a battle effect",
            [("Stun","pops/jp/popup/11072","pops/en/popup/11072"),
             ("Miss","pops/jp/popup/12752","pops/en/popup/12752"),
             ("Blind","status/blind/12984","status/english/12984")])
    compare("bosses","Katarina’s two victories",
            "These assisted tests give Katarina stronger equipment, stats and a skill. The Japanese "
            "original is on the left. The game determines the damage and plays the victory dialogue. "
            "The new header is visible above the still-Japanese weapon and skill names. "
            "Both replies were already in English in Brook.",
            "Choose the command panel or the reply",
            [(boss+" · "+label,f"boss/jp{key}/{shot}",f"boss/menus{key}/{shot}")
             for boss,key in (("Abyssal Naga","A16"),("Gwayne","6E6"))
             for label,shot in (("Command","menu"),("Reply","reply"))])
    m,s,c = result["matrix"],result["saves"],result["creation"]
    page.append(f'''<article id="checks"><h2>What the emulator checked</h2>
<p>Switching to Punch makes the game draw Khalid’s name a second time. In an early build this
changed the damage sequence. Grove now matches Brook through all {len(result["combat_files"])} tested
actions. With Punch selected, Lobo’s HP goes from 74 to 42, then 11, then 0 on the same frames.</p>
<ul><li>{c["pages"]+c["cycle"]} setup comparisons, including cursor wraparound and returning to the star page</li>
<li>{result["actors"]["headers"]} party name draws and {result["targets"]["draws"]} enemy name draws</li>
<li>{m["markers"]:,} dialogue markers on {m["routes"]} routes</li>
<li>{s["writes"]} saves and {s["reloads"]} reloads across three emulator cores</li>
<li>{sum(x["screens"] for x in result["skills"].values())} earlier Skills and Spells screens</li></ul>
<p>Other enemy names and later dialogue can still appear in Japanese. Physical SNES and FXPak Pro tests remain open.</p></article>
<footer><nav><a href="battle-grove.html">Battle name details</a>
<a href="camp-grove-review.html">Camp name tests</a>
<a href="brook-preview.html">Brook gallery</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"grove-preview.html").write_text("\n".join(page)+"\n")
