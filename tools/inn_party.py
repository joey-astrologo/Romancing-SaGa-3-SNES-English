"""Return to the Myules inn with Tatyana and check the two-person quote."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import inn_dialogue as inn
from .remaster import check

pub, r = inn.m.pub, inn.r
ROOT = inn.ROOT.parent / 'party'
ENTRY = 22438
MODES = ('cold', 'hurt', 'spent', 'short', 'price24')
SHOTS = {22119:'stairs', 22439:'counter', 22550:'welcome', 22740:'quote',
         23140:'room', 23430:'return'}
BUTTONS = ((21951,22040,pub.a.CORE.UP), (22040,22120,pub.a.CORE.RIGHT),
           (22120,22440,pub.a.CORE.UP), (22440,22444,pub.a.CORE.A),
           (22570,22573,pub.a.CORE.A), (22760,22763,pub.a.CORE.A))


def shots(mode):
    if mode=='flames':
        return {23415:'phase'}
    return {n:name for n,name in SHOTS.items()
            if (mode=='cold' or n>ENTRY) and (mode not in ('short','price24') or name!='room')}


def worker(digest,mode,checkpoint=None):
    check(mode in (*MODES,'flames') and (mode=='cold')==(checkpoint is None),'Wrong party route')
    lib=pub.a.library()
    def keys(n,_,old):
        if n<=21950:
            return inn.port.ferry.third.keys(n,old)
        if n==22439 and checkpoint and mode!='price24':
            ptr=lib.retro_get_memory_data(2)
            check(ctypes.string_at(ptr+0xf014,8)==bytes.fromhex('910091000a0a1a1a') and
                  ctypes.string_at(ptr+0xf319,3)==bytes.fromhex('023408'),'Unexpected party')
            ctypes.memmove(ptr+0xf31a,bytes([1 if mode in ('short','flames') else 2,0]),2)
            if mode=='spent':
                ctypes.memmove(ptr+0xf01a,b'\x01',1)
            else:
                ctypes.memmove(ptr+0xf014,b'\x3c',1)
        if mode=='price24':
            if n==22454:
                ptr=lib.retro_get_memory_data(2)+0xef00
                check(ctypes.string_at(ptr,2)==b'\x02\x00','Unexpected quote')
                ctypes.memmove(ptr,b'\x18',1)
            if 22760<=n<22763:
                return 0
        if n in (22440,22741,23430):
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(lib.retro_get_memory_data(2),131072))
        return next((key for start,end,key in BUTTONS if start<=n<end),None)
    with patch.object(pub,'ENTRY',ENTRY),patch.object(pub,'buttons',keys),patch.object(pub,'shots',shots):
        pub.worker(digest,mode,checkpoint)


def record(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    def route(name,digest):
        folder=root/name
        image=(inn.EVIDENCE/name/'test.sfc').read_bytes()
        check(r.sha(image)==digest,'Wrong inn version')
        for mode in (MODES+('flames',) if name=='base' else MODES):
            args=[] if mode=='cold' else [str((folder/'cold/entry.bin').resolve())]
            pub.h._capture(folder/('flames23415' if mode=='flames' else mode),image,digest,mode,*args,module='tools.inn_party')
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(route,k,v) for k,v in {'base':inn.m.fare.SHA,**inn.VERSIONS}.items()]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


def read(folder,digest,mode):
    meta=json.loads((folder/'core.json').read_text())
    start=0 if mode=='cold' else ENTRY
    stay=mode not in ('short','price24')
    check((folder/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x'
          and meta['route']=='field-katarina' and meta['frames']==23430-start
          and meta['captures']=={str(i-start):k for i,k in shots(mode).items()},'Wrong inn movie')
    rows=[line.split() for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==23430-start and all(len(v)==15 and int(v[0])==i for i,v in enumerate(rows,start)),
          'Missing frames')
    cash={'cold':2100,'hurt':2,'spent':2,'short':1,'price24':2100}[mode]
    for n in (22440,22741,23430):
        buf=(folder/f'w{n}.bin').read_bytes()
        wp=1 if mode=='spent' and n<23430 else 26
        hp=60 if mode in ('hurt','short') else 145
        money=0 if mode=='spent' and n==23430 else cash
        check(len(buf)==131072 and r.sha(buf)==rows[n-1-start][12]
              and (buf[0xf000],buf[0xf080],buf[0xf319])==(7,37,2)
              and buf[0xf014:0xf01c]==bytes((hp,0,145,0,10,10,wp,26))
              and int.from_bytes(buf[0xf31a:0xf31c],'little')==money,'Wrong party, payment or recovery')
    stop=23396 if stay else 22769
    tail=rows[22441-start:]
    check(all(int(v[7])==(int(v[0])<stop) for v in tail) and any(v[2]=='065' for v in tail)==stay
          and rows[-1][2:5]==['062','216','296' if stay else '288'],'Changed exit')
    digits=[(v[6],v[9][:4 if v[6]=='D56F' else 12]) for v in tail if v[5]=='7ED56D']
    check(digits==[('D56F','2302'),('D573','200023022304' if mode=='price24' else '200020002302')],
          'Wrong live guest or price')
    return rows,dict(frames=len(rows),balance=[cash,money],wp=[1 if mode=='spent' else 26,wp],
                     hp=hp,release=stop,quote=24 if mode=='price24' else 2)


def ink(a,b,layout,mode):
    from . import latin
    def text(label,y,selected=False):
        return {(96+x,y+v):selected for x,v in latin.compose(label,inn.port.a.batch.FONT)[0]}
    question='Can I offer you a room?'
    check(inn.port.fare_ink(b/'welcome.png')=={**text('Welcome!',23),**text(question,39)},'Changed welcome')
    expected={**text(question,23),**text('Guests:',39),**text('Aurums:',55)}
    original=inn.port.fare_ink(a/'quote.png')
    # Transfer only the native number cells from the same Japanese quote.
    for left,top,right,x,y,count in ((97,23,111,171 if layout=='wide' else 143,39,35),
                                     (111,39,139,157,55,75 if mode=='price24' else 35)):
        cell={(u-left+x,v-top+y):c for (u,v),c in original.items() if left<=u<right and top<=v<top+16}
        check(len(cell)==count and not any(cell.values()),'Wrong reference digits')
        expected.update(cell)
    if mode=='short':
        expected.update(text("My purse doesn't",135))
        expected.update(text("seem to agree.",151))
    else:
        expected.update(text('Stay.',135,True))
        expected.update(text('Leave.',151))
    check(inn.port.fare_ink(b/'quote.png')==expected,'Wrong quote pixels')
    return len(expected)


def verify(root=ROOT):
    from PIL import Image
    phase=root/'base/flames23415'
    check((phase/'sha256.txt').read_text().strip()==inn.m.fare.SHA and
          (phase/'field.tsv').read_bytes()==b''.join((root/'base/short/field.tsv').read_bytes().splitlines(
              keepends=True)[:-15]),'Unexpected flame reference')
    results={}
    for mode in MODES:
        a=root/'base'/mode
        original,data=read(a,inn.m.fare.SHA,mode)
        data['pixels']={}
        for layout,digest in inn.VERSIONS.items():
            b=root/layout/mode
            trial,info=read(b,digest,mode)
            check(all(data[k]==v for k,v in info.items()),'Changed stay')
            check(all(u[2:5]+u[7:8]+u[10:12]+u[13:]==v[2:5]+v[7:8]+v[10:12]+v[13:]
                      and (u[1]==v[1] or (mode=='short' and int(u[0])>=22605 and u[1]=='884' and v[1]=='882'))
                      and (int(u[0])>=22453 or u==v) for u,v in zip(original,trial)),'Changed field state')
            for name in shots(mode).values():
                if name in ('quote','welcome'):
                    continue
                before,after=[Image.open(p/(name+'.png')).convert('RGB') for p in (a,b)]
                if mode=='short' and name=='return':
                    check(sum(x!=y for x,y in zip(before.getdata(),after.getdata()))==44,'Changed flame count')
                    flame=Image.open(phase/'phase.png').convert('RGB')
                    for box in ((76,23,84,30),(156,39,164,46)):
                        before.paste(flame.crop(box),box)
                check(before.tobytes()==after.tobytes(),'Changed scene '+name)
            data['pixels'][layout]=ink(a,b,layout,mode)
        results[mode]=data
    return results


def gallery(root=ROOT):
    result=verify(root)
    def pair(mode,name,title,description):
        page.append(f'<h2>{title}</h2><p>{description}</p><section>')
        for side,label in [('base','Before'),('wide','English · aligned units')]:
            path=f'{side}/{mode}/{name}.png'
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" alt="{title} {label}"></a></figure>')
        page.append('</section>')
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · A room for two</title><style>body{font:17px/1.5 system-ui;background:#122831;color:#faeed5;margin:auto;padding:3%;max-width:1080px}
h1,h2{font:normal 2em Georgia}h1{font-size:clamp(2.6em,7vw,4.2em);margin:.24em 0}
p{max-width:75ch}a,small,figcaption{color:#88e1d0}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:16px}
figure{margin:0}img{width:100%;image-rendering:pixelated}table{border-collapse:collapse;width:100%}th,td{text-align:left;border-bottom:1px solid #537581;padding:8px 4px}</style>
<main><small>MYULES / PRIVATE EMULATOR COMPARISON</small><h1>A room for two</h1>
<p>Katarina meets Tatyana on the stairs, recruits her as Souffle and walks back to the inn. The first two pairs use controller input from power on. Both games display two guests and quote two aurums.</p>
<a href="../dialogue/paired/index.html">One guest</a> · <a href="results.json">Measurements</a>''']
    pair('cold','quote','Checking in','The English labels use the original live numbers. The units stay in one column.')
    pair('cold','room','Two occupied beds','Both games return control at frame 23,396 with 2,100 aurums.')
    page.append('''<h2>What the inn charges</h2><p>These checks start from the same approach to the counter. The test sets the initial balance and lowers one stat in memory. The game handles the stay and payment. Both versions give these results.</p>
<table><tr><th>Checkpoint</th><th>Before</th><th>After</th><th>Aurums</th></tr>
<tr><td>Low HP</td><td>60 HP</td><td>60 HP</td><td>2 → 2</td></tr>
<tr><td>Low WP</td><td>1 WP</td><td>26 WP</td><td>2 → 0</td></tr>
<tr><td>One short</td><td>60 HP</td><td>60 HP</td><td>1 → 1</td></tr></table>''')
    pair('short','quote','One aurum short','The earlier trial uses the ticket office reply. Steam gives the inn a separate reply for Katarina.')
    pair('price24','quote','Two guests, 24 aurums','This display check temporarily supplies 24 as the quote and cancels with B. It confirms that the English labels use the correct numbers. The regular Myules price for this party is two.')
    page.append('</main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
