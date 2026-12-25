"""Isolated 10-pixel row numbers for the F03 Events journal."""
from concurrent.futures import ThreadPoolExecutor
import json
import re
from . import saffron_trial as q, chestnut_equipment as gear
from . import hemlock_aliases as alias, sycamore_events as events
from .remaster import check

r=q.r
ROOT=r.WORK/'basil-menu'
SHA='d608eb317db820bb98d76092aba2ac878fe51843dbd6a3638ebe360a81e73815'
ADJACENT={'before':[(1206,1382)],'after':[(2676,2822),(2946,3062)]}
MODES=('normal','many','blue','back')
RANGES=((0x65e300,256),(0x65e600,896),(0x65ec00,896))


def base():
    return q.read(q.TIMED/'A','A')


def tiles(image):
    original=gear.restore(image)[:896]
    digits=gear.ash_digits.atlas(image)
    check(r.sha(original)=='7a1f430a4e6df85117b0591f9ed82822642b565fbb433ac15bdb300f0e1028b0'
          and r.sha(digits)=='0bc382751e7657b874adb82abf83e5c5e2eb281722459fde7c82185591bd7529',
          'Changed digit or heading masks')
    return digits[:256]+digits[576:],original


def edits(image):
    stock=r.rom_bytes()
    check(len(image)==8<<20 and r.sha(image[0x57a42:0x57cbc])==
          '4853a9cc0108672a30f903d541c37098155512618e5936edd34dd2a26553f15d',
          'Wrong Events formatter')
    for a,b in ((0x3dfd46,0x3dfdc1),(0x3d4c40,0x3d4fe8),(0x5cba8,0x5cc4e)):
        check(image[a:b]==stock[a:b],'Changed journal data or numeric formatter')
    for p,n in RANGES:
        at=p-0x400000
        check(image[p:p+n]==image[at:at+n]==stock[at:at+n],'Occupied journal mirror')
    for match in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].[\xe0-\xef]\x65)',image,re.S):
        ptr=int.from_bytes(image[match.start()+1:match.start()+4],'little')
        check(not any(a<=ptr<a+n for a,n in RANGES),'Direct journal reference')
    program=gear.name_entry.assemble('basil_menu')
    check(len(program)==173 and r.sha(program)=='d86c69a0b4e3d05355030476f82ec48b3710157da3fc311367574765bd69ff3c',
          'Different journal hook offsets or code')
    masks,original=tiles(image)
    chunks=[(RANGES[0][0],program),(RANGES[1][0],masks),(RANGES[2][0],original)]
    for p,old,new in (
        (0x57abe,'8506e220','2200e365'),
        (0x57b27,'85a785a8','2210e365'),
        (0x57c49,'bd044fe8e8','2260e365ea')):
        check(image[p:p+len(old)//2]==bytes.fromhex(old),'Changed Events hook')
        chunks.append((p,bytes.fromhex(new)))
    return sorted(chunks)


def apply(image):
    return gear.yew.join(image,image,edits(image))


def capture(root,cart,mode):
    root.mkdir(exist_ok=True,parents=True)
    if mode in ADJACENT:
        seed=(alias.SAVES/'first/battery.bin').read_bytes()
        alias.capture(root/mode,cart,seed,driver='basil_menu_join.lua')
    else:
        gear.creation_cedar.capture(root/mode,cart,int(mode in ('many','back')),driver='basil_menu.lua')


def replay(root,control,image):
    check(apply(control)==image,'Wrong journal layer')
    pairs=[(root/key,cart,mode) for mode in (*MODES,*ADJACENT) for key,cart in [('control',control),('trial',image)]]
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(lambda args:capture(*args),pairs))


def schedule(mode):
    route=[(8376,0)]
    if mode=='many':
        route.extend((8460+60*n,n)for n in range(1,13))
        route.append((9360,11))
    if mode=='back':
        route.extend((8460+60*n,n)for n in range(1,11))
        route.extend((9126+18*n,9-n)for n in range(10))
    return route


def video(original,digits,rows):
    """Rebuild each 2 by 2 tile row reference from the actual unshifted code."""
    out=bytearray(original)
    atlas,restored=digits
    check(original[0x4320:0x46a0]==restored,'Unexpected prior Equipment graphics')
    out[0x4320:0x46a0]=atlas
    for index,n in enumerate(rows):
        if n is None:
            continue
        check(1<=n<=41,'Invalid journal row number')
        tens,unit=divmod(n,10)
        for column,(value,delta)in enumerate([(tens,44),(unit,64)]):
            tile=2+value*4 if value or column else 0
            for line in range(2):
                addr=0xa306+128*index+column*2+64*line
                before=0x2000+tile+(line*2 if tile else 0)
                check(int.from_bytes(original[addr:addr+2],'little')==before,'Wrong native number')
                if tile:
                    out[addr]+=delta
    return bytes(out)


def screen(left,right,frame,original,expected,rows):
    """Check every pixel, including the newly exposed blank strip."""
    a,b=[events._picture(p,frame)for p in (left,right)]
    check(a.size==b.size==(512,448),'Wrong high-resolution capture')
    paper,black=(181,173,148),(8,8,8)
    for j,n in enumerate(rows):
        for off in (0,1):
            start=0xa306+128*j+2*off
            if original[start]==0:
                continue
            old,new=[gear._mask(v,3+off,12+2*j,v[start])for v in (original,expected)]
            shift=(5 if not off else -1)-int(original[start]==30)
            check(new=={(x+shift,y)for x,y in old},'Different numeral shape')
            for pt in old|new:
                check(a.getpixel(pt)==(black if pt in old else paper),f'Source digit changed at {pt}')
                a.putpixel(pt,black if pt in new else paper)
    check(a.tobytes()==b.tobytes(),f'Changed journal lettering or spacing at {frame}')


def beam(a,b,visits,*,adjacent):
    def events(rows):
        for f,k,v in rows:
            if k=='beam':
                words=list(map(int,v.split()))
                yield (f,words[1],words[0]) if adjacent else (f,words[0],words[2])
    old,new=list(events(a)),list(events(b))
    stops={f:(234,240)if j==0 else (229,241)for pair in visits for j,f in enumerate(pair)}
    check(len(old)==len(new)>1000 and [(x,y) for x,y in zip(old,new)if x!=y]==
          [((f,prior,15),(f,after,15))for f,(prior,after)in stops.items()],
          'Unexpected display timing')
    return len(new)


def route(path,control,image,mode):
    old,new=[path/k/mode for k in ('control','trial')]
    many=mode in ('many','back')
    stop=9840 if many else 9160
    exit_frame=9482 if many else 8822
    route_list=schedule(mode)
    expected_rows=[(f+j,1+i+j)for f,i in route_list for j in range(6)]
    before,after=[r.read_trace(p)for p in (old,new)]
    for cart,d,trace in [(control,old,before),(image,new,after)]:
        check((d/'image.sha256').read_text().strip()==r.sha(cart),'Wrong journal cartridge')
        flags=(d/'input.bin').read_bytes()
        records=(d/'rows.bin').read_bytes()
        check(records==events.select(cart,flags) and
              (len(records)==36 if many else records==(b'\0\0'if mode=='blue'else b'\0\1')),
              'Wrong objective list')
        if mode in ('normal','many'):
            events._check(d,cart,many=many)
        check([(f,v)for f,k,v in trace if k=='list']==
              [(f,f'{pos} {len(records)//2}')for f,pos in route_list],'Wrong scroll sequence')
        check([(f,v)for f,k,v in trace if k=='number']==
              [(f+j,f'3 {12+j*2} 2 {i+j+1}')for f,i in route_list for j in range(6)],
              'Incorrect formatter arguments')
    for file in ('initial.srm','progress.bin','rows.bin','input.bin'):
        check((old/file).read_bytes()==(new/file).read_bytes(),'Changed journal inputs')
    reads=[(f,k,v)for f,k,v in after if k in ('readStart','readEnd')]
    check(reads==[(8375,'readStart','65E600 65E34B'),(8375,'readEnd','65E97F'),
                 (exit_frame-1,'readStart','65EC00 65E34B'),(exit_frame-1,'readEnd','65EF7F')]
          and all(k not in ('unexpectedRead','readStart','readEnd')for f,k,v in before),
          'Unexpected journal ROM reads')
    def comparable(trace,trial):
        for f,k,v in trace:
            if k in ('beam','readStart','readEnd'):
                continue
            if k=='row':
                v=v.split()[:6]
            if k=='map':
                fields=v.split()
                words=['00FF','0000']
                if trial:
                    words=['2190'if fields[0]in ('C57AC5','C57B2B')else '21FF','0380']
                check(fields[6:8]==words,'Secondary transfer changed')
                v=fields[:6]+fields[8:9]
            yield f,k,v
    check(list(comparable(before,False))==list(comparable(after,True)),'Different state or dispatch')
    states=[f for f,k,v in after if k=='state']
    check(states==list(range(7830,stop+1))and after[-1]==(stop,'done',str(stop)),'Missing samples')
    count=beam(before,after,[(8376,exit_frame)],adjacent=False)
    digits=tiles(control)
    snapshots=set(range(8340,stop+1,60))
    frames=snapshots|set(range(8374,8387))|set(range(8820,8842))
    if many:
        frames.update(range(9480,9502))
    pictures=[]
    for f in sorted(frames):
        a,b=[(p/f'{f}.ppu').read_bytes()for p in (old,new)]
        check(len(a)==65536+544+512,'Incomplete video state')
        active=8377<=f<=exit_frame
        rows=[None]*6
        if active:
            for index,(tick,value)in enumerate(expected_rows):
                if tick+2<=f:
                    rows[index%6]=value
        expected=video(a,digits,rows)if active else a
        check(expected==b,f'Changed graphics at {mode}/{f}')
        if f in snapshots:
            x,y=[(p/f'{f}.bin').read_bytes()for p in (old,new)]
            check(len(x)==1280 and x==y and y[0x4aa]&15==2,'Changed progress, party or items')
            # At 9240 the reverse route is in the middle of the redraw.
            # The exact video memories above include that transition.
            if active and (mode,f)!=('back',9240):
                screen(old,new,f,a,b,rows)
                pictures.append(f)
    return dict(states=len(states),rows=len(expected_rows),video=len(frames),party=len(snapshots),
                screens=pictures,beam=count)


def adjacent(path,control,image,mode):
    left,right=[path/k/mode for k in ('control','trial')]
    seed=(alias.SAVES/'first/battery.bin').read_bytes()
    before,after=[r.read_trace(p)for p in (left,right)]
    visits=ADJACENT[mode]
    extra=[(f,'C5F4AF 2190 0380 '+val) for pair in visits for f,val in zip(pair,['00E2','0000'])]
    for d,rows,cart in [(left,before,control),(right,after,image)]:
        check((d/'initial.srm').read_bytes()==(d/'final.srm').read_bytes()==seed
              and (d/'sha256.txt').read_text()==r.sha(cart),'Wrong battery or adjacent-menu image')
        uses=[(f,v.split())for f,k,v in rows if k=='use']
        check([(f,int(words[3],16))for f,words in uses if words[0]=='C57C40']==
              [(f+j,j+1)for f,_ in visits for j in range(6)],'Wrong numbers on re-entry')
        check([(f,words[0])for f,words in uses if words[0]in ('C57AC5','C57B2B')]==
              [(f-1,pc)for pair in visits for f,pc in zip(pair,['C57AC5','C57B2B'])],
              'Changed entry or exit')
        for f,words in uses:
            if words[0]=='C5F4AF':
                continue
            if d==right and words[0] in ('C57AC5','C57B2B'):
                check(words[1:3]==['2190','0380'],'Missing number transfer')
            else:
                check(words[1].endswith('FF'),'Busy secondary transfer')
    def unchanged(trace):
        return [(f,k,v)for f,k,v in trace if k not in ('beam','use')]
    check(unchanged(before)==unchanged(after) and after[-1]==(3360,'done','3360'),
          'Changed controller or party state')
    states=[f for f,k,v in before if k=='state']
    check(states==list(range(680,3361)),'Incomplete adjacent-menu samples')
    def transfers(trace):
        return [(f,v)for f,k,v in trace if k=='use'and v.startswith('C5F4AF')]
    original=transfers(before)
    check(len(original)==7 and transfers(after)==sorted(original+extra),'Changed adjacent uploads')
    count=beam(before,after,visits,adjacent=True)
    times=[300,*range(720,3361,60)]
    digits=tiles(control)
    screens=[]
    for f in times:
        a,b=[(d/f'{f}.vram').read_bytes()for d in (left,right)]
        x,y=[(d/f'{f}.party').read_bytes()for d in (left,right)]
        check(len(x)==1280 and x==y and len(a)==65536,'Changed adjacent party')
        if any(start<f<=end for start,end in visits):
            slots=list(range(1,7))
            expected=video(a,digits,slots)
            screen(left,right,f,a,expected,slots)
            screens.append(f)
        else:
            expected=a
        check(expected==b,f'Adjacent VRAM changed on {mode} at {f}')
    return dict(states=len(states),rows=6*len(visits),video=len(times),party=len(times),screens=screens,
                beam=count)


def verify(root,control,image):
    check(apply(control)==image,'Changed journal composition')
    routes={m:route(root,control,image,m)for m in MODES}
    routes.update({m:adjacent(root,control,image,m)for m in ADJACENT})
    totals={k:sum(v[k]for v in routes.values())for k in ('states','rows','video','party','beam')}
    totals['screens']=sum(len(v['screens'])for v in routes.values())
    return dict(control=r.sha(control),trial=r.sha(image),cases=routes,totals=totals)


def gallery(root,control,image):
    result=verify(root,control,image)
    (root/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Events · Compact row numbers</title>
<style>
body{max-width:1100px;margin:2rem auto;padding:0 1rem;background:#171922;color:#f4e8d3;font:17px/1.5 system-ui}
h1,h2,strong,a{color:#ffdc93}h2{font-size:1.25rem;margin:2rem 0 .25rem}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}p{max-width:91ch}
</style><h1>Events · Compact row numbers</h1>
<p>Compare the two digits at the left of each journal entry. The original shapes now sit ten
pixels apart at 512 pixels wide. The heading, objective wording and colors are unchanged.</p>
<p>The scrolling demonstration supplies temporary progress flags to select 18 real objectives.
The original flags return before play resumes. Katarina’s ordinary list has one objective.</p>''']
    for mode,f,caption in (
        ('many',9240,'Rows 13–18 · assisted scrolling'),
        ('many',8880,'Rows 7–12 · the transition to two digits'),
        ('back',9300,'Rows 1–6 · after rapid scrolling back from 10–15'),
        ('normal',8520,'Katarina · ordinary opening'),
        ('blue',8520,'Katarina · assisted blue objective'),
        ('after',3000,'Myules · second visit after Equipment, Skills and Spells')):
        check(f in result['cases'][mode]['screens'],'Gallery frame was not verified')
        page.append(f'<h2>{caption}</h2><section>')
        for side,title in [('control','Original · 16 pixels'),('trial','Compact · 10 pixels')]:
            file=f'{side}/{mode}/{f}.png'
            page.append(f'<figure><figcaption><strong>{title}</strong> · {f}</figcaption>'
                        f'<a href="{file}"><img alt="{title}" src="{file}"></a></figure>')
        page.append('</section>')
    page.append(f'''<p>Six paired menu routes · <a href="checks.json">Verification results</a>
· {result['control'][:10]} to {result['trial'][:10]}</p></html>''')
    (root/'index.html').write_text('\n'.join(page))
    return result
