"""Effort estimate for the private project. Percentages are planning judgments."""
from typing import NamedTuple
from .remaster import check

AREAS=(
    ('Tools, font and cartridge',15,90,
     'Japanese events rebuild byte for byte. The Bold font, live names, paging and expanded storage work in play.',
     'Finish the remaining layout cases and validate the expanded cartridge on more hardware routes.'),
    ('Story and quests',40,10,
     'All eight openings have recordings. Work extends into Loanne, Castle Leonid, Myules and Pidona.',
     'Most later towns, optional quests, alternate branches and endings still need matching, insertion and testing.'),
    ('Menus and descriptions',15,70,
     'English labels cover <a href="../inventory-reviewed.html">255 inventory items</a>, 176 skills and 42 spells. We have checked <a href="../elm-tests/help/index.html">145 help descriptions</a>.',
     'Finish remaining item descriptions, shared prompts and high-resolution layouts.'),
    ('Battles and army commands',10,55,
     'Miss, Stun and other graphics are in English. We have <a href="campaign/spells/index.html">42 spell checks</a> and 45 army commands.',
     'Check more party positions, enemy actions, rewards, strategy notices and later battles.'),
    ('Business, other minigames and graphics',10,15,
     'We traced the first <a href="../../docs/business.md">business negotiation</a>, its company name and amounts.',
     'Insert and test the business interface, bids, remaining graphics, tutorials and credits.'),
    ('Full-game testing and editing',10,25,
     'Automated comparisons cover inputs, graphics, saves and many branches. You confirmed a cold save reload on FXPak Pro with Rowan.',
     'Finish complete playthroughs, <a href="../../docs/editorial.md">editing</a>, missing-text checks and hardware verification on the final build.'),
)


# Preserve the published Rosemary and Chervil snapshots.
CHERIMOYA=(
    AREAS[0],
    ('Story and quests',40,22,
     'The two ship routes now reach the reunion. Loanne, Pidona, Yarmouth, Ryblov, Zweig and Wilmington have playable English scenes.',
     AREAS[1][-1]),
    AREAS[2],
    ('Battles and army commands',10,62,
     'The 42 spell checks and 45 army commands now sit alongside additional targets, attack announcements and sword commands.',
     AREAS[3][-1]),
    ('Business, other minigames and graphics',10,20,
     'The first <a href="../cherimoya/00475eb3/trade/index.html">business screen</a> has three English choices, a live prompt and fourteen company settings. Loanne has government menus and workshop notices.',
     'Finish the accounts, company setup, bids and later negotiations, remaining graphics, tutorials and credits.'),
    ('Full-game testing and editing',10,30,
     'The regression archive includes save reloads, palace routes and Thomas’s journey. Full routes are deferred to Phase 7. Rowan passed a cold save reload on FXPak Pro.',
     AREAS[5][-1]),
)


CYCLAMEN=(
    (AREAS[0][0],15,100,
     'The <a href="../phase1/index.html">cartridge audit</a> verifies the shared Bold font, storage map, build and patch tools.',
     'Repeat compatibility checks on the final cartridge in Phase 7.'),
    CHERIMOYA[1],
    (AREAS[2][0],15,100,
     'The <a href="../cyclamen/index.html">field menu inventory</a> includes 255 items, 180 skills, 42 spells, 145 skill descriptions, 36 objectives and 21 formation choices.',
     'Review wording and unexpected variants during final playthroughs. Battle and minigame interfaces have separate budgets.'),
    *CHERIMOYA[3:],
)


GLADIOLUS=(
    *CYCLAMEN[:3],
    ('Battles and army commands',10,80,
     'Shared battle code now covers enemy names, move titles, command lists, speech, rewards, growth and event dialogue. Earlier work covers 45 army orders and common status graphics.',
     'All 153 army messages have English. Battle Prep includes both lists and help. Finish the remaining battle inventory. Verify the combined build.'),
    *CYCLAMEN[4:],
)


POLYANTHUS=(
    *GLADIOLUS[:3],
    ('Battles and army commands',10,100,
     'The <a href="../polyanthus/index.html">Phase 3 review</a> accounts for 70 battle slots, 153 army messages with words, Battle Prep and Commander Mode.',
     'Confirm natural appearances and review numbered placeholders during Phase 7.'),
    (AREAS[4][0],10,20,
     'The <a href="../ageratum/index.html">first business build</a> includes all 203 company names, 26 trading towns, the acquisition menu and the first funding screen.',
     '<a href="../impatiens/index.html">Grouped amounts and first bids</a> work. Complete later bids, accounts, company setup, other minigames, graphics, tutorials and credits. Reassess at the next inventory milestone.'),
    GLADIOLUS[5],
)


STARFLOWER=(
    *POLYANTHUS[:4],
    (AREAS[4][0],10,65,
     'The <a href="../ageratum/index.html">company list</a>, <a href="../impatiens/index.html">amounts</a> and <a href="../calathea/index.html">information screens</a> cover the first three funding paths and the main business lists. <a href="../asphodel/index.html">Asphodel</a> adds 68 negotiation patterns and extends the property list to 255 names. <a href="../wisteria/index.html">Wisteria</a> covers the results screen, acquisitions, partner changes and 20 news notices. <a href="../mimosa/index.html">Mimosa</a> finishes company setup, defense and the directory review. <a href="../oxalis/index.html">Oxalis</a> adds the four automatic Morastrum panels. <a href="../hollyhock/index.html">Hollyhock</a> covers 16 tournament teams and the formation label. <a href="../edelweiss/index.html">Edelweiss</a> translates 52 map destinations and repairs the eastern map. <a href="../snowdrop/index.html">Snowdrop</a> translates all 18 original staff cards. <a href="../meadowsweet/index.html">Meadowsweet</a> covers the training choices, guide and three army drills. <a href="../starflower/index.html">Starflower</a> adds Anna’s lessons and four spell diagrams.',
     'Inventory remaining minigames, graphics and tutorials. Verify exceptional business cases in the final playthroughs.'),
    POLYANTHUS[5],
)


PHASE4=(
    *STARFLOWER[:4],
    (*STARFLOWER[4][:2],100,STARFLOWER[4][3]+
     ' The <a href="../phase4/index.html">combined review</a> verified the twelve updates together.',
     'Review the 19 provisional business labels and natural triggers in Phase 7. Quest conversations remain in Phase 5.'),
    STARFLOWER[5],
)


BELLFLOWER=(
    PHASE4[0],
    (AREAS[1][0],40,23,PHASE4[1][3]+' <a href="../bellflower/index.html">Bellflower</a> covers 86 short conversations and branch replies.',AREAS[1][-1]),
    *PHASE4[2:],
)


CATMINT=(
    PHASE4[0],
    (AREAS[1][0],40,25,BELLFLOWER[1][3]+' <a href="../catmint/index.html">Catmint</a> adds 67 choices and 78 other passages across 73 scripts.',AREAS[1][-1]),
    *PHASE4[2:],
)


FEVERFEW=(
    PHASE4[0],
    (AREAS[1][0],40,26,CATMINT[1][3]+' <a href="../feverfew/index.html">Feverfew</a> adds the hunt, Vanguard controls, treasure hints and two versions of the red coral exchange.',AREAS[1][-1]),
    *PHASE4[2:],
)


LUNARIA=(
    FEVERFEW[0],
    (AREAS[1][0],40,27,FEVERFEW[1][3]+' <a href="../lunaria/index.html">Lunaria</a> adds recruitment choices, palace prompts, trial directions and the account of the Abyss Gates.',AREAS[1][-1]),
    *FEVERFEW[2:],
)


VERVAIN=(
    LUNARIA[0],
    (AREAS[1][0],40,28,LUNARIA[1][3]+' <a href="../vervain/index.html">Vervain</a> adds the butterfly routes, the Zelnam council, Huang and party replies before the final battle.',AREAS[1][-1]),
    *LUNARIA[2:],
)


SAMPHIRE=(
    VERVAIN[0],
    (AREAS[1][0],40,29,VERVAIN[1][3]+' <a href="../samphire/index.html">Samphire</a> adds all eight voices for the Vanguard negotiation and Harman’s dolphin clue.',AREAS[1][-1]),
    *VERVAIN[2:],
)
SEAFOAM=(
    SAMPHIRE[0],
    (AREAS[1][0],40,29,SAMPHIRE[1][3]+' <a href="../seafoam/index.html">Seafoam</a> covers the night scene, the stolen dolphin and the failed launch.',AREAS[1][-1]),
    *SAMPHIRE[2:],
)
SEAGRASS=(
    SEAFOAM[0],
    (AREAS[1][0],40,30,SEAFOAM[1][3]+' <a href="../seagrass/index.html">Seagrass</a> covers the successful launch and the four Abyss Gate entrances.',AREAS[1][-1]),
    *SEAFOAM[2:],
)
BEGONIA=(
    SEAGRASS[0],
    (AREAS[1][0],40,31,SEAGRASS[1][3]+' <a href="../begonia/index.html">Begonia</a> adds Yarmouth, the bandit, the temple, the circus and the snowman.',AREAS[1][-1]),
    *SEAGRASS[2:],
)
MULLEIN=(
    BEGONIA[0],
    (AREAS[1][0],40,32,BEGONIA[1][3]+' <a href="../mullein/index.html">Mullein</a> adds the rival mages, Vanguard requests and shield dispute in Moses.',AREAS[1][-1]),
    *BEGONIA[2:],
)
ELDER=(
    MULLEIN[0],
    (AREAS[1][0],40,33,MULLEIN[1][3]+' <a href="../elder/index.html">Elder</a> covers the Professor and both Moses gates.',AREAS[1][-1]),
    *MULLEIN[2:],
)
HAREBELL=(
    ELDER[0],
    (AREAS[1][0],40,34,ELDER[1][3]+' <a href="../harebell/index.html">Harebell</a> adds the Minstrel’s stories, five recent verses and the list of relics.',AREAS[1][-1]),
    *ELDER[2:],
)
GOLDENROD=(
    HAREBELL[0],
    (*HAREBELL[1][:3],HAREBELL[1][3]+' <a href="../goldenrod/index.html">Goldenrod</a> adds both mercenary offers, the dolphin clue and banking.',AREAS[1][-1]),
    *HAREBELL[2:],
)
JACARANDA=(
    GOLDENROD[0],
    (*GOLDENROD[1][:2],35,GOLDENROD[1][3]+' <a href="../jacaranda/index.html">Jacaranda</a> covers Gwayne and the Young Boy.',AREAS[1][-1]),
    *GOLDENROD[2:],
)
PEACH=(
    JACARANDA[0],
    (*JACARANDA[1][:2],36,JACARANDA[1][3]+' <a href="../peach/index.html">Peach</a> adds the eastern encounters and both Rashkuta awakenings.',AREAS[1][-1]),
    *JACARANDA[2:],
)
BRAMBLE=(
    PEACH[0],
    (*PEACH[1][:3],PEACH[1][3]+' <a href="../bramble/index.html">Bramble</a> adds the rooftop and eastern gate roster.',AREAS[1][-1]),
    *PEACH[2:],
)
# Keep the implementation counts and the effort sample on one line of history.
# Elapsed seconds start at the original Starflower IPS timestamp.
class StoryBuild(NamedTuple):
    name:str
    module:str
    totals:tuple
    counters:tuple
    elapsed:int
    choices:int
    story_percent:int
    summary:str


STORY_BUILDS=(
    StoryBuild('Thistle','abyss',(2509,1017),(65_113_924,165_394),13631,0,36,
               'The reunion in the Abyss, including the solo and group replies and Sarah’s separate route.'),
    StoryBuild('Snowberry','epilogue',(2583,1030),(65_216_823,166_211),14448,0,37,
               'All eight protagonist epilogues and the final stage recital, with 18 assisted comparisons by route.'),
    StoryBuild('Honeydew','fourth',(2607,1040),(65_321_249,166_843),15080,0,37,
               'The fourth Abyss Gate, including both departures, four forms of address and two inventory checks.'),
    StoryBuild('Wintergreen','johannes',(2620,1044),(65_396_573,167_360),15597,0,37,
               'Johannes explains the fifth gate to all eight leaders. Anna answers personal questions and forecasts the Aurora.'),
    StoryBuild('Locust','noor',(2648,1045),(65_459_592,167_812),16046,0,38,
               'Khalid’s opening memory and the City of Kings rumor, including four manual closing pages for Fatima.'),
    StoryBuild('Hickory','kyrdlund',(2682,1053),(65_569_833,168_448),16685,0,38,
               'The mayor’s betrayal in Kyrdlund, the rats and Nina’s rescue with all four combinations of meeting Nina and Paul.'),
    StoryBuild('Mulberry','nina',(2700,1056),(65_666_181,169_012),17249,0,38,
               'Kyrdlund after the rat battle, Nina’s question about Paul, the farewell and the cave entrance.'),
    StoryBuild('Walnut','paul',(2715,1062),(65_727_726,169_440),17677,0,39,
               'The bandit hideout, Paul’s two rescue scenes, the secret about Nina, the alarm and the farewell.'),
    StoryBuild('Oak','betrothal',(2766,1074),(65_819_618,170_115),18352,6,40,
               'The Duke’s visit, Monika’s wedding and escape, the shared thanks to Julian and the palace invitations.'),
    StoryBuild('Pecan','court',(2777,1083),(65_919_111,170_647),18884,0,40,
               'Monika’s return, the palace guard, advice in Myules, Castle Leonid, Nora’s departure and the sealed door.'),
    StoryBuild('Acorn','ruins',(2802,1092),(65_996_588,171_143),19380,10,40,
               'The shipwreck reunion, Sarah and Ellen, Pidona ruins, the hunter’s full party reply and both inn menus.'),
    StoryBuild('Marula','wonders',(2822,1102),(66_062_731,171_607),19844,4,41,
               'The Show of Wonders poster, admission and audience, the cave exit, Dolphin Figurine and mountain camp.'),
    StoryBuild('Guava','ake',(2834,1109),(66_168_616,172_139),20376,2,41,
               'The Root of Life trade in Ake, Tatyana’s eight aliases, recruitment and both Ryblov exits.'),
    StoryBuild('Papaya','maximus',(2859,1117),(66_308_208,173_010),21247,2,42,
               'Tiberius and Maximus, the tower switches, companion callouts, retreat and the five relics.'),
    StoryBuild('Lychee','campaign',(2887,1137),(66_491_513,173_866),22102,3,42,
               'Nine campaign reports, the outpost commander, the treaty and Fullbright’s payments.'),
    StoryBuild('Kiwi','scrolls',(2917,1149),(66_607_400,174_469),22703,4,43,
               'The fusion scrolls, Sarah and Ellen, the Faros house, Muse and Charl, two rest menus and merchant rewards.'),
    StoryBuild('Apricot','apricot',(2944,1149),(66_767_426,175_348),23563,0,44,
               'Katarina and the impostor, the talking snowmen, Gwayne’s challenge and the Holy Grail. All four events already had some English.'),
    StoryBuild('Plum','plum',(2978,1173),(66_943_258,176_420),24657,2,45,
               'The Vanguard ambush, the retreat, Nora’s assignments, both equipment lists and the crafting dialogue.'),
    StoryBuild('Fig','hoard',(2986,1184),(67_095_307,177_196),25433,0,45,
               'Shared chest replies, full bags, money and locked doors. Eight new records cover part of the 64 variants across 11 scripts.'),
    StoryBuild('Citron','citron_scene',(3002,1200),(67_259_025,178_096),26333,0,46,
               'The Kyrdlund introduction and six random exits, hunters’ welcome and fourteen final stats.'),
    StoryBuild('Persimmon','persimmon_scene',(3004,1202),(67_483_366,179_320),27557,0,46,
               'Godwin’s optional report fits a single window. Both palace interviews summon Julian in English.'),
    StoryBuild('Medlar','medlar_scene',(3006,1202),(67_648_294,180_181),28417,0,46,
               'The field scan found Leonid’s answer about the Grail and Monika’s cry in two events that already contained English.'),
    StoryBuild('Damson','damson_pub',(3006,1217),(67_816_198,181_193),29430,0,80,
               'Fifteen more pub scripts use the two existing English replies. The estimate changed after checking numbered slots against the actor list.'),
    StoryBuild('Blackberry','blackberry',(3022,1220),(68_390_418,184_735),34575,3,100,
               'Zweig registration, tournament prizes and Muse’s dream complete the known story inventory. The diagnostic menu uses separate SFC-only labels.'),
)
LATEST=(BRAMBLE[0],
        (*BRAMBLE[1][:2],STORY_BUILDS[-1].story_percent,
         BRAMBLE[1][3]+f' <a href="../{STORY_BUILDS[-1].name.lower()}/index.html">{STORY_BUILDS[-1].name}</a> · '+STORY_BUILDS[-1].summary,
         'In Phase 7, play through the eight routes and check for unexpected branches, imported names and remaining Japanese text.'),
        *BRAMBLE[2:])
OVERALL=sum(weight*done for _,weight,done,_,_ in LATEST)/100


def pivot(milestones):
    """Retain the first eight builds as a cross-check on the cumulative trend."""
    positions={m.name:i for i,m in enumerate(milestones)}
    def delta(a,b):
        i,j=positions[a],positions[b]
        start,end=(milestones[k].coverage.totals() for k in (i,j))
        return j-i,end[0]-start[0],end[1]-start[1]
    earlier,added,scripts=delta('Periwinkle','Chamomile')
    later,records,events=delta('Chamomile','Gladiolus')
    check((earlier,added,scripts,later,records,events)==(16,252,111,8,0,0),'Changed pivot ledger')
    # Cumulative goal counters at the pause, through Phase 1, menus and Gladiolus.
    start=(57_533_561,118_824)
    tools=(57_586_800,119_139)
    menus=(58_018_936,122_232)
    end=(58_878_072,127_372)
    commander=(59_042_290,128_484)
    formations=(59_182_920,129_359)
    matchup=(59_345_444,130_761)
    notices=(59_476_804,131_691)
    fixed=(59_603_953,133_003)
    timed=(59_699_103,133_948)
    calls=(60_064_599,135_078)
    awards=(60_164_363,135_900)
    siege=(60_240_981,136_701)
    unit=(60_332_116,137_315)
    gate=(60_430_761,138_163)
    losses=(60_499_442,138_716)
    totals=(60_656_295,140_132)
    prep=(60_814_818,141_083)
    battles=(60_965_288,141_804)
    companies=(61_150_915,142_960)
    amounts=(61_303_027,143_787)
    panels=(61_633_901,144_990)
    actions=(61_780_283,145_805)
    results=(61_887_294,146_516)
    setup=(62_050_562,147_404)
    opening=(62_157_722,148_059)
    bracket=(62_312_243,148_944)
    destinations=(62_440_560,149_739)
    credits=(62_523_285,150_279)
    army_help=(62_680_310,151_009)
    current=(62_797_936,151_763)
    review=(62_915_184,152_284)
    story=(63_041_045,152_978)
    # Goal counters and elapsed seconds since Starflower, recorded at staging.
    batches=[('Bellflower',story,1214,0),('Catmint',(63_195_923,153_862),2100,67),
             ('Feverfew',(63_314_813,154_589),2827,52),('Lunaria',(63_474_855,155_563),3798,51),
             ('Vervain',(63_614_916,156_344),4581,10),('Samphire',(63_728_984,157_134),5371,8),
             ('Seafoam',(63_834_251,157_738),5976,0),('Seagrass',(63_919_919,158_340),6577,8),
             ('Begonia',(64_019_775,159_051),7288,17),
             ('Mullein',(64_185_105,159_996),8233,10),
             ('Elder',(64_283_348,160_715),8952,2),
             ('Harebell',(64_587_440,162_318),10550,2),
             ('Goldenrod',(64_730_514,163_064),11301,6),
             ('Jacaranda',(64_805_358,163_516),11752,2),
             ('Peach',(64_886_923,164_019),12254,0),
             ('Bramble',(65_035_932,164_869),13104,0)]
    batches.extend((b.name,b.counters,b.elapsed,b.choices) for b in STORY_BUILDS)
    latest_name,latest,now_span,_=batches[-1]
    options=sum(b[3] for b in batches)
    phase_tokens,phase_seconds=(b-a for a,b in zip(review,latest))
    all_tokens,all_seconds=(b-a for a,b in zip(start,latest))
    hourly=all_tokens*3600/all_seconds
    # Freeze the original IPS staging times. Rebuilding a patch changes its mtime.
    # Toronto, Dec 26. 01:47:03–07:14:25 and 16:37:03–20:15:27.
    old_span=5*3600+27*60+22
    _,past,past_scripts=delta('Jonquil','Chamomile')
    _,active,active_scripts=delta('Starflower',latest_name)
    latest_totals=STORY_BUILDS[-1].totals
    check((past,past_scripts,active,active_scripts)==(515,217,latest_totals[0]-1455,latest_totals[1]-566),'Changed story comparison')
    ratio=active*old_span/(past*now_span)
    # Use the same filter even where no separate choice inventory was recorded.
    from .field_progress import longer_records
    def gained(a,b):
        first,last=(milestones[positions[k]].coverage.records for k in (a,b))
        check(first <= last,'Missing records in pace comparison')
        return last-first
    earlier_ids=gained('Jonquil','Chamomile')
    story_ids=gained('Starflower',latest_name)
    anchor,_,offset,_=batches[-4]
    recent_ids=gained(anchor,latest_name)
    # Use complete builds only. Never infer when individual records were added.
    hour_start,hour_counters,hour_offset,_=min(batches[:-1],key=lambda b:abs(now_span-b[2]-3600))
    hour_span=now_span-hour_offset
    hour_ids=gained(hour_start,latest_name)
    hour_tokens=latest[0]-hour_counters[0]
    check(hour_span>0 and 0<hour_tokens<phase_tokens,'Invalid recent build window')
    longer=longer_records(earlier_ids | story_ids)
    def pace_row(label,ids,span):
        count=len(ids & longer)
        return (f'<tr><th>{label}</th><td>{duration(span)}</td><td>{len(ids)}</td>'
                f'<td>{len(ids)*3600/span:.0f}</td><td>{count}</td><td>{count*3600/span:.0f}</td></tr>')
    recent_span=now_span-offset
    story_tokens,story_seconds=(b-a for a,b in zip(review,story))
    count,accepted,added_scripts=delta('Starflower','Bellflower')
    check((count,accepted,added_scripts)==(1,86,86),'Changed Bellflower ledger')
    builds,fields,events=delta('Chamomile','Starflower')
    check((builds,fields,events)==(35,37,16),'Changed Starflower ledger')
    check(delta('Chamomile','Gazania')==(10,0,0),'Changed Gazania ledger')
    tokens,seconds=(b-a for a,b in zip(start,review))
    staged_tokens=current[0]-start[0]
    staged_time=current[1]-start[1]
    old=start[0]*3600/start[1]
    first=(end[0]-start[0])*3600/(end[1]-start[1])
    new=tokens*3600/seconds
    recent=(current[0]-end[0])*3600/(current[1]-end[1])
    def duration(value):
        return f'{value//3600}h {value//60%60:02d}m {value%60:02d}s'
    def row(label,a,b):
        return f'<tr><th>{label}</th><td>{duration(b[1]-a[1])}</td><td>{b[0]-a[0]:,}</td></tr>'
    history=''
    last,prior='Starflower',review
    for name,counters,span,choices in batches:
        n,records,_=delta(last,name)
        check(n==1,'Missing story milestone')
        dt,ds=(b-a for a,b in zip(prior,counters))
        history+=(f'<tr><th><a href="../{name.lower()}/index.html">{name}</a></th>'
                  f'<td>{records}</td><td>{choices}</td><td>{duration(ds)}</td><td>{dt:,}</td>'
                  f'<td>{records*1e6/dt:.0f}</td></tr>')
        last,prior=name,counters
    trend=''
    for name,(count,elapsed) in [('Gazania',formations),('Cleome',notices),('Cowslip',fixed),('Bergenia',timed),('Scilla',calls),('Myrtle',awards),('Lantana',siege),('Amaryllis',unit),('Lobularia',gate),('Caladium',losses),('Heliotrope',totals),('Forsythia',prep),('Polyanthus',battles),('Ageratum',companies),('Impatiens',amounts),('Calathea',panels),('Asphodel',actions),('Wisteria',results),('Mimosa',setup),('Oxalis',opening),('Hollyhock',bracket),('Edelweiss',destinations),('Snowdrop',credits),('Meadowsweet',army_help),('Starflower',current),('Phase 4 review',review)]:
        rate=(count-start[0])*3600/(elapsed-start[1])
        trend+=(f'<tr><th>Resume through {name}</th><td>{duration(elapsed-start[1])}</td><td>{rate:,.0f}</td>'
                f'<td><meter max="100" value="{100*rate/old:.1f}">{rate/old:.0%}</meter></td></tr>')
    return f"""<h2 id="pace">What changed after Chamomile?</h2>
<aside><b>44% → {OVERALL:.0f}% overall · {len(milestones)-1-positions['Chamomile']} builds since the pivot</b>
<p>The known implementation inventories for Phases 1–5 are complete. The owner approved the Phase 7A automated audit after the discussion. The overall figure weights each area by its expected share of the work. It includes 30% credit for testing and editing already done. Final playthroughs and the editing pass are still ahead.</p>
<p><b>Why the estimate changed at Damson.</b> We revised story implementation from 46% to 80% after checking the <a href="#inventory">original script inventory</a>.
The change reflects a smaller apparent backlog. Damson itself extended two existing translations to fifteen additional scripts.
At Damson, 1,188 of 1,198 scripts outside the helper and numbered groups had at least one translated entry. Blackberry adds three. Six more are handled by their callers and one invitation is unreachable through its original caller. The <a href="../../docs/blackberry.md">combined review</a> closes the remaining implementation estimate, adding eight percentage points.
The final playthroughs and editing are counted separately.</p>
<p>Since Chamomile, {all_tokens:,} goal tokens covered {duration(all_seconds)}. The average fell from <b>{old:,.0f} to {hourly:,.0f} tokens per active hour</b> ({1-hourly/old:.1%} lower). A million tokens covered about {60e6/old:.0f} minutes before and {60e6/hourly:.0f} minutes after. The goal counter includes context and earlier parallel work. It cannot predict a subscription limit.</p></aside>
<h3>Field dialogue · {ratio:.1f}× the earlier pace across Phase 5</h3>
<p>On passages of ten or more English words the rate went from <b>{len(earlier_ids & longer)*3600/old_span:.0f} to {len(story_ids & longer)*3600/now_span:.0f} per hour</b>.
The <a href="#recent">recent comparison</a> uses the same cutoff. Script counts track the first English passage in each event. Filling in missing passages earns record credit even when the script count stays flat. <a href="../apricot/index.html#scenes">Apricot</a> added 27 records this way across four events.</p>
<article><table><thead><tr><th>Patch interval</th><th>Elapsed time</th><th>New Steam records</th><th>Additional scripts</th><th>Records per hour</th></tr></thead>
<tbody><tr><th>Jonquil to Chamomile</th><td>{duration(old_span)}</td><td>{past}</td><td>{past_scripts}</td><td>{past*3600/old_span:.0f}</td></tr>
<tr><th>Starflower to <a href="../{latest_name.lower()}/index.html">{latest_name}</a></th><td>{duration(now_span)}</td><td>{active}</td><td>{active_scripts}</td><td>{active*3600/now_span:.0f}</td></tr></tbody></table></article>
<p>Both intervals use elapsed time between private IPS files. The second interval includes the Phase 4 review and the wait for the final two decisions. The active-time and token figures stop at the last recorded goal counters before approval. They exclude the final export and report. Each Steam record counts once. The latest sample includes {options} short menu choices. Excluding those from the new sample alone leaves {active-options} records, or {(active-options)*3600/now_span:.0f} per hour. The older sample mixes story work with other tasks. Samphire’s 108 English versions count as 37 records because many speakers share an ID. Short conversations cannot predict the pace for complex quests.</p>
<p>The Harebell interval includes time spent checking the separate Zweig tournament trial and adding 89,712 usable bytes for longer stories. Its 35 records cover 11 scripts. The tournament entries count once at Blackberry.</p>
<p>Elder adds 111 records. Of these, 63 are fragments in the Professor’s dance. Counting the whole performance as one passage and keeping the menu choices yields {(active-62)*3600/now_span:.0f} records per elapsed hour for Phase 5. The nine additional scripts exclude two that already contained one English line each.</p>
<p>For a stricter comparison, remove all {options} recorded choices from Phase 5 and count the dance as one. That leaves {active-options-62} additions in {duration(now_span)}, or <b>{(active-options-62)*3600/now_span:.0f} per hour</b>. This is {(active-options-62)*old_span/(past*now_span):.1f}× the earlier rate even with all the older short entries included.</p>
<h3 id="recent">How fast are the latest three builds?</h3>
<p>The Lychee interval includes opening eight more banks for longer dialogue and checking the shared reader. That work added 147,128 usable bytes before placing the new scripts. The <a href="../lychee/index.html">campaign and merchant scenes</a> added 28 records. We count the time spent on storage in the rates below.</p>
<p>In the last <b>{duration(hour_span)}</b> we added {len(hour_ids)} distinct records across {delta(hour_start,latest_name)[2]} additional scripts.
That works out to <b>{len(hour_ids)*3600/hour_span:.0f} records per hour</b> and {len(hour_ids)*1e6/hour_tokens:.0f} per million goal tokens.
Earlier in Phase 5 we added {len(story_ids-hour_ids)*3600/hour_offset:.0f} per hour and {len(story_ids-hour_ids)*1e6/(phase_tokens-hour_tokens):.0f} per million.
This comparison starts at the build closest to one hour before {latest_name}.</p>
<p>The last three builds averaged <b>{len(recent_ids)*3600/recent_span:.0f} records per hour</b>, or {len(recent_ids)*old_span/(past*recent_span):.1%} of the earlier rate.
They added {len(recent_ids)} distinct records and reached {delta(anchor,latest_name)[2]} more scripts.
For example, <a href="../damson/index.html#scenes">Damson’s fifteen pub branches</a> reused two existing translations, so they added zero to the distinct record count. Each build is included in the Phase 5 total.</p>
<article><table><thead><tr><th>Patch interval</th><th>Elapsed time</th><th>All records</th><th>All per hour</th><th>10+ words</th><th>10+ per hour</th></tr></thead><tbody>
{pace_row('Jonquil to Chamomile',earlier_ids,old_span)}
{pace_row('Starflower to '+latest_name,story_ids,now_span)}
{pace_row(hour_start+' to '+latest_name,hour_ids,hour_span)}
{pace_row(anchor+' to '+latest_name,recent_ids,recent_span)}
</tbody></table></article>
<p>To check the effect of short replies, the last two columns apply the same cutoff to each interval. We count a Steam record once if it contains at least ten English words across its variants. We omit control codes, name placeholders and numbers. A longer source record can still be easy to implement, and a short line can require precise timing.</p>
<details><summary>Phase 5 only · {active*3600/phase_seconds:.0f} records per active hour and {active*1e6/phase_tokens:.0f} per million goal tokens</summary>
<p>Starting after the Phase 4 review gives {duration(phase_seconds)} and {phase_tokens:,} goal tokens. We have no dedicated pre-pivot token count for field dialogue.</p>
<article><table><thead><tr><th>Build</th><th>Records</th><th>Of which choices</th><th>Active time</th><th>Goal tokens</th><th>Records per million</th></tr></thead><tbody>{history}</tbody></table></article>
<p>Through Catmint, the first two builds averaged 527 records per active hour and 823 per million tokens, with 4.2× the earlier pace by patch time. From the pivot through Catmint the overall rate was 581,783 tokens per active hour. Through Feverfew, the first three builds averaged 550 records per active hour and 881 per million tokens.</p>
<aside><b>First Phase 5 batch · <a href="../bellflower/index.html">Bellflower</a></b>
<p>{accepted} Steam records across {added_scripts} scripts in {duration(story_seconds)}, using {story_tokens:,} goal tokens.
That works out to <b>{accepted*3600/story_seconds:.0f} records per active hour</b> and <b>{accepted*1e6/story_tokens:.0f} per million tokens</b>. The comparison starts at the Phase 4 review and includes the previous progress update.</p>
<p>Before the pivot, 515 records over 5h 27m of patch timestamps averaged about 94 per hour.
This first sample groups short replies. It is too early to extrapolate to cutscenes, moving speakers or complex quests. The older interval has no separate token reading.</p></aside></details>
<h3>Through the end of Phase 4</h3>
<p><b>44% → 62% overall</b> · <a href="../phase4/index.html">Phases 1–4 implemented</a> · <a href="../heliotrope/index.html">153 of 153 army messages</a></p>
<article><table><thead><tr><th>Measure</th><th>Through Chamomile</th><th>Through the Phase 4 review, since the pivot</th></tr></thead><tbody>
<tr><th>Active goal time</th><td>{duration(start[1])}</td><td>{duration(seconds)}</td></tr>
<tr><th>Total goal tokens</th><td>{start[0]:,}</td><td>{tokens:,}</td></tr>
<tr><th>Goal tokens per active hour</th><td>{old:,.0f}</td><td>{new:,.0f}</td></tr>
<tr><th>Active minutes per million tokens</th><td>{60_000_000/old:.0f}</td><td>{60_000_000/new:.0f}</td></tr>
<tr><th>Overall estimate at end</th><td>44%</td><td>61.8%</td></tr>
</tbody></table></article>
<p>Since the pivot we gained about 18 estimated percentage points in {seconds/3600:.1f} active hours.
The early gains include finishing partially implemented systems. The earlier 44% includes work done before the goal clock started.
Dividing both percentages by those hours would give a misleading speed comparison.</p>
<aside><b>{old/new:.1f}× as many active minutes per million goal tokens</b>
<p>These counters include all work from the pivot through the combined review. The story builds above follow this interval.</p>
<p>At the last build the estimate was 58.3%. The <a href="../phase4/index.html">combined review</a> accounts for the last 3.5 points. It confirmed the scope and tested the existing ROM. No new dialogue was counted for this step.</p></aside>
<h3>Where the time went</h3>
<article><table><thead><tr><th>Since Chamomile</th><th>Active time</th><th>Goal tokens</th></tr></thead><tbody>
{row('Tools, Bold font and cartridge',start,tools)}{row('Menus and descriptions',tools,menus)}
{row('Battle and army work, including SSD cleanup',menus,battles)}{row('Business',battles,setup)}{row('Opening panels',setup,opening)}{row('Tournament bracket and formation',opening,bracket)}{row('Map destinations and eastern map repair',bracket,destinations)}{row('Original staff roll',destinations,credits)}{row('Army training and progress review',credits,army_help)}{row('Spell lessons',army_help,current)}{row('Phase 4 inventory and combined checks',current,review)}
</tbody></table></article>
<p>The hourly rate stayed below the pre-pivot average after the first eight builds. From the pause to Gladiolus we used
{first:,.0f} tokens per active hour. Across the next {builds-later} builds we used {recent:,.0f} per hour.
The first four phases are ready for playtesting. Most of the remaining effort is in the story and quests.</p>
<p>{builds} playable builds in {duration(staged_time)} of active goal time. We closed tools and menus and
shipped 21 battle updates, including <a href="../camellia/index.html">Commander Mode</a>, <a href="../gazania/index.html">army formations</a>, <a href="../arnica/index.html">captains</a>, <a href="../cowslip/index.html">103 fixed messages</a>, <a href="../bergenia/index.html">16 timed messages</a>, <a href="../scilla/index.html">five live name messages</a>, <a href="../myrtle/index.html">six awards</a>, <a href="../lantana/index.html">six siege and diversion messages</a>, <a href="../amaryllis/index.html">four unit reports</a>, <a href="../lobularia/index.html">three commander scenes</a>, <a href="../caladium/index.html">both defeat reports and the surprise strategy</a>, <a href="../heliotrope/index.html">the four live totals</a> <a href="../forsythia/index.html">Battle Prep</a> and <a href="../polyanthus/index.html">the tournament results</a>. We used one agent, reused saved fights and tested each new renderer
against a small set of scenes. Full routes and editing remain scheduled for Phase 7.</p>
<aside><b>Goal tokens per active hour fell {1-new/old:.1%}</b>
<article><table><thead><tr><th>Period</th><th>Active time</th><th>Tokens per hour</th><th>Relative rate</th></tr></thead><tbody>
<tr><th>Start through Chamomile</th><td>{duration(start[1])}</td><td>{old:,.0f}</td><td><meter max="100" value="100">100%</meter></td></tr>
<tr><th>Resume through Gladiolus</th><td>{duration(end[1]-start[1])}</td><td>{first:,.0f}</td><td><meter max="100" value="{100*first/old:.1f}">{first/old:.0%}</meter></td></tr>
{trend}
</tbody></table></article>
<p>All post-pivot rows start at the same pause. The old counter covers the entire earlier goal, including parallel work. The new period includes
the SSD cleanup. These counters include context and cannot predict weekly Pro usage or a finish date.</p></aside>
<section><div><h3>Before · {earlier} builds in 2h 22m</h3>
<p>In the last 2h 22m of patch timestamps before the pause, Dianthus through Chamomile added
<b>{added} distinct Steam records in the field ledger</b> and English in {scripts} more scripts.
Over the longer Jonquil to Chamomile interval, 515 new records in 5h 27m averaged about 94 per hour.</p></div>
<div><h3>After · first {later} builds in 2h 22m</h3>
<p>The menu work included 36 objectives and 21 formation choices. Shared battle code covers
<a href="../cornflower/index.html">320 enemy slots</a>,
<a href="../buttercup/index.html">576 action titles</a> and
<a href="../snapdragon/index.html">403 command sources</a>.
Some labels recur, and some were already English. The field ledger stayed at 1,418 records in 550 scripts.</p></div></section>
<p>At the measured rates, one million goal tokens cover <b>{old/new:.1f} times as much active work time</b>. At these rates we got about {1_000_000/old*60:.0f} active minutes per million before the change and {1_000_000/new*60:.0f} minutes per million after it.
The estimate rose from 44% to about 62%. Six points came from completing and checking tools and menus, including earlier work.
Battles and army commands went from 62% to 100% of their inventory, worth 3.8 points overall. Business, the opening panels, the tournament, the map, credits and tutorials add eight points including the inventory review.
The four automatic opening panels and the two tutorials account for all 37 new Steam event records. A battle slot, an army message and a field record are different units, so we cannot convert the token saving into a translation speed multiplier.</p>
<p>The final Phase 4 build, from Meadowsweet to Starflower, took {duration(current[1]-army_help[1])} and {current[0]-army_help[0]:,} tokens. <a href="../starflower/index.html">Starflower</a> adds 25 Steam records in ten scripts, including the caster diagrams. <a href="../meadowsweet/index.html">Meadowsweet</a> adds eight training records. <a href="../snowdrop/index.html">Snowdrop</a> adds 63 rows of original staff credits and checks the playback of all 17 intervening battles. <a href="../edelweiss/index.html">Edelweiss</a> checks 64 label placements and restores the original list boundary for Xuan and Huang. <a href="../hollyhock/index.html">Hollyhock</a> covers all 16 tournament names and the special formation in the first fight. <a href="../oxalis/index.html">Oxalis</a> includes the four full prologue messages and verifies the Start button and return to the castle sequence.
<a href="../ageratum/index.html">Ageratum</a> covered the first 203 property names, 26 trading towns and 120 more message records.
<a href="../impatiens/index.html">Impatiens</a> adds grouped amounts, six message entries and the first contribution.
<a href="../calathea/index.html">Calathea</a> adds 253 business entries and a live prompt. <a href="../asphodel/index.html">Asphodel</a> adds 52 more property names and 68 action and reaction patterns. All 255 property names passed the lettering check. <a href="../wisteria/index.html">Wisteria</a> adds 46 message slots and corrects two more. <a href="../mimosa/index.html">Mimosa</a> covers company setup and the takeover warning. Of 536 slots, 509 have English handling, including 19 provisional placeholders. The others are one currency icon, eight superseded fragments and 18 empty slots.
The ordinary, wide-name, group and own-capital replays match their original ending bids and contributions. Five setup and defense routes add 80 matching state samples. Full business playthroughs remain for Phase 7. The field dialogue table counts distinct accepted field records.
The earlier patch dates give elapsed time only. There is no matching token reading for that short interval.</p>
<details><summary>Where the {staged_tokens:,} goal tokens went before the combined review</summary>
<article><table><thead><tr><th>Work through Starflower</th><th>Active time</th><th>Goal tokens</th></tr></thead><tbody>
{row('Tools and cartridge',start,tools)}{row('Menus and descriptions',tools,menus)}{row('Battles, including storage work',menus,end)}{row('Commander Mode and reporting',end,commander)}{row('Army formations and reporting',commander,formations)}{row('Army matchup',formations,matchup)}{row('Army directory and notices',matchup,notices)}{row('Remaining fixed messages',notices,fixed)}{row('Timed reports and scrolling',fixed,timed)}{row('Live orders and formations',timed,calls)}{row('Awards and custom name repair',calls,awards)}{row('Siege and diversions',awards,siege)}{row('Unit reports',siege,unit)}{row('Gate and challenge',unit,gate)}{row('Losses and surprise strategy',gate,losses)}{row('Survivors and siege counts',losses,totals)}{row('Battle Prep',totals,prep)}{row('Tournament and Phase 3 checks',prep,battles)}{row('Company names and first bids',battles,companies)}{row('Amounts and contribution text',companies,amounts)}{row('Information screens and funding',amounts,panels)}{row('Negotiations and eastern properties',panels,actions)}{row('Quarterly results and news',actions,results)}{row('Company setup and defense',results,setup)}{row('Opening panels',setup,opening)}{row('Tournament bracket and formation',opening,bracket)}{row('Map destinations and eastern map repair',bracket,destinations)}{row('Original staff roll',destinations,credits)}{row('Army training and progress review',credits,army_help)}{row('Spell lessons',army_help,current)}
</tbody></table></article>
<p>See the <a href="../../DEVELOPMENT.md">checkpoint log</a>. The two periods use different clocks for release counts.
The earlier sample covers patches staged between 04:52 and 07:14 Toronto time on December 26.
The later sample excludes the planning pause. Only the tokens-per-hour comparison uses active time on both sides.</p></details>"""


def growth(milestones):
    end=milestones[-1]
    records,scripts=end.coverage.totals()
    rows=[]
    for i,item in enumerate(milestones):
        if item.name not in ('Iris','Jonquil','Flax','Periwinkle','Acacia','Cherimoya') and item is not end:
            continue
        n,k=item.coverage.totals()
        if item.name=='Iris':
            first,initial,baseline=i,n,k
        rows.append(f'<tr><th><a href="{item.gallery}">{item.name}</a></th><td>{n:,}</td><td>{k:,}</td>'
                    f'<td><meter min="0" max="{records}" value="{n}">{n:,}</meter></td></tr>')
    return f"""<h2 id="overnight">Field work since Iris</h2>
<p>Across {len(milestones)-1-first} builds, <b>{records-initial:,} more Steam records</b> (+{records/initial-1:.0%}) and <b>{scripts-baseline:,} more scripts</b> (+{scripts/baseline-1:.0%}) have English. Each record counts once. A script can have other branches still in Japanese.</p>
<article><table><thead><tr><th>Playable build</th><th>Records</th><th>Scripts</th><th>Records relative to {end.name}</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></article>"""


def overview(*,areas=None,spell_folder='campaign',changes='Rosemary added 45 army commands, two formation names, two Loanne branches and two attack titles. The overall estimate is still in the same range. Tracking each change gives a clearer picture of progress than guessing at fractions of a percentage point.'):
    areas=AREAS if areas is None else areas
    check(sum(weight for _,weight,_,_,_ in areas)==100,'Work shares must total 100')
    score=sum(weight*done for _,weight,done,_,_ in areas)/100
    check(all(0<=weight<=100 and 0<=done<=100 for _,weight,done,_,_ in areas),
          'Work shares and completion estimates must be percentages')
    low=min(95,int(score//5)*5)
    queue='Phase 5 dialogue queue' if areas is GLADIOLUS or areas is POLYANTHUS or areas is STARFLOWER or areas is PHASE4 or areas is BELLFLOWER or areas is CATMINT or areas is FEVERFEW or areas is LUNARIA or areas is VERVAIN or areas is LATEST else 'Next batch'
    if areas is LATEST:
        queue='Dormant dialogue'
    sections=''.join(f"""<tr><th>{title}</th><td>{weight}%</td><td>{done}%</td>
<td><meter max="100" value="{done}">{done}%</meter></td></tr>""" for title,weight,done,_,_ in areas)
    details=''.join(f'<div><h3>{title}</h3><p>{now}</p><p><b>Remaining</b> · {todo}</p></div>'
                    for title,_,_,now,todo in areas)
    details=details.replace('href="campaign/spells/',f'href="{spell_folder}/spells/')
    return f"""<h2>Overall project</h2>
<aside><strong style="font-size:2.5em">{score:.0f}%</strong> &nbsp; estimated complete · <b>roughly {low}–{low+5}%</b>
<p>Our goal is a complete English game on the original console, including optional content, endings and final testing. The final playthroughs include checks of alternate story branches. Proofreading and hardware checks are also part of the remaining work.</p></aside>
<p>These are estimates of the work involved. The biggest uncertainty is how many later branches need custom layouts or extra testing. The score weights each area by its expected share of total effort. It does not predict a finish date.</p>
<article><table><thead><tr><th>Area</th><th>Share of work</th><th>Estimated done</th><th>Progress</th></tr></thead>
<tbody>{sections}</tbody></table></article>
<details><summary>What’s working and what remains in each area</summary><section>{details}</section></details>
<p><b>What moved since the last report?</b> {changes}</p>
<nav><a href="#story">Measured story coverage</a><a href="#next">{queue}</a><a href="../../PLAN.md">Full plan</a></nav>"""
