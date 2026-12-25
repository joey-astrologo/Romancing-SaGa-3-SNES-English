"""Power-on replays of event 840 and extra live-name stress tests."""
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
from . import dill as d
from .remaster import check

s,r,storm=d.s,d.r,d.storm
FIRST=(1120,1198,1490,1739,1770,1829,1888,2249,2429,2459,2519)
AFTER=(2890,4200)
POINTS=FIRST+(2549,2579,2621,2636,2666)+AFTER
OLD=FIRST+(2578,2608,2668)+AFTER
NAMES=('W','I','Li','WWWWWWWW')
HEROES=('katarina','monika')


def record(root):
    def one(case):
        hero,tag,edit=case
        offset=600 if hero=='monika' else 0
        old=tag=='control'
        presses=[] if old else [(2609+offset,2673+offset,255)]+[
            (n+offset,n+offset+4,8)for n in (2622,2637,2669)]
        storm.capture(root/tag,s.read() if old else d.read(),hero,
                      OLD if old else POINTS,presses,edit)
    with ThreadPoolExecutor(3)as pool:
        jobs=[(h,t,'')for h in HEROES for t in ('control','trial')]
        list(pool.map(one,jobs+[('monika',n,n)for n in NAMES]))


def boxes(name):
    p=storm.PAGES
    laughs=tuple(' '*((144-storm.a.batch.width(p[n][0][0])+4)//8)+p[n][0][0] for n in (58535,58540))
    target=('Make absolutely certain','that '+name,'is detained.')
    return {
        1120:[(16,127,224,['This weather surely bodes ill.'])],
        1198:[(16,127,224,['This weather surely bodes ill.','...I pray all is well with my brother.'])],
        1490:[(96,135,144,['What was that noise from','the throne room?','Is someone there?'])],
        1739:[(16,31,144,storm.STRIKE)],
        1770:[(16,31,144,storm.STRIKE),(96,135,144,['Indeed. An opportunity like','this will never present','itself again.'])],
        1829:[(16,15,224,p[58462][0])],
        1888:[(16,15,224,sum(p[58462],())[-4:])],
        2249:[(16,71,224,p[58493][0])],
        2429:[(48,127,144,p[58513][0])],
        2459:[(48,127,144,sum(p[58513],())[-3:])],
        2519:[(48,71,144,[laughs[0]]),(48,143,144,[laughs[1]])],
        2549:[(48,55,144,(laughs[0],)+p[58549][0])],
        2579:[(48,55,144,sum(p[58549][:2],())[-3:])],
        2621:[(48,55,144,target)],
        2636:[(48,55,144,target),(48,143,144,(laughs[1],)+p[58565][0])],
        2666:[(48,55,144,target),(48,127,144,sum(p[58565],()))],
    }


def ink(folder,name,offset):
    from PIL import Image
    count=0
    for tick,windows in boxes(name).items():
        with Image.open(folder/f't{tick+offset}.png')as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Unexpected storm video mode')
        for x,y,w,rows in windows:
            for j,line in enumerate(rows):
                points,width=storm.a.name_window.latin.compose(line,storm.a.batch.FONT)
                actual={(a,b)for a in range(max(w-8,width))for b in range(16)
                        if im.getpixel((x+a,y+j*16+b))==(255,255,255)}
                check(width<=w and actual==points,
                      f'Incorrect storm lettering {name} {tick} {line!r} {len(points-actual)} missing {len(actual-points)} extra')
                count+=1
    return count


def verify(root):
    info=storm.event(s.read(),full=True,wide=True)
    image=d.read()
    check(info['waits']==[0x538a6c,0x538aac] and len(info['stops'])==14 and
          all(image[pc-2:pc]==b'\x2b\x20' for pc in info['waits']) and
          all(image[pc]==0x2c for pc in info['stops']),'Unexpected storm controls')
    def rows(tag,hero):
        dest=root/tag/hero
        control=tag=='control'
        check((dest/'sha256.txt').read_text()==(s.SHA if control else d.SHA),'Wrong storm cartridge')
        offset=600 if hero=='monika' else 0
        frames=OLD if control else POINTS
        check({p.name for p in dest.glob('*.png')}=={f't{n+offset}.png'for n in frames},'Missing storm page')
        stream=[line.split()for line in (dest/'storm.tsv').read_text().splitlines()]
        check([int(x[0])for x in stream]==list(range(980,4200+offset)),'Missing storm frame')
        tape=storm.keys(hero)
        for row in stream:
            tick=int(row[0])
            key=tape[tick]
            if not control and 2609<=tick-offset<2673:
                key=storm.button(tick,offset) or 255
            check(len(row)==12 and int(row[9])==key,'Unexpected storm button')
        return stream
    cases={}
    for hero in HEROES:
        offset=600 if hero=='monika' else 0
        original=rows('control',hero)
        for tag in ('trial',*NAMES) if offset else ('trial',):
            after=rows(tag,hero)
            dest=root/tag/hero
            name=tag if tag!='trial' else 'Luna' if offset else 'Monika'
            changed=[]
            for x,y in zip(original,after):
                tick=int(x[0])
                check(x[:2]+x[7:9]==y[:2]+y[7:9],'Changed event, hero or RNG')
                if x[10:]!=y[10:]:
                    changed.append(tick)
            check(changed==([] if tag=='trial' else list(range(2800,3400))),'Different party state')
            stops=info['waits']+info['stops']
            spans=[(pc,len(list(g))) for pc,g in groupby(int(x[2],16)for x in after) if pc in stops]
            check([pc for pc,n in spans]==stops and [n for pc,n in spans[:2]]==[66,68]
                  and all(n>0 for pc,n in spans),'Skipped storm text')
            check(all((dest/f't{n+offset}.png').read_bytes()==(root/'control'/hero/f't{n+offset}.png').read_bytes()
                      for n in (1490,*AFTER)),'Unexpected change outside translated pages')
            count=ink(dest,name,offset)
            check(count==51,'Incomplete storm rows')
            cases[name]=dict(rows=count,frames=len(after),pages=len(spans),timed=[n for pc,n in spans[:2]])
    return dict(records=10,cases=cases)


def gallery(root):
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dill · The storm over Loanne</title><style>
body{background:#11252c;color:#f5f0df;font:17px/1.55 system-ui;margin:auto;max-width:1070px;padding:4%}
a,small{color:#a1dfcd}h1,h2{color:#ffdb9e;font:normal 2em Georgia}h1{font-size:clamp(40px,6vw,78px)}
img{width:100%;image-rendering:pixelated}section{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr))}
figure{margin:0}figcaption{padding-bottom:.3em}p{max-width:74ch}</style>
<main><small>ROMANCING SAGA 3 / DILL / 840</small><h1>The storm over Loanne</h1>
<p>Ten new Steam passages complete the scene. These captures follow Katarina from power-on.
The wider window gives each of Monika’s first two sentences its own line. Both pauses retain their original length.
<a href="../../../dill-storm/layout.html">Compare the layout and reading time</a>.</p>
<p>The chancellor and the marquis each need an extra press to show the complete text.
The Japanese column repeats the corresponding page for those continuations.</p>''']
    def picture(label,path):
        check((root/path).exists(),'Missing storm capture')
        return f'<figure><figcaption>{label}</figcaption><a href="{path}"><img alt="{label}" loading="lazy" src="{path}"></a></figure>'
    for title,tick,before in [('The storm',1120,1120),('A prayer',1198,1198),('Tonight',1739,1739),
            ('The marquis',1829,1829),('Loanne',1888,1888),('The claim',2249,2249),
            ('A request',2429,2429),('The chancellor',2459,2429),('Laughter',2519,2519),
            ('Loyalty',2549,2578),('A loose end',2579,2578),('The order',2621,2578),
            ('The reply',2636,2608),('The trump card',2666,2668)]:
        page.extend([f'<h2>{title}</h2><section>',picture('Sage',f'control/katarina/t{before}.png'),
                     picture('Dill',f'trial/katarina/t{tick}.png'),'</section>'])
    page.append('<h2>Names in the same sentence</h2><p>Each word gap measures five pixels. The last four runs substitute names in memory for this exchange.</p><section>')
    for label,path in [('Default · Monika','trial/katarina/t2621'),('Typed · Luna','trial/monika/t3221'),
                       *(('Assisted · '+n,n+'/monika/t3221')for n in NAMES)]:
        page.append(picture(label,path+'.png'))
    (root/'index.html').write_text(''.join(page)+'</section></main></html>')


def monika(folder):
    """Check the complete controller route, including the post-camp fight."""
    import zlib
    wide=folder.name=='WWWWWWWW'
    offset=510 if wide else 600
    first=590+offset
    before=s.FINAL/('routes/monika' if folder.name=='monika' else 'keyboard/camp/monika/'+folder.name)
    check((folder/'sha256.txt').read_text().strip()==d.SHA and
          (before/'sha256.txt').read_text().strip()==s.SHA,'Mixed Monika replay')
    left,right=[zlib.decompress((p/'states.z').read_bytes())for p in (before,folder)]
    check(len(left)==len(right)==(37000-first)*1283,'Incorrect Monika duration')
    keys=[(i-offset,a,b)for i,(a,b) in enumerate(zip(left[1282::1283],right[1282::1283]),first)if a!=b]
    check(keys==[(t,8 if t<2622 or t>=2641 else 255,255 if t<2622 or t>=2641 else 8)
                 for t in (2609,2610,2611,2612,2622,2623,2624,2625,2637,2638,2641,2642)],
          'Unexpected change to Monika input')
    check(all(left[i:i+1282]==right[i:i+1282]for i in range(0,len(left),1283)),
          'Changed Monika party, time or random movement')
    files={'trace.tsv','states.z'}
    if folder.name=='monika':
        files.add('dialogue.tsv')
    for file in files-{'states.z'}:
        x,y=[(p/file).read_bytes().splitlines()for p in (before,folder)]
        check(len(x)==len(y)==37000-first,'Short Monika log')
        paths=[]
        for records in x,y:
            paths.append([k for k,g in groupby(row.split()[1:5]for row in records)])
        if file=='trace.tsv':
            check(paths[0]==paths[1],'Changed Monika steps')
        for tick,(a,b) in enumerate(zip(x,y),first):
            if a==b:
                continue
            aa,bb=a.split(),b.split()
            columns={k for k,(u,v)in enumerate(zip(aa,bb))if u!=v}
            check(len(aa)==len(bb) and aa[0]==bb[0]==str(tick).encode() and 815<=tick-offset<=4359 and
                  (columns<={2,3,4} if file=='dialogue.tsv' else columns<={3,4,5,6,10,11}) and
                  (tick-offset<=3473 or columns=={10}),'Changed Monika field')
    return files
