"""Equipment selector attributes using Yew's inventory numeral masks."""
from . import ash_digits as digits, spell_menu
from .remaster import check

r=digits.r
ROOT=r.WORK/'yew-equipment'
ROM=r.WORK/'yew/trial/test.sfc'
CONTROL='f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c'


def capture(path,image):
    if path.parent.name=='julian':
        spell_menu.capture(path,image,script='yew_equipment.lua',last=14150,tavern_hold=5850,arrival_hold=8430)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    digits.target.pine.join.skills.creation_cedar.capture(path,image,0,driver='yew_equipment.lua')


def edits(image):
    check(r.sha(image)==CONTROL,'Expected Yew')
    code=digits.target.name_entry.assemble('yew_equipment')
    check(len(code)<256 and image[0x5dfb00:0x5dfc00]==image[0x1dfb00:0x1dfc00],'Code storage occupied')
    result=[(0x5dfb00,code)]
    for pc,old,new in ((0x53c04,'850620452e','2200fb5dea'),(0x53c74,'850620702e','2220fb5dea')):
        check(image[pc:pc+5]==bytes.fromhex(old),'Changed actor selection')
        result.append((pc,bytes.fromhex(new)))
    return sorted(result)


def apply(image):
    out=bytearray(image)
    for pc,data in edits(image):
        out[pc:pc+len(data)]=data
    result=digits.target.pine.join.banner.checksum(out)
    check(r.sha(result)==SHA,'Unexpected Equipment digest')
    return result


SHA='0925d3acf20a7d8a7c4b262e712a4fdf314a03fbdc538f2be1c0e76776bd6513'
MODES=('normal','bag','wide','julian')
LIMITS={'normal':9420,'bag':10620,'wide':8820,'julian':14144}
CLEAR={'normal':8940,'bag':8100,'wide':8640,'julian':14140}
OVERWRITE={'normal':9360,'bag':8370,'wide':8790,'julian':14150}
VALUES=(0,8,9,10,11,20,22,28,33,40,50,65,77,88,99)


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==image and r.sha(image)==SHA,'Unexpected Yew Equipment image')
    with ThreadPoolExecutor(2) as pool:
        for mode in MODES:
            jobs=[pool.submit(capture,root/mode/name,cart) for name,cart in (('base',base),('trial',image))]
            for job in jobs:
                job.result()


def _frames(mode):
    start=13440 if mode=='julian' else 7980
    if mode=='julian':
        points={14140}
    else:
        points=set(range(7950,LIMITS[mode]+1,30))
    for i in range(7 if mode in ('wide','julian') else 1):
        points.update(start+90*i+j for j in (*range(17),60))
    return sorted(points)


def _states(mode,path):
    if mode=='julian':
        return (path/'states.tsv').read_text().splitlines()
    return [f'{t} {v}' for t,k,v in r.read_trace(path) if k=='state']


def _timing(mode,left,right):
    states=_states(mode,left)
    first=13430 if mode=='julian' else 7800
    check(states==_states(mode,right) and [int(v.split()[0]) for v in states]==list(range(first,LIMITS[mode]+1)),
          'Changed control state, cursor, timing or field return')
    if mode=='julian':
        check((left/'trace.tsv').read_bytes()==(right/'trace.tsv').read_bytes(),'Changed Julian opening')
    else:
        def dispatch(path):
            return [(t,v[:18]) for t,k,v in r.read_trace(path)
                    if k=='draw' and v[:6] in ('C53C02','C53C09','C53C72','C53C79','C53CB4')]
        calls=dispatch(left)
        check(calls==dispatch(right) and len(calls)==dict(normal=9,bag=3,wide=15)[mode],
              'Changed recipient navigation or draw return frame')
        if mode=='normal':
            screens=[(t,v[:6]) for t,k,v in r.read_trace(right) if k=='draw' and v.startswith(('5DF95A','C52E45'))]
            check(screens==[(7982,'5DF95A'),(8793,'5DF95A'),(9122,'C52E45')],'Changed Equipment or Skills selection')
        if mode=='wide':
            def fixtures(path):
                return [tuple(map(int,v.split())) for _,k,v in r.read_trace(path) if k=='assist']
            expected=[(i,j,VALUES[(7*i+j)%15],(i+j)%3) for i in (0,1,2,3,4,5,0) for j in range(7)]
            check(fixtures(left)==fixtures(right)==expected,'Unexpected width fixture')
    def beam(path):
        rows=[tuple(map(int,s.split())) for s in (path/'beam.tsv').read_text().splitlines()]
        check(len(rows)==dict(normal=2820,bag=5220,wide=1620,julian=1414)[mode],'Missing screen blank data')
        return rows
    old,new=beam(left),beam(right)
    check([(t,v) for t,y,h,v in new]==[(t,v) for t,y,h,v in old],'Changed brightness schedule')
    def late(rows):
        return {(t,y,v) for t,y,h,v in rows if y<225}
    removed={ (13448 if mode=='julian' else 7988,11,15) }
    if mode=='normal':
        removed.add((8799,11,15))
    check(late(old)-late(new)==removed and not late(new)-late(old),'New visible blanking or missed entry')
    return len(states)


def _words(vram):
    return b''.join(vram[j:j+4] for j in range(0x932a,0x96aa,64))


def _remap(vram):
    out=digits._labels(vram[0x9000:0x9700],0x9000)
    for j in range(0x32a,0x6aa,128):
        pair=digits.mapped(out[j:j+4]+out[j+64:j+68])
        out[j:j+4]=pair[:4]
        out[j+64:j+68]=pair[4:]
    return out


def _video(mode,left,right,image):
    frames=_frames(mode)
    start=13440 if mode=='julian' else 7980
    end_map={'normal':9150,'bag':9300}.get(mode,LIMITS[mode]+1)
    first=(right/f'{start+60}.vram').read_bytes()
    masks=digits.atlas(image)
    labels=digits.target.digits.labels()
    previous=[]
    dynamic=[]
    for f in frames:
        a,b=[(d/f'{f}.vram').read_bytes() for d in (left,right)]
        check(len(a)==len(b)==65536,'Truncated VRAM')
        old,new=[(d/f'{f}.party').read_bytes() for d in (left,right)]
        check(len(old)==1280 and old==new,'Changed actor, equipment or bag')
        if f<start+5:
            check(a==b,'Unexpected early difference')
            continue
        if f<CLEAR[mode]:
            check(b[0x2540:0x2a00]==masks,'Missing digit masks')
        if f<start+9:
            # The original first draws Japanese, then overlays English.
            # The new path sends its masks first and draws English directly.
            check(a[:0x2000]==b[:0x2000] and a[0x30c0:0x9000]==b[0x30c0:0x9000]
                  and a[0x9700:]==b[0x9700:],'Changed graphics on entry')
            check(b[0x2000:0x2a00]==first[0x2000:0x2a00],'Wrong first upload')
            if f>=start+7:
                check(b[0x2a00:0x30c0]==labels and b[0x9000:0x9700]==first[0x9000:0x9700],
                      'Incomplete English selector')
            check((_words(b)==_words(first))==(f>=start+6),'Changed first attribute upload')
            continue
        expected=bytearray(a)
        if f<end_map:
            expected[0x9000:0x9700]=_remap(a)
        if f<CLEAR[mode]:
            check(a[0x2540:0x2c00]==labels,'Unexpected old labels')
            expected[0x2540:0x30c0]=masks+labels
            if not dynamic or dynamic[-1][1]!=a[0x2000:0x2540]:
                dynamic.append((f,a[0x2000:0x2540]))
            if not previous or previous[-1][1]!=_words(a):
                previous.append((f,_words(a)))
        elif f<OVERWRITE[mode]:
            # Last three hidden cells persist until the next menu upload.
            expected[0x3000:0x30c0]=labels[-192:]
        check(expected==b,f'Unexpected video memory change at {mode} {f}')
    if mode in ('julian','wide'):
        expected=[start+9]
        if mode=='julian':
            expected.extend(start+90*i+3 for i in range(1,7))
        check([t for t,_ in dynamic]==expected,'Changed dynamic tile timing')
        check([t for t,_ in previous]==[start+9]+[start+90*i+4 for i in range(1,7)],
              'Changed actor transition timing')
    return len(frames)


def _screens(mode,left,right,image,titles):
    from PIL import ImageChops
    start=13440 if mode=='julian' else 7980
    selectors={start+60+90*i:i%6 for i in range(7 if mode in ('wide','julian') else 1)}
    adjacent=[]
    if mode=='normal':
        selectors[8880]=0
        adjacent=[8160,8220,8400,8550,8640,8760,9150]
    elif mode=='bag':
        adjacent=[9330,9780,10020]
    for f in [*selectors,*adjacent]:
        a,b=[digits.target.status_panel.screenshot(d,str(f)) for d in (left,right)]
        diff=ImageChops.difference(a,b)
        if mode=='normal' and 8100<=f<=8760:
            diff.paste(0,(32,14,104,90))
            # The moving glove overlaps the bottom of the Armor heading.
            if f in (8550,8640):
                diff.paste(0,(60,234,92,262))
        else:
            diff.paste(0,(32,29,112,422 if mode in ('julian','wide') else 98))
        if f in selectors:
            slot=selectors[f]
            packet=_words((left/f'{f}.vram').read_bytes())
            actor=(right/f'{f}.party').read_bytes()[slot*128:]
            if mode=='wide':
                values=[digits._attribute(packet[i:i+8]) for i in range(0,56,8)]
                check(values==[(str(VALUES[(7*slot+j)%15]),0x2000+((slot+j)%3)*1024) for j in range(7)],
                      'Wrong assisted stat or color')
            if mode=='julian':
                check(actor[0]==(0,1,2,3,4,6)[slot],'Unexpected Julian party')
            digits._screen(image,b,packet)
            digits.target.check_panel(image,titles,actor,b)
            diff.paste(0,(336,190,368,414))
        check(not diff.getbbox(),f'Unexpected Equipment graphics at {f} near {diff.getbbox()}')
    def snapshot(frame):
        return (right/f'{frame}.party').read_bytes()
    if mode=='normal':
        check(snapshot(8160)[0x4b]==169 and snapshot(8160)[0x32e:0x330]==bytes([255,0]) and
              snapshot(8760)[0x4b]==255 and snapshot(8760)[0x32e:0x330]==bytes([169,1]),'Silk Shirt transfer failed')
    if mode=='bag':
        check(snapshot(9330)[26]==1 and snapshot(9330)[0x32e:0x330]==bytes([224,2]) and
              snapshot(10020)[26]==26 and snapshot(10020)[0x32e:0x330]==bytes([224,1]),'Skill Salts use failed')
    return len(selectors),len(adjacent)


def verify(root,base,image):
    check(apply(base)==image and r.sha(image)==SHA,'Unexpected equipment build')
    titles=digits.target.sources(image)
    report={}
    for mode in MODES:
        left,right=root/mode/'base',root/mode/'trial'
        filename='sha256.txt' if mode=='julian' else 'image.sha256'
        for path,digest in ((left,CONTROL),(right,SHA)):
            check((path/filename).read_text().strip()==digest and (path/'initial.srm').read_bytes()==r.fills()['FF'],
                  'Unexpected equipment inputs')
        states=_timing(mode,left,right)
        frames=_video(mode,left,right,image)
        panels,adjacent=_screens(mode,left,right,image,titles)
        report[mode]=dict(states=states,frames=frames,panels=panels,adjacent=adjacent)
    return report


def gallery(root=ROOT):
    base=ROM.read_bytes()
    stats=verify(root,base,apply(base))
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Equipment · Attribute spacing</title>
<style>body{background:#111d25;color:#f0f3ef;max-width:1056px;margin:auto;padding:2vw;font:17px/1.45 system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}p{max-width:78ch}
figure{margin:0}figcaption{color:#efcc83;font-weight:bold}img{display:block;width:100%;image-rendering:pixelated}
.zoom{overflow:hidden;aspect-ratio:120/232;max-width:300px;margin:auto}
.zoom img{width:426.666667%;transform:translate(-51.5625%,-41.071429%)}
@media(max-width:680px){section.full{grid-template-columns:1fr}}</style>
<main><h1>Equipment · Recipient attributes</h1>
<p>The same seven rows as Inventory now use ten-pixel spacing. The digits keep their original
shapes. The units move one pixel left and the tens move five pixels right.
Select any picture to open the full Mesen capture.</p>''']
    for mode,f,label,zoom in (
        ('julian',13500,'Julian · Original party',True),
        ('julian',13500,'Julian · Full screen',False),
        ('julian',13950,'Monika · Fifth switch',False),
        ('wide',8220,'Display test · Red 99 and single digits',True),
        ('wide',8400,'Display test · Blue 88 and red 99',False),
        ('normal',8160,'Katarina · Weapon and armor names',False),
        ('normal',8760,'After removing the Silk Shirt',False),
        ('normal',8880,'Back in Equipment · Both defenses are now zero',False),
        ('normal',9150,'Skills · Original spacing retained',False),
        ('bag',9780,'Inventory · Skill Salts raised WP from 1 to 26',False)):
        out.append(f'<h2>{label}</h2>')
        if mode=='wide':
            out.append('<p>Assisted values and colors test the two-digit display range. These are temporary display inputs, independent of normal stats.</p>')
        if mode=='bag':
            out.append('<p>The bag and current WP were prepared for this test. The game applied the item.</p>')
        out.append(f'<section class="{"close" if zoom else "full"}">')
        for key,name in (('base','Yew'),('trial','Prototype')):
            path=f'{mode}/{key}/{f}.png'
            spacing='10 px' if mode=='bag' or key=='trial' and (mode!='normal' or f==8880) else '16 px'
            if mode=='normal' and f in (8160,8760):
                spacing='item list'
            out.append(f'<figure><figcaption>{name} · {spacing} · {f}</figcaption><a href="{path}">'
                       f'<div class="{"zoom" if zoom else "capture"}"><img src="{path}" alt="{name} · {label}"></div></a></figure>')
        out.append('</section>')
    out.append(f'''<p>{sum(x['states'] for x in stats.values()):,} matched state samples ·
{sum(x['frames'] for x in stats.values())} pairs of video memory and party snapshots.
Control <code>{CONTROL[:8]}</code> · trial <code>{SHA[:8]}</code>.</p></main></html>''')
    page=root/'index.html'
    page.write_text('\n'.join(out))
    return page
