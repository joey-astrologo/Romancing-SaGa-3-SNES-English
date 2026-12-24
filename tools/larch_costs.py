"""Compact high-resolution cost fields on Larch."""
from concurrent.futures import ThreadPoolExecutor
from . import larch_menus, spell_menu, wind_dart, name_entry, skill_linden
from .remaster import check

r=larch_menus.r
ROOT=r.WORK/'larch-costs'
CART=larch_menus.CART
BASE=larch_menus.SHA
SHA='0b93ddbd4ff3a10271be8b38dad413c8d995eb1d314812e5e54f614b75bc7a67'
digits=larch_menus.digits


def capture(root,image):
    def run(mode):
        spell_menu.capture(root/mode,image,script='larch_costs.lua',last=16940 if mode=='skills' else 15240,
                           tavern_hold=5850,arrival_hold=8430)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,('skills','spells')))


def entries(image):
    rows=[wind_dart.lookup(image,key) for key in range(256)]
    check(max(row[-1] for row in rows if row and row[-1]!=255)==18,'Unexpected maximum cost')
    return bytes(int(bool(row and row[-1]<20)) for row in rows)


def edits(image):
    check(r.sha(image)==BASE,'Wrong Larch parent')
    code=name_entry.assemble('larch_costs')
    art=digits.atlas(image)
    check(image[0x5db6c0:0x5db6c0+len(art)]==art and len(code)<=512,'Changed cost layout')
    check(image[0x52e7f]==107 and image[0x456300:0x456305]==bytes.fromhex('c220ad2837'),'Changed return')
    out=[(0x5dfc00,code),(0x5dfe00,entries(image))]
    for p,data in out:
        check(image[p:p+len(data)]==image[p-0x400000:p-0x400000+len(data)],'Occupied cost mirror')
    for pc,old,new in ((0x5472f,'08e220a2d025','082200fc5dea'),(0x548cc,'640f20a8cb','2230fc5dea'),
                       (0x5f4af,'22006345','22b0fc5d')):
        check(image[pc:pc+len(bytes.fromhex(old))]==bytes.fromhex(old),'Changed call')
        out.append((pc,bytes.fromhex(new)))
    return sorted(out)


def apply(image):
    out=bytearray(image)
    for p,data in edits(image):
        out[p:p+len(data)]=data
    trial=digits.target.pine.join.banner.checksum(out)
    check(r.sha(trial)==SHA,'Changed cost candidate')
    return trial


def mapped(value):
    """Queue pair and VRAM pair for 0 through 19, leaving the leading zero blank."""
    from struct import pack
    check(0<=value<20,'Cost does not fit')
    tens,units=divmod(value,10)
    a=0x2362 if tens else 0x2000
    b=0x2366+4*units if units<4 else 0x23e8+4*(units-4)
    c=a+2*tens
    return pack('<4H',a,c,b,b+2),pack('<4H',a,b,c,b+2)


def _fields(image,ids):
    for i,key in enumerate(ids):
        row=wind_dart.lookup(image,key)
        if key!=255 and row and row[-1]<20:
            yield i,row[-1]


def _beam(path,start,last):
    rows=[tuple(map(int,line.split())) for line in (path/'beam.tsv').read_text().splitlines()]
    if last==15100:
        rows=[row for row in rows if row[0]<15033]
        last=15033
    check([(f,v) for f,_,_,v in rows]==[(f,v) for f in range(start,last) for v in (128,15)],
          'Unexpected forced blank transitions')
    check(all((225<=y<262 or (y in (0,11) and v==15)) and 0<=x<1364 for _,y,x,v in rows),
          'Unexpected scanline during screen change')
    return {f:(y,x) for f,y,x,v in rows if v==15}


def nested(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(spell_menu.capture,root/name/'forget',data,script='larch_costs.lua',
                          last=15110,tavern_hold=5850,arrival_hold=8430)
              for name,data in [('base',base),('costs',image)]]
        for job in jobs:
            job.result()


def _screens(before,after,base,skills):
    from PIL import Image,ImageChops
    loaded=(before/'initial.bin').read_bytes()
    if skills:
        records={k:loaded[:55]+bytes(ids)+loaded[63:] for k,ids in skill_linden.PAGES.items()}
        ids=skill_linden.PAGES
        check(loaded==records['natural'],'Unexpected original Skills')
    else:
        records=wind_dart.records(loaded)
        ids={key:data[63:71] for key,data in records.items()}
    sets=[]
    for key,record in records.items():
        for p in (before,after):
            check((p/(key+'.bin')).read_bytes()==record,'Wrong actor state on '+key)
        fields=dict(_fields(base,ids[key]))
        sets.append(fields)
        if not skills:
            wind_dart.check_field(before/(key+'.png'),'squall' if key=='restore' else key)
        with Image.open(before/(key+'.png')) as a, Image.open(after/(key+'.png')) as b:
            left,right=a.convert('RGB'),b.convert('RGB')
        check(left.size==right.size==(512,448),'Wrong list resolution')
        for j,value in fields.items():
            top=(110 if skills else 94)+32*j
            box=(208,top,240,top+32)
            ink={(i%32,i//32):rgb for i,rgb in enumerate(right.crop(box).getdata()) if rgb==(8,8,8)}
            expected=digits.pixels(base,skill_linden.packet(j,value)[1])
            check(ink==expected,f'Misaligned cost for {key} row {j+1}')
            left.paste(right.crop(box),box)
        # The character walks in place. Mesen's screenshot can sample a neighboring pose.
        if key in ('squall','restore'):
            pose=(40,22,88,86)
            left.paste(right.crop(pose),pose)
        check(ImageChops.difference(left,right).getbbox() is None,'Changed non-cost art on '+key)
    return sets


def _vram(before,after,base,skills,pages):
    start,stride,delay,addr,last=((13620,480,5,0x99da,16930) if skills else (13680,360,7,0x999a,15230))
    art=digits.atlas(base)
    atlas=art[:64]+art[576:]
    active={}
    total=0
    for first,page in zip(range(start,last,stride),pages):
        for tick in (*range(30),40,116,180,250,310,390):
            f=first+tick
            if tick>=stride or f>=last:
                continue
            for ext,n in (('party',1280),('vram',65536)):
                a,b=[(p/f'{f}.{ext}').read_bytes() for p in (before,after)]
                check(len(a)==len(b)==n and (ext!='party' or a==b),f'Wrong {ext} at {f}')
            expected=bytearray(a)
            if f>=start+delay:
                expected[0x7620:0x7760]=atlas[:320]
                expected[0x7e80:0x8000]=atlas[320:]
            for j in range(8):
                pos=addr+128*j
                # Leaving Spells can clear the upper and lower rows separately.
                for half in (0,1):
                    p=pos+64*half
                    span=slice(4*half,4*half+4)
                    if tick==delay+j//3:
                        active[p]=page.get(j)
                    value=active.get(p)
                    if value is None:
                        continue
                    if a[p:p+4]!=skill_linden.packet(j,value)[1][span]:
                        check(tick!=delay+j//3,'Cost appeared on a different frame')
                        active[p]=None
                        continue
                    expected[p:p+4]=mapped(value)[1][span]
            check(expected==b,f'Wrong list graphics or map at {f}')
            total+=1
    return total


def _common(before,after,base,image,last):
    for p,rom in ((before,base),(after,image)):
        check((p/'sha256.txt').read_text().strip()==r.sha(rom),'Wrong cartridge recording')
    a,b=[(p/'trace.tsv').read_bytes() for p in (before,after)]
    check(a==b and a.decode().splitlines()[-1]==f'{last+10}\tdone\t0','Changed event or input timing')
    a,b=[(p/'drawing.tsv').read_text().splitlines() for p in (before,after)]
    check([line for line in a if ' C548CE ' not in line]==b,'Changed drawing trace')
    if last==15100:
        fade=[[line for line in (p/'beam.tsv').read_text().splitlines() if int(line.split()[0])>=15033]
              for p in (before,after)]
        check(len(fade[0])==61 and fade[0]==fade[1],'Changed exit fade')
    left,right=[_beam(p,13400,last) for p in (before,after)]
    shifted=[f for f in left if left[f][0]!=right[f][0]]
    check(all(225<=left[f][0]<=253 and 225<=right[f][0]<=259 for f in shifted),
          'Delayed transitions or late cost transfer')
    return shifted


def _list(root,base,image,skills):
    mode='skills' if skills else 'spells'
    a,b=[root/side/mode for side in ('base','costs')]
    shifted=_common(a,b,base,image,16930 if skills else 15230)
    pages=_screens(a,b,base,skills)
    expected=[]
    file='costs.tsv' if skills else 'cost.tsv'
    for line in (a/file).read_text().splitlines():
        fields=line.split()
        if fields[1]=='C548CE':
            continue
        if skills and fields[1]=='C548D1':
            key,value=int(fields[3]),int(fields[5])
            if wind_dart.lookup(base,key):
                check(wind_dart.lookup(base,key)[-1]==value,'Changed lookup')
                line=line[:-16]+mapped(value)[0].hex().upper()
        expected.append(line)
    check((b/file).read_text().splitlines()==expected,'Changed cost calls or queue')
    start,step=(13624,480) if skills else (13686,360)
    check(shifted==[start+step*i for i in range(len(pages))],'Wrong digit upload schedule')
    return dict(screens=len(pages),fields=sum(map(len,pages)),transfers=shifted,
                frames=_vram(a,b,base,skills,pages))


def gallery(root):
    pairs=[
        ('skills','double','Golden Dragon and Monsoon Slash','Assisted loadout. The costs 12 and 10 keep the same right edge as the lower single digits.'),
        ('spells','170','Dragon’s Descent','Assisted loadout. Compare 18 at the bottom. Wind Dart at the top misses the category scan. Its stray 22 stays untouched.'),
        ('forget','14650','Artful Slash on the right','After forgetting Artful Slash, the test enables relearning. Both columns use the same numerals.'),
        ('skills','natural','Khalid’s original Skills','Ordinary controller input. Parry, Artful Slash and Sweep show 0, 2 and 0.'),
        ('spells','squall','Thomas’s Squall','Original school spell. Its separate level display stays unchanged.'),
        ('skills','forced','Category misses','The two forced IDs at the top still have the original stray mark and 14. Only supported rows use compact costs.'),
    ]
    html=['''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Larch · Skills and Spells</title>
<style>body{background:#151a22;color:#f6eddf;margin:auto;padding:1rem;max-width:1080px;font:17px/1.45 system-ui}
p{max-width:74ch}article{display:flex;gap:12px}figure{margin:0;flex:1;min-width:0}
img{max-width:100%;image-rendering:pixelated;display:block}h2{margin-bottom:0}figcaption{color:#f0c378;margin-bottom:.5em}
@media(max-width:650px){article{display:block}figure{margin-bottom:1em}}</style>
<h1>High-resolution Skills and Spells</h1>
<p>Original Mesen frames from Larch and the private trial. The trial spaces the digits ten pixels apart at 512 × 448. Both columns have the same values. Open any image to inspect the full frame.</p>''']
    for mode,key,title,note in pairs:
        html.append(f'<section id="{key}"><h2>{title}</h2><p>{note}</p><article>')
        for side,caption in (('base','Larch · 16 pixels'),('costs','Trial · 10 pixels')):
            path=f'{side}/{mode}/{key}.png'
            html.append(f'<figure><figcaption>{caption}</figcaption><a href="{path}">'
                        f'<img src="{path}" alt="{title} on {caption}"></a></figure>')
        html.append('</article></section>')
    (root/'index.html').write_text('\n'.join(html),encoding='utf-8')


def _nested(root,base,image):
    """Track both cost columns and every help, sprite, actor and cursor sample."""
    from PIL import Image,ImageChops
    before,after=[root/k/'forget' for k in ('base','costs')]
    shifted=_common(before,after,base,image,15100)
    check(shifted==[13624,14312,14525,14732],'Unexpected redraw schedule')
    left,right=[(p/'live.bin').read_bytes() for p in (before,after)]
    size=5796
    check(len(left)==len(right)==1481*size,'Incomplete list movement')
    for f in range(13620,15101):
        offset=(f-13620)*size
        data=bytearray(left[offset:offset+size])
        ids=[15,17,110] if f<14311 else [15,110] if f<14731 else [15,110,17]
        check(data[0x237:0x23f]==bytes(ids).ljust(8,b'\xff'),'Incorrect forget or relearn')
        fields=[]
        if f>=13625:
            costs=[0,2,0] if f<14313 else [0,0] if f<14733 else [0,0,2]
            fields.extend((0x1da+128*j,cost) for j,cost in enumerate(costs))
        if 14526<=f<14737:
            fields.append((0x178,2))
        for pos,value in fields:
            old=skill_linden.packet(0,value)[1]
            new=mapped(value)[1]
            for half in (0,1):
                index=3748+pos+64*half
                span=slice(4*half,4*half+4)
                check(data[index:index+4]==old[span],'Unexpected original price')
                data[index:index+4]=new[span]
        check(data==right[offset:offset+size],f'Changed menu during forget or relearn on {f}')
    with Image.open(before/'14650.png') as a, Image.open(after/'14650.png') as b:
        first,second=a.convert('RGB'),b.convert('RGB')
    for x,y,value in ((208,110,0),(208,142,0),(448,78,2)):
        box=(x,y,x+32,y+32)
        ink={(i%32,i//32):rgb for i,rgb in enumerate(second.crop(box).getdata()) if rgb==(8,8,8)}
        check(ink==digits.pixels(base,skill_linden.packet(0,value)[1]),'Incorrect relearn digit')
        first.paste(second.crop(box),box)
    check(not ImageChops.difference(first,second).getbbox(),'Visible change outside relearn digits')
    return dict(frames=len(left)//size,transfers=shifted)


def verify(root,base,image):
    check(apply(base)==image,'Wrong Larch costs build')
    return dict(skills=_list(root,base,image,True),spells=_list(root,base,image,False),
                forget=_nested(root,base,image))


def replay(root,base,image):
    check(apply(base)==image,'Wrong Larch costs build')
    capture(root/'base',base)
    capture(root/'costs',image)
    nested(root,base,image)


if __name__=='__main__':
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT)
    opts=parser.parse_args()
    base=CART.read_bytes()
    image=apply(base)
    if opts.capture:
        replay(opts.output,base,image)
    report=verify(opts.output,base,image)
    gallery(opts.output)
    print(json.dumps(report,indent=2))
