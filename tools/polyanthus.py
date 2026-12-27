"""Phase 3 playtest build and inventory."""
from . import battle_streak as streak,battle_inventory as inventory,checkpoint
from .polyanthus_cart import r,ROOT,SHA,read
base=streak.base


def review(cart):
    proof=inventory.audit(cart)
    proof['streak']=streak.verify(cart)
    proof['defend']=inventory.battle_moves.combat(cart)
    body="""<h2>Battle and army playtest</h2>
    <p>The two Zweig results finish the known battle inventory. The name comes from the winning
    fighter. The number and clean sweep use the original streak logic and Steam system 920 and 921.</p>
    <section><div><h3>Battle labels</h3><p>320 enemy slots · 576 move titles · 403 command sources ·
    306 spoken moves · 256 items with two notices each · 220 mastery and 36 ward slots.
    Some entries share labels. Numbered placeholders remain marked for review.</p></div>
    <div><h3>Army</h3><p>153 of 153 messages with words · 27 formation names · 45 commands plus
    four reserved slots · 60 Battle Prep help entries and four numbered labels. The other 102 army
    records contain controls or numbered placeholders.</p></div></section>
    <p><b>Ordinary controls</b> · The Defend replay from a forest checkpoint followed the same three actions
    and ten combat states over 1,500 samples. The final transition came four frames earlier than Cornflower.</p>
    <p><b>Assisted displays</b> · The screenshots below use a saved fight to call the tournament result directly.
    All 18 cases matched the expected lettering and returned on the same frame. Seven took one more or one fewer
    frame to draw. Only the two timing counters differed at return. Full campaigns, natural tournament progression,
    editing and hardware checks remain for Phase 7.</p>"""
    body+=checkpoint.search_table('Check all 70 battle messages by slot',['Slot','Address','Bytes','Use'],
        ['<tr>'+''.join(f'<td>{v}</td>'for v in row)+'</tr>' for row in proof['directory']])
    pairs=[(title,*(streak.ROOT/h[:8]/'paired'/f'{i}.png' for h in (base.SHA,SHA)))
           for i,title in [(1,'Julian · first victory'),(45,'Khalid · clean sweep'),
                           (1001,'Edited name · JulianA'),(4003,'Space inside a name'),
                           (2005,'Eight wide letters'),(3002,'Single letter')]]
    links=[('Notes',r.ROOT/'docs/polyanthus.md'),('Army reports',r.WORK/'heliotrope/index.html'),
           ('Battle Prep',base.ROOT/'index.html'),('Commander Mode',r.WORK/'camellia/index.html'),
           ('Battle graphics',r.WORK/'combat-art/index.html')]
    return 'Battles and army commands',body,pairs,links,proof


if __name__=='__main__':
    print(checkpoint.publish('Polyanthus',ROOT,base,streak.changes,SHA,review))
