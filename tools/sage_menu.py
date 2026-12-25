"""Mode 7 Warehouse names, list headings and original item stat labels."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import thyme, cinnamon_menus as menus, shop_prompts as shop, name_entry, chestnut_equipment as gear
from .remaster import check

r=thyme.r
ROOT=r.WORK/'sage-menu'
LABELS={870:('倉庫','Warehouse'),880:('持ち物','Inventory'),872:('預ける','Store'),873:('引き出す','Retrieve')}
LAYOUT=(('Page',3,21),('Warehouse',4,4),('Inventory',4,7),('Retrieve',3,2),('Store',2,2))
REGIONS=((0x65f000,64),(0x65f600,1024))


def base():
    return thyme.read(thyme.ALIGNED)


def sources():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        labels={i:(ja,en)for i,ja,en in db.execute("""SELECT id,ja,en FROM strings
                  WHERE category='system' AND id IN (870,880,872,873)""")}
    check(labels==LABELS,'Different Steam Warehouse labels')
    return labels


def masks():
    data=bytearray(1024)
    data[::2]=b''.join(shop.cell_data(*row)for row in LAYOUT)
    return bytes(data)


def edits(image):
    stock=r.rom_bytes()
    check(len(image)==8<<20 and r.sha(image[0x59de8:0x5a643])==
          'e2c64f5862bb352ce6d242e8cb91fee3fb0c4651c6d32890f1bba49b5f10017f',
          'Changed Warehouse menu')
    for p,n in REGIONS:
        check(image[p:p+n]==image[p-0x400000:p-0x400000+n]==stock[p-0x400000:p-0x400000+n],
              'Occupied Warehouse mirror')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].[\xf0-\xfc]\x65)',image,re.S):
        at=int.from_bytes(image[m.start()+1:m.start()+4],'little')
        check(not any(p<=at<p+n for p,n in REGIONS),'Warehouse storage reference')
    for p,n,digest in (
        (0x52e00,8,'f240895a22d8b656c1b7cb674f1734dd0ecf82ae0a27b5f1b00688219c26fb3b'),
        (0x5f96c,96,'605fb45cafb32db1982d3d1720b8717c68715ee9bf3b2893563b2d084ece56ea'),
        (0x16a700,0x500,'b9102901bbed4c428b10c57c8cc5bccaa50b87c92811adcf8d68420f790b8841'),
        (0x5e6a8,192,'c6f742573aa794ccc7b084894a24ce674896a056e6ebbd3b0ce8b798d85d25ba')):
        check(r.sha(image[p:p+n])==digest,'Changed stat labels or banner reader')
    check(image[0x3dfc6d:0x3dfcd8]==stock[0x3dfc6d:0x3dfcd8],'Different Warehouse source')
    program=name_entry.assemble('sage_menu')
    data=masks()
    check(len(program)<=64 and r.sha(program)=='960ff36bd48ae878781707ee1ce7be928159bfddf751eb590804019f4578f264'
          and r.sha(data)=='ac98321211caa606aae36a92a86faa9cc6c9d32a48b9b48c4e0985cb459196d2'
          and image[0x5ccf00:0x5ccfc0]==data[:192],'Unexpected Page or loader')
    result=[(REGIONS[0][0],program),(REGIONS[1][0],data)]
    for p,old,new in (
        (0x9e53,'2003de','20002e'),
        (0x9e61,'f021','9021'),(0x9e67,'4003','0004'),
        (0x9e73,'e2202003de','2200f065ea'),
        (0x9e86,'03','04'),(0x9e8a,'46','4e'),
        (0x9e97,'0c','0b'),(0x9e9b,'02','04'),
        (0x9eaa,'02','04'),(0x9eb0,'0c','0b'),(0x9ebb,'03','04'),
        (0x9eed,'03','02'),(0x9ef1,'62','6a'),
        (0x9f0c,'04','03'),(0x9f10,'52','5e')):
        pos=0x50000+p
        check(image[pos:pos+len(old)//2]==bytes.fromhex(old),f'Changed call {p:04x}')
        result.append((pos,bytes.fromhex(new)))
    return sorted(result)


def apply(image):
    return menus.c.s.redwood.yew.join(image,image,edits(image))


SHA='c813e6ee7fe71c25025647a823ce30da003391da447559f1ce2a89acdcd4a385'
MODES=('withdraw','store','many','shields','cancel','empty')


def capture(folder,image):
    menus.driver.capture(folder,image,menus.driver.batteries()['roll4'],driver='sage_menu.lua')


def replay(root,control,image,*,modes=MODES):
    check(image==apply(control),'Unexpected Warehouse cartridge')
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/m/side,data) for m in modes
              for side,data in (('control',control),('trial',image))]
        for job in jobs:
            job.result()


LENGTH={'withdraw':6,'store':5,'many':12,'shields':6,'cancel':5,'empty':3}
TITLE_HASH='3f8c918a90c9082a36e526f32af2b9460d54c2ef0ae2823f261fd85b30d01aca'


def _timing(left,right,mode):
    original,new=[r.read_trace(d)for d in (left,right)]
    transfer=828 if mode=='many' else 827
    back=840+105*LENGTH[mode]
    end=back+1170
    reads=[row for row in new if row[1]in ('read','loaded')]
    check(reads==[(transfer-1,'read','65F600 65F00F'),(transfer-1,'loaded','1024')],
          'Wrong banner reads')
    revised=[row for row in new if row[1]not in ('read','loaded')]
    check(not any(k in ('read','loaded','unexpected')for f,k,v in original)
          and len(original)==len(revised) and original[-1]==(end,'done',str(end)),
          'Unexpected Warehouse read or duration')
    check([f for f,k,v in original if k=='state']==list(range(720,end+1))
          and [(f,v)for f,k,v in original if k=='entry']==[(797,'0'),(back+227,'0')],
          'Wrong dispatch or field return')
    expected={'withdraw':[(1266,'C5A1CE')],'store':[(1159,'C5A09E')]}
    check([(f,v[:6])for f,k,v in original if k=='call'and v[:6]in ('C5A1CE','C5A09E')]
          ==expected.get(mode,[]),'Unexpected transfer')
    shifts=[]
    changed=[]
    calls=peak=beam=0
    for (f,k,v),(g,l,w) in zip(original,revised):
        check((f,k)==(g,l),'Moved Warehouse event')
        if k not in ('beam','call'):
            check(v==w,f'Different {mode} {k} at {f}')
            continue
        a,b=v.split(),w.split()
        if k=='call':
            calls+=1
            if a[:4]==['C5F4A3','0600','21F0','0340']:
                changed.append(f)
                a[2:4]=['2190','0400']
            delta=(int(a[-2])-int(b[-2]))*1364+int(a[-1])-int(b[-1])
            peak=max(peak,abs((delta+131*1364)%(262*1364)-131*1364))
        else:
            beam+=1
            if a[-2]!=b[-2]:
                shifts.append((f,int(a[0]),int(a[-2]),int(b[-2])))
        check(a[:-2]==b[:-2],f'Different {k} at {mode}/{f}')
    check(changed==[transfer]and shifts==[(transfer,1,233,236)]and peak<=4800,
          'Changed Warehouse graphics timing')
    shots=[855,*range(1020,back+76,105),*range(back+285,back+1006,120),end]
    check(shots==[f for f,k,v in original if k=='shot'],'Missing Warehouse screenshots')
    if mode=='many':
        pages={(v.split()[7],v.split()[8])for f,k,v in original if k=='state'and 855<=f<back}
        check(pages=={('00','00'),('00','01'),('00','02'),('01','01')},'Did not change both pages')
    return shots,back,dict(states=end-719,beam=beam,call=calls,peak_clocks=peak,upload=transfer)


def _banner(x,cells):
    return b''.join(bytes([x+8*i,8+8*j,0xf0+2*piece+j,0x1c])
                    for i,piece in enumerate([0]+[1]*cells+[2])for j in (0,1))


def _map(v,cell,y,count,start,ink):
    for i in range(count):
        for half in (0,1):
            p=0xb000+64*(y+half)+2*(cell+i)
            v[p:p+2]=bytes([start+4*i+2*half,ink]) if start else bytes(2)


def _stats(image,native):
    data=bytearray(native)
    for i in range(24):
        p=int.from_bytes(image[0x16a700+2*i:0x16a702+2*i],'little')
        if p:
            check(0xa7a0<=p<=0xabff,'Stat source outside English table')
            data[64*i:64*(i+1):2]=image[0x160000+p:0x160020+p]
    return bytes(data)


def video(image,before,sprites,f,transfer,back,mode):
    check(len(before)==65536 and len(sprites)==1056,'Incomplete PPU data')
    v,o=bytearray(before),bytearray(sprites)
    if f>=transfer:
        v[0x79c0:0x7fc0]=_stats(image,before[0x79c0:0x7fc0])
    # The first Store help upload copies seven rows from the same buffer.
    # After the last displayed line it includes six unused stat cells.
    # Selecting the next item repaints two of them. Cancel clears all six.
    if f>=1020 and (mode=='store' or (mode=='cancel' and f<1230)):
        start=0x7060 if f<1230 else 0x70e0
        check(before[start:0x71e0]==before[start+0xde0:0x7fc0],'Different help suffix')
        v[start:0x71e0]=v[start+0xde0:0x7fc0]
        if f<back:
            check(not any((start-0x4000)//16<=tile&1023<0x31e
                          for tile in struct.unpack_from('<896H',v,0xb000)),'Visible suffix tile')
    if transfer<f<back:
        check(r.sha(v[0x4320:0x4720])=='ed05f9f68cc4500a56593d6049432911aab37d5f7d5e4f2403fa00daeca8550a',
              'Unexpected original headings')
        v[0x4320:0x4720]=masks()
        _map(v,11,1,4,0x3e,32)
        _map(v,18,1,4,0x4e,32)
    if transfer+2<=f<back:
        for p,x,n in ((400,88,2),(456,136,3)):
            check(o[p:p+8*(n+2)]==_banner(x,n),'Unexpected native banner')
        o[400:448]=_banner(80,4)
        o[456:504]=_banner(136,4)
    if transfer+3<=f<back:
        for y,n,tile in [(20,2,0x6a),(22,3,0x5e)]:
            ink=v[0xb000+64*y+11]
            check(ink in (32,36),'Invalid active command palette')
            _map(v,5,y,n,tile,ink)
            _map(v,5+n,y,1,0,0)
    return bytes(v),bytes(o)


def _transfer(start,current,mode,f):
    expected=bytearray(start[0x32a:0x469])
    if mode in ('many','shields'):
        # The original menu clamps these injected shield stacks on entry.
        count=18 if mode=='many' else 1
        check(min(expected[0x90:0x90+count])>9,'Incorrect wide fixture')
        expected[0x90:0x90+count]=bytes([9])*count
    if mode=='withdraw' and f>=1335:
        check(expected[6:8]==b'\xff\0'and expected[0x3fa-0x32a]==1,'Wrong withdrawal fixture')
        expected[6:8]=bytes([144,1])
        expected[0x3fa-0x32a]=0
    if mode=='store' and f>=1230:
        check(expected[:8]==bytes([5,1,20,1,0,1,255,0])and expected[0x36f-0x32a]==0,
              'Wrong deposit fixture')
        expected[:6]=bytes([20,1,0,1,255,0])
        expected[0x36f-0x32a]=1
    check(current[0x32a:0x469]==expected,f'Unexpected item movement at {mode}/{f}')


def _pixels(a,b,f,*,offset=0):
    from PIL import Image,ImageChops
    old=Image.open(a/f'{f+offset}.png').convert('RGB')
    new=Image.open(b/f'{f}.png').convert('RGB')
    check(old.size==new.size==(512,448),'Wrong Warehouse resolution')
    check(r.sha(new.crop((160,14,368,48)).tobytes())==TITLE_HASH,'Changed banner edges or text')
    diff=ImageChops.difference(old,new)
    diff.paste(0,(160,14,368,48))
    for path,pic in ((a,old),(b,new)):
        v=(path/f'{f+offset if path==a else f}.vram').read_bytes()
        cells=[(x,1)for x in range(2,26)]+[(x,y)for y in (20,22)for x in range(5,9)]
        cells.extend((x,y)for y in (21,23,25) for x in range(17,24))
        for x,y in cells:
            tile=int.from_bytes(v[0xb000+64*y+2*x:0xb002+64*y+2*x],'little')
            if y==1 and not 0x32<=tile&1023<0x52 or y>22 and not 0x39c<=tile&1023<0x3fc:
                continue
            if y==21 and not 0x39c<=tile&1023<0x3fc:
                continue
            if not tile:
                continue
            ink=gear._mask(v,x,y,tile&1023)
            colors={(0,0,255)}if tile&0x400 else {(8,8,8)}
            if y in (21,23,25):
                colors.add((8,8,132))
            for pt in ink:
                check(pic.getpixel(pt)in colors,f'Missing Warehouse ink at {pt} on {path}/{f}')
                diff.putpixel(pt,(0,0,0))
                if y in (21,23,25)and pt[0]%2:
                    # The transparent blue overlay affects the next column.
                    pos=(pt[0]+1,pt[1])
                    red,green,blue=diff.getpixel(pos)
                    if red==green==0 and blue<=124:
                        diff.putpixel(pos,(0,0,0))
    check(diff.getbbox() is None,f'Changed outside Warehouse masks {diff.getbbox()} at {a}/{f}')


def _return(a,b,f):
    # Use a complete common screenshot at the same tick on both runs.
    for i in (0,-1,1,-2,2,-3,3,-4,4):
        left,right=[path/f'{f+i}.png' for path in (a,b)]
        if left.exists() and right.exists() and left.read_bytes()==right.read_bytes():
            return i
    raise ValueError(f'Different return frame at {a}/{f}')


def verify_case(root,mode,control,image):
    a,b=[root/mode/key for key in ('control','trial')]
    for folder,cart in ((a,control),(b,image)):
        check((folder/'sha256.txt').read_text()==r.sha(cart),'Different Warehouse capture')
    check((a/'initial.srm').read_bytes()==(b/'initial.srm').read_bytes()==menus.driver.batteries()['roll4']
          and (a/'start.bin').read_bytes()==(b/'start.bin').read_bytes(),'Wrong battery or fixture')
    shots,back,summary=_timing(a,b,mode)
    frames=[*range(824,835),*shots]
    poses={}
    phase={}
    for f in frames:
        for ext in ('vram','video','party'):
            check((a/f'{f}.{ext}').exists()and (b/f'{f}.{ext}').exists(),'Missing Warehouse snapshot')
        v,o=video(control,(a/f'{f}.vram').read_bytes(),(a/f'{f}.video').read_bytes(),f,summary['upload'],back,mode)
        check((b/f'{f}.vram').read_bytes()==v and (b/f'{f}.video').read_bytes()==o,
              f'Different graphics, banner sprites or colors at {mode}/{f}')
        party=(a/f'{f}.party').read_bytes()
        check((b/f'{f}.party').read_bytes()==party and len(party)==1280,'Different Warehouse data')
        if f in shots:
            _transfer((a/'start.bin').read_bytes(),party,mode,f)
            if f<back:
                try:
                    _pixels(a,b,f)
                except ValueError:
                    if mode not in ('shields','cancel','withdraw','store') or f not in (1125,1230):
                        raise
                    phase[f]=_cursor(root,mode,f,control,summary['upload'],back)
            elif f!=shots[-1]:
                try:
                    poses[f]=_return(a,b,f)
                except ValueError:
                    if not (root/'phase'/mode).exists():
                        raise
                    poses[f]=_field_phase(root,mode,f,control,summary['upload'],back)
                    phase[f]='field'
    return dict(**summary,panels=sum(f<back for f in shots),ppu=len(frames),poses=poses,phase=phase)


def verify(root,control,image):
    check(apply(control)==image,'Not the Warehouse overlay on this input')
    sources()
    return {mode:verify_case(root,mode,control,image)for mode in MODES}


def _cursor(root,mode,f,image,transfer,back):
    """The secondary cursor blinks while awaiting the second A press."""
    a,b=[root/'phase'/mode/key for key in ('control','trial')]
    for alt in (a,b):
        nominal=root/mode/alt.name
        for key in ('sha256.txt','trace.tsv','start.bin',f'{f}.vram',f'{f}.video',f'{f}.party'):
            check((nominal/key).read_bytes()==(alt/key).read_bytes(),f'Different cursor control at {key}')
    for tick in range(f-6,f+7):
        v,o=video(image,(a/f'{tick}.vram').read_bytes(),(a/f'{tick}.video').read_bytes(),
                  tick,transfer,back,mode)
        check((b/f'{tick}.vram').read_bytes()==v and (b/f'{tick}.video').read_bytes()==o,
              'Changed blinking cursor or graphics')
    # Match both original captures independently to a complete control
    # with the same cursor pose. No cursor or portrait pixels are masked.
    def fetch(left,right,shift):
        for i in (0,-1,1,-2,2,-3,3,-4,4,-5,5,-6,6):
            try:
                _pixels(left,right,f if shift else f+i,offset=i if shift else -i)
                return i
            except ValueError:
                continue
        raise ValueError(f'No full cursor match for {mode} {f}')
    return [fetch(a,root/mode/'trial',True),fetch(root/mode/'control',b,False)]


def _field_phase(root,mode,f,image,transfer,back):
    """A moving field NPC may have a different screenshot phase after closing."""
    a,b=[root/'phase'/mode/key for key in ('control','trial')]
    for alt in (a,b):
        nominal=root/mode/alt.name
        for key in ('sha256.txt','trace.tsv','start.bin',f'{f}.vram',f'{f}.video',f'{f}.party'):
            check((nominal/key).read_bytes()==(alt/key).read_bytes(),'Changed field control')
    for tick in range(f-4,f+5):
        v,o=video(image,(a/f'{tick}.vram').read_bytes(),(a/f'{tick}.video').read_bytes(),
                  tick,transfer,back,mode)
        check((b/f'{tick}.vram').read_bytes()==v and (b/f'{tick}.video').read_bytes()==o,
              'Changed field graphics')
    # Compare only complete frames at one common tick. All four recordings
    # were checked above against their exact trace and PPU states.
    for before,after in [(a,b),(a,root/mode/'trial'),(root/mode/'control',b)]:
        try:
            return _return(before,after,f)
        except ValueError:
            continue
    raise ValueError(f'Different repeated field pose at {mode}/{f}')


EXAMPLES=(
    ('withdraw',855,'Warehouse and Inventory','The original two lists and their contents on entry.'),
    ('withdraw',1125,'Retrieve · Leather Armor','The active command stays blue. Physical and magic defense use the existing Inventory labels.'),
    ('withdraw',1335,'Withdrawal complete','One Leather Armor moved to Inventory. The selection advances to Silk Shirt.'),
    ('store',1230,'Deposit complete','Faerie Stone moved to the Warehouse. The next item shows its weapon attack.'),
    ('many',1230,'Warehouse · Page 2 of 3','The supplied stock spans three pages. The right list stays on its first page.'),
    ('many',1335,'Warehouse · Page 3 of 3','Only the final two entries remain on this page.'),
    ('many',1860,'Inventory · Page 2 of 2','The two lists scroll independently. The figures still use their original spacing.'),
    ('empty',1125,'Empty Warehouse','Trying Retrieve with no stored items leaves Inventory unchanged.'),
    ('withdraw',2235,'Back in Inventory','The normal field menu still shows the retrieved armor.'))


def gallery(root,control,image):
    checks=verify(root,control,image)
    report=dict(control=r.sha(control),image=r.sha(image),labels=sources(),checks=checks)
    (root/'checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Warehouse · Store and Retrieve</title>
<style>body{max-width:1080px;margin:2rem auto;padding:0 1rem;color:#eee9df;background:#181d26;
font:17px/1.5 system-ui} h1,h2,strong,a{color:#ffd787} h2{margin:2rem 0 0;font-size:1.35rem}
p{max-width:90ch} section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0} img{display:block;width:100%;image-rendering:pixelated}
@media(max-width:620px){section{grid-template-columns:1fr}}</style>
<h1>Warehouse · Store and Retrieve</h1>
<p>These Mesen replays load a controller save, then open the Warehouse through the game's
menu dispatcher. The transfers use the original commands and the save’s items.
Only the multi-page and empty examples here use supplied stocks.</p>
<p>All six paired routes passed. View the <a href="checks.json">verification data</a>
or select a screenshot to see the original capture.</p>''']
    for mode,f,title,detail in EXAMPLES:
        page.append(f'<h2>{title}</h2><p>{detail}</p><section>')
        offset=checks[mode]['poses'].get(f,0)
        for side,label in [('control','Before'),('trial','English labels')]:
            file=f'{mode}/{side}/{f+offset}.png'
            page.append(f'<figure><figcaption><strong>{label}</strong></figcaption>'
                        f'<a href="{file}"><img src="{file}" alt="{title} · {label}"></a></figure>')
        page.append('</section>')
    page.append('</html>')
    (root/'index.html').write_text('\n'.join(page))
    return checks
