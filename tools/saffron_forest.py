"""Isolate the compact Equipment transfer from the three changes to battle text."""
from unittest.mock import patch
from PIL import Image
from . import saffron_trial as q, saffron_imports as imported, ash_roam as roam, dogwood
from .remaster import check

r=q.r
COUNTS={0:(61,59,56,46,18,1342),5:(106,107,65,55,0,-684),6:(120,120,62,58,0,-204)}


def isolate(root):
    from concurrent.futures import ThreadPoolExecutor
    from . import item_forest
    before=(root/'no_menu.sfc').read_bytes()
    alone=q.equipment.apply(q.s.clean())
    def sample(i):
        for side,cart in [('plain',before),('gear',alone)]:
            item_forest.capture(root,side,cart,i,follow=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(sample,range(8)))


def picture(path,compact):
    with Image.open(path/'gear.png') as im:
        im=im.convert('RGB')
    check(im.size==(512,224),'Changed Equipment resolution')
    pixels={(x,y)for x in range(128,160)for y in range(176,206)if im.getpixel((x,y))==imported.BLACK}
    x,y,z=(136,146,146) if compact else (131,147,148)
    check(pixels==imported.ink(1,x,175)|imported.ink(3,y,175)|imported.ink(7,z,191),
          'Wrong forest Equipment numbers')
    return im


def paired_files(left,right):
    def files(root):
        return {p.name for p in root.iterdir() if p.suffix in ('.png','.bin','.z','.json')}
    names=files(left)
    check(names==files(right) and {'gear.png','party.z','later.png'}<=names and
          all((left/name).read_bytes()==(right/name).read_bytes() for name in names),
          'Forest isolated replay does not reproduce the full trial')


def wallet(path):
    from . import sycamore_digits as funds, forest_outcome as f
    image=q.read(path,'A')
    before=(path/'no_menu.sfc').read_bytes()
    alone=q.equipment.apply(q.s.clean())
    check(q.equipment.apply(before)==image and r.sha(alone)==q.equipment.SHA,'Changed forest controls')
    result=funds._verify_mesen((funds.ROOT/'before',path/'after'),image,torch=True)
    funds._verify_saves(path,image)
    cases=[]
    for i in range(8):
        plain,gear,trial,old=[p/str(i)for p in (path/'plain',path/'gear',path/'forest',q.a.ROOT/'forest')]
        paired_files(plain,old)
        paired_files(gear,trial)
        for p,digest in [(plain,r.sha(before)),(gear,q.equipment.SHA)]:
            check((p/'image.sha256').read_text().strip()==digest,'Wrong isolated forest build')
        a=f.record(old,q.a.SHA,i)
        b=f.record(trial,q.DIGESTS['A'],i)
        data=f.compare(a,b,i)
        check(data['return_delta']==0 and data['roaming']>data['field_return']+1080,
              'First change preceded the final menu exit')
        for name in funds.item_forest.frames(i,True,None).values():
            if name not in ('gear','back','roaming','later'):
                funds._same((old,trial),name+'.png')
        left,right=picture(old,False),picture(trial,True)
        for y in range(176,206):
            for x in range(128,160):
                if imported.BLACK in (left.getpixel((x,y)),right.getpixel((x,y))):
                    left.putpixel((x,y),right.getpixel((x,y)))
        check(left.tobytes()==right.tobytes(),'Unexpected change outside Equipment digits')
        cases.append(data)
    return dict(result,forest=cases)


def exits(path):
    result={}
    label='saffron-A'
    with patch.dict(roam.CARTS,{**dogwood.CARTS,label:(path,q.DIGESTS['A'])}):
        for i,expected in COUNTS.items():
            old=dogwood.NEW if i==5 else dogwood.ROOT
            left=roam.samples(old/'exits',i,'chestnut',count=120,split=True)
            right=roam.samples(path/'exits',i,label,count=120,split=True)
            data=roam.counts([roam.pair(x,y)for x,y in zip(left,right)])
            check(tuple(data[key]for key in ('before','after','earlier','later','neither','capped_delta_frames'))==expected
                  and data['pairs']==120 and data['same']==0,'Unreviewed change in encounter timing')
            result[i]=data
    return result
