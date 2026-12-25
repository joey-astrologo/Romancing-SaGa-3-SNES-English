"""Keep all of C04's original formatters and add two fixed-size map uploads."""
from . import sycamore_profile as first
from .remaster import check
import json,struct

age=first.age
r=first.r
ROOT=first.ROOT/'aligned'
SHA='6ff6c7c13f100f0e73a11767c74b0f7b332f6a2758e043b35929919615592c91'
CASES=[(0,i) for i in first.INDICES]+[(slot,i) for slot in range(1,8) for i in (0,10,26)]


def steering(root,base,image):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import sys,os,PIL,subprocess
    out=root/'routes'
    out.mkdir()
    def run(job):
        slot,i,key=job
        with TemporaryDirectory(dir=out) as path:
            p=Path(path)
            (p/'test.sfc').write_bytes(base if key=='control' else image)
            env=dict(os.environ,HOME=path,RS3_CORES=str(r.CORES),
                     PYTHONPATH=os.pathsep.join((str(r.ROOT),str(Path(PIL.__file__).parents[1]))))
            subprocess.run([sys.executable,'-B','-m','tools.sycamore_profile',str(i),str(slot)],
                           cwd=p,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            record=json.loads((p/'core.json').read_text())
            record['sha256']=r.sha((p/'test.sfc').read_bytes())
            (out/f'{key}-{slot}-{i}.json').write_text(json.dumps(record,indent=2))
    with age.funds.ThreadPoolExecutor(2) as pool:
        list(pool.map(run,[(slot,i,key) for slot,i in CASES for key in ('control','trial')]))


def verify_steering(root,base,*,parent=None,candidate=None):
    if parent is None and candidate is None:
        parent,candidate=first.portrait.SHA,SHA
    check(r.sha(base)==parent and candidate is not None,"Wrong steering reference")
    result=[]
    for slot,i in CASES:
        actor=age.grove.prompt.ACTORS[slot]
        at=0x3e0628+48*actor
        d,w=divmod(i,9)
        selection=bytes(((base[at]+d)%5,(base[at+2]+w)%9))
        states=[]
        for key,digest in (('control',parent),('trial',candidate)):
            data=json.loads((root/'routes'/f'{key}-{slot}-{i}.json').read_text())
            stamp=850+30*(d+w)
            check(data['sha256']==digest and data['core']=='Snes9x' and data['frames']==stamp
                  and data['captures']=={str(stamp):'opening'},'Wrong steering recording')
            sample=data['state'][str(stamp)]
            record=bytes.fromhex(sample['actor'])
            check(bytes.fromhex(sample['sel'])==selection and len(record)==128 and record[0]==actor,
                  f'Wrong setup selection {slot} {i} {sample["sel"]} {selection.hex()}')
            states.append(sample)
        check(states[0]==states[1],f'Changed starting state {slot} {i}')
        result.append((first.ROUTES[slot],*selection,states[0]['seed']))
    return result


def starting_ranges(image):
    """Follow C5:E8B3, C5:95F6 and C5:9619..96DD for all 360 starts."""
    def signed(b):
        return -(b&127) if b&128 else b
    hp=set()
    tech=set()
    stars=image[0x3e9649:0x3e9671]
    weapons=image[0x3e9679:0x3e96c1]
    for hero in range(8):
        p=0x3e0600+hero*48
        gender=image[p+2]&192
        check(gender in (64,128),'Unexpected protagonist flag')
        gear=set(image[p+31:p+39])|set(image[0x3e9707:0x3e9719:2])
        for q in range(0x3e9fa2,0x3e9fb2,2):
            item,mask=image[q:q+2]
            check(item==255 or item not in gear or mask&gender,'Colored equipment modifier')
        life=image[p+5]
        check(life==10,'Unknown initial LP')
        for star in range(5):
            for weapon in range(9):
                hp.add((struct.unpack_from('<H',image,p+3)[0]&0x7fff)+
                       signed(stars[star*8+7])+signed(weapons[weapon*8+7]))
                selected=image[0x3e9706+weapon*2]&15
                levels=[(v&31)+int(j==selected) for j,v in enumerate(image[p+13:p+18])]
                tech.add(max(levels)*2+sum(levels))
    # MP starts at zero. At most one school can receive the starting point.
    masks=set()
    for p in range(0x3e96ee,0x3e9706,4):
        choice,group,gender,school=image[p:p+4]
        check(choice==8 and school<6 and gender in (64,128,192),'Unknown starting magic')
        for bit in (64,128):
            if bit&gender:
                check((group,bit) not in masks,'More than one starting magic school')
                masks.add((group,bit))
    check(min(hp)==40 and max(hp)==195 and all(v%5==0 for v in hp) and max(tech)==31,
          'Changed starting ranges')
    return hp,tech


def _lookup(values,start,render,count):
    table=bytearray(count*2)
    tiles=bytearray()
    for n in sorted(values):
        struct.pack_into('<H',table,2*n,start+len(tiles))
        tiles+=render(n)
    return bytes(table),bytes(tiles)


def pair_table():
    data=bytearray()
    for n in range(100):
        a,b=divmod(n,10)
        left=0x2298+a*4 if a else 0x2000
        right=0x22c0+b*4
        data+=struct.pack('<4H',left,left+2 if a else left,right,right+2)
    # Blank magic row for zero MP, level 1 for five MP.
    data+=struct.pack('<4H',*([0x2000]*4))
    return bytes(data)


def edits(image):
    check(r.sha(image)==first.portrait.SHA,'Expected compact portrait')
    for x,y in ((0x5c3840,0x5c4000),(0x5cd000,0x5cff00)):
        check(image[x:y]==image[x-0x400000:y-0x400000],'Occupied profile overlay mirror')
    check(image[0x5db6c0:0x5dbb80]==first.pair.atlas(image),'Changed stat figures')
    values,pool=starting_ranges(image)
    check(values.issubset(range(40,200,5)),'Missing hero HP')
    hp,hdata=_lookup(range(40,200,5),0xd000,lambda n:first.wp.hp.tiles(image,n),256)
    wp,wdata=_lookup(pool,0xe000,lambda n:first.wp.tiles(image,(n,n)),32)
    check(len(hdata)==4096 and len(wdata)==4608,'Changed points masks')
    mp=struct.pack('<6H',0x3940,0,0,0,0,0x39c0)
    points=b''.join(first.portrait.packet(0x4800+x+32*y,tiles) for x,y,tiles in first.POINTS)+b'\xff\x00'
    code=age.grove.name_entry.assemble('sycamore_profile_fixed')
    check(len(code)==2061 and not any(code[120:1280]) and len(points)==99,'Overlay size')
    return [(0x52a12,bytes.fromhex('2200f55c60')),(0x59754,bytes.fromhex('2200fa5c')),
            (0x5c322c,struct.pack('<H',119)),(0x5c3840,first.graphics(image)),
            (0x5c3b00,pair_table()),(0x5c3e40,bytes.fromhex('64000000000100')),
            (0x5cd000,hdata+wdata+hp+wp+mp),(0x5cf500,code[:120]),
            (0x5cfa00,code[1280:]),(0x5cfe00,points)]


def apply(image):
    result=age.funds.sycamore.h.join(image,image,edits(image))
    check(r.sha(result)==SHA,'Changed overlay image')
    return result


def _instrument(cart,extra):
    """Diagnostic copies only. Latch HV in the post-upload blink loop."""
    check(cart[0x59787:0x5978b]==bytes.fromhex('ad883d1a'),'Changed blink loop')
    code=(bytes.fromhex('08 e220 48')+b'\xea'*extra+
          bytes.fromhex('af372100 af3c2100 8f60ff7e af3c2100 8f61ff7e '
                        'af3d2100 8f62ff7e af3d2100 8f63ff7e af3f2100 68 28 ad883d1a 6b'))
    check(cart[0x5c3f00:0x5c3f00+len(code)]==cart[0x1c3f00:0x1c3f00+len(code)],'Occupied diagnostic mirror')
    return age.funds.sycamore.h.join(cart,cart,[(0x59787,bytes.fromhex('22003f5c')),(0x5c3f00,code)])


def _counter_worker():
    import ctypes
    from pathlib import Path
    from unittest.mock import patch
    from . import core_boot as c
    def sample(ptr):
        h,hh,v,vh=ctypes.string_at(ptr+0xff60,4)
        return [h+256*(hh&1),v+256*(vh&1)]
    std=c.button
    with patch.dict(c.NATURAL,{'creation':{732:'prompt'}}),\
         patch.object(c,'button',lambda f,_:std(f,'field-julian')),patch.object(c,'opening_state',sample):
        c.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],'creation')


def phase(root,base,image):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import sys,os,PIL,subprocess
    def run(item):
        key,cart,pad=item
        with TemporaryDirectory(dir=root) as path:
            p=Path(path)
            probe=_instrument(cart,pad)
            (p/'test.sfc').write_bytes(probe)
            env=dict(os.environ,HOME=path,RS3_CORES=str(r.CORES),
                     PYTHONPATH=os.pathsep.join((str(r.ROOT),str(Path(PIL.__file__).parents[1]))))
            subprocess.run([sys.executable,'-B','-m','tools.sycamore_profile_fixed'],
                           cwd=p,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            record=json.loads((p/'core.json').read_text())
            record.update(parent=r.sha(cart),probe=r.sha(probe))
            (root/f'phase-{key}-{pad}.json').write_text(json.dumps(record,indent=2))
    with age.funds.ThreadPoolExecutor(2) as pool:
        list(pool.map(run,[(key,cart,pad) for key,cart in [('control',base),('trial',image)]
                           for pad in (0,1)]))


def replay(root,base,image,*,parent=None,candidate=None):
    first.replay(root,base,image,overlay=True,parent=parent,candidate=candidate)
    steering(root,base,image)
    phase(root,base,image)


def verify(root,base,image,*,parent=None,candidate=None):
    summary=first.verify(root,base,image,overlay=True,parent=parent,candidate=candidate)
    summary['routes']=verify_steering(root,base,parent=parent,candidate=candidate)
    summary['settled']=verify_settled(root)
    verify_phase(root,base,image,parent=parent,candidate=candidate)
    return summary


def verify_settled(root):
    from PIL import Image
    results=[]
    for key,end in (('Julian',745),('None',775)):
        for side in ('control','trial'):
            folder=root/side/key
            def panel(name):
                return Image.open(folder/(name+'.png')).convert('RGB').crop((288,38,497,420)).tobytes()
            # The screenshot callback can reuse a previous complete PPU
            # frame. Only the known setup phases may precede the final view.
            from itertools import groupby
            phases=[
                'decea1e3802fd9adf835130f9a151c5602490416aeb7bb73f4db737aea62d4ec',
                '72e2e1dccee2471f4be5cd77cb1dbabcbaa4c5b62daf45b7c293edf3207d4891',
                '4cc4c0dc7d91ed21421fe44a5985e40555182d28edd8389492e624ba59395055',
                ('23cb913c4f25f4cbccf7efc44346b33b6136a939a4cfaf59557b21a18f5beee2' if key=='Julian'
                 else '83a09fd3d203b7d448774cd78a3f7d9d3f07549ff43bd341d73bcc52cb76008d'),
                r.sha(panel('profile'))]
            observed=[r.sha(panel(f'step{i}')) for i in range(end-25,end+1)]
            sequence=[digest for digest,_ in groupby(observed)]
            check(sequence in (phases,phases[:1]+phases[2:]) and observed[-13:]==[phases[-1]]*13,
                  'Unknown or unstable panel transition')
            results.append(end-25+observed.index(phases[-1]))
        check(abs(results[-1]-results[-2])<=1,'Profile display shifted')
    return results


def verify_phase(root,base,image,*,parent=None,candidate=None):
    if parent is None and candidate is None:
        parent,candidate=first.portrait.SHA,SHA
    check((r.sha(base),r.sha(image))==(parent,candidate),'Wrong phase pair')
    for key,cart in (('control',base),('trial',image)):
        for pad in (0,1):
            record=json.loads((root/f'phase-{key}-{pad}.json').read_text())
            check(record['core']=='Snes9x' and record['frames']==732 and record['parent']==r.sha(cart)
                  and record['probe']==r.sha(_instrument(cart,pad)) and
                  record['state']=={'732':[64+4*pad,237]},'Changed confirmation timing')
    return ((64,237),(68,237))


def gallery(root,base,*,parent=None,candidate=None):
    first.gallery(root,routes=verify_steering(root,base,parent=parent,candidate=candidate))


if __name__=='__main__':
    _counter_worker()
