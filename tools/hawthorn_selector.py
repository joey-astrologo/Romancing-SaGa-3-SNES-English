"""Keep the shared actor selector on Laurel's schedule while allowing 00–02."""
from concurrent.futures import ThreadPoolExecutor
from . import hawthorn as h, forest_outcome as forest, item_forest as items
from .remaster import check

ROOT=h.r.WORK/'hawthorn-selector'
CART=h.ROOT/'actor/test.sfc'
CONTROL=h.r.WORK/'laurel/clean/forest'
SHA='2a7c482f27e8bfaa3a43d85e9d3aa6b69454c8ae2712525cd039f60f1df9b563'


def edits(image):
    check(h.r.sha(image)==h.SHA,'Expected Hawthorn')
    check(image[0x5dfb42:0x5dfb4b]==bytes.fromhex('c220a5d62000ffb02b') and
          image[0x5dfb76:0x5dfb7b]==bytes.fromhex('7afa186000'),'Unexpected selector')
    # Caller is A8. Compare only the menu byte, balance the two slow bus
    # reads with BIT #0 (preserves carry), then widen for the party guards.
    # Relative branches within the guard block keep the same displacements.
    code=bytes.fromhex('a5d6 c903 8900 c220 b02b')+image[0x5dfb4b:0x5dfb7a]
    return [(0x5dfb42,code)]


def apply(image):
    result=h.join(image,image,edits(image))
    check(h.r.sha(result)==SHA,'Changed selector image')
    return result


def battle(root,image,i):
    items.capture(root,'forest',image,i,follow=True)
    return compare(root,i)


def compare(root,i):
    a,b=CONTROL/str(i),root/'forest'/str(i)
    left=forest.record(a,h.laurel.SHA,i)
    right=forest.record(b,SHA,i)
    check(left==right,f'Forest state changed on item {i}')
    for name in items.frames(i,True,None).values():
        check((a/(name+'.png')).read_bytes()==(b/(name+'.png')).read_bytes(),
              f'Changed {name} after item {i}')
    return forest.compare(left,right,i)


def menu(root,image,mode,*,candidate=SHA):
    check(h.r.sha(image)==candidate,'Wrong selector')
    h.levels.costs.spell_menu.capture(root/mode/'trial',image,script='larch_levels.lua',
                                      last=h.levels.MODES[mode],tavern_hold=5850,arrival_hold=8430)


def replay(root,image):
    check(h.r.sha(image)==SHA,'Wrong selector')
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(battle,root,image,i) for i in range(8)]
        jobs+=[pool.submit(menu,root,image,mode) for mode in h.levels.MODES]
        for job in jobs:
            job.result()


def verify_menu(root,image,mode,reference=h.ROOT/'actor/levels',*,candidate=SHA,funds=False,dispatch=None):
    """Compare the rendered result, input, queue and field state to Hawthorn."""
    src,dst=(d/mode/'trial' for d in (reference,root))
    check(h.r.sha(image)==candidate,'Wrong selector image')
    for d,sha in ((src,h.SHA),(dst,candidate)):
        check((d/'sha256.txt').read_text().strip()==sha and
              (d/'initial.srm').read_bytes()==b'\xff'*8192,'Wrong selector replay source')
    for name in ('states.tsv','trace.tsv'):
        check((src/name).read_bytes()==(dst/name).read_bytes(),f'Changed {mode} {name}')
    check((dst/'trace.tsv').read_text().splitlines()[-1].split()==[str(h.levels.MODES[mode]),'done','0'],
          'Truncated menu trace')
    def beam(path):
        return [(f,y,v) for f,y,hc,v in (map(int,row.split()) for row in (path/'beam.tsv').read_text().splitlines())]
    logs=beam(src)
    if dispatch is None:
        check((src/'draw.tsv').read_bytes()==(dst/'draw.tsv').read_bytes(),'Changed draw log on '+mode)
    else:
        logs=dispatch(src,dst,mode,logs)
    check(len(logs)>3000 and logs==beam(dst),'Changed blanking line on '+mode)
    frames=h.levels._frames(mode)
    for f in frames:
        for ext,n in (('party',1280),('vram',65536),('oam',544)):
            a,b=[(d/f'{f}.{ext}').read_bytes() for d in (src,dst)]
            if funds and ext=='vram':
                from . import catalpa,beech
                check(candidate in (catalpa.SHA,*beech.compact_profiles()),'Unexpected Funds panel')
                # The party wallet tiles live for five more frames. Menu
                # references remain in VRAM after the tiles are reused.
                a=catalpa.funds.expected(a,image,100,90 if f<h.levels.START[mode]+5 else 210)
            check(len(a)==n and a==b,f'Changed {mode} {ext} at {f}')
    # Re-run the pixel checks against the unmodified pre-level control.
    before=reference/mode/'base'
    titles=h.levels.digits.target.sources(image)
    slots={f+60:i%6 for i,f in enumerate(range(h.levels.START[mode],h.levels.PAGES[mode][0],90))}
    slots.update({f+330:(4 if mode=='skills' else 3) for f in h.levels.PAGES[mode]})
    for f,i in slots.items():
        h.levels._actor(image,titles,before,dst,f,i)
    return dict(frames=len(frames),states=len((dst/'states.tsv').read_text().splitlines()),
                panels=len(slots),lists=h.levels._lists(mode,before,dst,image))


def verify(root,image):
    check(h.r.sha(image)==SHA,'Unexpected selector candidate')
    rows=[compare(root,i) for i in range(8)]
    return dict(forest=rows,frames=sum(x['frames'] for x in rows),
                menus={key:verify_menu(root,image,key) for key in h.levels.MODES})
