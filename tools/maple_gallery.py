"""Offline Maple comparisons from validated controller and checkpoint captures."""
from . import regression as r
from .comparison import comparison

ORDER=("JulianA","Julian","Abcdefgh","Iiiiiiii","WWWWWWWW")
VERSIONS=("Cedar","Maple")


def sample(label,path):
    return label,"samples/control/"+path,"samples/trial/"+path


def sequence(compare):
    compare("julian","From Julian to JulianA",
            "To type JulianA, move down to the keyboard and press B four times to clear the original name. "
            "Type Julian, then highlight A. Only the black letters count. The blue letter previews the next selection, "
            "so one more blue A appears after you enter the first one. It disappears when you press Start.",
            "Follow the same controller inputs on both builds",
            [sample(label,"Julian/JulianA/"+shot) for label,shot in (
                ("Default","initial"),("Preview A","preview"),("Entered A","typed"),("Stars","stars"),
                ("Weapon","weapons"),("Confirm","profile"))],captions=VERSIONS)
    compare("dialogue","The same spelling in dialogue",
            "Sarah says her own name in the village. We typed each spelling as Sarah to see the actual dialogue "
            "renderer at work. The spacing in this window already worked in Cedar. Look at the lower bubble.",
            "Choose a name",[sample(text,"Sarah/"+text+"/dialogue") for text in ORDER],captions=VERSIONS)


def names(root):
    page,compare=comparison(root,"Maple names","Cedar",(
        ("julian","JulianA"),("dialogue","Dialogue"),("match","Default vs typed"),
        ("stars","Stars"),("weapons","Weapons"),("profile","Confirmation"),
        ("edit","Backspace"),("limits","Eight letters"),("menu","Party"),("file","Save"),
        ("load","Continue"),("fight","Battle")),switchable=True)
    sequence(compare)
    compare("match","Does a typed name look like the default?",
            "These are two Maple runs. On the left the game stores the original Japanese record and shows its "
            "English label. On the right we entered the same six letters in English. Both now use the same Bold widths.",
            "Choose a page",[(label,"creation/trial/Julian/"+shot,"samples/trial/Julian/Julian/"+shot)
                              for label,shot in (("Stars","stars"),("Weapon","weapons"),("Confirm","profile"))],
            captions=("Default Julian","Typed Julian"))
    for shot,title in (("stars","Choosing a star"),("weapons","Choosing a weapon"),("profile","Confirming the name")):
        compare(shot,title,"Compare the lettering with the labels on the same page.",
                "Choose a name",[sample(t,"Julian/"+t+"/"+shot) for t in ORDER],captions=VERSIONS)
    def setup(label,shot):
        return label,"creation/control/"+shot,"creation/trial/"+shot
    compare("edit","Deleting a default",
            "B removes one original character at a time. The remaining Japanese characters appear until the field "
            "is empty. The blue letter now appears only where an English letter can be entered.",
            "Follow Julian’s keyboard",[setup(label,"edit/"+str(t)) for label,t in (
                ("Before editing",620),("One deletion",650),("Cleared",770),("Two Ms",950),("Back to one",980))],
            captions=("Cedar spacing","Maple"))
    compare("limits","The eighth W",
            "The last blue W becomes black when you enter it. All eight letters fit the original field. "
            "The native limit stays at eight letters even for narrow names.",
            "Follow Sarah’s keyboard",[setup(label,"wide/"+str(t)) for label,t in (
                ("Seven and preview",1040),("Eight entered",1070),("After extra input",1250),("Dialogue",2330))],
            captions=("Cedar spacing","Maple"))
    for key,title,shot in (("menu","Party menu","menu"),("file","Saving the game","saved"),
                           ("load","Loading after restart","load/load")):
        compare(key,title,"Katarina’s opening gives quick access to a save point. Each name was entered with the "
                "controller. The two builds wrote identical save data for each spelling. These captures use Snes9x.",
                "Choose a name",[sample(t,"files/"+t+"/"+shot) for t in ORDER],captions=VERSIONS)
    compare("fight","Names in the first battle",
            "Both sides use Maple. For this check we loaded the same battle checkpoint and supplied each custom "
            "name in memory. A separate controller run takes Julian through this fight as ABC.",
            "Compare with the default",[(t,"actors/trial/default/longsword","samples/fights/"+t+"/longsword")
                                         for t in ORDER],captions=("Default Julian","Custom name"))
    page.append('<footer><nav><a href="maple-preview.html">All Maple changes</a>'
                '<a href="#top">Back to top</a></nav></footer></body></html>')
    (r.WORK/"maple-names.html").write_text("\n".join(page)+"\n")


def gallery(root,result,reference):
    names(root)
    page,compare=comparison(root,"Maple","Cedar",(
        ("julian","JulianA"),("dialogue","Dialogue"),("files","Save and reload"),("bosses","Doppelslasher"),
        ("camp","Monika’s answer"),("checks","Results")),switchable=True)
    page.append('<p>Start with <b>Preview A</b> to see where the next letter lands. '
                'The <a href="maple-names.html">full name comparison</a> also covers backspace, '
                'the eight-letter limit, party menus and battle headers.</p>')
    sequence(compare)
    compare("files","From menu to save slot",
            "Here the player is Katarina, renamed with the controller. On restart the game reads exactly the "
            "same eight name bytes in both builds. These pictures use Snes9x.",
            "Choose a name and screen",[sample(text+" · "+label,"files/"+text+"/"+shot)
                for text in ("JulianA","Iiiiiiii","WWWWWWWW")
                for label,shot in (("Party","menu"),("Save","saved"),("Load","load/load"))],captions=VERSIONS)
    compare("bosses","Katarina calls out Doppelslasher!",
            "The command was already English. Now the speech bubble fits the full name and the game’s own "
            "exclamation mark. These assisted fights use a prepared solo Katarina. Other positions still need testing.",
            "Choose an encounter",[(boss+" · "+label,str(reference/"boss"/("menus"+key)/shot),"boss/menus"+key+"/"+shot)
                for key,boss in (("6E6","Gwayne"),("A16","Abyssal Naga"))
                for label,shot in (("Call","speech"),("Command","menu"),("Target","target"))],captions=VERSIONS)
    compare("camp","Monika agrees to go to Podorui",
            "Look at the lower window. We shortened the end of the Steam line to keep the original pause. "
            "The game still looks up Brother at runtime. Mikhail’s preceding question remains in Japanese.",
            "Choose a controller run",[(name,"camp/"+key+"-base/brother","camp/"+key+"/brother")
                for key,name in (("mikhail","Mikhail"),("julian","Julian"),("khalid","Khalid"),
                                 ("julian-late","Julian delayed"))])
    m,s,pool=result["matrix"],result["samples"],result["pool"]
    page.append(f'''<article id="checks"><h2>What the replays checked</h2><ul>
<li>All eight heroes kept their opening seeds. Each of the five test names passed on three emulator cores
for {s["restarts"]} custom save reloads.</li>
<li>Both boss fights matched Japanese Rev 1 and Cedar across 126 action and HP records.
All seven announcements started on the same frames as before.</li>
<li>The 4 MiB preview includes {result["passages"]} translated passages beyond the pilot.
The tests followed {m["markers"]:,} dialogue markers across {m["routes"]} event routes.</li>
<li>A separate 8 MiB test moved {pool["events"]} events and checked {pool["markers"]} dialogue markers.
The playable image stays at 4 MiB.</li></ul>
<p>Business screens, additional battle formations and physical hardware still need testing.</p></article>
<footer><nav><a href="maple-names.html">All name comparisons</a>
<a href="camp-maple-review.html">Camp details</a><a href="cedar-preview.html">Previous preview</a>
<a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"maple-preview.html").write_text("\n".join(page)+"\n")
