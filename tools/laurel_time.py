"""Save and Load slot numerals on the corrected Laurel menu trial."""
from concurrent.futures import ThreadPoolExecutor
from . import larch_levels as levels, slot_check, party_digits, name_entry
from .remaster import check

r=levels.r
ROOT=r.WORK/'laurel-time'
BASE=levels.FINAL
CART=levels.ROOT/'army/levels/test.sfc'


def capture(folder,image):
    folder.parent.mkdir(parents=True,exist_ok=True)
    levels.digits.target.pine.join.skills.creation_cedar.capture(folder,image,0,driver='laurel_time.lua')


def edits(image):
    check(r.sha(image)==BASE,'Expected corrected Laurel selector')
    code=name_entry.assemble('laurel_time')
    pos=0x5df000
    check(len(code)<=0x460 and image[pos:pos+len(code)]==image[pos-0x400000:pos-0x400000+len(code)],
          'Occupied slot renderer area')
    check(image[0x5db6c0:0x5dbb80]==levels.digits.atlas(image),'Changed compact atlas')
    output=[(pos,code)]
    for pc,old,new in ((0x57f91,'2200755e','2200f05d'),(0x58416,'a90385066407','2230f05deaea'),
                       (0x5ce12,'698002','69a002'),(0x5ce36,'a50e38e92000','2290f05deaea'),
                       (0x582b7,'640f20a8cb','2260f05dea'),(0x582cd,'640f20a8cb','2250f05dea'),
                       (0x5ce66,'640f20a8cb','2260f05dea'),(0x5ce82,'640f20a8cb','2250f05dea')):
        check(image[pc:pc+len(bytes.fromhex(old))]==bytes.fromhex(old),f'Changed slot call {pc:06X}')
        output.append((pc,bytes.fromhex(new)))
    return sorted(output)


def apply(image):
    out=bytearray(image)
    for pc,buf in edits(image):
        out[pc:pc+len(buf)]=buf
    return levels.digits.target.pine.join.banner.checksum(out)


def multiple(root,cart):
    root.mkdir(parents=True)
    slot_check.multiple(root/'slots',cart)
    data=(root/'slots/final.srm').read_bytes()
    slot_check.launch(root/'load',cart,'snes9x',data)


SHA='9abb3cb637aeb6a2b0d1076d920d0c454ebfca3c57012254084a04dce3eb24c8'
ROUTES=('slots','load','load1','load2','abc','abc-load')
MODES=('plain','wide')
INK=(8,8,8)
RED=(255,0,0)
BLUE=(0,0,255)
ORDINARY=(0,2,145,10,INK)
ROWS={
    'wide':((12,0,145,10,INK),(99,59,999,1,RED),(10,0,111,12,INK),(1,9,9,7,BLUE)),
    'plain':(ORDINARY,(0,1,145,10,INK),ORDINARY,ORDINARY)
}


def _sessions(root,image):
    multiple(root,image)
    saved=(root/'slots/final.srm').read_bytes()
    for i in range(2):
        slot_check.launch(root/f'load{i+1}',image,'snes9x',saved[:1]+bytes([i])+saved[2:])
    slot_check.multiple(root/'abc',image,custom=True,english=True)
    slot_check.launch(root/'abc-load',image,'snes9x',(root/'abc/final.srm').read_bytes())


def replay(root,base,image):
    check(apply(base)==image and r.sha(image)==SHA,'Wrong time trial')
    with ThreadPoolExecutor(2) as pool:
        for mode in (*MODES,None):
            jobs=[pool.submit(capture if mode else _sessions,(root/mode if mode else root)/key,cart)
                  for key,cart in (('base',base),('fixed',image))]
            for job in jobs:
                job.result()


def _points(image,n):
    data=party_digits.tiles(image,n)
    return {(x,y) for x in range(32) for y in range(8)
            if data[16*(x//8)+2*y]&(128>>(x%8))}


def _clock(image,n,minute=False):
    check(0<=n<=99,'Out-of-range clock display')
    offset=2 if minute and n<10 else 18
    return {(offset+x-10*j,y) for j,d in enumerate(reversed(str(n)))
            for x,y in levels.digits.digits.glyph(image,int(d))}


def _readout(image,shot,i,row):
    hours,minutes,hp,lp,color=row
    scale=shot.height//224
    y=39+48*i
    for x,top,height,mask,ink in (
            (112,y+16,8,_points(image,hp),INK),(176,y+16,8,_points(image,lp),color),
            (368,y,16,_clock(image,hours),INK),(416,y,16,_clock(image,minutes,True),INK)):
        field=shot.crop((x,scale*top,x+32,scale*(top+height)))
        actual={(u,v):field.getpixel((u,v)) for u in range(32) for v in range(field.height)
                if field.getpixel((u,v)) in (INK,RED,BLUE)}
        expected={(u,v*scale+line):ink for u,v in mask for line in range(scale)}
        check(actual==expected,f'Wrong row {i} at x={x} for {row}, {len(actual)} vs {len(expected)}')


def _screen(a,b,*,mesen):
    from PIL import Image,ImageChops
    left,right=[Image.open(p).convert('RGB') for p in (a,b)]
    scale=2 if mesen else 1
    if mesen and int(a.stem)>=10080:
        check(left.size==right.size==(256,224),'Wrong field resolution')
        diff=ImageChops.difference(left,right)
        diff.paste(0,(84,83,92,92))
        check(not diff.getbbox(),'Unexpected field change after Save')
        return right
    check(left.size==right.size==(512,224*scale),'Wrong screenshot dimensions')
    diff=ImageChops.difference(left,right)
    for y in (39,87,135,183):
        for x,stop in ((368,400),(416,448)):
            diff.paste(0,(x,y*scale,stop,(y+16)*scale))
        diff.paste(0,(112,(y+16)*scale,224,(y+24)*scale))
    if mesen:
        # Mesen can deliver adjacent animation frames. Independently compare
        # the separator in both rows of VRAM, even on its flashing edge.
        diff.paste(0,(406,88,409,100))
        diff.paste(0,(40,30,96,424))
    check(not diff.getbbox(),f'Unexpected screen change on {a} at {diff.getbbox()}')
    return right


def _snes(root,image):
    import json
    count=0
    for route in ROUTES:
        a,b=(root/key/route for key in ('base','fixed'))
        for src,digest in ((a,BASE),(b,SHA)):
            check((src/'image.sha256').read_text()==digest,'Unexpected Snes9x ROM')
        for name in ('core.json','final.srm'):
            check((a/name).read_bytes()==(b/name).read_bytes(),'Save difference on '+route)
        if route.startswith('load') or route=='abc-load':
            for src in (a,b):
                saved=(src.parent/('abc' if route=='abc-load' else 'slots')/'final.srm').read_bytes()
                index={'load1':0,'load2':1}.get(route,2)
                seed=saved[:1]+bytes([index])+saved[2:]
                check(len(seed)==8192 and seed==(src/'initial.srm').read_bytes()==(src/'final.srm').read_bytes(),
                      'Wrong Load data on '+route)
            expected={'load','restored','hall','prompt','options'}
        else:
            expected=set(slot_check.COUNTS)|{'before','menu'}
        session=json.loads((b/'core.json').read_text())
        check(set(session['captures'].values())==expected and session['frames'] in (11490,1755),
              'Incomplete slot replay')
        for label in expected:
            x,y=[src/(label+'.png') for src in (a,b)]
            if label not in ('load',*slot_check.COUNTS) or label=='saved':
                check(x.read_bytes()==y.read_bytes(),'Changed non-slot shot on '+label)
            else:
                shot=_screen(x,y,mesen=False)
                if label in ('all','load'):
                    for i in range(int(label=='load'),4):
                        _readout(image,shot,i,ORDINARY)
            count+=1
    return count


def _vram(left,right):
    check(len(left)==len(right)==65536,'Truncated video sample')
    if left==right:
        return False
    check(left[:0x2540]==right[:0x2540] and left[0x3000:0xb800]==right[0x3000:0xb800]
          and left[0xc000:]==right[0xc000:],'Unexpected video change beyond slot area')
    z=bytearray(right[0xb800:0xc000])
    old=left[0xb800:0xc000]
    for row in (5,11,17,23):
        for y in (64*row,64*(row+1)):
            z[y+46:y+50]=old[y+46:y+50]
            z[y+52:y+56]=old[y+52:y+56]
            if row!=5:
                z[y+12:y+28]=old[y+12:y+28]
        y=64*(row+2)
        z[y+14:y+28]=old[y+14:y+28]
    check(z==old,'Changed separator, label or unrelated tile')
    return True


def _mesen(root,image,mode):
    a,b=(root/mode/key for key in ('base','fixed'))
    for src,digest in ((a,BASE),(b,SHA)):
        check((src/'image.sha256').read_text().strip()==digest and
              (src/'initial.srm').read_bytes()==b'\xff'*8192,'Unexpected Mesen inputs')
    def trace(path):
        lines=(path/'trace.tsv').read_text().splitlines()
        check(lines[-1]=='10200\tdone\t10200','Incomplete menu run')
        states=[s for s in lines if '\tstate\t' in s]
        calls=[(s.split()[0],s.split()[2]) for s in lines
               if '\tdraw\t' in s and 'C5CBA8' not in s and 'C5F4' not in s]
        return states,calls
    states,calls=trace(a)
    check((states,calls)==trace(b) and len(states)==2401 and len(calls)==1022,'Changed menu timing or state')
    def beam(path):
        return [(f,y,v) for f,y,h,v in (map(int,l.split()) for l in (path/'beam.tsv').read_text().splitlines())]
    before,after=beam(a),beam(b)
    check(len(before)==len(after)==4730,'Incomplete blanking log')
    check([(x,y) for x,y in zip(before,after) if x!=y]==
          [((f,237,15),(f,245,15)) for f in (8075,8495,8975,9455)],'New blanking effect')
    frames=[f for f in range(7950,10201) if f%30==0 or 30<=f%120<=48]
    changes=0
    for f in frames:
        x,y=[(src/f'{f}.party').read_bytes() for src in (a,b)]
        check(x==y and len(y)==1280,f'Changed party bytes at {f}')
        changed=_vram(*[(src/f'{f}.vram').read_bytes() for src in (a,b)])
        check(changed==(8076<=f<10080),f'Changed upload or return frame at {f}')
        changes+=changed
        if f%30==0:
            shot=_screen(a/f'{f}.png',b/f'{f}.png',mesen=True)
            if f in (9510,9540,9870):
                for i,row in enumerate(ROWS[mode]):
                    _readout(image,shot,i,row)
                old,new=[(src/f'{f}.vram').read_bytes() for src in (a,b)]
                check(new[0x2540:0x2a00]==levels.digits.atlas(image),'Unexpected slot atlas')
                for j,(_,_,hp,lp,_) in enumerate(ROWS[mode][1:]):
                    p=0x2800+j*512
                    check(new[p+512:p+1024]==old[p:p+384]+party_digits.tiles(image,hp)+party_digits.tiles(image,lp),
                          'Wrong stored name or digit masks')
    return dict(states=len(states),calls=len(calls),frames=len(frames),changed=changes,blank=len(after))


def verify(root,base,image):
    check(apply(base)==image and r.sha(image)==SHA,'Wrong save trial')
    return dict(snes9x=_snes(root,image),**{k:_mesen(root,image,k) for k in MODES})


def gallery(root,base,image):
    results=verify(root,base,image)
    # The close-ups use the same source PNGs as the full views.
    def section(title,note,paths,crop=False):
        parts=[f'<section><h2>{title}</h2><p>{note}</p><div class="pair">']
        for path,label in zip(paths,['A · Original spacing','B · Ten-pixel digits']):
            parts.append(f'<figure><figcaption>{label}</figcaption><a href="{path}">')
            if crop:
                parts.append(f'<div class="crop"><img src="{path}" alt="{label}, {title}"></div>')
            else:
                parts.append(f'<img src="{path}" alt="{label}, {title}">')
            parts.append('</a></figure>')
        return ''.join(parts)+'</div></section>'
    wide=['wide/'+k+'/9510.png' for k in ('base','fixed')]
    body=section('Play Time at 99:59 and 10:0',
                 'The separator stays in place. B has six more pixels between it and the first minute digit at 59 than at 0. Both views retain the game’s single-digit minutes. These are assisted examples.',
                 wide,True)
    for title,note,pattern in (
        ('Three real saves','Katarina after writing the third file. HP and LP follow the same positions as the party list.','{}/slots/all.png'),
        ('Load','The same files after restart. All three slots loaded with unchanged data.','{}/load/load.png'),
        ('Limit and color checks','Mesen with a clock rollover and temporary preview values. HP spans one to three digits. LP keeps its red, black and blue states. The live header blinks.','wide/{}/9510.png'),
        ('Edited name','ABC entered through the English keyboard, saved and loaded.','{}/abc-load/load.png'),
        ('Overwrite prompt','The No choice stays selected and cancel preserves the file.','{}/slots/no.png')):
        body+=section(title,note,[pattern.format(k) for k in ('base','fixed')])
    report="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Save and Load digit review</title>
<style>body{font:16px/1.5 system-ui;background:#101825;color:#f4f0e8;max-width:1060px;margin:2em auto;padding:0 1em}
h1,h2{line-height:1.15}h2{margin-bottom:.25em}p{max-width:75ch;margin-top:.6em;color:#cdd7e2}
section{border-top:1px solid #374759;margin-top:2.2em}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
figure{margin:0}figcaption{font-weight:bold;color:#f4d58d;margin-bottom:.6em}
img{display:block;width:100%;aspect-ratio:8/7;image-rendering:pixelated}
.crop{position:relative;overflow:hidden;width:100%;aspect-ratio:120/80}
.crop img{position:absolute;width:426.66667%;left:-283.33333%;top:-97.5%}
@media(max-width:760px){.pair{grid-template-columns:1fr}}</style>
<h1>Save and Load digit review</h1><p>Private Laurel comparison. Open any image to see the captured screen. The two versions wrote identical save files.</p>
"""
    (root/'index.html').write_text(report+body)
    return results
