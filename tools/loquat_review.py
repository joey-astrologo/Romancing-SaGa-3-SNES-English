"""Compare two timing trials and the Zweig draw on Damson without staging a release."""
import json
from . import loquat_trial as u
from .remaster import check

SHA='7d4b51e7d023c997cb59bc019eda04912ee5fd0760a7b6c214628698dcdc6858'
FAST='2293ce0d3e5b2dbfe4aa6d5ee7ca0cbd00ace82b1422c4b8af402ecbd77e4220'


def timing(before,cart):
    root=u.ROOT/SHA[:8]/'items'
    fast=u.build(before,32)
    check(u.r.sha(cart)==SHA and u.r.sha(fast)==FAST,'Wrong trial')
    slow=u.capture_items(before,cart)
    for mask in u.dreams.u.ALL:
        if not (root/str(mask)/'fast/sha256.txt').exists():
            u.dreams.u.record(root,fast,32,mask)
    quick=u.dreams.verify(root,32,control=before,image=fast,relocated=u.inventory(before,fast,32))
    check(quick==slow,'Different dream coverage')
    (root/'index.html').write_text(u.dreams.gallery(root))
    return root,dict(fast=quick,slow=slow,fast_sha256=FAST)


def review(before,cart):
    root,items=timing(before,cart)
    event=u.duke_check.verify(cart,parent=u.base,bank=u.BANK)
    pairs=u.duke_check.comparisons(before,cart)
    for tick,title in zip((148390,148530,148640,148799,148996),
                          ('A fading dream',*u.items.NAMES,'The Silver Glove stays')):
        after=tick+96 if 148530<=tick<=148799 else tick
        pairs.append((title,root/f'7/base/t{tick}.png',root/f'7/slow/t{after}.png'))
    residual,scan=u.field_inventory.scan(cart)
    body="""<aside>Damson on the left · English trial on the right. These scenes are still under review.</aside>
    <h2>Zweig tournament</h2>
    <p>Registering with identical inputs gave a different draw. Delaying confirmation by
    one or two frames also produced different opponents on each build. All six brackets
    contained twelve distinct teams including the player. The random number routine,
    registration controls and prize logic are unchanged.</p>
    <p>The first four comparisons replay registration in Snes9x. Mesen starts from a fixed
    draw for the hall and uses assisted states for the singular invitation and victory.
    Both builds gave one medal, 10,000 aurums and the same quest flags.</p>
    <h2>Muse’s dream</h2>
    <p>Use the playback link above to compare 1.1 and 2.7 seconds for the opening message.
    The last five pairs show the longer version. Both timings accepted the same final button
    press for all eight item combinations. Only the Silver Glove stays.</p>
    <h2 id="scenes">Scene comparisons</h2>"""
    data=dict(items=items,tournament=event,scan=scan,residual=[f'{i:03X}' for i in residual])
    return body,pairs,data,root/'index.html'


def main():
    before=u.base.read()
    cart=u.build(before)
    proof=u.checkpoint.verify(before,u.base.SHA,u.changes(before),cart,SHA)
    body,pairs,data,playback=review(before,cart)
    log=u.ROOT/'verified.json'
    log.write_text(json.dumps(dict(data,cartridge=proof),indent=2)+'\n')
    links=[('Play both timings',playback),('Checks',log),('Progress',u.r.WORK/'cumin/progress.html')]
    page=u.checkpoint.report(u.ROOT,'Loquat · Zweig and Muse',body,pairs,links,proof)
    (u.ROOT/'index.html').write_text(page)


if __name__=='__main__':
    main()
