"""The 36 active objectives in the field Events menu."""
from concurrent.futures import ThreadPoolExecutor
from . import chamomile as base, hemlock_aliases as driver, redwood_formations as forms
from . import checkpoint, dogwood_journal as source, name_entry, shop_prompts, batch
from .remaster import check

r=base.r
ROOT=r.WORK/'menu-objectives'
MODES=('normal','first','last')


def capture(cart):
    seed=forms.seeds()['one']
    folder=ROOT/r.sha(cart)[:8]
    def visit(case):
        driver.capture(folder/case,cart,seed,driver='menu_objectives.lua')
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(visit,MODES))

# Review copy for the SFC task list. Preserve the original progress distinctions.
TITLE, MORE = 'Events in Progress', 'More'
LABELS = (
    "Baron Godwin's Coup", "Go to the Marquis of Loanne's camp", "Visit Count Leonid, the vampire",
    'Search for Masquerade', 'Confront Baron Godwin', 'Find Gon in the Archfiend Palace',
    'Defeat the monster in the Sacrificial Cave', "Attack Buné's Lair",
    'Find the entrance beneath Vanguard', 'Find the orichalcum dolphin statue',
    'Seeking Genbu Mages', 'Speak with the Nefteans', 'Rescue Muse from the Dream Eater',
    'Pursue Maximus', 'Aim for 100 million aurums through trade',
    'Defeat Dophore through trade', 'Defeat the Abyss League through trade',
    'Find the kidnapped Monika', "Guard Monika on her way to marry the Duke of Zweig's son",
    "Marry the Duke of Zweig's son",
    '4 Abyss Gates left', '3 Abyss Gates left', '2 Abyss Gates left', '1 Abyss Gate left',
    'Defeat the monster at Arctic Lake', 'Retrieve the Holy Grail from Castle Leonid',
    'Attack the Zelnam Haunt', 'Destroy the Hyper Gold... Dragon Machine',
    'Go to the eastern gate', 'Final Battle',
    *(f'Follow the {color} butterfly to the Fire Fortress'
      for color in ('blue','purple','green','red','white','yellow')))


def masks(text,count,center=False):
    advance=batch.width(text)
    offset=1+(16*count-advance)//2 if center else 1
    data=bytearray(count*64)
    data[::2]=shop_prompts.cell_data(text,count,offset)
    return bytes(data)


def changes(cart):
    from struct import pack_into
    stock=r.rom_bytes()
    check(cart[source.TABLE:source.TABLE+936]==stock[source.TABLE:source.TABLE+936]
          and cart[0x3dfbea:0x3dfbf8]==stock[0x3dfbea:0x3dfbf8]
          and cart[0x3dfd46:0x3dfdc1]==stock[0x3dfd46:0x3dfdc1],'Changed journal source')
    check(cart[0x760000:0x770000]==stock[0x360000:0x370000] and cart[0x52e7f]==0x6b,
          'Changed journal mirror or native return')
    gaps=checkpoint.mirror_gaps(stock,cart,0x76,0x800,0xfb0)
    code=name_entry.assemble('menu_objectives')
    check(len(code)<=256 and code[:4]==bytes.fromhex('2200e365') and code[64:66]==bytes.fromhex('a9fd'),
          'Changed journal entry')
    slots=source.audit(source.PARENT.read_bytes())['records']
    check(len(slots)==len(LABELS)==36,'Incomplete journal')
    table=bytearray(936)
    writes=[(0x800,code),(0xcb0,masks(TITLE,10,True)+masks(MORE,2,True)),(0x900,table)]
    tiles={}
    for i,(row,text) in enumerate(zip(slots,LABELS)):
        cells=max(len(row['jp']),(batch.width(text)+15)//16)
        check(cells<=26 and batch.width(text)<=368,'Objective overflow')
        tiles[i]=masks(text,cells)
    for i,data in sorted(tiles.items(),key=lambda pair:-len(pair[1])):
        n=len(data)
        a=checkpoint.fit(gaps,n)
        pack_into('<HH',table,i*26,a,n-1)
        writes.append((a,data))
    return [(0x57abe,bytes.fromhex('2200e3652003de'),bytes.fromhex('22000876eaeaea')),
            (0x57c6e,bytes.fromhex('a9fd8577202dde'),bytes.fromhex('22400876eaeaea')),
            *((0x760000+a,stock[0x360000+a:0x360000+a+len(d)],bytes(d)) for a,d in writes)]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


SHA = '80dc1f62e219f1f67e0a929353556b4a4302251d57418bb92515d82b8f9acdd4'


def screen(before, after, mode, frame):
    from PIL import Image, ImageChops
    a,b=(Image.open(d/f'{frame}.png').convert('RGB') for d in (before,after))
    diff=ImageChops.difference(a,b)
    seen=set()
    if 1200<=frame<=2160:
        def ink(text,left,top,width,blue=False,center=False):
            box=(left,top,left+width,top+32)
            dx=(width-batch.width(text))//2 if center else 0
            points=shop_prompts.latin.compose(text,batch.FONT)[0] if text else []
            expected={(x+dx,y*2+i) for x,y in points for i in (0,1)}
            want=(0,0,255) if blue else (8,8,8)
            pixels=b.crop(box).load()
            actual={(x,y) for y in range(32) for x in range(width)
                    if pixels[x,y] in ((8,8,8),(0,0,255))}
            check(actual==expected and all(pixels[p]==want for p in expected),
                  f'{mode} {frame} {text!r} mismatch {len(expected)} vs {len(actual)}')
            diff.paste((0,0,0),box)
        ink(TITLE,176,62,160,center=True)
        offset=0 if mode=='normal' else (11 if frame==2160 else max(0,min(12,(frame-1320)//60)))
        for i in range(6):
            slot=(18 if mode=='last' else 0)+i+offset
            empty=mode=='normal' and i
            ink('' if empty else LABELS[slot],96,190+i*32,368,mode!='normal' and slot%2==0)
            if not empty:
                seen.add(slot)
        ink(MORE if mode!='normal' and offset<12 else '',240,382,32,True,True)
    check(diff.getbbox() is None,f'{mode} {frame} outside text {diff.getbbox()}')
    return seen


def verify(digest):
    seen=set()
    peak=states=images=0
    for mode in MODES:
        old,new=(ROOT/d[:8]/mode for d in (base.SHA,digest))
        def trace(folder,sha):
            check((folder/'sha256.txt').read_text().strip()==sha,'Wrong Events capture')
            for t,k,v in r.read_trace(folder):
                if k=='draw' and v.startswith(('C57AC5','C57C75')):
                    v=v.rsplit(' ',1)[0]
                yield t,k,v
        original=list(trace(old,base.SHA))
        check(original==list(trace(new,digest)) and original[-1][:2]==(2520,'done'),
              'Events state, draw or wait changed')
        check([t for t,k,v in original if k=='state']==list(range(1110,2521)),'Missing frames')
        states+=sum(k=='state' for t,k,v in original)
        peak=max(peak,max(int(v.split()[-1]) for t,k,v in r.read_trace(new)
                          if k=='draw' and v.startswith('C57C75')))
        for frame in range(1140,2521,60):
            name=f'{frame}.party'
            party=(old/name).read_bytes()
            check(len(party)==4096 and party==(new/name).read_bytes(),'Party mismatch')
            seen.update(screen(old,new,mode,frame))
            images+=1
    check(seen==set(range(36)) and peak<224,'Events coverage or draw deadline')
    return dict(states=states,pictures=images,objectives=len(seen),latest_scanline=peak)


def section(digest,stats):
    from html import escape
    rows=source.audit(source.PARENT.read_bytes())['records']
    copy=''.join(f'<tr><td>{i:02X}</td><td lang="ja">{escape(row["jp"])}</td>'
                 f'<td>{escape(label)}</td></tr>' for i,(row,label) in enumerate(zip(rows,LABELS)))
    summary=f"""<p>The ordinary save shows the first objective.
    Two assisted lists exercise every entry, both colors, scrolling to the end and returning.
    Only the test lists replace objective IDs in memory.</p>
    <p>All 36 labels, heading and footer match Bold pixel for pixel.
    {stats['states']:,} frames agree on menu state. {stats['pictures']} party samples and
    all pixels outside the labels match. The last row draw finished by scanline {stats['latest_scanline']}.</p>
    <details><summary>Review the 36 SFC objectives in both languages</summary>
    <table><tr><th>Slot</th><th>Original</th><th>English</th></tr>{copy}</table></details>"""
    pairs=[(caption,*(ROOT/d[:8]/mode/f'{frame}.png' for d in (base.SHA,digest)))
           for mode,frame,caption in [('normal',1260,'Katarina · ordinary save')]+[
           (mode,t,f'Assisted list · objectives {n+i+1}–{n+i+6}')
           for n,mode in [(0,'first'),(18,'last')] for i,t in [(0,1260),(6,1680),(12,2040)]]]
    return summary,pairs
