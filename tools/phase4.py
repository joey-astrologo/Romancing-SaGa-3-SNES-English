"""Rebuild the twelve Phase 4 layers and verify their combined Starflower captures."""
import json
from collections import Counter

from . import (ageratum, impatiens, calathea, asphodel, wisteria, mimosa, oxalis,
               hollyhock, edelweiss, snowdrop, meadowsweet, starflower, checkpoint,
               battle_inventory, cartridge_audit, trade_setup_check as business,
               prologue_check, bracket_check, world_map_check as world, teak_trade)
from .trade_actions_check import trace
from .remaster import check

r = starflower.r
ROOT = r.WORK/'phase4'
LAYERS = (ageratum.firms, impatiens.m, calathea.panels, asphodel.actions, wisteria.results,
          mimosa.setup, oxalis.prologue, hollyhock.bracket, edelweiss.w, snowdrop.u,
          meadowsweet.u, starflower.u)
IPS = checkpoint.patch.latest.DEST/'RS3-JP-v1.1-to-English-Starflower-ExHiROM.ips'


def path(cart, mode):
    return ROOT/r.sha(cart)[:8]/mode


def capture():
    """Record only missing paths. An incomplete recording fails validation."""
    cart = starflower.read()
    if not path(cart,'idle').exists():
        teak_trade.capture(path(cart,'idle'),cart,script='attract.lua')
    for mode in ('travel','sweep'):
        if not world.m.folder(cart,mode).exists():
            world.m.record(cart,mode)
    if not hollyhock.bracket.folder(cart,'draw').exists():
        hollyhock.bracket.capture(cart,'draw')
    t = business.t
    for mode in ('raid','name'):
        if not t.folder(cart,mode).exists():
            t.capture(cart,mode)
        for image in (cart,mimosa.read()):
            if not path(image,mode).exists():
                teak_trade.capture(path(image,mode),image,script='trade_redraw.lua',
                    extra=dict(RS_PANEL=mode,RS_PANEL_KEYS=t.ROUTES[mode],
                               RS_TRADE_SCRIPT=str(r.TEST/'business.lua'),
                               RS_ACTION_SCRIPT=str(r.TEST/'trade_panels.lua'),
                               RS_SETUP=str(r.TEST/'trade_setup.lua')))


def rebuild(cart,*,installed=None):
    parent = ageratum.base.read()
    owners, overlaps = {}, Counter()
    for layer in LAYERS:
        edits = layer.changes(parent)
        name = layer.__name__.split('.')[-1]
        for pc,_,data in edits:
            for offset in range(pc,pc+len(data)):
                if offset in owners:
                    overlaps[owners[offset],name] += 1
                owners[offset] = name
        parent = checkpoint.compose(parent,layer.base.SHA,edits)
    expected = {('trade_'+a,'trade_'+b):n for a,b,n in (
        ('firms','money',12),('firms','panels',1029),('firms','actions',8),
        ('panels','actions',2),('firms','results',92),('panels','results',4),
        ('firms','setup',84),('actions','setup',11))}
    check(overlaps==expected and len(owners)==96909 and cart==parent,'Phase 4 composition')
    if installed is not None:
        # Compare the final owner after all twelve layers, including bytes
        # whose replacement value happens to match the original cartridge.
        for pc,name in owners.items():
            check(installed[pc]==cart[pc],f'Changed {name} byte at {pc:06X}')
    proof = json.loads((starflower.ROOT/'verified.json').read_text())['cartridge']
    source,patch = r.rom_bytes(),IPS.read_bytes()
    check(r.sha(source)==proof['source'] and r.sha(cart)==proof['sha256']==starflower.SHA and
          r.sha(patch)==proof['patch'] and checkpoint.patch.apply(source,patch)==cart,'Starflower IPS')
    check(len(battle_inventory.audit(cart)['army_messages'])==153,'Army inventory')
    return dict(cartridge=proof,assigned_bytes=len(owners),
                available={k:v['available'] for k,v in cartridge_audit.survey(cart).items()})


def title(cart):
    p = oxalis.prologue
    prologue_check.directory(cart)
    folder = path(cart,'idle')
    data = trace(cart,folder)
    check([v for _,k,v in data if k=='request']==['805','806','807','808','809']+
          ['B4C']*8+['805'] and data[-1]==(17360,'done','2'),'Title loop')
    scenes = [v.split(' ',1)[1] for _,k,v in data if k=='scene']
    check(scenes==['11 36','11 38','11 3A','11 3B','11 39','19 F0','19 F1','19 F2',
                   '19 F3','15 10','11 37'],'Demonstrations')
    pixels = sum(prologue_check.screen(page,folder/f'{i:X}-1.png')
                 for i,page in zip(p.IDS,p.PAGES))
    prologue_check.screen(p.PAGES[0],folder/'805-2.png')
    # The tail also contains tiles left from the last demonstration. Compare
    # through the last 16x16 tile referenced by the visible BG3 map.
    a,b = [(folder/f'805-{i}.bin').read_bytes() for i in (1,2)]
    indices = [int.from_bytes(a[j:j+2],'little')&1023
               for row in range(14) for j in range(row*64,row*64+32,2)]
    end = 0x1000+max(indices)*16+0x120
    check(end==0x2ba0 and a[:end]==b[:end],'Second eclipse')
    return dict(scenes=scenes,foreground=pixels,frames=data[-1][0])


def trade(cart):
    business.limits(cart)
    inventory = business.inventory(cart)
    images = (mimosa.read(),cart)
    states = samples = 0
    for mode in ('raid','name'):
        ordinary = [business.t.folder(c,mode) for c in images]
        logs = [trace(c,d) for c,d in zip(images,ordinary)]
        states += business.compare(*logs,mode)
        folders = [path(c,mode) for c in images]
        check(logs[0]==logs[1] and logs==[trace(c,d) for c,d in zip(images,folders)],'Setup replay')
        frames = (set(range(1920,3781,60))|set(range(2997,3004))
                  if mode=='raid' else set(range(1260,1921,60)))
        for tick in frames:
            a,b = [(d/f'{tick}.bin').read_bytes() for d in folders]
            check(a==b and len(a)==544+512+65536,f'{mode} graphics at {tick}')
        samples += len(frames)
        for i in ((19,21,31) if mode=='raid' else (0,11)):
            a,b = [(d/f'{i}.png').read_bytes() for d in ordinary]
            check(a==b,f'{mode} stable picture {i}')
    return dict(entries=len(inventory),states=states,graphics=samples)


def games(cart):
    b = hollyhock.bracket
    old = oxalis.read()
    roster = bracket_check.compare(trace(old,b.folder(old,'draw')),trace(cart,b.folder(cart,'draw')),'draw')
    original = b.folder(hollyhock.read(),'draw')
    for name in [*(f'{i}.bin' for i in range(len(roster))),'1200.png','1645.png']:
        check((original/name).read_bytes()==(b.folder(cart,'draw')/name).read_bytes(),'Bracket '+name)
    ticks = world.travel(world.pair(world.w.base.read(),cart,'travel'))
    world.sweep(world.pair(world.control(),cart,'sweep'),world.w.places.names(cart))
    return dict(teams=len(b.labels(cart)),travel=ticks,stops=len(world.m.STOPS))


def report():
    from .fennel_preview import pic
    cart = starflower.read()
    results = dict(rebuild(cart),title=title(cart),business=trade(cart),games=games(cart))
    evidence = ROOT/'verified.json'
    evidence.write_text(json.dumps(results,indent=2)+'\n')
    idle = path(cart,'idle')
    t,b = business.t,hollyhock.bracket
    pairs = [('Opening panel',oxalis.prologue.folder(mimosa.read())/'805.png',idle/'805-1.png'),
             ('Company setup',t.folder(wisteria.read(),'name')/'0.png',t.folder(cart,'name')/'0.png'),
             ('Tournament',b.folder(oxalis.read(),'draw')/'1200.png',b.folder(cart,'draw')/'1200.png'),
             ('World map',world.m.folder(world.w.base.read(),'travel')/'t18540.png',
              world.m.folder(cart,'travel')/'t18540.png')]
    body = """<h2>One playable cartridge</h2>
    <aside>All twelve updates rebuild Starflower byte for byte. The comparisons below use
    the last build before each feature and the same final cartridge in every right column.</aside>
    <p>The unattended title loop reached four fights, an army demonstration and the next
    opening in 17,360 frames. The company and tournament examples use assisted setups.
    All 44 business state checks and 50 graphics memory samples agree with Mimosa.
    The map tests cover 64 placements and 1,255 ticks of ordinary travel.</p>
    <details open><summary>Title loop on Starflower</summary><section>"""
    body += ''.join(pic(ROOT,idle/f'{n}.png',caption) for n,caption in
                    [(9810,'First fight'),(13230,'Army demonstration'),
                     (15660,'Return to title'),('805-2','Second eclipse')])
    body += """</section></details><p>Story dialogue, including tournament registration,
    continues in Phase 5. Natural routes, hardware and editorial review remain for Phase 7.</p>"""
    links = [('Progress',r.WORK/'cumin/progress.html'),('Build',starflower.ROOT/'index.html'),
             ('Evidence',evidence),('Directory',mimosa.ROOT/'index.html'),('Credits',snowdrop.ROOT/'index.html'),
             ('Army drills',meadowsweet.ROOT/'index.html')]
    page = checkpoint.report(ROOT,'Phase 4 · Starflower',body,pairs,links,results['cartridge'])
    (ROOT/'index.html').write_text(page)
    return results


if __name__=='__main__':
    print(json.dumps(report(),indent=2))
