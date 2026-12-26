"""Strictly compare generated policy menus with the original options and costs."""
from PIL import ImageChops
from . import hibiscus_policy_run as run,hibiscus_check as panel,quince_check as routing
from .remaster import check

h,SEAT,ROOT=run.h,run.t.SEAT,run.ROOT/'aligned'
r=h.r
LOCAL=(150000,300000,600000,1200000,2500000)
COSTS=(LOCAL,LOCAL,(100000,200000,300000),(1000000,2000000,3000000),(9994390,20000000,30000000))
PRIMARY=(('FC6342','4D8259'),('FC637C','4D8299'),('FC6594','4D840E'),('FC6675','4D851C'),('FC6758','4D862A'))
SECONDARY=(('FC65BE','4D843F'),('FC669F','4D854D'),('FC6782','4D865B'))
pixel=panel.previous.pixels


def wait(rows,pc):
    ticks=[int(x[0])for x in rows if x[5]==pc]
    check(ticks and ticks==list(range(ticks[0],ticks[-1]+1)),'Missing or broken wait '+pc)
    return ticks[0]


def funds(ram):
    return int.from_bytes(ram[0xf31c:0xf320],'little')


def menu(image,labels,left,top,count,selected):
    box=(left,top,left+96,top+16*count)
    check(0<=selected<len(labels)<=count,'Wrong menu capacity')
    for i in range(count):
        rect=image.crop((left,top+16*i,left+96,top+16*i+16))
        visible={(j%96,j//96):c for j,c in enumerate(rect.getdata())if c[0]==255 and abs(c[1]-c[2])<=3}
        if i>=len(labels):
            check(not visible,'Text left after the last row')
            continue
        n=labels[i]
        text=h.LABELS[n]
        bullet=text.startswith('・')
        if bullet:
            text='・ '+text[1:]
        expected={(x-int(bullet),y)for x,y in h.batch.latin.compose(text,h.batch.FONT)[0]}
        check(visible.keys()==expected and len(set(visible.values()))==1,'Wrong option ink '+str(n))
        active=next(iter(visible.values()))[1]<255
        # The single remaining Quit row flashes through white on the second sample.
        check(active==(i==selected)or len(labels)==1,'Incorrect selection '+str(n))
    return box


def instruction(image):
    wanted={(16+x,159+16*i+y)for i,word in enumerate(h.HELP)for x,y in h.batch.latin.compose(word,h.batch.FONT)[0]}
    got={(x,y)for x in range(16,240)for y in range(143,207)if image.getpixel((x,y))==(255,255,255)}
    check(wanted==got,'Wrong diplomacy instruction')
    return 16,143,240,207


def lines(case):
    k=case.band
    costs=[cost for cost in COSTS[k]if case.funds>=cost]
    ids=lambda n:[line for line,_,_ in h.GROUPS[n]]
    if k<2:
        return ids(0x93d)[:len(costs)]+ids(0x93b+k),[]
    cities=ids(0x942+k)
    names=[n for i,n in enumerate(cities[:3])if not case.flags&(1<<i)]
    amounts=ids(0x947+2*(k-2))[:len(costs)]+[cities[4]] if 0<=case.target<len(names)else []
    return names+[cities[3]],amounts


def visuals(paths,case,tape,shots):
    names,prices=lines(case)
    seen=[]
    for tick in [*shots,len(tape)]:
        a,b=[pixel(d/f't{tick}.png')for d in paths]
        delta=ImageChops.difference(a,b)
        boxes=[]
        if case.band<2 and tick in (137235,137390):
            boxes.append(menu(b,names,16,23,6,max(0,case.option) if tick==137390 else 0))
            seen+=names
        if case.band>=2 and tick in (137235,137335):
            boxes.append(menu(b,names,16,39,4,max(0,case.target) if tick==137335 else 0))
            seen+=names
        if prices and tick in (137535,137690):
            boxes.extend([menu(b,prices,152,39,4,max(0,case.option)if tick==137690 else 0),instruction(b)])
            seen+=prices+[55500]
        for box in boxes:
            delta.paste((0,0,0),box)
        check(delta.getbbox()is None,f'Unexpected pixels {paths[1]} {tick} {delta.getbbox()}')
    return sorted(set(seen))


def counters(rows,sample,count):
    # Reconstruct the exact F000..F4FF bytes at every option-counter step
    # from the settled menu, the recorded clock and the possible row count.
    ram=bytearray(sample[0xf000:0xf500])
    observed=[]
    for tick in range(137100,137150):
        x=rows[tick-SEAT]
        ram[0x30a:0x30e]=int(x[10]).to_bytes(4,'little')
        for n in range(count+1):
            ram[0x4c2]=ram[0x4c2]&15|16*n
            if r.sha(ram)==x[12]:
                observed.append(n)
                break
        else:
            raise ValueError('Changed data beyond the Domestic row count')
    check(observed==sorted(observed)and set(observed)==set(range(count+1)),'Skipped a funding tier')
    return [137100+observed.index(j)for j in range(1,count+1)]


def pair(root,name,case,*,digests=(h.PARENT,h.SHA)):
    paths=[root/side/name for side in ('control','trial')]
    tape,shots=run.plan(case)
    (a,control),(b,trial)=[panel.trace(d,sha,tape,shots)for d,sha in zip(paths,digests)]
    if case.tap:
        threshold=(137145,137151)
        for rows,pc,opening in zip((a,b),PRIMARY[case.band],threshold):
            check(wait(rows,pc)+2==opening and
                  (rows[-1][5]=='53B0AC')==(case.tap+case.length>opening),'Unexpected cancel behavior')
        return dict(name=name,accepted=[x[-1][5]=='53B0AC'for x in (a,b)])
    names,prices=lines(case)
    domestic=case.band<2
    visible=len(names)-1
    entry=[wait(rows,pc)for rows,pc in zip((a,b),PRIMARY[case.band])]
    if domestic:
        offset=(-1,1,3,5,5,6)[visible]
    else:
        offset=(int(bool(case.flags&1))-int(bool(case.flags&4)))if case.band==4 else 0
    check(entry[1]-entry[0]==offset,'Different opening delay')
    if prices:
        check(wait(a,SECONDARY[case.band-2][0])==wait(b,SECONDARY[case.band-2][1]),'Moved donation input')
    for x,y in zip(a,b):
        check(x[:5]+x[7:8]+x[9:12]+x[14:]==y[:5]+y[7:8]+y[9:12]+y[14:],
              'Changed event, activity, inputs, scene, position, clock or random cursor')
        if x[12]!=y[12]or x[8]!=y[8]:
            check(domestic and 137100<=int(x[0])<137150 and x[1]=='93D'and
                  (x[8]==y[8]or (x[8],y[8])==('0','1')),'Unexpected stack or saved data difference')
    if domestic:
        times=[counters(rows,mem[137235],visible)for rows,mem in ((a,control),(b,trial))]
    else:
        times=[]
    start=trial[137235]
    stop=trial[len(tape)-1]
    check(funds(start)==case.funds and stop[0xf000:0xf500]==control[len(tape)-1][0xf000:0xf500],
          'Wrong funding or final state')
    available=names if domestic else prices
    paid=0<=case.option<len(available)-1
    cost=COSTS[case.band][case.option]if paid else 0
    check(funds(stop)==case.funds-cost,'Wrong treasury deduction')
    if not domestic:
        addr,shift=((0xf4e5,0),(0xf4e5,4),(0xf4e3,4))[case.band-2]
        added=h.TOWNS.index(names[case.target])%3 if paid else 0
        check(start[addr]>>shift&7==case.flags and
              stop[addr]>>shift&7==case.flags|(1<<added if paid else 0),'Wrong diplomatic target')
    evidence=visuals(paths,case,tape,shots)
    return dict(name=name,band=run.BANDS[case.band],entries=entry,rows=times,records=evidence,
                funds=case.funds,charged=cost,after=funds(stop),frames=len(a),screens=len(shots)+1)


def verify(root=ROOT):
    base=h.parent()
    info=h.event(base)
    cart=(root/'test.sfc').read_bytes()
    check(h.build(base)==cart and r.sha(cart)==h.SHA,'Wrong policy candidate')
    scans=routing.probes(root/'bank',h.SHA,info['marks'])
    original=routing.run.ROOT/'routing/selector'
    check((original/'sha256.txt').read_text().strip()==h.PARENT and
          (root/'selector/sha256.txt').read_text().strip()==h.SHA,'Wrong selector captures')
    want=(original/'lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        want[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(len(want)==3072 and want==(root/'selector/lookups.tsv').read_text().splitlines(),'Different selector')
    data,taps=[],[]
    for name,case in [*run.cases(),*run.extra(),*run.more()]:
        (taps if case.tap else data).append(pair(root,name,case))
    check(sorted({line for v in data for line in v['records']})==h.RECORDS,'Incomplete menu coverage')
    return dict(parent=h.PARENT,trial=h.SHA,events=info['events'],records=h.RECORDS,marks=len(info['marks']),
                probes=scans,visits=data,taps=taps,**{k:sum(v[k]for v in data)for k in ('frames','screens')})


def gallery(data,root=ROOT):
    from .fennel_preview import STYLE,pic
    import json
    check(data['trial']==h.SHA and len(data['records'])==32,'Incomplete policy report')
    items=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Domestic and Diplomacy</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / LOANNE / ASSISTED SNES9X VISITS</small>
<h1>Domestic and Diplomacy</h1>
<p>Both columns use the same controller buttons. The trial translates the price tiers, destinations, donation amounts and instructions. Choose a screenshot for its original size.</p>
<aside>The tests start from Julian’s throne checkpoint and set temporary access flags and balances. In some recordings the treasury changes after the status panel has been drawn, so the earlier Funds line still shows zero.</aside>
<nav><a href="#domestic">Domestic</a><a href="#cities">Destinations</a><a href="#amounts">Amounts</a><a href="#limit">The 10 million threshold</a></nav>''']
    def pair(name,tick,title):
        items.append(f'<p>{title}</p><section>'+''.join(pic(root,root/s/name/f't{tick}.png',title+' · '+caption)
                   for s,caption in [('control','Before'),('trial','English')])+'</section>')
    items.append('<h2 id="domestic">Domestic</h2>')
    pair('social-row2',137390,'Social Policy · Retail Price')
    pair('industry-row4',137390,'Industry · Outrageous')
    pair('social-cost1',137390,'Only two tiers affordable · Quit selected')
    items.append('''<details><summary>Input timing with every tier available</summary>
<p>The longer words add six drawing frames. A one-frame B at 137,145 works on the Japanese menu. The English menu finishes later and first accepts B at 137,151. Holding it for ten frames from the earlier time cancels both.</p>''')
    pair('social-tap137145-1',137145,'While the last row is being drawn')
    items.append('</details><h2 id="cities">Diplomatic destinations</h2>')
    for name,title in (('low','Low Power'),('average','Average'),('full','Full Power')):
        pair(name+'-pay2',137335,title)
    pair('full-hide2',137235,'Pidona unavailable · two destinations remain')
    pair('low-hide7',137235,'All three unavailable · only Quit remains')
    items.append('''<h2 id="amounts">Donations</h2>
<p>The entire instruction fits in the old status window. Each list opens on the same frame as the corresponding Japanese list.</p>''')
    for name,title in (('low','300,000'),('average','3 million'),('full','30 million')):
        pair(name+'-pay2',137690,'Donation of '+title)
    items.append('''<h2 id="limit">What “10 million” costs</h2>
<p>The SFC shows 1,000 units of 10,000. Steam says “10 million”. The original availability and payment commands both use 9,994,390. Both builds retain that amount.</p>''')
    pair('full-limit9994389',137535,'9,994,389 stored · no donation available')
    pair('full-limit9994390',137535,'9,994,390 stored · first donation available')
    pair('full-limit9994390',137935,'After payment · zero left')
    items.append('''<p>One aurum above this threshold leaves one. A treasury of 50,000,000 leaves 40,005,610 after the same donation. This inherited discrepancy is flagged for later review.</p>
<p><a href="results.json">All routes, amounts, row timings and sources</a></p></main></html>''')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(items))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
