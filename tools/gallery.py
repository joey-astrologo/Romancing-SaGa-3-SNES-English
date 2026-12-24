"""Rebuild the private screenshot gallery from a passing regression run."""
import argparse
import base64
import json
from pathlib import Path

from . import combined, core_opening, core_room, opening, opening_fit, opening_relocation, relocation, room, savegame, storm
from .build import HASHES, WORK
from .remaster import check
from .sfc import SHA256

# Pair each English page with its original Japanese speech, including the
# two places where one Japanese window became two English pages.
READING = (
    ("1 · Julian", "Julian gives the all clear. His first sentence fits in two rows.", "julian", "page"),
    ("2 · Ellen", "Ellen begins her reply. The English version gives her a second page after this sentence.", "ellen", "storm"),
    ("3 · Storm", "After a press of A, Ellen finishes her thought in the same lower window.", "ellen", "ellen"),
    ("4 · Sarah", "Sarah asks about the monsters. Ellen’s last page remains visible below.", "sarah", "together"),
    ("5 · Thomas", "Thomas answers from the upper right. His reply takes all three rows.", "thomas", "thomas"),
    ("6 · Ellen", "Thomas’s reply stays open. Ellen starts a new sentence in the lower left.", "name_token", "lead"),
    ("7 · Name", "The game looks up Sarah’s name here. A player’s custom name has room for all eight characters.", "name_token", "name"),
    ("8 · Laughter", "Three speech tails point to the group. The first row stays empty and the laughter sits in the middle.", "laughter", "laughter"),
    ("9 · Rain", "Julian suggests heading inside. This is the last speech before the scene changes.", "rain", "rain"),
)
FINALE = ("Julian’s opening · all seven windows in English", (
    ("Last two pages", "The group laughs, then Julian suggests going inside. Both windows now use English lettering from the cartridge.",
     "finale-julian/first/laughter", "The group laughs", "finale-julian/first/rain", "Before the rain"),
    *((title, caption, "base-julian/"+jp, "Japanese original", "finale-julian/first/"+en, f"English · page {i} of 9")
      for i,(title,caption,jp,en) in enumerate(READING,1)),
))

EMULATORS = ("Mesen", "bsnes", "bsnes2014 Accuracy", "Snes9x")
COMBINED = ("One cartridge · Julian and Katarina", (
    ("Both scenes", "Two different starts use the same cartridge. Julian’s party talks outside the inn. Katarina chooses what to do in Monika’s room.",
     "combined-finale-julian/first/together", "Julian’s route · Overlapping windows",
     "combined-english-prepare/options", "Katarina’s route · Second option selected"),
    ("Names", "The same line reads Sarah’s default name or the eight characters the player entered on the Japanese keyboard.",
     "combined-finale-julian/first/name", "Julian’s route · Default name",
     "combined-finale-renamed/first/name", "Sarah’s route · Custom name"),
    ("Rain", "Julian’s last line closes before the fade. The clouds belong to the next event.",
     "combined-finale-julian/first/rain", "Last English page",
     "combined-finale-julian/first/clouds", "After the fade"),
    ("Question", "Katarina returns to Monika’s room. The question waits for a button press before showing the options.",
     "combined-english-wait/prompt", "Question", "combined-english-wait/options", "First option selected"),
    ("Outcomes", "Wait starts another conversation in Japanese. Continue preparations leaves Katarina in the room with the menu available.",
     "combined-english-wait/outcome", "Wait for the outcome", "combined-english-prepare/outcome", "Continue preparations"),
    ("Neighbors", "These nearby events still use the Japanese scripts and lettering. The locked door is an isolated test.",
     "combined-finale-mikhail/audience", "Mikhail’s audience", "combined-english-door/locked", "Locked door"),
))

COMBINED_SAVES = ("One cartridge · Save compatibility", (
    ("Reopen the choice", "A single save from the combined build was loaded twice. The cartridge running after the restart determines the language.",
     "load-snes9x-combined-japanese/options", "Japanese cartridge", "load-snes9x-combined-combined/options", "Combined cartridge"),
    ("Save and resume", "Katarina stays by the entrance after Continue preparations. The combined build saves in slot one and resumes at the same position.",
     "save-combined/before", "Before saving", "load-snes9x-combined-combined/restored", "After restarting"),
    ("Japanese save", "The combined cartridge resumes a save from the unmodified Japanese game. Walk out and return to see the translated prompt.",
     "load-snes9x-japanese-combined/restored", "Resumed in Monika’s room", "load-snes9x-japanese-combined/prompt", "Question on returning"),
))
OPENING_CORES = (
    ("Four emulators · Julian’s route", "julian"),
    ("Four emulators · Sarah’s custom name", "renamed"),
)

UPPER = ("Sarah and Thomas · the upper windows", (
    ("The exchange", "Read the upper window in each picture. Sarah asks her sister about the monsters. Thomas answers after both of the earlier windows close.",
     "upper-julian/first/together", "Sarah above Ellen", "upper-julian/first/thomas", "Thomas replies"),
    ("Sarah", "Sarah’s question fills two rows. The first row uses all nine tile slots, so the game moves the next word down automatically. Ellen’s text stays visible below.",
     "base-julian/sarah", "Japanese original", "upper-julian/sarah", "English cartridge"),
    ("Thomas", "Thomas compares the monsters to puppies. His English reply fills three rows and pauses on the same frame as his Japanese reply in the previous build.",
     "named-julian/thomas", "Previous cartridge", "upper-julian/thomas", "English cartridge"),
    ("Both pages", "The lower window turns the page after “called”. The entire upper window keeps Thomas’s reply while the game looks up the name.",
     "upper-julian/first/lead", "Before the name", "upper-julian/first/name", "After the page turn"),
    ("Player name", "On Julian’s route the name comes from the character table. On Sarah’s route it comes from the player’s entry. The lower line and Thomas’s reply stay in place.",
     "upper-fixed/spoken", "Default name", "upper-renamed/spoken", "Eight-character name"),
))

NAMES = ("Sarah’s name in English dialogue", (
    ("Both pages", "Read the lower window across the two pictures. A turns the page. Thomas’s Japanese line stays open above the party.",
     "named-julian/first/lead", "Page 1 · before A", "named-julian/first/name", "Page 2 · default name"),
    ("Default and custom", "The original name command looks up Sarah for Julian. On Sarah’s route, the player can give her a different name. Both versions keep the last line in the same place.",
     "named-fixed/first/name", "Julian’s route · Sarah", "named-renamed/first/name", "Sarah’s route · eight characters"),
    ("Player entry", "All eight characters entered here appear in the lower window. The name begins with サラ, the two characters of Sarah’s Japanese name.",
     "named-renamed/entry", "Original name screen", "named-renamed/spoken", "The same name in dialogue"),
    ("Japanese and English", "The original sentence begins with the name. In English it comes near the end, so the cartridge calls the game’s name command on the second page.",
     "storm-fixed/spoken", "Japanese · one page", "named-fixed/spoken", "English · second page"),
    ("After the name", "After both windows close, the script continues into the group’s laughter. The final rain dialogue still appears in Japanese.",
     "named-julian/laughter", "The group laughs", "named-julian/rain", "The last window"),
))

STORM = ("Ellen’s storm speech · two English pages", (
    ("Both pages", "One press of A replaces the first sentence with the second. Both pages use Ellen’s original lower window and point to the same speaker.",
     "storm-julian/first/storm", "Page 1 · before A", "storm-julian/first/ellen", "Page 2 · after A"),
    ("Sarah speaks", "The next press opens Sarah’s Japanese question above Ellen. The lower window keeps every tile of the second page.",
     "storm-julian/ellen", "Ellen’s second page", "storm-julian/sarah", "Sarah replies"),
    ("Japanese and English", "The Japanese version fits in one window. The English version needs four lines, so the cartridge uses the remaster’s pause between sentences.",
     "base-julian/ellen", "Japanese · one page", "storm-julian/first/storm", "English · first page"),
    ("Player name", "Sarah’s eight-character name still comes from the player’s entry. The later sentence stays in Japanese on both cartridges.",
     "first-renamed/spoken", "Earlier build", "storm-renamed/spoken", "After the extra page"),
    ("Extra reading time", "Both runs reach the same final Japanese line. Waiting an extra second before advancing Ellen’s first page moves the handoff from frame 1882 to 1942.",
     "storm-julian/rain", "Regular input", "storm-hold/rain", "Delayed input"),
))

FIRST = ("Julian’s first English line · cartridge test", (
    ("base-julian/julian", "julian/julian", "First sentence", "Julian gives the all clear. The game draws two 73-pixel rows and reaches the same pause on frame 1288."),
    ("fit-julian/preview/julian", "julian/first/page", "Preview and cartridge", "The preview uses prepared tiles. The cartridge draws each letter as the scene runs. Every pixel inside the 144 × 48 text area matches."),
    ("base-julian/ellen", "julian/ellen", "Ellen’s reply", "The first English sentence ends here. Ellen’s Japanese text uses the original font, with the window now on the left."),
    ("renamed/spoken", "renamed/spoken", "Player name", "On Sarah’s route the game still inserts all eight characters entered on the name screen and resumes the Japanese sentence."),
    ("base-julian/rain", "julian/rain", "Heading inside", "The last Japanese window closes before the party goes indoors. Both runs enter event 848 on frame 1822."),
))

FIT = ("Julian’s opening · English layout preview", (
    ("julian", "Julian", "The first sentence needs 149 pixels on one line. Splitting it at a word boundary gives two equal rows."),
    ("storm", "Ellen · 1", "The remaster gives Ellen an extra pause after her first sentence. Both sentences together need four rows."),
    ("ellen", "Ellen · 2", "The second sentence fills all three rows. This page would replace the first before Sarah speaks."),
    ("sarah", "Sarah", "Sarah’s question appears at the top while Ellen’s second page stays visible below."),
    ("thomas", "Thomas", "His reply fills the upper window. The English localization changes the example from goblins to puppies."),
    ("name_token", "Default name", "Ellen uses Sarah’s name on the last line. The remaster puts the name in the middle of the sentence."),
    ("lead", "Long name · 1", "For a long name, a second page keeps the name and the end of the sentence together. This first page is shown on Julian’s route."),
    ("custom", "Long name · 2", "Sarah’s route supplies all eight characters entered on the Japanese name screen. They use 112 pixels of advance on their own row."),
    ("laughter", "Laughter", "The first row stays blank. The lettering sits under the three speech tails."),
    ("rain", "Rain", "Julian’s last line fits on two rows before the group heads indoors."),
))

ROOM = ("Katarina in Monika’s room · rebuilt event 401", (
    ("wait/prompt", "The question on returning", "Katarina asks what to do next. The game pauses here before displaying the two choices."),
    ("blocked-actor/returned", "When the menu stays closed", "In this isolated test we changed the flag for Katarina’s route on re-entry. The event ends before the question. Changing the room’s story flag gives the same picture through a different exit."),
    ("wait/options", "First row · Wait for the outcome", "The top option is red. Confirming this row sends the game to event 40D."),
    ("prepare/options", "Second row · Continue preparations", "Pressing Down moves the red highlight. Confirming this row ends event 401 here in the room."),
    ("wait/outcome", "After waiting", "The scene advances to a conversation at the table. The room’s story flag changes from 2 to 3."),
    ("prepare/outcome", "After continuing preparations", "Katarina stays by the entrance. The menu closes and the story flag stays at 2."),
))

CARTRIDGE = ("First English cartridge · Katarina’s choice", (
    ("wait/prompt", "Prompt", "The question fits on one line. The game waits for input before showing the answers. Both scripts reach the pause on frame 9152."),
    ("wait/options", "Wait", "The first answer is selected. The red letters pulse under the game’s own palette control."),
    ("prepare/options", "Prepare", "One press of Down highlights the second row. Each English option uses eight blocks of the original window."),
    ("wait/outcome", "After waiting", "Both cartridges enter event 40D on frame 9275. The next conversation is still in Japanese."),
    ("prepare/outcome", "After preparing", "Both games close the window and leave Katarina in the room. The story flag stays at 2."),
    ("blocked-actor/returned", "Actor flag", "This isolated check changes the actor flag. The event exits before it reads the English text."),
    ("blocked-story/returned", "Story flag", "Changing the story flag instead reaches a different early exit. The room looks the same."),
    ("door/locked", "Neighboring door", "The isolated locked-door message still uses the Japanese font in event 402. Its original script and location are intact."),
))

SAVES = ("Katarina’s save · From Japanese to English", (
    ("Reopened choice", "Two fresh starts use the same Japanese save. After leaving the room and coming back, Katarina sees the choices in the language of the loaded cartridge.",
     "original/options", "Japanese cartridge", "translated/options", "English test cartridge"),
    ("Save menu", "After Continue preparations, open the menu and press Up to reach セーブ. The three slots are empty.",
     "writer/menu", "Select Save", "writer/slots", "Choose the first slot"),
    ("Restart", "The game confirms the save. A fresh emulator process receives the 8 KiB save file and shows Katarina in the Load menu.",
     "writer/saved", "Japanese cartridge · Saved", "translated/load", "English test cartridge · Load"),
    ("Restored room", "The room matches pixel for pixel. Katarina is standing by the entrance with 145 HP and the same story flags.",
     "writer/before", "Before saving", "translated/restored", "After loading"),
    ("Walk back", "Katarina walks into the hall, speaks with the chancellor and returns to the room. Only the room question and its answers are translated.",
     "translated/hall", "Outside the room", "translated/prompt", "On returning"),
))

COMPAT = ("English cartridge · Four emulators", (
    ("wait/prompt", "Prompt", "The question appears before the answers. All three cores started from power-on."),
    ("wait/options", "Wait", "The top row is selected. Compare the letters, outline and red highlight."),
    ("prepare/options", "Prepare", "Pressing Down selects the second answer on every core."),
    ("wait/outcome", "After waiting", "Katarina joins the conversation at the table. This scene is still in Japanese."),
    ("prepare/outcome", "After preparing", "The window closes and Katarina stays in the room."),
))

FONT = ("Katarina’s choice · English font preview", (
    ("wait/options", "Wait for the outcome", "The game highlights the first option. Both replays continue to event 40D."),
    ("prepare/options", "Continue preparations", "Pressing Down moves the highlight to the second row. Both replays leave Katarina in the room."),
))

TRIAL = ("Event 401 · before and after relocation", (
    ("wait/options", "Wait", "The first row is selected. The Japanese script now runs from FA:5840. The red highlight pulses, so its brightness can vary."),
    ("wait/outcome", "After waiting", "Both games enter event 40D on the same frame. The story flag changes from 2 to 3."),
    ("prepare/options", "Prepare", "The second row is selected. Check the spacing and the window tail above Katarina."),
    ("prepare/outcome", "After preparing", "Both versions close the menu and leave the story flag at 2. The inline exit moves from FB:08F8 to FA:5884."),
    ("wait/prompt", "Prompt", "Katarina asks what to do. The prompt pauses before the menu opens. Event 400 ran at its original address on the way back."),
    ("blocked-actor/returned", "Actor flag", "This isolated test changes one flag. The room closes its event early at FB:08C0 in the original and FA:584C in the trial."),
    ("blocked-story/returned", "Story flag", "A different flag gives the same view through a different exit. The trace shows FB:08C7 in the original and FA:5853 in the trial."),
    ("door/locked", "Neighboring door", "Event 402 says the door appears locked. We invoked this neighboring event in isolation. Its first read stays at FB:08FA in both runs."),
))

OPENING = ("Julian’s opening · rebuilt event 846", (
    ("julian/scene", "The patrol gathers in Sinon", "The rebuilt scene starts outside the inn. Watch the characters move into position before the first speech window opens."),
    ("julian/julian", "1 · Julian gives the all clear", "Julian speaks from the lower right. This is the first of seven windows, at file offset 3C1430."),
    ("julian/ellen", "2 · Ellen hears thunder", "After the flash, Ellen says they should be safe tonight. Her window opens on the left."),
    ("julian/sarah", "3 · Sarah asks why", "Sarah wonders why monsters stay away during a storm. Her window opens above the party."),
    ("julian/thomas", "4 · Thomas explains", "Thomas says many monsters dislike lightning. His three-line reply starts at 3C14DA."),
    ("julian/name_token", "5 · Ellen teases Sarah", "The first two characters, サラ, come from Sarah’s name record. The game reads them from a temporary buffer, then returns to the sentence."),
    ("julian/laughter", "6 · Three voices in one window", "The three speech tails point to the laughing characters. The script draws each tail separately and displays one line of laughter."),
    ("julian/rain", "7 · Time to head inside", "Julian suggests going in before the rain starts. After the pause the game closes the window, fades out and transfers to event 848."),
))

SHIFT = ("Julian’s opening · before and after relocation", (
    *OPENING[1],
    ("fixed/spoken", "Fixed name", "On Julian’s route the game looks up Sarah’s name in the cartridge table. The script resumes two bytes after the name command."),
    ("renamed/spoken", "Player name", "On Sarah’s route the same command displays all eight characters entered by the player. The text comes from work RAM in both games."),
    ("tavern-thomas/answer", "Thomas · tavern", "Thomas reaches the tavern through the relocated opening. Check his reply in the upper window and the player’s chosen name in the lower one."),
    ("tavern-sarah/follow", "Sarah · tavern", "Sarah’s route follows the kitchen conversation after the shared scene."),
    ("tavern-ellen/request", "Ellen · request", "On Ellen’s route the request includes her eight-character player name. Compare the lettering and the window outline over the moving scenery."),
    ("tavern-ellen/follow", "Ellen · later", "The conversation stays with Julian on Ellen’s route. Watch the background and the actors near the bottom of the room."),
    ("mikhail/audience", "845 · Mikhail", "The preceding event shares its end pointer with Julian’s original opening. Mikhail hears that Monika has arrived, then his scene continues to event 852."),
    ("tavern-khalid/answer", "847 · Khalid", "The next event begins immediately after Julian’s original script. Khalid takes that route directly to the tavern, where Thomas answers Julian."),
))

TAVERN = ("One tavern exchange · six routes", (
    ("tavern-julian/request", "Julian asks to speak to Ellen", "Julian is the green-haired character at the table. The first line reads トム, or Tom. The second line names Ellen."),
    ("tavern-thomas/request", "Thomas’s chosen name replaces Tom", "The same request now starts with トーマスアイウエ. The replay entered all eight characters on Thomas’s name screen."),
    ("tavern-khalid/answer", "Khalid’s route enters from a different scene", "Julian is still speaking in the lower window. Thomas answers above him. The remaster translates his reply as “By all means.”"),
    ("tavern-ellen/answer", "Ellen’s name changes in the second line", "Look for エレンアイウエオ in the lower window. The game keeps Tom on the first line and inserts the eight-character name chosen for Ellen."),
    ("tavern-monika/follow", "Monika’s route stays with Julian", "Julian talks to Ellen about a ship arriving in port. Julian, Khalid and Ellen also see this conversation."),
    ("tavern-sarah/follow", "Sarah’s route follows the kitchen conversation", "Sarah asks Tom how he can do everything. Thomas’s route also follows this conversation, with his chosen name."),
))

BUSINESS = ("Pidona Fisheries · Japanese Rev 1", (
    ("business/buy", "Choosing Buy Business", "The red middle option opens the acquisition list. This replay jumps to Pidona’s business event with Julian as president."),
    ("business/fisheries", "The fee and the price", "The quill points to ピドナ水産, Pidona Fisheries. The speech bubble shows a 20,400 aurum fee. The lower panel lists a market value of 204,000 and forecast earnings of 80,000."),
    ("business/confirm", "Confirming the target", "Yes is highlighted in red. The company description below has nine Japanese matches in the remaster, all with the same English wording."),
    ("business/bid", "The opening bid", "Pidona Fisheries has 141,688 on the left. Julian starts at zero on the right. Each 万 stands for ten thousand."),
    ("business/funds", "Requesting funds", "The quill points to Hans Trading. The estimate above the companies is 86,000 aurums."),
    ("business/raised", "83,076 raised", "Julian’s pile on the right shows the actual contribution. His capital remains 100,000. The negotiation is still open."),
))
REFERENCES = ("Fan patches · the same company selection", (
    ("business-english/fisheries", "English v0.30", "The older patch uses “Pidona water prod” and shortens the fee label to “Commiss”. The remaster calls this company Pidona Fisheries."),
    ("business-spanish/fisheries", "Spanish v1.0 · diagnostic capture", "The game selected the same company and fee, but the lettering is garbled in this isolated Mesen replay. We still need to check this screen through ordinary play."),
))

SECTIONS = (
    ("Ellen’s Tomahawk", (
        ("tomahawk/technique", "Technique menu", "The lower-right panel describes throwing an axe at an enemy like a boomerang. The Japanese text occupies two lines."),
        ("tomahawk/tomahawk", "The cost", "The highlighted command is トマホーク. At the top right, 1/10 means the move costs 1 WP and Ellen has 10 available."),
        ("tomahawk/wolf", "Initial target", "The glove points to the wolf. Its label appears at the top left."),
        ("tomahawk/fairy", "Selected target", "The cursor moves to the lower fairy. Only this target takes damage from Ellen’s throw."),
        ("tomahawk/call", "Calling the move", "Ellen announces Tomahawk in a speech bubble. This is another place to check English text width."),
        ("tomahawk/throw", "Axe in flight", "Look just above the lower fairy. The axe crosses the screen while Ellen stays on the right."),
        ("tomahawk/damage", "81 damage", "The fairy drops from 88 HP to 7. The wolf stays at 54 HP during this attack."),
        ("tomahawk/remaining", "Next turn", "The same move now shows 1/9. Ellen has spent one weapon point."),
    )),
    ("Opening dialogue", (
        ("renamed/spoken", "Sarah’s custom name", "The lower speech bubble begins with サラアイウエオワ, the eight characters entered on Sarah’s name screen."),
        ("renamed/entry", "Sarah’s name entry", "The test fills all eight spaces on the name screen. The dialogue must display the full name and then resume the sentence."),
    )),
    ("Battle graphics", (
        ("battle/stun", "Stun", "Look for スタン just right of center. This is a separate replay from the Tomahawk test."),
        ("battle/miss", "Miss", "Look for ミス near the lower right. Both labels share the ス tile."),
    )),
)

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · SFC captures</title>
<style>
*{box-sizing:border-box}body{background:#10161e;color:#faf5df;margin:auto;padding:26px;max-width:1120px;font:16px/1.5 system-ui}
h1,h2,h3{line-height:1.2}h1{font-size:clamp(1.6rem,4vw,2.5rem);margin:0 0 10px}
h2{border-top:1px solid #40505a;padding-top:24px;margin:34px 0 16px;color:#f4cc86}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px 32px}
figure{margin:0}h3{font-size:1.16rem;margin:12px 0 5px}img{width:100%;display:block;image-rendering:pixelated}
figcaption,p{color:#c9d5e2;margin:0}nav{display:flex;flex-wrap:wrap;gap:8px 24px;margin-top:16px}a{color:#91d9ca}
.pairs{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.pairs input{position:absolute;opacity:0;width:1px;height:1px}
.pairs label{border:1px solid #577080;border-radius:6px;padding:6px 10px;cursor:pointer}
.pairs input:focus-visible+label{outline:2px solid white;outline-offset:2px}
.pairs input:checked+label{background:#f4cc86;color:#10161e;border-color:#f4cc86}
.pairs article{display:none;order:1;width:100%}
.pairs input:checked+label+article{display:block}
.pairs article p{margin:8px 0 12px}
.pairs figcaption{color:#91d9ca;margin-bottom:6px;font-weight:600}
.cores img,.saves img{aspect-ratio:8/7}
.fit .measurements{grid-template-columns:repeat(auto-fit,minmax(min(100%,195px),1fr));margin:14px 0 4px}
.fit .measurements span{display:block;height:7px;background:#40505a;margin:5px 0;border-radius:3px;overflow:hidden}
.fit .measurements i{display:block;height:100%;background:#91d9ca}
.measurements{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:18px;margin-top:20px}
.measurements div{font-size:.95rem;color:#c9d5e2}
.measurements b{font-variant-numeric:tabular-nums;float:right;color:#faf5df}
.track{display:block;margin-top:6px;height:10px;border-radius:3px;background:#40505a;overflow:hidden;position:relative}
.track i{display:block;background:#91d9ca;height:100%}
.track:after{position:absolute;content:"";inset:0;background:repeating-linear-gradient(90deg,#10161e 0 1px,transparent 1px calc(100% / 9))}
</style><main><h1>Romancing SaGa 3</h1>
<p>Super Famicom · Japanese Rev 1 and test builds · Captured in Mesen unless labeled</p>
"""


def capture(root, report, path, title, emulator="mesen"):
    case = emulator + "-" + path.split("/")[0]
    check(case in report["cases"] and "comparisons" in report["cases"][case],
          "Run the regression suite with --battle and --dialogue first")
    data = (root / f"{emulator}-{path}.png").read_bytes()
    check(data.startswith(b"\x89PNG\r\n\x1a\n"), f"Expected a PNG for {path}")
    encoded = base64.b64encode(data).decode("ascii")
    return f'<img alt="{title}" src="data:image/png;base64,{encoded}">'


def opening_cores(root, report, route):
    intro = ("Julian’s route uses Sarah’s default name on page 7." if route == "julian" else
             "On Sarah’s route the player entered eight characters. Page 7 keeps them in Japanese.")
    parts = [f"<p>{intro} The three cores matched the reviewed Mesen frames after color and resolution "
             "conversion. These captures keep each emulator’s colors. The light at the far left can "
             "vary between Mesen runs.</p>",
             '<div class="pairs cores">']
    group = "opening-"+route
    pages = [(title,caption,key) for title,caption,_,key in READING]
    pages.append(("Next scene","The clouds appear after the fade. All four runs have left the village dialogue.","clouds"))
    for i,(title,caption,key) in enumerate(pages):
        checked = " checked" if i == 6 else ""
        parts.append(f'<input id="{group}{i}" type="radio" name="{group}"{checked}>'
                     f'<label for="{group}{i}">{title}</label><article><p>{caption}</p><section>')
        for core,label in zip(("mesen",*core_room.CORES), EMULATORS):
            prefix = "bold-" if "bold" in report else ""
            path = prefix+"finale-"+route+("/first/" if core=="mesen" else "/")+key
            img = capture(root, report, path, f"{label} · {title}", core)
            parts.append(f'<figure><figcaption>{label}</figcaption>{img}</figure>')
        parts.append('</section></article>')
    return "".join(parts + ["</div>"])


def finale_pairs(root, report):
    trial = report["finale"]
    pairs = trial["pairs"]
    check(trial["event"]=="846" and trial["lines"]==list(opening.LINES) and trial["pages"]==9
          and pairs.keys()==storm.CASES.keys() and pairs["julian"]["pauses"][-2:]==[1826,1887],
          "Incomplete opening results")
    for name,route in storm.CASES.items():
        case = report["cases"]["mesen-finale-"+name]
        check(case["rom"]==trial["sha256"] and case["reference"]=="mesen-upper-"+name,
              "Wrong complete opening cartridge or reference")
        if route in opening.PARTY:
            check(len(pairs[name]["pauses"])==9 and pairs[name]["dispatches"]==28
                  and pairs[name]["handoff"]==report["upper"]["pairs"][name]["handoff"],
                  "Missing page or changed transfer")
    intro = ("Choose a numbered page to follow the scene from the beginning. "
             "Ellen’s storm speech and the sentence with Sarah’s name each span two English pages.")
    return speech_pairs(root,report,FINALE,"finale",intro)


def upper_pairs(root, report):
    trial = report["upper"]
    pairs = trial["pairs"]
    check(trial["event"] == "846" and trial["lines"] == [59209,59222]
          and pairs.keys() == storm.CASES.keys() and pairs["julian"]["pauses"] == [1589,1662],
          "Incomplete upper window results")
    for name, route in storm.CASES.items():
        case = report["cases"]["mesen-upper-"+name]
        check(case["rom"] == trial["sha256"] and case["reference"] == "mesen-named-"+name,
              "Wrong upper window cartridge or reference")
        if route in opening.PARTY:
            check(pairs[name]["dispatches"] == 50 and
                  pairs[name]["handoff"] == report["name_window"]["pairs"][name]["handoff"],
                  "Upper dialogue changed the handoff")
    intro = ("This earlier cartridge draws the first five opening windows in English. "
             "The group’s laughter and the final line about the rain are still in Japanese.")
    return speech_pairs(root,report,UPPER,"upper",intro)


def name_pairs(root, report):
    trial = report["name_window"]
    pairs = trial["pairs"]
    check(trial["event"] == "846" and trial["line"] == 59231 and pairs.keys() == storm.CASES.keys()
          and pairs["julian"]["handoff"] == 1942 and pairs["hold"]["handoff"] == 2002,
          "Incomplete live name results")
    for name, route in storm.CASES.items():
        case = report["cases"]["mesen-named-"+name]
        check(case["rom"] == trial["sha256"] and case["reference"] == "mesen-storm-"+name,
              "Wrong name cartridge or reference")
        if route in opening.PARTY:
            check(pairs[name]["source"] == ("player" if route == 4 else "table")
                  and pairs[name]["bytes"] == (8 if name == "renamed" else 2), "Unexpected name source or length")
    intro = ("This build draws three of the seven opening windows in English. "
             "Name entry still uses the original Japanese keyboard.")
    return speech_pairs(root,report,NAMES,"named",intro)


def storm_pairs(root, report):
    trial = report["storm"]
    pairs = trial["pairs"]
    check(trial["event"] == "846" and trial["line"] == 59200 and pairs.keys() == storm.CASES.keys()
          and pairs["julian"]["handoff"] == 1882 and pairs["hold"]["handoff"] == 1942,
          "Incomplete storm results")
    for name in storm.CASES:
        case = report["cases"]["mesen-storm-"+name]
        check(case["rom"] == trial["sha256"] and
              case["reference"] == "mesen-first-"+storm.reference(name) and
              pairs[name].get("delay",0) == storm.delay(name), "Wrong storm trial or timing")
    intro = ("This earlier cartridge draws Julian’s first line and both pages of Ellen’s reply in English. "
             "The remaining five windows are in Japanese.")
    return speech_pairs(root,report,STORM,"storm",intro)


def speech_pairs(root, report, section, prefix, intro, emulator="mesen", variant="combined"):
    parts = [f'<p>{intro}</p><div class="pairs {prefix}">']
    for i,(title,caption,a,left,b,right) in enumerate(section[1]):
        checked = " checked" if i == 0 else ""
        parts.append(f'<input id="{prefix}{i}" type="radio" name="{prefix}"{checked}>'
                     f'<label for="{prefix}{i}">{title}</label><article><p>{caption}</p><section>')
        for path,label in ((a,left),(b,right)):
            path = path.replace("combined", variant)
            img = capture(root, report, path, f"{title} · {label}", emulator)
            parts.append(f'<figure><figcaption>{label}</figcaption>{img}</figure>')
        parts.append('</section></article>')
    return "".join(parts + ["</div>"])


def first_pairs(root, report):
    trial = report["first_line"]
    check(trial["event"] == "846" and trial["line"] == 59172 and trial["widths"] == [73,73]
          and trial["pairs"].keys() == opening_relocation.CASES.keys()
          and trial["pairs"]["julian"]["pause"] == 1288 and trial["pairs"]["julian"]["handoff"] == 1822,
          "Incomplete English opening results")
    for name, route in opening_relocation.CASES.items():
        case = report["cases"]["mesen-first-"+name]
        check(case["rom"] == trial["sha256"] and
              case["reference"] == "mesen-"+opening_relocation.reference(name) and
              ("pause" in trial["pairs"][name]) == (route in opening.PARTY),
              "Wrong opening cartridge or reference")
    parts = ['<p>Only Julian’s first sentence is in English on this cartridge. '
             'All four protagonists who share this scene reached the next event on schedule.</p>'
             '<div class="pairs first">']
    for i, (left, right, title, caption) in enumerate(FIRST[1]):
        checked = " checked" if i == 0 else ""
        parts.append(f'<input id="first{i}" type="radio" name="first"{checked}>'
                     f'<label for="first{i}">{title}</label><article><p>{caption}</p><section>')
        before = "English layout preview" if left.startswith("fit-") else "Original Japanese ROM"
        for path, label in ((left, before), ("first-"+right, "Opening test cartridge")):
            img = capture(root, report, path, f"{label} · {title}")
            parts.append(f'<figure><figcaption>{label}</figcaption>{img}</figure>')
        parts.append('</section></article>')
    return "".join(parts + ["</div>"])


def opening_pairs(root, report):
    study = report["opening_fit"]
    check(study["event"] == "846" and set(study["windows"]) == opening_fit.WINDOWS.keys(),
          "Incomplete opening study")
    parts = ['<p>Seven windows, each with three rows of 144 pixels. Mesen displays prepared English tiles during the original Japanese pauses. The page splits are proposals. The cartridge still runs the Japanese script.</p><div class="pairs fit">']
    for i, (key, title, caption) in enumerate(FIT[1]):
        route = "renamed" if key == "custom" else "julian"
        case = report["cases"]["mesen-fit-"+route]
        check(case["rom"] == SHA256 and case["isolated"] and case["trace_matched"]
              and case["reference"] == "mesen-"+route, "Wrong opening layout evidence")
        name = {"storm": "ellen", "lead": "name_token", "custom": "name_token"}.get(key, key)
        window = study["windows"][name]
        widths = window["widths"][int(key == "ellen")]
        if key == "lead":
            widths = [opening_fit.width(line) for line in window["shared"][0]]
        elif key == "custom":
            widths = [window["custom_advance"], opening_fit.width(window["shared"][1][1])]
        checked = " checked" if i == 0 else ""
        parts.append(f'<input id="fit{i}" type="radio" name="fit"{checked}>'
                     f'<label for="fit{i}">{title}</label><article><p>{caption}</p><section>')
        original = "renamed/spoken" if key == "custom" else "julian/"+name
        for path, label in ((original, "Japanese · original"), ("fit-"+route+"/preview/"+key, "English · layout preview")):
            img = capture(root, report, path, f"{label} · {title}")
            parts.append(f'<figure><figcaption>{label}</figcaption>{img}</figure>')
        parts.append('</section><div class="measurements">')
        for row, width in enumerate(widths, 1):
            check(0 <= width <= 144, "Opening row exceeds the window")
            parts.append(f'<div><b>{width} / 144 px</b>Row {row}<span>'
                         f'<i style="width:{100*width/144:.2f}%"></i></span></div>')
        parts.append('</div></article>')
    return "".join(parts + ["</div>"])


def verify_combined_saves(report, variant="combined"):
    previous = "combined" if variant == "bold" else "english"
    extra = report["saves"][variant]
    writes = {f"{core}-save-{variant}" for core in core_room.CORES}
    reads = {f"{reader}-load-{writer}-{src}-{dst}": f"{writer}-save-{src}"
             for reader,writer,src,dst in savegame.combined_loads(variant, previous)}
    check(set(extra["writes"]) == writes and set(extra["reads"]) == reads.keys(),
          "Missing combined saves or restarts")
    digests = {"japanese": SHA256, previous: report[previous]["sha256"],
               variant: report[variant]["sha256"]}
    for key in writes | reads.keys():
        case = report["cases"][key]
        check(case["rom"] == digests[key.rsplit("-",1)[1]]
              and case["comparisons"] == (4 if key in writes else 5), "Wrong save cartridge or captures")
        if key in reads:
            source = reads[key]
            check(case["source"] == source and
                  case["sram"] == case["final_sram"] == report["cases"][source]["final_sram"],
                  "Broken combined save handoff")


def save_pairs(root, report):
    cases = report["cases"]
    writes = {f"{core}-save-{lang}" for core in core_room.CORES for lang in savegame.LANGUAGES}
    reads = {f"{core}-load-{writer}-{src}-{dst}": f"{writer}-save-{src}"
             for core, writer, src, dst in savegame.loads()}
    check(set(report["saves"]["writes"]) == writes and set(report["saves"]["reads"]) == reads.keys(),
          "Missing save or restart cases")
    for key in writes | reads.keys():
        item = cases[key]
        digest = report["english"]["sha256"] if key.endswith("-english") else SHA256
        check(item["rom"] == digest and item["comparisons"] == (4 if key in writes else 5),
              "Wrong save cartridge or incomplete captures")
        if key in reads:
            source = reads[key]
            check(item["source"] == source and item["sram"] == item["final_sram"] == cases[source]["final_sram"],
                  "Broken save handoff")
    paths = {"writer": "save-japanese", "original": "load-snes9x-japanese-japanese",
             "translated": "load-snes9x-japanese-english"}
    parts = ['<p>Six saves and 18 fresh starts passed across three cores. These Snes9x captures follow one Japanese save through both cartridges.</p><div class="pairs saves">']
    for i, (title, caption, left, first, right, second) in enumerate(SAVES[1]):
        checked = " checked" if i == 0 else ""
        parts.append(f'<input id="save{i}" type="radio" name="save"{checked}>'
                     f'<label for="save{i}">{title}</label><article><p>{caption}</p><section>')
        for path, label in ((left, first), (right, second)):
            alias, shot = path.split("/")
            img = capture(root, report, paths[alias]+"/"+shot, f"{label} · {title}", "snes9x")
            parts.append(f'<figure><figcaption>{label}</figcaption>{img}</figure>')
        parts.append('</section></article>')
    return "".join(parts + ["</div>"])


def pairs(root, report, section):
    if section is SHIFT:
        trial = report["opening_relocation"]
        check(trial["event"] == "846" and trial["start"] == "FCE060"
              and trial["records_reached"] == 110 and trial["paired_traces"] == list(opening_relocation.CASES)
              and set(trial["neighbor_dispatches"]) == {"845", "847"}, "Missing opening relocation evidence")
        group, prefix, second, digest = "shift", "shift-", "Relocated event 846", trial["sha256"]
        intro = ("The opening moved from FC:1399 to FC:E060. Both cartridges use the same Japanese text. "
                 "All nine replays matched the original command sequence and timing. "
                 "The last two comparisons follow Mikhail and Khalid through the neighboring events.")
    elif section is COMPAT:
        trial = report["english"]
        names = EMULATORS
        group, prefix, digest = "cores", "english-", trial["sha256"]
        intro = ("All 12 English cold boots matched the Japanese boot screens. "
                 "Both choices matched Mesen on all three cores after accounting for color and resolution. "
                 "These captures retain the original colors, so bsnes looks darker.")
    elif section is CARTRIDGE:
        trial = report["english"]
        check(trial["event"] == "401" and trial["start"] == "FA5840"
              and trial["paired_traces"] == list(relocation.CASES), "Missing English cartridge evidence")
        group, prefix, second, digest = "cart", "english-", "English · cartridge test", trial["sha256"]
        intro = ("The temporary cartridge draws the English letters from its own font. "
                 "Choose a moment below to compare the two Mesen runs. Only this room choice is translated.")
    elif section is FONT:
        trial = report["font_preview"]
        check(trial["isolated"] and trial["event"] == "401"
              and trial["paired_traces"] == ["wait","prepare"], "Missing preview evidence")
        group, prefix, second, digest = "font", "font-", "English · emulator memory preview", SHA256
        intro = ("These are live Mesen captures. The test loads the English lettering into video "
                 "memory after the menu opens. The Japanese ROM and game script stay unchanged.")
    else:
        trial = report["relocation"]
        check(trial["event"] == "401" and trial["start"] == "FA5840"
              and trial["paired_traces"] == list(relocation.CASES), "Missing relocation evidence")
        group, prefix, second, digest = "view", "moved-", "Relocated event 401", trial["sha256"]
        intro = ("Choose a checkpoint to compare the two Mesen captures. All five replays "
                 "matched frame by frame after accounting for the new script addresses.")
    parts = [f'<p>{intro}</p><div class="pairs {group}">']
    for i, (path, title, caption) in enumerate(section[1]):
        checked = " checked" if i == 0 else ""
        parts.append(f'<input id="{group}{i}" type="radio" name="{group}"{checked}>'
                     f'<label for="{group}{i}">{title}</label><article><p>{caption}</p>')
        name, shot = path.split("/")
        base = ""
        if section is SHIFT:
            base = "base-" if name in opening_relocation.BASE else ""
            check(report["cases"]["mesen-"+base+name]["rom"] == SHA256, "Wrong opening reference")
            if shot in trial["pairs"][name]["different_full_frames"]:
                parts.append("<p>The visual checks passed. Some pixels differ outside the comparison.</p>")
            else:
                parts.append("<p>Every pixel in these two captures matches.</p>")
        case = report["cases"]["mesen-"+prefix+name]
        check(case["rom"] == digest and case["reference"] == "mesen-" + base + name,
              "Mismatched trial image or reference")
        if section is COMPAT:
            variants = [(core, prefix, label) for core, label in zip(("mesen", *core_room.CORES), names)]
        else:
            variants = [("mesen", base, "Original Japanese ROM"), ("mesen", prefix, second)]
        parts.append("<section>")
        for core, variant, label in variants:
            img = capture(root, report, variant+path, f"{label} · {title}", core)
            parts.append(f'<figure><figcaption>{label}</figcaption>{img}</figure>')
        parts.append('</section></article>')
    parts.append("</div>")
    if section is FONT:
        check(len(trial["widths"]) == 3 and trial["line_pixels"] == 144, "Wrong font metrics")
        parts.append('<div class="measurements">')
        for label, width in zip(("Prompt","Wait","Prepare"),trial["widths"]):
            check(0 < width <= 128, "Preview lettering exceeds eight blocks")
            parts.append(f'<div><b>{width} / 144 px</b>{label}<span class="track">'
                         f'<i style="width:{100*width/144:.2f}%"></i></span></div>')
        parts.append('</div><p style="margin-top:12px">Widths include the outline. '
                     'Each segment is one 16-pixel block. All three lines leave the ninth block clear.</p>')
    return "".join(parts)


def gallery(root):
    report = json.loads((root / "results.json").read_text())
    check(report["passed"] and report["rom"] == SHA256, "Expected a passing Japanese Rev 1 run")
    sections = []
    if "combined" in report:
        cores = core_room.CORES if "cores" in report["finale"] else ()
        variant = "bold" if "bold" in report else "combined"
        for build in ("combined", "bold"):
            if build not in report:
                continue
            base = "-combined-" if build == "bold" else "-"
            expected = {f"{core}-{build}-{label}": core+base+label
                        for core,label in combined.pair_keys(cores, ("FF","00","60","random"))}
            check(set(report[build]["pairs"]) == expected.keys(), "Missing combined replays")
            for key,ref in expected.items():
                case = report["cases"][key]
                check(case["rom"] == report[build]["sha256"] and case["reference"] == ref
                      and case["comparisons"] == report["cases"][ref]["comparisons"],
                      "Wrong combined cartridge or reference")
            if "saves" in report:
                verify_combined_saves(report, build)
        sections.append(COMBINED)
        if "saves" in report:
            sections.append(COMBINED_SAVES)
    if "cores" in report.get("finale", {}):
        trial = report["finale"]
        matrix = core_opening.verify_matrix(report["cases"], trial, report["cases"]["bsnes-FF"]["sram"])
        check(matrix == trial["cores"], "Missing opening core results")
        sections.extend(OPENING_CORES)
    if "finale" in report:
        sections.append(FINALE)
    if "upper" in report:
        sections.append(UPPER)
    if "name_window" in report:
        sections.append(NAMES)
    if "storm" in report:
        sections.append(STORM)
    if "first_line" in report:
        sections.append(FIRST)
    if "opening_fit" in report:
        sections.append(FIT)
    if "saves" in report:
        sections.append(SAVES)
    if "cores" in report.get("english", {}):
        seeds = {k: report["cases"]["bsnes-"+k]["sram"] for k in ("FF", "00", "60", "random")}
        matrix = core_room.verify_matrix(report["cases"], report["english"]["sha256"], seeds)
        check(report["english"]["cores"] == matrix, "Missing English core results")
        sections.append(COMPAT)
    if "english" in report:
        sections.append(CARTRIDGE)
    if "font_preview" in report:
        sections.append(FONT)
    if "room_event" in report and "mesen-wait" in report["cases"]:
        event = report["room_event"]
        check(event["id"] == "401" and event["sha256"] == room.DIGEST
              and event.get("records_reached") == event["instructions"] == 24,
              "Incomplete room reconstruction")
        sections.append(TRIAL if "relocation" in report else ROOM)
    if "rebuilt_event" in report:
        event = report["rebuilt_event"]
        check(event["id"] == "846" and event["sha256"] == opening.DIGEST
              and event["records_reached"] == event["instructions"] == 110,
              "Incomplete opening reconstruction")
        sections.append(SHIFT if "opening_relocation" in report else OPENING)
    if "mesen-tavern-julian" in report["cases"]:
        sections.append(TAVERN)
    if "mesen-business" in report["cases"]:
        sections.append(BUSINESS)
        if "mesen-business-english" in report["cases"]:
            for version in ("english", "spanish"):
                case = report["cases"].get("mesen-business-" + version, {})
                check(case.get("rom") == HASHES[version], f"Wrong {version} reference")
            sections.append(REFERENCES)
    if ("mesen-battle" not in report["cases"] and
            any(k in report for k in ("font_preview", "english", "opening_fit", "opening_relocation"))):
        sections.append(SECTIONS[1])
    else:
        sections.extend(SECTIONS)
    nav = "".join(f'<a href="#part{i}">{name}</a>' for i, (name, _) in enumerate(sections))
    parts = [HEADER, f"<nav>{nav}</nav>"]
    for i, section in enumerate(sections):
        name, images = section
        parts.append(f'<h2 id="part{i}">{name}</h2>')
        if section is COMBINED:
            intro = ("The playable build uses Bold for dialogue, Sarah’s default name and both choices. "
                     "Earlier experiments below retain their original lettering." if variant == "bold" else
                     "Both English scenes use one font. The tests compare each route with its separate build.")
            parts.append(speech_pairs(root, report, section, "combined", intro, variant=variant))
            continue
        if section is COMBINED_SAVES:
            parts.append(speech_pairs(root, report, section, "resume",
                "Snes9x captures from the three combined cartridge saves and 27 additional restarts.", "snes9x", variant))
            continue
        if section in OPENING_CORES:
            parts.append(opening_cores(root, report, images))
            continue
        if section is FINALE:
            parts.append(finale_pairs(root,report))
            continue
        if section is UPPER:
            parts.append(upper_pairs(root, report))
            continue
        if section is NAMES:
            parts.append(name_pairs(root, report))
            continue
        if section is STORM:
            parts.append(storm_pairs(root, report))
            continue
        if section is FIRST:
            parts.append(first_pairs(root, report))
            continue
        if section is FIT:
            parts.append(opening_pairs(root, report))
            continue
        if section is SAVES:
            parts.append(save_pairs(root, report))
            continue
        if section in (COMPAT, CARTRIDGE, TRIAL, FONT, SHIFT):
            parts.append(pairs(root, report, section))
            continue
        parts.append("<section>")
        for path, title, caption in images:
            img = capture(root, report, path, title)
            parts.append(f'<figure>{img}<figcaption><h3>{title}</h3>{caption}</figcaption></figure>')
        parts.append("</section>")
    return "\n".join(parts + ["</main></html>"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="run directory printed by tools.regression")
    target = WORK / "screenshots.html"
    target.write_text(gallery(parser.parse_args().run), encoding="utf-8")
    print(target)
