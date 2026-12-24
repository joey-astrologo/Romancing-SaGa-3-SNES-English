"""Extend the Equipment selector and compact cost masks to Skills and Spells."""
from concurrent.futures import ThreadPoolExecutor
from . import larch_costs as costs
from .remaster import check

r=costs.r
digits=costs.digits
defense=costs.larch_menus.defense
ROOT=r.WORK/'larch-levels'
BASE=costs.SHA
MODES={'skills':15020,'spells':16460,'wide':16460}


def original():
    return costs.apply(costs.CART.read_bytes())


def edits(image):
    check(r.sha(image)==BASE,'Expected Larch Costs')
    code=costs.name_entry.assemble('larch_levels')
    pc=0x5dff00
    check(len(code)<=64 and image[pc:pc+len(code)]==image[pc-0x400000:pc-0x400000+len(code)],
          'Occupied selector storage')
    out=[(pc,code)]
    for pc,old,new in ((0x5dfb46,'29ff00d02b','2000ffb02b'),(0x5537b,'a2d02f8e242b','2210ff5deaea'),
                       (0x553b4,'a20600','a26a03')):
        check(image[pc:pc+len(bytes.fromhex(old))]==bytes.fromhex(old),'Changed selector or starter')
        out.append((pc,bytes.fromhex(new)))
    return sorted(out)


def apply(image):
    out=bytearray(image)
    for pc,data in edits(image):
        out[pc:pc+len(data)]=data
    trial=digits.target.pine.join.banner.checksum(out)
    check(r.sha(trial)==SHA,'Changed Larch Levels image')
    return trial


def _pair(base,image):
    source=original()
    check(costs.larch_menus.larch.yew.join(base,source,edits(source))==image,'Wrong selector pair')


def replay(root,base,image,*,modes=None):
    _pair(base,image)
    with ThreadPoolExecutor(2) as pool:
        for mode in modes or MODES:
            last=MODES[mode]
            jobs=[pool.submit(costs.spell_menu.capture,root/mode/k,cart,script='larch_levels.lua',
                              last=last,tavern_hold=5850,arrival_hold=8430)
                  for k,cart in [('base',base),('trial',image)]]
            for job in jobs:
                job.result()


SHA='b77b7de903d21dda2e0a51cace84a7065ca81368b6bf3856e58bff349bdacf5e'
START={'skills':13470,'spells':13500,'wide':13500}
PAGES={'skills':(14460,),'spells':(14400,14760,15120,15480,15840)}
PAGES['wide']=PAGES['spells']
SCHOOLS=((3,),(0,4),(1,5),(2,4),(3,))


def _frames(mode):
    start=START[mode]
    picks=tuple(range(start,PAGES[mode][0],90))
    return sorted({f+i for f in picks for i in (*range(17),60)} |
                  {f+i for f in PAGES[mode] for i in (*range(20),60,120,210,*range(270,287),330)} |
                  {MODES[mode]-11})


def _map(old):
    data=bytearray(old)
    data[0x9000:0x9700]=defense.gear._remap(old)
    for i,pos in enumerate(defense.FIELDS):
        cell=old[pos:pos+4]+old[pos+64:pos+68]
        new=defense._remap(cell,i)
        data[pos:pos+4],data[pos+64:pos+68]=new[:4],new[4:]
    return data[0x9000:0x9700]


def _actor(image,titles,left,right,f,slot):
    from PIL import ImageChops
    old,new=[digits.target.status_panel.screenshot(p,str(f)) for p in (left,right)]
    previous,updated=[(p/f'{f}.vram').read_bytes() for p in (left,right)]
    actor=(right/f'{f}.party').read_bytes()[slot*128:(slot+1)*128]
    check(actor[0]==(0,1,2,3,4,6)[slot],'Unexpected actor')
    payload=digits.target.payload(image,titles,actor)
    check(previous[0x2000:0x2c00]==payload and updated[0x2000:0x2540]==payload[:0x540],
          'Invalid title or point graphics')
    check(updated[0x9000:0x9700]==_map(previous),'Wrong selector map')
    digits.target.check_panel(image,titles,actor,new)
    digits._screen(image,new,defense.gear._words(previous))
    packet=defense._packet(previous)
    levels=list(actor[37:42])+[v for v in actor[42:48] if v][:2]
    diff=ImageChops.difference(old,new)
    diff.paste(0,(32,29,112,422))
    diff.paste(0,(336,190,368,414))
    for i,(x,y) in enumerate(defense.BOXES):
        cell=packet[8*i:8*i+8]
        if i>=len(levels)+2:
            check(cell==defense.EMPTY,'Unassigned magic level')
            continue
        if i>=2:
            check(int(digits._attribute(cell)[0])==levels[i-2],'Level mismatch')
        box=(x,y,x+32,y+32)
        ink={(j%32,j//32):c for j,c in enumerate(new.crop(box).getdata())
             if c in digits.target.digits.lp.COLORS}
        check(ink==digits.pixels(image,cell),'Wrong defense or level pixels')
        diff.paste(0,box)
    check(not diff.getbbox(),'Adjacent changes on actor panel')
    return levels


def _timing(mode,left,right,base,image):
    for p,rom in ((left,base),(right,image)):
        check((p/'sha256.txt').read_text().strip()==r.sha(rom) and
              (p/'initial.srm').read_bytes()==r.fills()['FF'],'Wrong starting image or save')
    def paired(name):
        first,second=[(p/name).read_text().splitlines() for p in (left,right)]
        check(first==second,f'Changed input or state on {mode}: {name}')
        return [line.split() for line in first]
    check(paired('trace.tsv')[-1]==[str(MODES[mode]),'done','0'],'Incomplete menu replay')
    states=paired('states.tsv')
    check([int(row[0]) for row in states]==list(range(13430,MODES[mode]-9)),'Missing state samples')
    for j,tick in enumerate(range(START[mode],PAGES[mode][0],90)):
        check(states[tick+60-13430][-4:]==['01' if mode=='skills' else '02',f'{j%6:02X}','0B','02'],
              'Wrong actor or command')
    def draw(p):
        return [row.split()[:5] for row in (p/'draw.tsv').read_text().splitlines()
                if row.split()[1].startswith(('C53C','C553','C554','C547','C548'))]
    draws=draw(left)
    check(draws and draws==draw(right),'Changed selector, starter or list timing')
    def beam(p):
        return [tuple(map(int,row.split())) for row in (p/'beam.tsv').read_text().splitlines()]
    old,new=beam(left),beam(right)
    check([(f,v) for f,y,h,v in old]==[(f,v) for f,y,h,v in new] and len(old)>3000,
          'Changed brightness schedule')
    late=lambda rows:{(f,y,v) for f,y,h,v in rows if y<225}
    removed={(START[mode]+8,11,15)}|{(f+(279 if mode=='skills' else 283),11,15) for f in PAGES[mode]}
    check(late(old)-late(new)==removed and not late(new)-late(old),'Changed visible blanking')
    return dict(states=len(states),selectors=sum(v[1]=='C53C09' for v in draws),
                starters=sum(v[1]=='C553B4' for v in draws),late_removed=len(removed))


def _panel(expected,previous,settled,initial,frame,mode,masks,labels):
    entry=START[mode]
    offset=276 if mode=='skills' else 280
    if frame<entry+5:
        return
    if frame<MODES[mode]-11:
        if frame>=entry+7:
            expected[0x2a00:0x30c0]=labels
        expected[0x2540:0x2a00]=masks
    if frame<entry+9 or any(f+offset<=frame<f+offset+4 for f in PAGES[mode]):
        expected[0x2000:0x2540]=settled[0x2000:0x2540]
        end=_map(settled)
        if frame>=entry+7:
            expected[0x9000:0x9700]=end
        else:
            early=bytearray(initial[0x9000:0x9700])
            for row in range(6):
                for pos,n in ((0x1a8,2),(0x1b2,2),(0x1b8,2)) if row<2 else ((0x1aa,3),(0x1b2,3)):
                    i=pos+row*64
                    early[i:i+2*n]=end[i:i+2*n]
            if frame==entry+6:
                for i in range(0x32a,0x6aa,64):
                    for j in (i,i+16):
                        early[j:j+4]=end[j:j+4]
            expected[0x9000:0x9700]=early
        return
    expected[0x9000:0x9700]=_map(previous)


def _school_graphics(expected,frame,mode,costs_art):
    if mode=='skills' or frame<PAGES[mode][0]+6:
        return
    if frame==PAGES[mode][0]+6:
        expected[0x7620:0x7760]=costs_art[:320]
        expected[0x7e80:0x8000]=costs_art[320:]
    for p,prior,new in ((0x999c,6,0x6a),(0x99dc,8,0x6c),(0x9a1c,6,0x6a),(0x9a5c,8,0x6c)):
        if expected[p:p+2]==bytes((prior,0x24)):
            expected[p:p+2]=bytes((new,0x27))


def _video(mode,left,right,image):
    masks=digits.atlas(image)
    labels=digits.target.digits.labels()
    first=START[mode]
    initial=(left/f'{first}.vram').read_bytes()
    frames=_frames(mode)
    for f in frames:
        for ext,n in (('party',1280),('oam',544),('vram',65536)):
            a,b=[(d/f'{f}.{ext}').read_bytes() for d in (left,right)]
            check(len(a)==len(b)==n and (ext=='vram' or a==b),f'Changed {ext} on {mode} at {f}')
        # When returning, titles and points transfer first. The levels follow
        # one frame later. The two assisted school rows make this observable.
        offset=277 if mode=='skills' else 281
        prior=max((page+330 for page in PAGES[mode] if page+offset<=f),default=first+60 if f<PAGES[mode][0] else PAGES[mode][0]-30)
        settled=(left/f'{prior}.vram').read_bytes()
        expected=bytearray(a)
        _panel(expected,a,settled,initial,f,mode,masks,labels)
        _school_graphics(expected,f,mode,masks[:64]+masks[576:])
        check(expected==b,f'Changed video on {mode} at {f}')
    return len(frames)


def _lists(mode,left,right,image):
    from PIL import ImageChops
    count=0
    for page,start in enumerate(PAGES[mode]):
        rows=() if mode=='skills' else SCHOOLS[page]
        mixed=mode=='wide' and page in (1,2,3)
        if rows:
            party=(right/f'{start}.party').read_bytes()
            actor=party[384:512]
            check(actor[0]==3 and tuple(i for i,v in enumerate(actor[42:48]) if v)==rows,
                  'Changed Thomas school fixture')
            check(actor[63:71]==(bytes([171,176]) if mixed else b'').ljust(8,b'\xff'),
                  'Wrong manual entries')
            vram=(right/f'{start+6}.vram').read_bytes()
            check(vram[0x76a0:0x76e0]==digits.tiles(image,1,2),'School glyph arrived late')
            for j in range(len(rows)):
                p=0x999c+128*j
                check(vram[p:p+2]+vram[p+64:p+66]==bytes.fromhex('6a276c27'),'Wrong blue starter tile')
        for frame in (start+60,start+120):
            a,b=[digits.target.status_panel.screenshot(p,str(frame)) for p in (left,right)]
            diff=ImageChops.difference(a,b)
            diff.paste(0,(40,22,88,86))
            values=[1]*len(rows)+([3,18] if mixed else [])
            for j,val in enumerate(values):
                y=94+j*32
                box=(208,y,240,y+32)
                actual={(i%32,i//32):rgb for i,rgb in enumerate(b.crop(box).getdata())
                        if rgb in digits.target.digits.lp.COLORS}
                expected=digits.pixels(image,costs.skill_linden.packet(j,val)[1])
                if j<len(rows):
                    expected={p:(0,0,255) for p in expected}
                    diff.paste(0,box)
                check(actual==expected,'Wrong starter or mixed cost pixels')
            check(not diff.getbbox(),f'Changed label or list at {frame}')
            count+=1
    return count


def verify(root,base,image,*,modes=None):
    _pair(base,image)
    titles=digits.target.sources(image)
    result={}
    for mode in modes or MODES:
        left,right=[root/mode/k for k in ('base','trial')]
        report=_timing(mode,left,right,base,image)
        report['frames']=_video(mode,left,right,image)
        report['lists']=_lists(mode,left,right,image)
        slots={f+60:i%6 for i,f in enumerate(range(START[mode],PAGES[mode][0],90))}
        slots.update({f+330:(4 if mode=='skills' else 3) for f in PAGES[mode]})
        panels=[_actor(image,titles,left,right,f,slot) for f,slot in slots.items()]
        if mode=='wide':
            check(panels[0]==[0,9,10,50,99,10,50],'Expected two-digit level boundaries')
            data=(right/'13560.party').read_bytes()
            check(data[22:30]==bytes((231,3,1,99,2,100,255,255)),'Wrong point boundaries')
        report['panels']=len(panels)
        result[mode]=report
    return result


def reader_edits(image):
    """Restrict the extra cost dispatch to the existing help queue only."""
    # Original C5:F4AF call and its non-help destination branch run untouched.
    # Inside the 3BB0 branch, direct the 704-byte cost request to the split
    # transfer. Other lengths repeat the displaced help test at 5D:FCB0.
    check(image[0x456300:0x456312]==bytes.fromhex('c220ad2837c9b03bd02aad2a37c94003d022'),
          'Changed help queue')
    original_code=costs.name_entry.assemble('larch_costs')
    check(image[0x5dfc00:0x5dfc00+len(original_code)]==original_code,'Changed cost dispatch')
    changes=[]
    for pc,old,new in (
            (0x5f4af,'22b0fc5d','22006345'),
            (0x5dfc1b,'a2103b','a2b03b'),
            (0x45630a,'ad2a37c9','5cbafc5d'),
            (0x5dfcb0,'c220ad2837c9103bd01b','ad2a37c940035c106345'),
            (0x5dfcd2,'ad28375c056345','5cb0fc5deaeaea')):
        data=bytes.fromhex(old)
        check(image[pc:pc+len(data)]==data,'Wrong help queue overlay')
        changes.append((pc,bytes.fromhex(new)))
    return sorted(changes)


def reader(image):
    out=bytearray(image)
    for pc,data in reader_edits(image):
        out[pc:pc+len(data)]=data
    return digits.target.pine.join.banner.checksum(out)


JOINED='0c7eaca9dccdc0f1927c97bea456120209f585e14c674e6c391da1b0dc8aa427'
FINAL='036e4f6debbaa8707c8cb2f05c20b2c6f667a54352281ac8888fd3221e012404'


def joined():
    """Reproduce both corrected Laurel menu trials from the uncorrected image."""
    source=original()
    parent=(r.WORK/'laurel/paired/test.sfc').read_bytes()
    check(r.sha(parent)=='8b5e0f3c634a534d1ef418718d9399df99bf6d1f0df6965fb9d4a6669f18842b',
          'Expected the original combined Costs image')
    base=reader(parent)
    image=costs.larch_menus.larch.yew.join(base,source,edits(source))
    check(r.sha(base)==JOINED and r.sha(image)==FINAL,'Wrong joined menu image')
    return base,image


def replay_army(root):
    from . import yew_caldawing
    base,image=joined()
    with ThreadPoolExecutor(2) as pool:
        for mode,names in [('pulse',('pulse','levels')),('slow',('slow','levels-slow'))]:
            jobs=[pool.submit(yew_caldawing.capture,root/name,cart,mode,candidate=r.sha(cart))
                  for name,cart in zip(names,(base,image))]
            for job in jobs:
                job.result()


def army(root,reference=r.WORK/'laurel/clean'):
    results={}
    for mode in ('pulse','slow'):
        folder=reference if mode=='pulse' else reference/'slow'
        control=folder/'trial'
        check((control/'sha256.txt').read_text().strip()=='5dc62de75e9554b9975492bca09220cdcf7c39e978961b1bc1568ee0ee70e1b6',
              'Unexpected Monika-only control')
        for name,digest in ((mode,JOINED),('levels' if mode=='pulse' else 'levels-slow',FINAL)):
            trial=root/name
            check((trial/'sha256.txt').read_text().strip()==digest,'Wrong Khalid test image')
            images={v.name for v in control.glob('*.png')}
            check(images and images=={v.name for v in trial.glob('*.png')},'Missing Khalid screenshots')
            for f in sorted(images|{'battle.tsv','trace.tsv','core.json'}):
                check((trial/f).read_bytes()==(control/f).read_bytes(),f'Changed {name} record {f}')
            count=lambda k:len((trial/k).read_text().splitlines())
            trace,battle=count('trace.tsv'),count('battle.tsv')
            check((trace,battle)==((49130,19700) if mode=='pulse' else (21400,0)),'Incomplete Khalid trace')
            results[name]=dict(trace=trace,memory=battle,screens=len(images))
    return results


def compare_repair(root,corrected,mode):
    """The new queue must yield precisely the recorded menu images in memory."""
    for side in ('base','trial'):
        before,after=[d/mode/side for d in (root,corrected)]
        check((before/'states.tsv').read_bytes()==(after/'states.tsv').read_bytes(),'Changed repaired selector route')
        for f in _frames(mode):
            for ext in ('vram','oam','party'):
                name=f'{f}.{ext}'
                check((before/name).read_bytes()==(after/name).read_bytes(),'Changed menu sample '+name)
        def turns(path):
            return [int(s.split()[0]) for s in (path/'draw.tsv').read_text().splitlines()
                    if ' 5DFCB0 ' in s and s.endswith(' 3BB0 0340')]
        check(turns(before)==turns(after),'Changed live help page timing')
    return len(_frames(mode))


def gallery(root):
    sections=(
        ('skills',13890,'Khalid selects Skills','Regular controls. Check defense and the five weapon levels. HP, LP, WP and MP retain the ten-pixel spacing already present in the selector.',(320,48,184,320)),
        ('spells',13830,'Thomas selects Spells','Regular controls. The last level on the right belongs to his magic school.',(320,48,184,352)),
        ('spells',14460,'Squall’s blue cost','Thomas’s ordinary starter spell. Its single digit moves one pixel left to match the equipped cost column.',(192,80,64,64)),
        ('wide',14820,'Blue and black costs together','Assisted display. Wind Dart and Sunshine come from two schools. Snooze and Dragon’s Descent occupy equipped slots. The units in 1, 3 and 18 share the same column.',(176,80,80,160)),
        ('wide',13560,'Display boundaries','Assisted display. Julian has five weapon levels and two magic levels, plus HP 999, LP 1/99, WP 2/100 and MP 255/255. This tests the display only.',(320,48,184,368)),
    )
    html=['''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Skills and Spells · Compact levels</title>
<style>
body{max-width:1060px;margin:2em auto;padding:0 1em;background:#112029;color:#f4f1e4;font:17px/1.5 system-ui}
p{max-width:76ch}h1,h2{line-height:1.2}h2{margin:1.6em 0 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0;min-width:0}figcaption{font-weight:bold;color:#efcb83}img{display:block;max-width:100%;image-rendering:pixelated}
.zoom{overflow:hidden;max-width:100%;margin:.6rem auto;background:#172b37}.zoom img{max-width:none}
@media(max-width:750px){article{grid-template-columns:1fr}}
</style><h1>Skills and Spells</h1>
<p>Paired Mesen frames. The trial uses the same ten-pixel columns as Equipment. The detail under each image magnifies the actual screen. Select the full image to inspect it.</p>''']
    for mode,f,heading,note,(x,y,w,h) in sections:
        html.append(f'<section id="f{f}"><h2>{heading}</h2><p>{note}</p><article>')
        scale=4 if w<=80 else 2
        for name,caption in [('base','Before · equipped costs only'),('trial','After · selector and school starters')]:
            src=f'{mode}/{name}/{f}.png'
            html.append(f'<figure><figcaption>{caption}</figcaption><a href="{src}"><img src="{src}" alt="{heading}"></a>'
                        f'<div class="zoom" style="width:{w*scale}px;height:{h*scale}px">'
                        f'<img src="{src}" alt="" style="width:{512*scale}px;transform:translate(-{x*scale}px,-{y*scale}px)"></div></figure>')
        html.append('</article></section>')
    (root/'index.html').write_text('\n'.join(html),encoding='utf-8')


if __name__=='__main__':
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT)
    parser.add_argument('--joined',action='store_true')
    opts=parser.parse_args()
    a=original()
    b=apply(a)
    if opts.capture:
        replay(opts.output,a,b)
    result={'standalone':verify(opts.output,a,b)}
    gallery(opts.output)
    if opts.joined:
        a,b=joined()
        folder=opts.output/'joined'
        if opts.capture:
            replay_army(opts.output/'army')
            replay(folder,a,b)
        result['army']=army(opts.output/'army')
        result['joined']=verify(folder,a,b)
        result['repeat']={mode:compare_repair(opts.output,folder,mode) for mode in MODES}
        gallery(folder)
    print(json.dumps(result,indent=2))
