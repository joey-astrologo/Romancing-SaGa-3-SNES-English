"""Battle move names above the field, on the Cornflower build."""
from html import escape
import json
from . import battle_moves as moves, checkpoint
from .remaster import check

base=moves.base
r=base.r
ROOT=r.WORK/'buttercup'
SHA='981749b581421c1986fa27636b652945ecadc6d4fe9117be189f677f6c7349ad'


def read():
    cart=(checkpoint.patch.latest.DEST/'RS3-English-Buttercup-ExHiROM.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Buttercup')
    return cart


def ledger(records):
    rows=[]
    for key,first,count,_ in moves.GROUPS:
        for i in range(count):
            src=first+10*i
            _,name,source,jp=records[src]
            tested='Mesen' if src in moves.CASES or src==0x2cde else 'Offline'
            fields=(key.replace('_',' ').capitalize(),str(i),jp,name,source,tested)
            rows.append('<tr>'+''.join('<td>'+escape(s)+'</td>' for s in fields)+'</tr>')
    return checkpoint.search_table('Search 576 action records',
                                   ('Table','Slot','SFC','Name','Source','Check'),rows)


def publish():
    parent=base.read()
    edits=moves.changes(parent)
    cart=checkpoint.compose(parent,base.SHA,edits)
    proof=checkpoint.verify(parent,base.SHA,edits,cart,SHA)
    info=moves.audit(cart)
    info.update(cartridge=proof,left=moves.verify_panels(cart),right=moves.verify_panels(cart,True),
                forest=moves.combat(cart))
    records=moves.records(cart)
    ROOT.mkdir(parents=True,exist_ok=True)
    (ROOT/'verified.json').write_text(json.dumps(info,indent=2)+'\n')
    rom,ips=checkpoint.patch.export(r.rom_bytes(),cart,SHA,'Buttercup')
    check(read()==cart and r.sha(ips.read_bytes())==proof['patch'],'Wrong Buttercup outputs')
    links=[('Private ROM',rom),('Japanese v1.1 IPS',ips),('Checks',ROOT/'verified.json'),
           ('Enemy names',base.ROOT/'index.html'),('Field menus',base.base.ROOT/'index.html')]
    pairs=[]
    for key,ids in (('moves',(0x36e8,0x3a44,0x3b34,0x2b26,0x3bc0,0x31c0)),('right',(0x301c,0x3e18,0x3c92))):
        for src in ids:
            label=records[src][1]
            pairs.append((f'{label} · FD {src:04X}',*(moves.ROOT/h[:8]/key/'assist'/f'{src}.png'
                                                     for h in (base.SHA,SHA))))
    for n,label in enumerate(('Conserve Strength','Wind Dart','Rapid Volley'),91):
        pairs.append(('Forest · '+label,base.targets.ROOT/base.SHA[:8]/'native/defend'/f'{n}.png',
                      moves.ROOT/SHA[:8]/'native/defend'/f'{n}.png'))
    intro="""<p>The top panel names the action in progress. Cornflower is on the left and
    Buttercup on the right. The first examples use the same forest fights with substituted
    move names. The last three show the actual moves chosen during the Defend replay.</p>
    <p>All 256 player skill records, 256 enemy skill records and 64 formation moves have a label.
    The 387 distinct labels include placeholders and duplicate actions. This covers the top
    action panel. Command lists, spoken attacks and victory notices have separate readers.</p>
    <p>We checked all stored names and 23 assisted examples on screen. The unmodified party
    reached the same ten combat states. The last state arrived four frames earlier, and the
    two time counters advanced four extra ticks. The party and inventory otherwise matched.</p>"""
    (ROOT/'index.html').write_text(checkpoint.report(ROOT,'Buttercup · Battle moves',
                                  intro+ledger(records),pairs,links,proof))
    return proof


if __name__=='__main__':
    print(publish())
