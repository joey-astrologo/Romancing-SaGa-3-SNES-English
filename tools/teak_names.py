"""Company headings, the president prompt and a Pidona bidding control."""
from concurrent.futures import ThreadPoolExecutor
import json
from PIL import Image,ImageChops
from . import teak_headings as u, business
from .remaster import check
from .fennel_preview import header,pic

r,t,v=u.r,u.t,u.v
ROOT=v.t.ROOT/'names'
NAMES={'typed':'Julian','extra':'JulianA','short':'I','wide':'WWWWWWWW','mixed':'La na',
       'three':'WWWWWWil','two':'WWWWWWAA','lower':'nora','last':'Zara','lastfull':'ZZZZZZZZ'}
TITLES=((12,24,160,68),(128,94,384,126),(40,219,200,254))


def variants():
    yield 'julian','Julian',None
    raw=r.rom_bytes()
    for i,name in enumerate(t.actors.NAMES):
        addr=0x3d1480+8*i
        yield 'stock'+str(i),name,raw[addr:addr+8]
    for key,name in NAMES.items():
        yield key,name,name


def record(folder,cart):
    def run(item):
        key,label,value=item
        t.capture(folder/key,cart,value)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,variants()))


def points(text,center,y0):
    width=v.batch.width(text)
    tighten=0
    while width>256:
        tighten+=1
        width-=text.count(' ')
    pen=(center-width//2 if center else 48)+1
    if center==80:
        pen=max(pen,17)
    pixels=set()
    for c in text:
        ink,advance=v.latin.letter(c,v.batch.FONT)
        pixels.update((pen+x,y0+2*y+j)for x,y in ink for j in (0,1))
        pen+=advance-(tighten if c==' 'else 0)
    return pixels,5-tighten


def check_name(path,name,*,label=None):
    image=Image.open(path).convert('RGB')
    company=label or name+' Company'
    gaps=[]
    for box,(text,c,y0)in zip(((1,24,192,68),*TITLES[1:]),((company,80,30),(t.question(name),256,94),(company,0,222))):
        expected,gap=points(text,c,y0)
        x0,top,x1,bottom=box
        black={(x,y)for y in range(top,bottom)for x in range(x0,x1)if image.getpixel((x,y))==(0,0,0)}
        check(black==expected,f'Wrong {name} pixels at {box} ({len(expected^black)})')
        gaps.append(gap)
    return gaps[1]


if __name__=='__main__':
    a=u.build(u.parent.read())
    path=ROOT/r.sha(a)[:8]
    print(path,flush=True)
    record(path,a)


def verify(folder,routes,cart,control,*,build=u.build):
    digest=r.sha(cart)
    check(cart==build(control),'Unexpected name layer')
    gaps={}
    for key,name,value in variants():
        area=folder/key
        check((area/'sha256.txt').read_text()==digest,'Wrong name cartridge')
        rows=r.read_trace(area)
        check(rows[-1]==(1200,'done','board')and rows[-2][2].split()[0]=='100000','Missed opening')
        gaps[key]=check_name(area/'board.png',name)
    for key in ('stock0','typed'):
        check((folder/key/'board.png').read_bytes()==(folder/'julian/board.png').read_bytes(),'Changed Julian')
    check(set(gaps.values())=={2,3,4,5}and all(gaps['stock'+str(i)]==5 for i in range(8)),'Wrong spaces')
    logs=[]
    for tag,image in [('before',control),('after',cart)]:
        path=routes/tag
        check((path/'sha256.txt').read_text()==r.sha(image),'Wrong bidding control')
        logs.append(r.read_trace(path))
    expected=[(f,k,x)for f,k,x in logs[0]if not(k=='render'and x.startswith(('message 175 ','message 293 '))and f<1200)]
    check(len(logs[0])-len(expected)==5 and expected==logs[1],'Unexpected bid or redraw timing')
    for frame,key in business.SHOTS.items():
        a,b=[Image.open(routes/tag/(key+'.png')).convert('RGB')for tag in ('before','after')]
        if key in ('board','buy'):
            check_name(routes/'after'/(key+'.png'),'Julian')
            boxes=TITLES
        elif key in ('winery','sugar','fisheries','confirm'):
            boxes=TITLES[:1]
        else:
            boxes=()
        for im in (a,b):
            for box in boxes:
                im.paste(0,box)
            business.mask(im,key)
        check(ImageChops.difference(a,b).getbbox()is None,'Changed pixels '+key)
        idx=logs[1].index((frame,'screen',key))
        business.state(key,logs[1][idx+1][2],'japanese')
    return dict(control=r.sha(control),image=digest,gaps=gaps,states=len(business.SHOTS))


def render(folder,routes,report):
    out=[header('President Julian','PRIVATE EXPERIMENT').replace('FENNEL','TEAK'),'''
<aside>Mesen captures of the Pidona business introduction. These show a separate experiment with the Company suffix. The earlier menu translation is already in Gentian. This page tests the president’s full Steam question and two headings. Other parts of the screen are still Japanese.</aside>
<h2>Opening choices</h2><section>''']
    for tag,label in [('before','Gentian'),('after','New headings and prompt')]:
        out.append(pic(ROOT,routes/tag/'board.png',label))
    out.append('''</section><h2>Spacing by name length</h2>
<p>Default names keep five empty pixels between words. The prompt uses less space between words only when a very wide name would leave the 256-pixel line. Every letter keeps its original shape and spacing. The two headings always use five-pixel gaps.</p>
<p>The fixture starts Julian’s business event and substitutes the eight stored name bytes. The portrait and party stay Julian’s. This tests the renderer separately from the process of unlocking the game as another hero.</p><section>''')
    for key,name,_ in variants():
        kind='Default' if key.startswith('stock')else 'Typed' if key!='julian'else 'Original'
        out.append(pic(ROOT,folder/key/'board.png',f"{kind} · {name} · {report['gaps'][key]} px"))
    out.append('''</section><h2>Business state</h2><p>The default route still raises 83,076 from Hans Trading against a bid of 141,688. The nine stops compare the fixed text panels, money, fees and cursor. The company type selector, other suffixes and the rest of the business screens need separate work.</p></main></html>''')
    return ''.join(out)


def publish():
    a=u.parent.read()
    b=u.build(a)
    folder=ROOT/r.sha(b)[:8]
    route=v.t.ROOT/'routes'/folder.name
    report=verify(folder,route,b,a)
    (ROOT/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'index.html').write_text(render(folder,route,report))
    return report
