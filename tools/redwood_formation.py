"""Private Myules formation panel on the repaired Redwood image."""
from contextlib import closing
import sqlite3
from . import redwood_skills as skill, field_menu as menu, battle_brook
from .remaster import check

r=skill.r
ROOT=r.WORK/'redwood-formation'
HOOKS=(0x2e66e,0x2e71b,0x2e77c)
LABELS=('Free For All','Vivifier')
PREFIX='2-Person Form: '


def packet(text,width):
    cells=(width+15)//16
    raw=battle_brook.tiles(text,cells,False)
    return b''.join(raw[j+16:j+16+width*2] for j in (0,len(raw)//2))


def edits(base):
    check(r.sha(base)==skill.SHA,'Expected repaired Redwood')
    check(tuple(menu.formations(base)[29:31])==LABELS,'Changed two-member names')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("SELECT ja,en FROM strings WHERE category='system' AND id=286").fetchall()
        check(rows==[('２人陣形：',PREFIX)],'Changed formation header')
    check(base[0x5da280:0x5db000]==base[0x1da280:0x1db000]==r.rom_bytes()[0x1da280:0x1db000],
          'Formation mirror occupied')
    check(all(base[p:p+4]==bytes.fromhex('22daaafe') for p in HOOKS),'Changed drawing pointers')
    code=menu.name_entry.assemble('redwood_formation')
    check(len(code)<=384,'Formation helper size')
    return [(p,bytes.fromhex('2280a25d')) for p in HOOKS]+[(0x5da280,code),
        (0x5da400,b''.join(packet(name,104) for name in LABELS)),
        (0x5da740,b''.join(packet(PREFIX+name,176) for name in LABELS))]


def apply(base):
    return skill.redwood.yew.join(base,base,edits(base))


def capture(root,image):
    driver=skill.skill.d.names
    driver.capture(root,image,driver.batteries()['roll4'],driver='redwood_formation.lua')


SHA='0e59c347ee6314a658c6503a0b7e6383728d19f6d5647591bd0501d11664d483'
INTERRUPTS={'normal':'77fc5da2791e7b8bee66c1169d5358338eaa074e0b123f459a48287728453652',
            'other':'6e879674a1908bf5abb45d1415a4857eeedb9f6057c3b8c385fb42cc32fa19d4'}


def replay(root):
    base=(skill.ROOT/'test.sfc').read_bytes()
    trial=apply(base)
    check(r.sha(trial)==SHA,'Unexpected formation overlay')
    with skill.skill.d.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/mode/s,image) for mode in INTERRUPTS
              for s,image in [('base',base),('trial',trial)]]
        for job in jobs:
            job.result()


def panel(raw,start,label,*,heading=False,bottom=False):
    """Reconstruct both 2bpp strips and the one pixel of old katakana outline."""
    width=176 if heading else 104
    tiles=packet(PREFIX+label if heading else label,width)
    if not heading and label==LABELS[0] and not bottom:
        check(raw[start-8]==0xfd,'Unexpected Japanese border overhang')
        raw[start-8]=0xfc
    for j in range(int(bottom),2):
        pos=start+j*512
        raw[pos:pos+2*width]=tiles[j*2*width:(j+1)*2*width]


def controls(a,b,mode):
    for p,sha in ((a,skill.SHA),(b,SHA)):
        check((p/'sha256.txt').read_text()==sha and
              (p/'initial.srm').read_bytes()==skill.skill.d.names.batteries()['roll4']==
              (p/'final.srm').read_bytes(),'Wrong formation ROM or save')
    def pairs(event):
        return [[(f,v)for f,k,v in r.read_trace(p) if k==event]for p in (a,b)]
    for event,count in [('state',2681),('beam',4952 if mode=='normal' else 4895),('done',1)]:
        old,new=pairs(event)
        if event=='beam':
            old,new=[[(f,v.rsplit(' ',1)[0]) for f,v in events] for events in (old,new)]
        check(old==new and len(old)==count,'Changed formation '+event)
    old,new=pairs('staging')
    check(len(old)==len(new)==18,'Missing panel calls')
    interrupt=bytearray()
    drift=[]
    active=[]
    for (f,x),(g,y) in zip(old,new):
        l,h=x.split(),y.split()
        pc=l[0].lower()
        check(f==g and l[:8]+l[10:]==h[:8]+h[10:],'Changed native registers')
        drift.append(1364*(int(l[8])-int(h[8]))+int(l[9])-int(h[9]))
        stem=f'{f}-{pc}'
        v,w=[(p/(stem+'.dp')).read_bytes() for p in (a,b)]
        check(len(v)==len(w)==256 and v[:250]+v[253:]==w[:250]+w[253:],'Changed direct page')
        interrupt.extend(v[250:253]+w[250:253])
        v=bytearray((a/(stem+'.bin')).read_bytes())
        if pc=='c2e66e' and l[1]=='01C0' or pc=='c2e77c':
            active=[]
        if pc=='c2e672':
            row=len(active)
            check(l[1]==('0122','012C')[row],'Wrong list row')
            active.append((0x840+row*1024,LABELS[row],False))
        if pc in ('c2e71f','c2e780'):
            active.append((0x240,LABELS[int(l[7],16)-29],pc=='c2e71f'))
        for start,name,heading in active:
            panel(v,start,name,heading=heading)
        check(len(v)==4608 and v==(b/(stem+'.bin')).read_bytes(),'Unexpected staging at '+stem)
    check(r.sha(interrupt)==INTERRUPTS[mode] and max(map(abs,drift))<=80,'Unexpected interrupt timing')
    return max(map(abs,drift))


def visible(a,b,f,lines):
    from PIL import Image, ImageChops
    old,new=[Image.open(p/f'{f}.png').convert('RGB') for p in (a,b)]
    check(old.size==new.size==(256,224),'Wrong field view')
    diff=ImageChops.difference(old,new)
    for i,text in enumerate(lines):
        top=7 if i==0 else 31+(i-1)*16
        span=176 if text.startswith(PREFIX) else 104
        ink=menu.latin.compose(text,menu.batch.FONT)[0]
        outline={(x+dx,y+dy)for x,y in ink for dx,dy in ((0,1),(0,-1),(1,0),(-1,0))}-ink
        for pts,color in [(ink,(222,)*3),(outline,(24,)*3)]:
            actual={(x,y) for x in range(span) for y in range(16) if new.getpixel((x+32,y+top))==color}
            check(pts==actual,'Incorrect lettering or outline '+text)
        diff.paste(0,(32,top,32+span,top+16))
        if text==LABELS[0]:
            diff.paste(0,(31,top+4,32,top+5))
    check(not diff.getbbox(),'Changed surrounding screen at '+str(f))


def verify(root=ROOT/'balanced'):
    check(r.sha(apply((skill.ROOT/'test.sfc').read_bytes()))==SHA,'Wrong trial')
    result={}
    for m in INTERRUPTS:
        a,b=[root/m/s for s in ('base','trial')]
        shift=controls(a,b,m)
        for f in [300,*range(720,3361,60)]:
            party=(a/f'{f}.party').read_bytes()
            check(len(party)==1280 and party==(b/f'{f}.party').read_bytes(),'Changed party')
            other=m=='other' and f>=1560
            if f>=720:
                check(party[0x319]==2 and party[0x322]==29+other,'Formation selection')
            v=bytearray((a/f'{f}.vram').read_bytes())
            if 1380<=f<=(1380 if m=='normal' else 1560) or 2040<=f<=2160:
                panel(v,0x4240,LABELS[int(other and f>=2040)],heading=True)
                panel(v,0x4840,LABELS[0])
                panel(v,0x4c40,LABELS[1])
            elif 1380<=f<=1980:
                panel(v,0x4240,LABELS[int(other)])
            elif 2220<=f<=2280:
                panel(v,0x4840,LABELS[0],bottom=True)
                panel(v,0x4c40,LABELS[1])
            check(len(v)==65536 and v==(b/f'{f}.vram').read_bytes(),f'Changed VRAM at {f}')
        visible(a,b,1380,(PREFIX+LABELS[0],*LABELS))
        visible(a,b,1620,(LABELS[int(m=='other')],))
        visible(a,b,2100,(PREFIX+LABELS[int(m=='other')],*LABELS))
        result[m]=dict(selected=LABELS[int(m=='other')],stages=18,snapshots=46,states=2681,
                       max_clock_delta=shift)
    return result


def gallery(root=ROOT/'balanced'):
    import json
    result=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Two-person formations</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#142b30;color:#fff5db;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:20px}
img{width:100%;image-rendering:pixelated}a,small{color:#9bdfcd}figure{margin:0}h1{font:40px Georgia}</style>
<main><small>MYULES / FORMATION</small><h1>Free For All and Vivifier</h1>
<p>Katarina and Souffle open Formation after reloading a regular save. The header and both choices use the complete Steam labels. These captures show the original panel size at twice the native resolution.</p>''']
    for mode,n,title in [('normal',1380,'Opening list'),('normal',1620,'Free For All'),
                         ('other',1620,'Vivifier'),('other',2100,'Returning to the list with Vivifier active')]:
        page.append(f'<h2>{title}</h2><section>')
        for side,label in [('base','Before'),('trial','After')]:
            path=f'{mode}/{side}/{n}.png'
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" alt="{title} {label}"></a></figure>')
        page.append('</section>')
    page.append('<p><a href="results.json">Verification results</a></p></main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
