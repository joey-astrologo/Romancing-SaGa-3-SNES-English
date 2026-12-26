"""Effort estimate for the private project. Percentages are planning judgments."""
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
     'Save reloads, the palace routes and Thomas’s journey run on each combined image. Rowan passed a cold save reload on FXPak Pro.',
     AREAS[5][-1]),
)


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
    sections=''.join(f"""<tr><th>{title}</th><td>{weight}%</td><td>{done}%</td>
<td><meter max="100" value="{done}">{done}%</meter></td></tr>""" for title,weight,done,_,_ in areas)
    details=''.join(f'<div><h3>{title}</h3><p>{now}</p><p><b>Remaining</b> · {todo}</p></div>'
                    for title,_,_,now,todo in areas)
    details=details.replace('href="campaign/spells/',f'href="{spell_folder}/spells/')
    return f"""<h2>Overall project</h2>
<aside><strong style="font-size:2.5em">{score:.0f}%</strong> &nbsp; estimated complete · <b>roughly {low}–{low+5}%</b>
<p>Our goal is a complete English game on the original console, including optional content, endings and final testing. The early game feels further along because the core menus and font appear throughout it. Most of the remaining work is in scenes outside the opening routes.</p></aside>
<p>These are estimates of the work involved. The biggest uncertainty is how many later branches need custom layouts or extra testing. The score weights each area by its expected share of total effort. It does not predict a finish date.</p>
<article><table><thead><tr><th>Area</th><th>Share of work</th><th>Estimated done</th><th>Progress</th></tr></thead>
<tbody>{sections}</tbody></table></article>
<details><summary>What’s working and what remains in each area</summary><section>{details}</section></details>
<p><b>What moved since the last report?</b> {changes}</p>
<nav><a href="#story">Measured story coverage</a><a href="#next">Next batch</a><a href="../../PLAN.md">Full plan</a></nav>"""
