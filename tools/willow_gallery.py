"""Side-by-side Willow battle and camp comparisons, with all images embedded."""
from . import batch, latin, regression as r, reward_willow
from .comparison import comparison
from .remaster import check


PENDING = (("Lightning Pierce","6E6",1), ("Deadly Fumes","A16",2),
           ("Tail Swipe","A16",3), ("Ultrasonic Wave","A16",4), ("Mirage Blade","A16",8))


def width_guide(root):
    """Measure the proposed Bold lettering against the recorded calls."""
    parts=['''<h3>How much wider?</h3>
    <p>These samples use the game’s English font. Teal marks the current opening.
    Gold shows how much more room the lettering needs, including its outline.
    Mirage Blade would grow to the left to keep the right edge in place.</p>
    <style>
    .fit{display:grid;grid-template-columns:12rem minmax(0,1fr);align-items:center;
         padding:.65rem 0;border-top:1px solid var(--line)}
    .fit span{color:var(--teal);font-size:.92rem}.fit b{color:var(--gold)}
    .fit svg{width:352px;max-width:100%;height:auto}
    @media(max-width:615px){.fit{grid-template-columns:1fr;gap:.5rem}}
    </style>''']
    for label,key,index in PENDING:
        calls=(root/"boss"/("menus"+key)/"actions.tsv").read_text().splitlines()
        _,pc,_,origin,count,owner,_=calls[2*index-2].split()
        ink,width=latin.compose(label,batch.FONT)
        available=16*int(count,16)
        extra=width-available
        right=owner=="153D"
        check(pc=="C2CC78" and origin=="0105" and 0<extra<width<=88 and
              right==(label=="Mirage Blade"),"Changed attack measurement for "+label)
        start=88-width if right else 0
        offset=88-available if right else 0
        pixels="".join(f"M{x+start} {y}h1v1h-1z" for x,y in sorted(ink))
        parts.append(f'''<div class="fit"><div><strong>{label}</strong><br>
        <span>{available} px <b>+ {extra}</b> = {width} px</span></div>
        <svg viewBox="0 0 88 16" shape-rendering="crispEdges" aria-hidden="true">
        <rect x="{start}" width="{width}" height="16" fill="var(--gold)"/>
        <rect x="{offset}" width="{available}" height="16" fill="var(--teal)"/>
        <path d="{pixels}" fill="#0e1d25"/></svg></div>''')
    return "".join(parts)


def gallery(root,result):
    page,compare=comparison(root,"Willow","Maple",(
        ("turns","Boss turns"),("victory","Victory"),("camp","War camp"),
        ("digits","Currency"),("timing","Frame timing"),("next","Remaining attacks"),("checks","Results")),switchable=True)
    page.append('''<style>
    .score{display:flex;flex-wrap:wrap;gap:1rem 2.7rem;padding:1rem 0}
    .score div{display:grid;color:var(--teal);font-size:.98rem}
    .score strong{font:700 2.25rem/1.2 Georgia,serif;color:var(--gold)}
    #turns{padding-top:.8rem}figcaption{font-weight:600}a:hover{color:white}
    </style>
    <p>Watch the top left for the attack and the bottom left for the enemy.
    Select a scene, then choose <b>After</b> to inspect the English screen at a larger size.
    Both battles use the same prepared solo Katarina on each cartridge.</p>''')

    def boss(label,key,shot):
        path="menus"+key+"/"+shot
        return label,"boss/control/"+path,"boss/"+path

    compare("turns","The enemy’s turn",
            "Both bosses now have English names when they act. Three attacks fit their original frames. "
            "Gaze and Spit Venom appear in the rooftop fight. Windup appears in both battles.",
            "Choose an attack or actor",[
                boss("Naga · Spit Venom","A16","action-7"),boss("Gwayne · Windup","6E6","action-2"),
                boss("Naga · Gaze","A16","action-1"),boss("Naga · Windup","A16","action-5"),
                boss("Gwayne · actor","6E6","enemy-3")],captions=("Maple","Willow"))
    compare("victory","What Katarina earned",
            "The short bubble announces a WP increase. The SFC command panel calls these points WP. "
            "The next window shows Dragon Scale after Gwayne and the actual award of 76 aurums after the Naga.",
            "Choose a victory message",[
                boss("Dragon Scale","6E6","reward"),boss("76 aurums","A16","reward"),
                boss("Gwayne · WP","6E6","gain"),boss("Naga · WP","A16","gain")],
            captions=("Maple","Willow"))
    compare("camp","Mikhail defends Count Leonid",
            "Mikhail’s question now stays above Monika’s reply. The game reads Count, Leonid and Monika "
            "as it draws the window. We kept the two original pauses and shortened the Steam dialogue "
            "to fit them. These captures use only controller input from power-on.",
            "Follow the exchange",[(label,"camp/"+hero+"-base/"+shot,"camp/"+hero+"/"+shot)
                for hero,shot,label in (("mikhail","brother","Both windows"),("mikhail","leonid","First pause"),
                    ("mikhail","agree","Second pause"),("julian","brother","Julian"),
                    ("khalid","brother","Khalid"),("julian-late","brother","Julian delayed"))])
    page.append('<p><a href="camp-willow-review.html">More camp scenes, including two edited names</a></p>')
    compare("digits","Does the amount still fit?",
            "Only 76 came from this battle. To test the other widths we reloaded a checkpoint and changed "
            "the digits sent to the display. The original number renderer draws them in every case. "
            "The suffix always uses the plural form.",
            "Choose a test amount",[(f"{amount:,}","amounts/control/"+str(amount)+"/reward",
                                     "amounts/trial/"+str(amount)+"/reward")
                                    for amount in reward_willow.AMOUNTS],captions=("Maple","Willow"))
    video=result["video"]
    page.append("""<article id="timing"><h2>When do the names appear?</h2>
    <p>On Gwayne’s second turn, Willow starts preparing Windup one frame later and finishes on the
    same frame. We checked all 64 KiB of video memory for 55 consecutive frames. Both builds load and
    clear the same two panels together on this timeline.</p>
    <style>
    .frames{display:grid;grid-template-columns:7em 1fr;align-items:center;gap:.4em .7em}
    .frames strong{grid-column:1/-1;margin-top:.7rem;color:var(--gold)}
    .frames .ticks{display:flex;justify-content:space-between;color:var(--teal);font-size:.88em}
    .track{display:grid;grid-template-columns:repeat(55,1fr);background:#1b313c;height:1em}
    .track span{background:var(--teal)}.track .willow{background:var(--gold)}
    </style><div class="frames"><span>Frame</span><div class="ticks">
    <span>9456</span><span>9483</span><span>9510</span></div>""")
    for key in ("windup","gwayne"):
        first,last=video[key]
        page.append(f'<strong>{key.title()} · frames {first}–{last}</strong>')
        for name in ("Maple","Willow"):
            page.append(f'<span>{name}</span><div class="track" aria-hidden="true"><span '
                        f'class="{name.lower()}" style="grid-column:{first-9455}/span {last-first+1}"></span></div>')
    page.append(f'</div><p>Across all three Gwayne turns, the checks cover '
                f'{video["frames"]+video["other_turns"]} pairs of complete video memory snapshots. '
                'The first and third name uploads also match, at frames 8721 and 9903.</p></article>')
    compare("next","Five attacks still in Japanese",
            "Each proposed English name is wider than the current frame. The labels below identify the "
            "attacks for review. Mirage Blade is Katarina’s action at the top right.",
            "Choose a remaining label",[boss(text,key,f"action-{i}") for text,key,i in PENDING],
            captions=("Maple","Willow"))
    if (r.WORK/"willow-widths.html").is_file():
        page.append('<p><a href="willow-widths.html">See the five proposed panels in Mesen</a> '
                    '· This separate experiment uses temporary display changes.</p>')
    page.append(width_guide(root))
    v=result["victories"]
    total=sum(b["samples"] for b in v.values())
    m,e=result["matrix"],result["expanded"]
    page.append(f'''<article id="checks"><h2>Replay results</h2><div class="score">
    <div><strong>{total}</strong>battle action and HP records</div>
    <div><strong>{m["routes"]}</strong>event routes</div>
    <div><strong>{m["markers"]:,}</strong>dialogue markers</div>
    <div><strong>{result["passages"]}</strong>passages beyond the pilot</div></div>
    <p>The two fights match the original Japanese game and Maple across all {total} action and HP records.
    The tests also check the ten attacking enemy panels, victory windows and the following dialogue.</p>
    <p>Willow stays at 4 MiB. A separate 8 MiB experiment moved {e["events"]} events and checked
    {e["markers"]} dialogue markers using a direct lookup for all {e["selector"]["lookups"]:,} event numbers.</p>
    <p>This is a partial translation. Other battle formations, business screens and physical hardware need more testing.</p>
    </article><footer><nav><a href="maple-preview.html">Maple preview</a>
    <a href="maple-names.html">Name comparisons</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"willow-preview.html").write_text("\n".join(page)+"\n")
