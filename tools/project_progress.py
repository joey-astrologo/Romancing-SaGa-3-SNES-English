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


def overview(*,spell_folder='campaign',changes='Rosemary added 45 army commands, two formation names, two Loanne branches and two attack titles. The overall estimate is still in the same range. Tracking each change gives a clearer picture of progress than guessing at fractions of a percentage point.'):
    check(sum(weight for _,weight,_,_,_ in AREAS)==100,'Work shares must total 100')
    score=sum(weight*done for _,weight,done,_,_ in AREAS)/100
    check(score==37.5,'Update the planning range when revising the estimate')
    sections=''.join(f"""<tr><th>{title}</th><td>{weight}%</td><td>{done}%</td>
<td><meter max="100" value="{done}">{done}%</meter></td></tr>""" for title,weight,done,_,_ in AREAS)
    details=''.join(f'<div><h3>{title}</h3><p>{now}</p><p><b>Remaining</b> · {todo}</p></div>'
                    for title,_,_,now,todo in AREAS)
    details=details.replace('href="campaign/spells/',f'href="{spell_folder}/spells/')
    return f"""<h2>Overall project</h2>
<aside><strong style="font-size:2.5em">{score:.0f}%</strong> &nbsp; estimated complete · <b>roughly 35–40%</b>
<p>Our goal is a complete English game on the original console, including optional content, endings and final testing. The early game feels further along because the core menus and font appear throughout it. Most of the remaining work is in scenes outside the opening routes.</p></aside>
<p>These are estimates of the work involved. The biggest uncertainty is how many later branches need custom layouts or extra testing. The score weights each area by its expected share of total effort. It does not predict a finish date.</p>
<article><table><thead><tr><th>Area</th><th>Share of work</th><th>Estimated done</th><th>Progress</th></tr></thead>
<tbody>{sections}</tbody></table></article>
<details><summary>What’s working and what remains in each area</summary><section>{details}</section></details>
<p><b>What moved since the last report?</b> {changes}</p>
<nav><a href="#story">Measured story coverage</a><a href="#next">Next batch</a><a href="../../PLAN.md">Full plan</a></nav>"""
