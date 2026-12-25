"""Spell vendor. Keep the original transactions, schools and command inputs."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import sage, sage_menu as warehouse, name_entry
from .remaster import check

r=sage.r
ROOT=r.WORK/'dill-menu'
shop=warehouse.shop
LABELS={
    21:('いいえ','No'),807:('が必要です。','required.'),
    816:('蒼龍','Soryu'),817:('朱鳥','Shucho'),818:('白虎','Byakko'),
    819:('玄武','Genbu'),820:('太陽','Solar'),821:('月','Lunar'),
    830:('この術を覚えると\n{SPELL_KIND}の術は全て忘れます\nいいですか？',
         'If you learn this spell, you will forget \nall {SPELL_KIND}-based spells.'),
    836:('はい','Yes'),848:('封印する','Forget')}
SCHOOLS=tuple(LABELS[i][1] for i in range(816,822))
HINT='X: Status Screen'
REGIONS=((0x658200,0x100),(0x658300,0xe41))


def base():
    return sage.read()


def sources():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        labels={i:(ja,en)for i,ja,en in db.execute("""SELECT id,ja,en FROM strings
                  WHERE category='system' AND id BETWEEN 21 AND 848""") if i in LABELS}
    check(labels==LABELS,'Different Steam spell vendor labels')
    return labels


def masks(stock):
    cell=shop.cell_data
    data=b''.join(cell(text,3,1)for text in SCHOOLS)
    # Preserve the aurum sign. Keep both the price and its six-cell tail in place.
    data+=stock[0x2dc240:0x2dc280:2]+cell(LABELS[807][1],5,9)
    data+=cell(HINT,8,19)+cell(LABELS[848][1],4,1)
    intro,tail=LABELS[830][1].splitlines()
    data+=cell(intro.rstrip(),13,1)+bytes(12*32)
    data+=cell(LABELS[836][1],2,1)+cell(LABELS[21][1],3,1)
    data+=b''.join(cell(tail.replace('{SPELL_KIND}',text),8,1)for text in SCHOOLS)
    check(len(data)==0xe40,'Spell bank size')
    return data+b'\0'


def edits(image):
    stock=r.rom_bytes()
    check(len(image)==8<<20,'Expected an expanded cartridge')
    for a,b,digest in (
        (0x5497d,0x5560f,'ea9f62eedaaac9b58ed67583203bd65094f30e822cdbe6253ac6fd0c52c20deb'),
        (0x3dfc33,0x3dfc79,'8fb57aab88e6d122bb7964c7262b0f23cd37371a3a061f9bac34c6fc1fdc9f79'),
        (0x3dfd06,0x3dfd27,'c806bc129d2f6a75abc0fe92272206363a5a01581054589099510ad19a5d8e0a'),
        (0x3e9ca6,0x3e9d46,'94a4d9b7e188d1a008358ef0fcd437f2fbea0192b98e86693ea5e8a595e33c91'),
        (0x5d836,0x5d940,'b0a3d5ccd21267aaa848677f06163f1093a514863677f44df5ca60f5ee00b7a4')):
        check(r.sha(image[a:b])==digest,'Changed spell menu or source')
    check(image[0x2dc240:0x2dc280]==stock[0x2dc240:0x2dc280],'Changed aurum icon')
    for p,n in REGIONS:
        check(image[p:p+n]==image[p-0x400000:p-0x400000+n]==stock[p-0x400000:p-0x400000+n],
              'Occupied spell vendor mirror')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].[\x82-\x91]\x65)',image,re.S):
        at=int.from_bytes(image[m.start()+1:m.start()+4],'little')
        check(not any(p<=at<p+n for p,n in REGIONS),'Spell vendor storage reference')
    code=name_entry.assemble('dill_menu')
    data=masks(stock)
    check(len(code)==110 and r.sha(code)=='8fc4f6c0b000e41187f84a06f497b559a030dd3a285b7d2661fc6c715778925d'
          and r.sha(data)=='958f252f8ea9095fb737e71583e09a93ce9e68bea346117a55dba317d5c930f7',
          'Unexpected vendor code or artwork')
    # Use one address per inventory record, including the duplicate Solar and Lunar vendors.
    table=bytes(0x3e+12*i for i in (0,1,2,3,4,4,5,5))
    out=[(REGIONS[0][0],code),(0x658280,table),(REGIONS[1][0],data)]
    for pos,old,new in (
        (0x4b02,'0003','8004'),(0x4b0b,'a90c85062003de','22008265eaeaea'),
        (0x4b2c,'a91285062003de','22098265eaeaea'),
        (0x4e04,'0a0a0a18693e00','221b8265eaeaea'),(0x4e1d,'02','03'),
        (0x4e82,'e2202003de','22278265ea'),
        (0x50a0,'0a0a0a18693e00','221b8265eaeaea'),(0x50b9,'02','03'),
        (0x5254,'bfa451c50a0a0a18693e','bf808265eaeaeaeaeaea'),
        (0x526b,'02','03'),(0x527c,'a902850ce606e606','a901850ca9178506'),
        (0x52af,'a976850e640f','a22203860eea'),
        (0x52f6,'12','14'),(0x52fe,'0c','08')):
        check(image[0x50000+pos:0x50000+pos+len(old)//2]==bytes.fromhex(old)
              and len(old)==len(new),f'Changed vendor instruction at C5:{pos:04X}')
        out.append((0x50000+pos,bytes.fromhex(new)))
    # The preceding 13-cell draw now carries the entire first line.
    # Draw "all" in black and the remaining seven cells in blue.
    # C5:5435 has already cleared the third line.
    row=bytes.fromhex('a9128506 a90a8508 a901850c a05602840e 204ed8 '
                      'a9138506 a907850c a05a02840e 2036d8')
    out.append((0x54ea8,row+bytes([0xea])*(0x4ee8-0x4ea8-len(row))))
    return sorted(out)


def apply(image):
    return warehouse.menus.c.s.redwood.yew.join(image,image,edits(image))


SHA='d293363560d88722c1328a874e5900df6b83ea9f6554c6928d629c896c778aeb'
LENGTH=dict(buy=3,forget=6,poor=5,status=7,list=18,decline=5,
            change=4,byakko=4,genbu=4,solar=4,lunar=4)
MODES=tuple(LENGTH)


def capture(folder,image):
    driver=warehouse.menus.driver
    driver.capture(folder,image,driver.batteries()['roll4'],driver='dill_menu.lua')


def replay(root,control,image,*,modes=MODES):
    check(image==apply(control),'Unexpected spell vendor cartridge')
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/m/side,data)for m in modes
              for side,data in (('control',control),('trial',image))]
        for job in jobs:
            job.result()

# Old school, requested shop table index. Solar and Lunar each have two lists.
WARN={'decline':(0,1),'change':(1,0),'byakko':(2,3),'genbu':(3,2),
      'solar':(4,6),'lunar':(5,4)}
HALL={'status':(2,4,5),'list':tuple(range(6)),'poor':(3,),'decline':(1,),
      'change':(0,),'byakko':(3,),'genbu':(2,),'solar':(5,),'lunar':(4,5)}


def _timing(a,b,mode):
    start=960
    back=start+(LENGTH[mode]-1)*120
    last=back+720
    shots=[855,*range(start+75,back+76,120),back+135,back+315,back+555,back+615,last]
    original,trial=[r.read_trace(p)for p in (a,b)]
    n=4 if mode=='status' else 1
    for data,count in [(original,0),(trial,n*2304+(2432 if mode in WARN else 0))]:
        check(data[-2:]==[(last,'reads',str(count)),(last,'done',str(last))]
              and [f for f,k,v in data if k=='state']==list(range(720,last+1))
              and [f for f,k,v in data if k=='shot']==shots
              and [(f,v) for f,k,v in data if k=='entry']==[(797,'0'),(back+257,'0')]
              and not any(k=='unexpected' for f,k,v in data),'Incomplete spell vendor trace')
    revised=[row for row in trial if row[1]!='selector']
    check(len(original)==len(revised),'Extra vendor calls')
    selector=[int(v,16)-0x658280 for f,k,v in trial if k=='selector']
    expected=[6 if i==5 else i for i in HALL.get(mode,(0,))]
    check(selector==expected*dict(list=7,status=5,forget=3).get(mode,2),'Wrong school selector')
    prices={'buy':[300],'forget':[300],'poor':[200,2800],'status':[300],
            'list':[300,200,300,200,600,400],'decline':[200],'change':[300],
            'byakko':[200],'genbu':[300],'solar':[400],'lunar':[600]}
    check([int(v.split()[2],16)for f,k,v in original if k=='call' and v.startswith('C5CBA8 55B6 ')]
          ==prices[mode],'Different quoted prices')
    check([(f,v.split()[2:4])for f,k,v in original if k=='call'and v[:6]=='C54E82']
          ==([(1086,[f'{i:02X}'for i in WARN[mode]])] if mode in WARN else []),'Wrong school warning')
    check([f for f,k,v in original if k=='call'and v[:6]=='C54F1E']
          ==([1200]if mode=='change'else []),'Wrong switch decision')
    check([f for f,k,v in original if k=='stock']==([829,*range(1085,2886,360)]if mode=='list'else []),
          'Unexpected availability override')
    transfers=[]
    shifts=[]
    calls=beam=peak=0
    for (f,k,v),(g,l,w) in zip(original[:-2],revised[:-2]):
        check((f,k)==(g,l),f'Moved vendor event {mode}/{f}')
        if k not in ('call','beam'):
            check(v==w,f'Changed vendor {k} at {mode}/{f}')
            continue
        one,two=v.split(),w.split()
        if k=='call':
            calls+=1
            if one[:4]==['C5F4A3','0600','21F0','0300']:
                transfers.append(f)
                one[3]='0480'
            delta=(int(one[-2])-int(two[-2]))*1364+int(one[-1])-int(two[-1])
            peak=max(peak,abs((delta+131*1364)%(262*1364)-131*1364))
        else:
            beam+=1
            if one[-2]!=two[-2]:
                u,t=int(one[-2]),int(two[-2])
                check((u,t)in ((247,246),(248,246),(248,247),(249,248),(232,234),(230,231),(240,237)),
                      f'Unexpected display shift {mode}/{f}')
                shifts.append((f,u,t))
        check(one[:-2]==two[:-2],f'Changed vendor {k} at {mode}/{f}')
    check(transfers==([831,1091,1208,1328] if mode=='status'else [831])
          and transfers==[f for f,u,t in shifts if (u,t)==(232,234)]and peak<=3400,
          'Changed spell vendor upload')
    return shots,back,dict(states=last-719,beam=beam,call=calls,peak_clocks=peak,
                           uploads=transfers,vblank=shifts,selectors=selector)


def _party(mode,f,p):
    school=WARN[mode][0] if mode in WARN else None
    level=[0]*6
    spell=255
    if school is not None:
        level[school]=1
        spell=0xab+school*7
    spent=300 if (mode in ('buy','forget') and f>=1155) or (mode=='change' and f>=1275) else 0
    if spent:
        level=[1,0,0,0,0,0]
        if mode!='forget' or f<1515:
            spell=0xab
    check(len(p)==1280 and p[0x3f:0x47]==bytes([spell]+[255]*7) and p[0x2a:0x30]==bytes(level)
          and int.from_bytes(p[0x31a:0x31c],'little')==2100-spent and p[0x1d]==(5 if spent else 0),
          f'Unexpected spell, level or payment at {mode}/{f}')


def _get(v,x,y):
    return struct.unpack_from('<H',v,0x9800+64*y+2*x)[0]


def _put(v,x,y,n,tile,pal=0x2000):
    for i in range(n):
        for row in (0,1):
            value=pal+(tile+4*i+row*2 if tile else 0)
            struct.pack_into('<H',v,0x9800+64*(y+row)+2*(x+i),value)


def _video(data,before,mode,f,back):
    check(len(before)==65536,'Incomplete VRAM')
    v=bytearray(before)
    masks=[]
    def mark(x,y,n):
        masks.extend((x+i,y)for i in range(n))
    def stage(a,b,source,pin):
        check(r.sha(before[a:b])==pin and len(source)*2==b-a and
              not any(before[a+1:b:2]),f'Unexpected native graphics at {a:04x}')
        v[a:b:2]=source
    if 832<=f<back:
        stage(0x43e0,0x4860,data[:0x240],'8ab5f1ee1cc3f93eec880ed052794c211849aee52101b43a9ed8e79989732b29')
    if 833<=f<back:
        stage(0x6ea0,0x7320,data[0x240:0x480],'165bc8572829b957426048158a7d1753bf82b95afa10267ccd54afab7fd63cec')
    if f>=back:
        stage(0x7000,0x7320,data[0x2f0:0x480],'3c688ccd093dd6421629b83515308fd2ac5175fb534b6879eae42e2533500eeb')
    if mode in WARN and 1155<=f<back:
        start=0x840+256*WARN[mode][0]
        row=data[0x480:0x620]+data[start:start+256]+data[0x720:0x840]
        stage(0x6220,0x69a0,row,'03672419d14da2aaedf8d02c88f0611f2759e4e920fab9ec353389c77299aef7')
    if 831<=f<back+240:
        hall=_get(v,18,19)==0x2302
        count=len(HALL.get(mode,(0,))) if hall else 1
        for i in range(count):
            y=3+2*i
            tile=_get(v,20,y)
            index=((tile&1023)-0x3e)//8
            pal=tile&0xfc00
            check(0<=index<=5 and pal in (0x2000,0x2400) and tile==pal+0x3e+8*index,
                  f'Wrong school tile {mode}/{f}')
            if hall:
                check(index==HALL.get(mode,(0,))[i],'Wrong vendor list')
            elif mode=='list':
                check(index==(f-1035)//360,'Wrong list heading')
            _put(v,20,y,3,0x3e+index*12,pal)
            mark(20,y,3)
        if hall:
            y=3+count*2
            check(_get(v,20,y)==0x2476,'Missing Forget')
            _put(v,20,y,4,0x322,0x2400)
            mark(20,y,4)
            _put(v,18,19,12,0)
            _put(v,20,19,8,0x302)
            mark(18,19,12)
        if _get(v,23,18)==0x22ea:
            mark(24,18,5)
        warning=_get(v,18,8)==0x2222
        check(warning==((mode in WARN and f==1155) or (mode=='decline' and f==1275)),
              'Unexpected school warning frame')
        if warning:
            check(mode in WARN and _get(v,26,8)==0x243e+8*WARN[mode][0],'Wrong old school')
            yes,no=(0x2686,0x228e) if f==1155 else (0x2286,0x268e)
            check((_get(v,20,15),_get(v,24,15))==(yes,no),'Wrong confirmation choice')
            _put(v,18,8,13,0x222)
            _put(v,18,10,1,0x256)
            _put(v,19,10,7,0x25a,0x2400)
            _put(v,18,12,6,0)
            mark(18,8,13)
            mark(18,10,8)
            mark(18,12,6)
            mark(20,15,2)
            mark(24,15,3)
    return bytes(v),masks


def _pixels(a,b,f,locations):
    from PIL import Image, ImageChops
    masks=[]
    for p in (a,b):
        v=(p/f'{f}.vram').read_bytes()
        ink={}
        for x,y in locations:
            tile=_get(v,x,y)
            if not tile&1023:
                continue
            color={0x2000:(8,8,8),0x2400:(0,0,255)}[tile&0xfc00]
            check(_get(v,x,y+1)==tile+2,'Broken lower half')
            for pt in warehouse.gear._mask(v,x,y,tile&1023):
                ink[pt]=color
        masks.append(ink)
    for delta in (0,-1,1,-2,2,-3,3,-4,4):
        paths=[p/f'{f+delta}.png'for p in (a,b)]
        if not all(p.exists()for p in paths):
            continue
        if not locations:
            if paths[0].read_bytes()==paths[1].read_bytes():
                return delta
            continue
        frames=[Image.open(p).convert('RGB')for p in paths]
        if any(i.size!=(512,448)for i in frames):
            continue
        diff=ImageChops.difference(*frames)
        if any(i.getpixel(pt)!=color for i,mask in zip(frames,masks)for pt,color in mask.items()):
            continue
        for mask in masks:
            for pt in mask:
                diff.putpixel(pt,(0,0,0))
        if diff.getbbox() is None:
            return delta
    raise ValueError(f'Unmatched spell vendor screenshot at {a}/{f}')


def verify_case(root,mode,control,image):
    a,b=[root/mode/side for side in ('control','trial')]
    for p,data in ((a,control),(b,image)):
        check((p/'sha256.txt').read_text()==r.sha(data),'Different spell vendor recording')
    check((a/'initial.srm').read_bytes()==(b/'initial.srm').read_bytes()==warehouse.menus.driver.batteries()['roll4']
          and (a/'start.bin').read_bytes()==(b/'start.bin').read_bytes(),'Changed initial state')
    _party(mode,0,(a/'start.bin').read_bytes())
    shots,back,result=_timing(a,b,mode)
    poses={}
    fades={}
    data=masks(r.rom_bytes())
    for f in [*range(829,837),*shots]:
        p=(a/f'{f}.party').read_bytes()
        o=(a/f'{f}.video').read_bytes()
        _party(mode,f,p)
        check((b/f'{f}.party').read_bytes()==p,'Different party')
        check((b/f'{f}.video').read_bytes()==o and len(o)==1056,'Different sprites or palette')
        v,locations=_video(data,(a/f'{f}.vram').read_bytes(),mode,f,back)
        check((b/f'{f}.vram').read_bytes()==v,f'Changed VRAM at {mode}/{f}')
        if f in (back+75,back+555):
            # These transitional field PNGs can sample different fade steps.
            # Their PPU data and full brightness schedule remain mandatory.
            # The next settled field comparison is 60 frames later.
            fades[f]=(a/f'{f}.png').read_bytes()==(b/f'{f}.png').read_bytes()
        elif f in shots and f!=shots[-1]:
            visible=f<back and not (mode=='status' and f==1035)
            poses[f]=_pixels(a,b,f,locations if visible else [])
    return dict(**result,poses=poses,fade_png_equal=fades,ppu=len(shots)+8,panels=sum(f<back for f in shots))


def verify(root,control,image):
    check(apply(control)==image,'Not the spell vendor overlay on this input')
    sources()
    return {mode:verify_case(root,mode,control,image)for mode in MODES}


EXAMPLES=(
    ('list',855,'Six schools in one list','This test supplies one availability flag per school. Each icon stays with its original name.'),
    ('buy',1035,'Soryu · 300 aurums','The currency sign, price and spell costs retain their native positions. Only the price suffix changes.'),
    ('buy',1155,'Purchase complete','Snooze appears in the first slot. Katarina now has 1,800 aurums, down from 2,100.'),
    ('forget',1395,'Forget · select Snooze','The hand points to the learned spell. Its description still uses the existing English spell help.'),
    ('forget',1515,'Snooze removed','The first slot is empty again. Soryu remains at level 1 and no aurums were refunded.'),
    ('poor',1275,'Insufficient funds','Thunderclap costs 2,800 aurums. Trying to buy it with 2,100 left the balance and spell list unchanged.'),
    ('status',1035,'X opens the status screen','The Japanese controller hint has no matching Steam label. The original X button opens this screen.'),
    ('status',1275,'Shoulder switch · Souffle','The three-school list stays in place when switching to the second character.'),
    ('decline',1155,'Changing schools · Yes selected','This test starts with a supplied Soryu spell. The blue phrase names the school whose spells would be lost.'),
    ('decline',1275,'No selected','Pressing A here keeps Snooze and the current balance.'),
    ('change',1155,'Switch from Shucho to Soryu','The reverse test starts with Flashfire. Answering Yes clears the previous school.'),
    ('change',1275,'Switch complete','Snooze replaces Flashfire, the school level changes, and 300 aurums are paid.'),
    ('buy',1515,'Back in the field menu','The ordinary field menu shows the reduced balance. Both pictures have identical pixels.'))


def gallery(root,control,image):
    checks=verify(root,control,image)
    from html import escape
    records=dict(control=r.sha(control),image=r.sha(image),sources=sources(),hint=HINT,checks=checks)
    (root/'checks.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spell vendor · Before and after</title>
<style>body{font:17px/1.5 system-ui;background:#141c24;color:#f1ede5;max-width:1100px;margin:2rem auto;padding:0 1rem}
h1,h2,a,strong{color:#ffda91}h2{margin:2rem 0 .4rem;font-size:1.3rem}p{max-width:86ch;margin:.4rem 0 1rem}
main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}
@media(max-width:640px){main{grid-template-columns:1fr}}</style>
<h1>Spell vendor</h1>
<p>Each pair uses the same save and controller inputs in Mesen. A test hook opens the game's spell vendor.
The six-school list and the school-change tests supply additional availability or known spells.
The remaining examples use the save's original spells and balance.</p>
<p>Eleven pairs passed. Click a screenshot for the original capture or open the <a href="checks.json">measurements</a>.</p>''']
    for mode,f,title,note in EXAMPLES:
        page.append(f'<h2>{escape(title)}</h2><p>{escape(note)}</p><main>')
        for side,label in (('control','Before'),('trial','English vendor')):
            frame=f+checks[mode]['poses'][f]
            file=f'{mode}/{side}/{frame}.png'
            page.append(f'<figure><figcaption><strong>{label}</strong> · {frame}</figcaption>'
                        f'<a href="{file}"><img src="{file}" alt="{escape(title)} · {label}"></a></figure>')
        page.append('</main>')
    page.append('</html>')
    (root/'index.html').write_text('\n'.join(page))
    return checks
