"""Phase 2 menu inventory. Distinguish original slots, English assets and live tests."""
from collections import Counter
from contextlib import closing
from html import escape
import json
import sqlite3
from . import anise_menu, cartridge_audit, checkpoint, cinnamon_menus, dill_menu, field_menu
from . import hemlock_aliases, help_atlas, item_help_rows, menu_formation_help as help_y
from . import menu_objectives, name_entry, sage_menu, sycamore_digits, system_fidelity
from . import weapon_skill_audit as weapons
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'menu-inventory'


def installed(cart,*,source_rows=None):
    stock=r.rom_bytes()
    rowan=(r.WORK/'rowan4/test.sfc').read_bytes()
    check(r.sha(rowan)==system_fidelity.ROWAN,'Changed reference')
    def same(pc,data):
        check(cart[pc:pc+len(data)]==data,'Menu asset mismatch at %06X'%pc)

    class Current(system_fidelity.Audit):
        # Reuse the label source checks. Sycamore repurposed empty map
        # cells for Funds and equipment removed the two blank trailing cells.
        def guard(self,pc,data):
            super().guard(pc,data)
            if pc==system_fidelity.creation_grove.STARS:
                # Edelweiss restored the final map terminator and moved the
                # masks one byte. Check the actual reader in both layouts.
                moved=cart[0x26e2ed]==0xe9
                same(0x26e2ec,bytes.fromhex('bfe999f929ff0099282b' if moved else 'bfe899f929ff0099282b'))
                same(pc,b'\xff'+data if moved else data+b'\xff')
                return
            same(pc,sycamore_digits.layout(rowan)+b'\xff' if pc==field_menu.LAYOUT else data)

    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        labels=Current(rowan,db)
        labels.menus()
        skills=system_fidelity.Audit(cart,db)
        skills.skills(db)
        if source_rows is not None:
            # Paged descriptions replaced the original single-panel versions.
            source_rows.extend(v for v in labels.rows+skills.rows if not v['group'].endswith(' help'))
        counts=Counter(v['group'] for v in labels.rows+skills.rows if not v['group'].endswith(' help'))
    crowns=system_fidelity.rowan_crowns.labels()[::2]
    same(0x3d73f0,crowns[:32]+crowns[64:96])
    same(0x4b8200,b''.join(anise_menu.tiles(t) for t in anise_menu.sources(cart).values()))
    same(0x5d9200,b''.join(hemlock_aliases.tiles(t) for t in hemlock_aliases.NAMES[:8]))
    same(0x5ad400,cinnamon_menus.packet())
    for module,pc,masks in ((sage_menu,0x65f600,sage_menu.masks()),(dill_menu,0x658300,dill_menu.masks(stock))):
        module.sources()
        same(pc,masks)
    pages=cartridge_audit.paging(cart)
    entries=help_atlas.entries(rowan)
    same(0x3e94c3,stock[0x3e94c3:0x3e95c3])
    skill_ids={k for k,n in enumerate(cart[0x3e94c3:0x3e95c3]) if n!=255}
    check(set(entries)==skill_ids,'Missing skill descriptions')
    base=item_help_rows.base
    items=base.records(cart)
    # Original one and two row descriptions, then the wider or taller panels.
    raw=base.pack(items)
    same(base.BASE,raw[:0x90])
    same(base.BASE+0x100,raw[0x100:])
    extra=item_help_rows.pack(items)
    extra[0xd0:0xd6]=bytes.fromhex('5c00505eeaea')
    same(0x5a4000,extra)
    same(0x5e5000,name_entry.assemble('help_packet'))
    for pc,_,new in item_help_rows.HOOKS:
        same(pc,bytes.fromhex(new))
    source=weapons.CART.read_bytes()
    for pc,data in weapons.edits(source):
        same(pc,data)
    # Nine early entries and the later extension share the same mastery flags.
    same(0x3e0020,stock[0x3e0020:0x3e0140])
    same(0x54957,stock[0x54957:0x5497d])
    same(0x5a3dc0,source[0x5a3dc0:0x5a3fc0])
    for key,row in weapons.records(source).items():
        if row['existing']:
            pc=0x5a3ec0+(row['ptr']&255)
            addr=0x5a0000+int.from_bytes(source[pc:pc+2],'little')
            same(addr,source[addr:addr+640])
    check(counts['Inventory']==255 and counts['Skill names']==176 and counts['Spell names']==42,
          'Changed menu inventory')
    # Only later builds extend the spell reader into the four innate rows.
    if cart[0x2bf318]==0x5c:
        from . import menu_leonid
        for pc,_,data in menu_leonid.changes(menu_leonid.base.read()):
            same(pc,data)
        groups=(system_fidelity.spell_list,system_fidelity.tech_list,system_fidelity.tech_more,
                system_fidelity.tech_next,system_fidelity.tech_final)
        installed_ids={i for module in groups for i in module.fields(cart)}|set(range(212,216))
        initial={k for n in range(41) for k in cart[0x3e0617+48*n:0x3e061f+48*n]}-{255}
        check(len(installed_ids)==222 and initial<=installed_ids,'Untranslated starting skill')
        counts['Skill names']+=len(menu_leonid.NAMES)
    else:
        same(0x2bf318,bytes.fromhex('c9996c9020'))
    return counts,pages,items,skill_ids


def descriptions(cart,items,skill_ids):
    # Each native slot gets exactly one owner even if several item or
    # formation IDs select it. The two unused rows literally read あき.
    owners={}
    def own(kind,slots):
        for i in set(slots):
            check(i not in owners,'Conflicting help ownership')
            owners[i]=kind
    own('Stars',cart[0x3e963b:0x3e9640])
    own('Skills and Spells',(cart[0x3e94c3+i] for i in skill_ids))
    own('Items',(v['slot'] for v in items.values()))
    own('Formation Y',(cart[0x3e9c66+i] for i in help_y.SLOTS))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        own('Unused',(k for k,s in db.execute("SELECT slot,decoded FROM descriptions WHERE section='help'") if s=='あき'))
    check(set(owners)==set(range(185)),'Unaccounted native help slots')
    return owners


def inventory(cart,*,source_rows=None):
    counts,pages,items,skills=installed(cart,source_rows=source_rows)
    owners=descriptions(cart,items,skills)
    return dict(sha256=r.sha(cart),labels=dict(counts),pages=pages,items=len(items),
                descriptions=owners,by_owner=dict(Counter(owners.values())))


SCREENS=(
    ('Creation and names','Eight heroes, 28 titles, five stars, nine starting weapon choices. Review short star roles during editing.','creation-delete'),
    ('Party and Equipment','Eight commands, three headings, 94 place labels, 25 companion slots and eight dessert aliases.','anise-menu'),
    ('Inventory and gear','255 names. The 30 prose items share 18 source records. Another 216 IDs use equipment statistics and nine lack native prose.','item-help-rows'),
    ('Weapon details','38 skill names across 40 weapon records. The second skill depends on mastery.','weapon-skill-audit'),
    ('Skills and Spells','176 skill names and 42 spells. The game requests help for 145. Of these, 61 fit on one page and 84 use two pages at two seconds each.','help-use'),
    ('Events','Compact row numbers installed. The separate English trial covers the heading, More and all 36 objectives. Wording review open.','basil-menu'),
    ('Formation','21 field choices and 16 distinct names. The Y descriptions below are a separate trial.','redwood-formations'),
    ('Settings','Two options, seven English labels.','cinnamon-menus'),
    ('Save and Continue','Nine file-selector labels, compact clock with two minute digits and overwrite prompts.','sycamore-saves'),
    ('Shops','Ordinary buy and sell, quantity, price and preview statistics.','nutmeg-shop'),
    ('Warehouse','Storage and retrieval headings, commands and transfer checks.','sage-menu'),
    ('Spell vendor','Six schools, prices, X shortcut and the school replacement warning.','dill-menu'),
)


def report():
    parent=help_y.base.read()
    data=inventory(parent)
    cart=help_y.trial()
    proof=checkpoint.verify(parent,help_y.base.SHA,help_y.changes(parent),cart,help_y.SHA)
    stats,seen=help_y.verify(cart)
    data['formation_trial']=dict(**stats,sha256=proof['sha256'])
    table=[]
    for label,description,ref in SCREENS:
        check((r.ROOT/'docs'/f'{ref}.md').is_file(),'Missing screen reference')
        table.append(f'<tr><td><a href="../../docs/{ref}.md">{escape(label)}</a></td>'
                     f'<td>{escape(description)}</td></tr>')
    overview="""<style>td{vertical-align:top;border-bottom:1px solid #43616b;padding:.65em}
    td:first-child{min-width:9em}table{border-collapse:collapse}summary{cursor:pointer}</style>
    <p>Chamomile is the playable baseline. The English Events and Formation help panels
    are independent previews. The counts below use the native Super Famicom menus.</p>
    <h2>185 source descriptions accounted for</h2>
    <p>Chamomile has English graphics for 145 skill and spell descriptions, 18 item records
    and five star roles. Two slots say “unused” in Japanese. The remaining 15 descriptions
    appear by holding Y in Formation. Several choices share the same text.</p>
    <p>The inventory checks stored labels and links to earlier screen tests.
    The checks for the two previews use new Mesen recordings. These counts do not measure every
    prompt, transition or route. The combined build and a check for other Japanese menu text are still open.</p>
    <table>"""+''.join(table)+"""</table><h2>Hold Y in Formation</h2>
    <p>All 21 choices match Steam. The trial fits the complete text into two rows and
    checks every visible letter. Releasing Y restores the list. The ordinary one- and
    two-member saves use controller input. The other runs adjust party size or unlock choices
    in memory. The solo Free For All uses Steam's solo description even though its original
    Japanese help points to Desert Lance.</p>
    <p>All 181 menu state samples and 97 party snapshots, including the play clock,
    agree with Chamomile. The final field views match. Moving sprites can differ during exit.</p>"""
    pairs=[(f'{seen[k][0]} · Steam {k+1}',*seen[k][1:]) for k in (10,9,0,5,30,31)]
    (ROOT/'inventory.json').write_text(json.dumps(data,indent=2)+'\n')
    links=[('Events preview',menu_objectives.ROOT/'index.html'),('Slot inventory',ROOT/'inventory.json'),
           ('Previous build',r.WORK/'chamomile/index.html')]
    (ROOT/'index.html').write_text(checkpoint.report(ROOT,'Menus and descriptions',overview,pairs,links,proof))
    return stats


if __name__=='__main__':
    print(report())
