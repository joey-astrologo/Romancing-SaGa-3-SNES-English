"""Private Phase 3 checkpoint for the two enemy name panels."""
from html import escape
import json
from . import battle_targets as targets, checkpoint
from .remaster import check

base=targets.base
r=base.r
ROOT=r.WORK/'cornflower'
SHA='29e53a8c4b0f359dde8e5b93bd917f57c52b2e0038739c49ff3a8ed016be5637'


def read():
    cart=(checkpoint.patch.latest.DEST/'RS3-English-Cornflower-ExHiROM.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Cornflower')
    return cart


def ledger(labels):
    rows=[]
    for i,name in labels.items():
        source='SFC placeholder' if i in targets.PLACEHOLDERS else (
            f'Same Japanese as slot {i+4}' if 300<=i<=303 else 'Steam')
        tag='Mesen pair' if i in targets.CASES else 'Offline'
        cells='Existing' if i in targets.PRIOR else str(targets.mask(name)[0])
        rows.append(f'<tr><td>{i}</td><td>{escape(name)}</td><td>{source}</td><td>{cells}</td><td>{tag}</td></tr>')
    return checkpoint.search_table('Find an enemy in all 320 slots',
                                   ('Slot','Name','Source','Target cells','Check'),rows)


def publish():
    parent=base.read()
    changes=targets.changes(parent)
    cart=checkpoint.compose(parent,base.SHA,changes)
    proof=checkpoint.verify(parent,base.SHA,changes,cart,SHA)
    info=targets.audit(cart)
    info.update(cartridge=proof,upper=targets.panel(cart,'upper'),lower=targets.panel(cart,'lower'),
                combat=targets.combat(SHA))
    labels=targets.names(cart)
    ROOT.mkdir(parents=True,exist_ok=True)
    (ROOT/'verified.json').write_text(json.dumps(info,indent=2)+'\n')
    rom,ips=checkpoint.patch.export(r.rom_bytes(),cart,SHA,'Cornflower')
    check(read()==cart and r.sha(ips.read_bytes())==proof['patch'],'Wrong Cornflower files')
    pairs=[]
    for key,ids in [('upper',(13,16,253,288,31,301)),('lower',(0,13,17,277,319,186))]:
        for i in ids:
            title='Target' if key=='upper' else 'Attacker'
            pairs.append((f'{title} · {labels[i]} · {i}',*(p/f'{i}.png' for p in targets.folders(SHA,key))))
    intro="""<p>The red panel names the enemy you select. The blue panel names the attacker.
    The left side shows Cyclamen and the right shows Cornflower. Both use a forest battle
    checkpoint with a substituted name pointer. The same monsters appear under different
    names because their graphics, stats and behavior are unchanged.</p>
    <p>303 entries match Steam directly. Four repeat other bosses. Thirteen are numbered
    placeholders and use Foe plus the original code. They may never appear during play.
    The approved Evil Ogre target is included as an unchanged reference.</p>
    <p>All 320 slots passed the offline checks. Mesen covered 23 in both panels.
    The ordinary Defend replay matched on all 2,800 sampled frames. With two long names
    substituted, combat reached the same ten states and ended with identical party data.
    The timing of those states moved by up to three frames between builds with the same fixture.
    The original field menus are included. Battle moves, messages and army controls remain in progress.</p>"""
    links=[('Private ROM',rom),('Japanese v1.1 IPS',ips),('Checks',ROOT/'verified.json'),
           ('Field menus',base.ROOT/'index.html'),('Events and Formation',base.base.ROOT/'index.html')]
    html=checkpoint.report(ROOT,'Cornflower · Enemy names',intro+ledger(labels),pairs,links,proof)
    (ROOT/'index.html').write_text(html)
    return proof


if __name__=='__main__':
    print(publish())
