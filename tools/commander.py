"""Commander Mode battle panels and strategy selection."""
from . import gladiolus as base, spell_menu, checkpoint
from .remaster import check
r=base.r
ROOT=r.WORK/'commander'


def capture(cart,key,buttons):
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'start.mss').exists():
        (folder/'start.mss').write_bytes((r.WORK/'aspen3/cases/forest/start.mss').read_bytes())
    with (folder/(key+'.txt')).open('x') as f:
        f.write(buttons)
    spell_menu.capture(folder/key,cart,script='commander.lua',last=10560+60*len(buttons))


def run(cart,plans):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda key:capture(cart,key,plans[key]),plans))


def labels(cart):
    from contextlib import closing
    import sqlite3
    from . import menu_formation_help as m
    stock=r.rom_bytes()
    for a,z in [(0,320),(0x58c0,0x5906),(0x9ad4,0x9b06)]:
        check(cart[0x3d0000+a:0x3d0000+z]==stock[0x3d0000+a:0x3d0000+z],'Commander source')
    result={i*10:(n,104)for i,n in enumerate(m.forms.pair.menu.formations(cart)) if n}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        def text(i):
            return db.execute("SELECT en FROM strings WHERE category='system' AND id=?",(i,)).fetchone()[0]
        for j in range(7):
            result[0x140+10*j]=(text(261+j),120)
        check(text(253)=='Strategy.' and text(260)=='Strategy: ','Strategy title')
        result.update({0x190:(text(246),88),0x198:(text(247),64),0x1a0:(text(245),120),
                       0x1a8:(text(253)[:-1],64),0x1b8:(base.opening.entries(cart)['fusion'][1],80)})
    return result


def layout(cart):
    from . import menu_formation_help as m, name_entry
    import struct
    taken=[(p%65536,p%65536+len(d))for p,_,d in m.changes(m.base.read()) if p>>16==0x70]
    gaps=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x70,0x8100,0x8800,reserved=taken)
    code=name_entry.assemble('commander')
    check(len(code)<=0x400,'Commander code spill')
    table=bytearray(0x1c0)
    data={0x708100:code}
    # A frame spent drawing menus no longer advances the battle random cursor.
    # Match the native row costs using the original count of one- or two-byte glyphs.
    def ticks(pc,n):
        raw=cart[pc:pc+n]
        pos=count=0
        while pos<n and raw[pos]!=0x50:
            pos+=1+(raw[pos]<0x24)
            count+=1
        return max(1,count)
    data[0x708600]=b''.join(struct.pack('<H',1700*ticks(0x3d0280+i*8,8)) for i in range(256))
    stored={}
    for x,(name,limit) in labels(cart).items():
        width=checkpoint.batch.width(name)
        span=(width+7)//8*8
        check(span<=limit,'Commander overflow '+name)
        if name not in stored:
            rows=m.forms.pair.packet(name,span)
            ptr=checkpoint.fit(gaps,len(rows))
            data[0x700000+ptr]=rows
            stored[name]=ptr
        addr=stored[name]
        if x<0x140:
            wait=1985*ticks(0x3d0000+x,10)
        elif x<0x190:
            wait=4650 if x!=0x168 else 6550
        else:
            wait={0x190:2200,0x198:15600,0x1a0:15800,0x1a8:1400,0x1b8:17100}[x]
        struct.pack_into('<HHHH',table,x,addr,addr+2*span,2*span-1,wait)
    data[0x708400]=bytes(table)
    return data


def changes(cart):
    import struct
    h=bytes.fromhex
    draws={0x8100:[0x2289a,0x2ead8],0x8140:[0x2342f,0x235f2],0x8160:[0x2326f,0x234bb,0x2efa6],
           0x8240:[0x228f8]}
    writes=[(pc,h('22daaafe'),struct.pack('<BHB',0x22,address,0x70)) for address,pcs in draws.items() for pc in pcs]
    writes.extend([(0x23c79,h('2200685e'),h('22008370')),(0x2278c,h('a902'),h('a907')),(0x227bc,h('2285b5fe'),h('22002b64')),
                   (0x227ff,h('2285b5fe'),h('22008270')),
                   (0x2324e,h('a903'),h('a906')),(0x23255,h('a906'),h('a904')),
                   (0x2344f,h('a902'),h('a908')),(0x23490,h('a902'),h('a904'))])
    return writes+[(pc,cart[pc:pc+len(d)],d) for pc,d in layout(cart).items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


CASES={'ordercost':'YDrbDa','movescost':'DrbDDDrb','packtime':'RDDrbL',
       'lastrow':'YUrbb','tactics':'YDDrbaa..........','orderturn':'YDaa............',
       'roster':'bDrbba.........','compare':'brbDarb...........','turn':'a..............',
       'packuse':'RDrbLa............'}


def sample(cart,keys=CASES):
    run(cart,{key:CASES[key] for key in keys})


def title(cart,key='title'):
    from . import menu_formation_help as m
    m.hemlock_aliases.capture(ROOT/r.sha(cart)[:8]/key,cart,m.forms.seeds()['six'],driver='commander_title.lua')


def audit(cart):
    import struct
    from . import battle_lists as lists, battle_loot as loot, redwood_formation as forms
    records=labels(cart)
    for offset,(text,limit) in records.items():
        a,b,last,wait=struct.unpack_from('<HHHH',cart,0x708400+offset)
        width=(last+1)//2
        raw=b''.join(cart[0x700000+p:0x700000+p+last+1] for p in (a,b))
        check(0<wait<20000 and 0<width<=limit and width%8==0 and
              raw==forms.packet(text,width),'Commander artwork '+text)
    check(lists.audit(cart)['records']==403 and loot.audit(cart)['slots']==256,'Shared art')
    for idx,name in loot.names(cart).items():
        n=cart[0x638200+8*idx]+1
        check(len(loot.rows(name)[0])<=2*lists.moves.INTERIOR[n],'Item width')
    forms_count=sum(x<0x140 for x in records)
    return dict(formations=forms_count,strategies=7,headings=4,skills=64,items=256,fusion=1)


def folders(cart,key,source=ROOT):
    return [source/h[:8]/key for h in (base.SHA,r.sha(cart))]


def ordinary(cart):
    from . import battle_lists
    frames=0
    for key,count in [('spear',460),('flee',600)]:
        a,b=folders(cart,key,battle_lists.ROOT)
        for p,h in zip((a,b),(base.SHA,r.sha(cart))):
            check((p/'sha256.txt').read_text().strip()==h,'Wrong ordinary capture')
        for file in ('state.bin','video.bin'):
            raw=(a/file).read_bytes()
            check(len(raw)>0 and raw==(b/file).read_bytes(),'Shortcut '+key)
        check((b/'state.bin').stat().st_size==2308*count,'Incomplete recording')
        frames+=count
    return frames


def states(cart):
    total=0
    for key,seq in CASES.items():
        a,b=folders(cart,key)
        for folder,h in zip((a,b),(base.SHA,r.sha(cart))):
            check((folder/'sha256.txt').read_text().strip()==h and
                  (folder.parent/(key+'.txt')).read_text()==seq,'Wrong buttons '+key)
        def clocks(folder):
            rows=[line.split()[:-1] for line in (folder/'clock.tsv').read_text().splitlines()
                  if any(s in line for s in ('screen',' w','C22A5F'))]
            check(sum(row[1]=='screen'for row in rows)==len(seq)+2,'Missing clock samples')
            return rows
        check(clocks(a)==clocks(b),'Battle clocks or commands changed '+key)
        for t in range(10550,10551+60*len(seq),60):
            raw=(a/f'{t}.bin').read_bytes()
            check(len(raw)==2118 and raw==(b/f'{t}.bin').read_bytes(),'Battle state '+key+' '+str(t))
            total+=1
    a,b=folders(cart,'leader')
    for folder,h in zip((a,b),(base.SHA,r.sha(cart))):
        check((folder/'sha256.txt').read_text().strip()==h and
              'title\t9AFB 0405' in (folder/'trace.tsv').read_text(),'Wrong leader')
    for f in ('initial.srm','1300.bin','1380.bin','1530.bin','1650.bin','trace.tsv'):
        check((a/f).read_bytes()==(b/f).read_bytes(),'Leader changed '+f)
    return total


def visuals(cart):
    from . import latin, batch
    from PIL import Image
    count=0
    def rows(key,t,lines):
        nonlocal count
        img=Image.open(folders(cart,key)[1]/f'{t}.png').convert('RGB')
        for row,s in enumerate(lines):
            if not s:
                continue
            top=7 if row==0 else 31+16*(row-1)
            left=34 if key=='packtime' and row else 32
            ink=latin.compose(s,batch.FONT)[0]
            # The unavailable Fusion spell dims when the cursor returns.
            white=156 if key=='movescost' and t==11030 and row==5 else 222
            check(all(img.getpixel((left+x,top+y))==(white,)*3 for x,y in ink),f'Missing {s} in {key} at {t}')
            count+=1
    rows('leader',1530,('Desert Lance','Commander Mode'))
    for t in (10550,10730,11030):
        rows('movescost',t,('Formation Skill','Desert Lance','Delayed Attack','X-Attack','Frenzied Counter','Fusion spell'))
    for t in (10610,10850):
        rows('packtime',t,('Backpack','Amentum','Khamsin','Quality Balm'))
        a,b=folders(cart,'packtime')
        rect=(142,31,170,79)
        check(Image.open(a/f'{t}.png').convert('RGB').crop(rect).tobytes()==
              Image.open(b/f'{t}.png').convert('RGB').crop(rect).tobytes(),'Backpack quantities')
    data=labels(cart)
    strategy=['Strategy']+[data[0x140+10*j][0]for j in range(7)]
    for key in ('ordercost','lastrow'):
        rows(key,10610,strategy)
        rows(key,10790,strategy)
    rows('lastrow',10730,strategy[:-1]+['Flee'])
    rows('compare',10730,(None,'Free For All','Whirlwind',"Hunter's Gambit",'Desert Lance'))
    return count
