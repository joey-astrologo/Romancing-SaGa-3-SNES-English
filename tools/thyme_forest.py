"""Isolate the effect of Thyme's battle lettering on the optional item and menu tapes."""
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import hashlib
from . import thyme as t, forest_outcome as f, ash_roam as roam, saffron_forest as old
from .remaster import check

r,b,game=t.r,t.b,f.forest
ROOT=r.WORK/'thyme-forest'
ORIGINAL=r.WORK/'thyme/trial'
INITIAL='403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586'
PINS={
    'plain':'0e05112815a7ca8fb595c1e20b7703997eff279f9aeaeecd75b0ee0bedb6c9db',
    'only':'42e580356ee5f0a984a91c2479319afc0a2db498af7338acb07b1a4ca4f91a0e',
    'low':'bb6cae483eb8bfa0950dd3de8a733a226cb438adcae6fd2352b8c7e40c5c00be',
    'names':'714a6f28c57678589ece564c9e47475c48e9ffc6621d4353f78489eb581aa1c3',
    'width':'99369cc5169d43881d15f8d4e19d922e5b1b1fcdcce44360970f8911b4f3e63e'}
FOREST=('3885863234df2e99e7522477104f989a1a6cdde851d449ebd915920f4d794161',
        'ca8cfd5c520cb6ec88db16a9757320e101fc00fcc37cc0d0b6d7f8512080872b')
EXITS=('56d4c0045acb94c19f87dfe60992c8e1a9c4a9c09de048a46d7a315f9ee5b0c1',
       'b76f85930f72b3b80b0b4554dca4a1af19f3a0ec8a1db50715c9d84259dc091d')
EARLY={1:[13623,*range(13628,13637)],2:[13690],6:[13509,13515]}
CHANGED=(1,2,3,5,6)


def initial(path=ORIGINAL):
    original=(path/'test.sfc').read_bytes()
    check(r.sha(original)==INITIAL,'Expected initial Thyme')
    return original


def original_edits(path=ORIGINAL):
    # Exact previous ranges even after the battle reader is revised.
    original=initial(path)
    spans=[(0x3a57e8,1),(0x3a581c,4),(0x3a5e1c,4),(0x3a5e6a,1),(0x5e62df,2),
           (0x5edb00,115),(0x5edb80,73),(0x5edc00,78),(0x5edc80,48),(0x5edd00,45),
           (0x5edd80,68),(0x5ede00,48),(0x5ee000,352),(0x5ee200,352),(0x5ee400,352),
           (0x5ee600,352),(0x5ee800,480)]
    return [(pc,original[pc:pc+length]) for pc,length in spans]


def controls(path=ORIGINAL):
    plain=(path/'no_battle.sfc').read_bytes()
    source=b.read()
    edits=original_edits(path)
    only=t.battle.s.anise.join(source,source,edits)
    check(r.sha(only)==PINS['only'] and r.sha(plain)==PINS['plain'] and
          t.battle.s.anise.join(plain,source,edits)==initial(path),'Unexpected isolated battle graphics')
    return dict(plain=plain,only=only)


def isolate(root=ROOT,path=ORIGINAL,workers=2):
    images=controls(path)
    def run(i):
        for side,image in images.items():
            game.capture(root,side,image,i,follow=True)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run,(6,2,1,5,3,0,4,7)))


def worker(digest,item):
    import ctypes
    from pathlib import Path
    check(r.sha(Path('test.sfc').read_bytes())==digest,'Unexpected item probe image')
    item=int(item)
    native=game.inputs
    library=t.castle.a.library()
    def profile(tick,end):
        if game.FIRST<=tick<=end+485:
            ptr=library.retro_get_memory_data(2)
            ram=ctypes.string_at(ptr,0x20000)
            def read(addr,size=2):
                return int.from_bytes(ram[addr:addr+size],'little')
            fields=[tick,*(f'{read(addr):04x}'for addr in (0x9aa,0x99e,0x97e,0x980,0x9ac,0xd51b,0xd000,0x914)),
                    ram[0xf30a:0xf30e].hex(),r.sha(ram)]
            log.write(' '.join(map(str,fields))+'\n')
        return native(tick,end)
    with open('draw.tsv','w')as log,patch.object(game,'inputs',profile):
        game.worker(item,follow=True)


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


def probe(root=ROOT,path=ORIGINAL,items=(1,6),workers=2):
    def run(side,image):
        for i in items:
            t.castle.g.h._capture(root/'trace'/side/str(i), image,r.sha(image),str(i),module='tools.thyme_forest')
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda pair:run(*pair),[('basil',b.read()),('thyme',initial(path))]))


def halves():
    source=b.read()
    w={0x3a57e8,0x3a581c}
    n={0x3a5e1c,0x3a5e6a,0x5e62df}
    edits=original_edits()
    check({pc for pc,_ in edits if pc<0x5edb00}==w|n,'Unexpected hook set')
    return {key:t.battle.s.anise.join(source,source,[(pc,data)for pc,data in edits if pc not in skip])
            for key,skip in [('width',n),('names',w)]}


def isolate_hooks(root=ROOT,items=(1,6,2,3,5),workers=2):
    images=halves()
    def run(i):
        for side,image in images.items():
            game.capture(root,side,image,i,follow=True)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run,items))


def low_hook():
    src=b.read()
    return t.battle.s.anise.join(src,src,[(pc,v)for pc,v in original_edits()
                                        if pc==0x3a5e1c or pc>=0x5edb00])


def isolate_low(root=ROOT,items=(1,6,2,3,5),workers=2):
    image=low_hook()
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda i:game.capture(root,'low',image,i,follow=True),items))


def clock(row):
    h,m,s,k=row[0x30a:0x30e]
    return ((h*60+m)*60+s)*60+k


def compare(old_data,new_data,item):
    """Accept only the measured historical exceptions to identical field return."""
    spent,clear,end=game.EVENTS[item]
    stop=end+2570
    check(len(old_data)==len(new_data)==(stop+1-game.FIRST)*f.S,'Missing history')
    outcomes=[f.next_battle(data,end) for data in (old_data,new_data)]
    contact=min(o['transition'] or stop+1 for o in outcomes)
    load=min(o['load'] or stop+1 for o in outcomes)
    for data in (old_data,new_data):
        check(next(t for t in range(clear,end+2) if game.sample(data,t,0xad2,2)==b'\x44\x0b')==end,
              'Changed return event')
        check(game.sample(data,spent-1,0x847,4)==bytes([item,8,9,255]) and
              game.sample(data,spent,0x847,4)==bytes([255,8,9,255]) and
              game.sample(data,clear-1,0x47,1)==bytes([item]) and
              game.sample(data,clear,0x47,1)==bytes([255]),'Changed consumption')
    observed=[]
    roaming=None
    for tick in range(game.FIRST,stop+1):
        p=(tick-game.FIRST)*f.S
        x,y=old_data[p:p+f.S],new_data[p:p+f.S]
        check(x[:0x30a]==y[:0x30a] and x[0x30e:0x500]==y[0x30e:0x500] and
              x[0xad2:f.MAP]==y[0xad2:f.MAP],'Changed party, inventory, event or player position')
        if tick<contact+7:
            check(clock(y)-clock(x)==int(item==1 and tick>=13741),'Unexpected play clock change')
        if tick<load:
            delta=int.from_bytes(y[0xad0:0xad2],'little')-int.from_bytes(x[0xad0:0xad2],'little')
            check(delta==(16 if item==1 and tick>=13940 else 0),'Unexpected cursor change')
        if tick<=end and x!=y:
            observed.append(tick)
            check(tick>clear,'Changed first battle')
        if tick<load and not clear<tick<end:
            check(x[0x500:0xad0]==y[0x500:0xad0],'Changed commands or actors')
        if tick>=end and roaming is None and x[f.MAP+0xa20:f.MAP+0xf20]!=y[f.MAP+0xa20:f.MAP+0xf20]:
            roaming=tick
    check(observed==EARLY.get(item,[]),'Unreviewed field reload timing')
    check(roaming==(None,13801,14900,14663,None,12604,13677,None)[item],'Changed onset of roaming')
    return dict(item=item,frames=len(old_data)//f.S,spent=spent,field_return=end,roaming=roaming,
                control=outcomes[0],trial=outcomes[1],clock_lead=int(item==1),reload=observed)


def verify_isolation(path=ORIGINAL,root=ROOT):
    candidates={**controls(path),**halves(),'low':low_hook()}
    check({key:r.sha(img)for key,img in candidates.items()}==PINS,'Incorrect isolated images')
    count=0
    for label,digest in PINS.items():
        ref=b.FINAL if label in ('plain','width') else path
        for item in range(8)if label in ('only','plain')else CHANGED:
            folder=root/label/str(item)
            check((folder/'image.sha256').read_text().strip()==digest,'Wrong isolated recording')
            old.paired_files(ref/'forest'/str(item),folder)
            count+=1
    for label,digest,ref in [('basil',b.SHA,b.FINAL),('thyme',INITIAL,path)]:
        for item in (1,6):
            d=root/'trace'/label/str(item)
            check((d/'sha256.txt').read_text()==digest,'Wrong trace image')
            old.paired_files(ref/'forest'/str(item),d)
            rows={int(line.split()[0]):line.split() for line in (d/'draw.tsv').read_text().splitlines()}
            line=rows[game.EVENTS[item][0]+1]
            check(line[1:5]==[f'{0x280+item*8:04x}','154c','0105','0005'] and line[5].endswith('fd'),
                  'Incorrect item source')
    return count


def forest(path=ORIGINAL,root=ROOT):
    check(f.schedule()>0 and verify_isolation(path,root)==31,'Incomplete menu isolation')
    samples=[]
    sums=[hashlib.sha256(),hashlib.sha256()]
    for i in range(8):
        arrays=[]
        for src,digest,h in zip((b.FINAL,path),(b.SHA,INITIAL),sums):
            folder=src/'forest'/str(i)
            arrays.append(f.record(folder,digest,i))
            for file in sorted(folder.iterdir()):
                if file.suffix in ('.png','.bin','.json','.z'):
                    h.update(file.read_bytes())
        samples.append(compare(*arrays,i))
    check(tuple(s.hexdigest()for s in sums)==FOREST,'Unreviewed forest evidence')
    return samples


def exits(path=ORIGINAL):
    profiles={'basil':(b.FINAL,b.SHA),'thyme':(path,INITIAL)}
    result={}
    sums=[hashlib.sha256(),hashlib.sha256()]
    with patch.dict(roam.CARTS,profiles):
        for i in (0,5,6):
            data=[]
            for (key,(src,_)),h in zip(profiles.items(),sums):
                data.append(roam.samples(src/'exits',i,key,count=120,split=True))
                for name in ('schedule.json','samples.z'):
                    h.update((src/'exits'/str(i)/key/name).read_bytes())
            result[i]=roam.counts([roam.pair(x,y)for x,y in zip(*data)])
    check(tuple(s.hexdigest()for s in sums)==EXITS,'Unreviewed menu delays')
    return result


ALIGNED='e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610'


def aligned_record(root=ROOT/'aligned',image=None,candidate=ALIGNED,workers=2):
    if image is None:
        image=(r.WORK/'thyme-aligned/test.sfc').read_bytes()
    check(r.sha(image)==candidate,'Incorrect aligned item candidate')
    def run(i):
        game.capture(root,'forest',image,i,follow=True)
        old.paired_files(b.FINAL/'forest'/str(i),root/'forest'/str(i))
        print('Basil match',i,flush=True)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run,(1,6,2,3,5,0,4,7)))


def aligned(root=ROOT/'aligned',candidate=ALIGNED):
    for i in range(8):
        left,right=b.FINAL/'forest'/str(i),root/'forest'/str(i)
        f.record(left,b.SHA,i)
        f.record(right,candidate,i)
        old.paired_files(left,right)
    return 8


def aligned_exits(path=t.ALIGNED,root=ROOT/'aligned'):
    check(r.sha((path/'test.sfc').read_bytes())==ALIGNED,'Wrong exit case')
    aligned(root)
    profiles={'basil':(b.FINAL,b.SHA),'thyme-aligned':(root,ALIGNED)}
    result={}
    with patch.dict(roam.CARTS,profiles):
        for item in (0,5,6):
            before=roam.samples(b.FINAL/'exits',item,'basil',count=120,split=True)
            after=roam.samples(path/'exits',item,'thyme-aligned',count=120,split=True)
            check(before==after and len(before)==120,'Aligned exit drift')
            result[item]=roam.counts([roam.pair(x,y)for x,y in zip(before,after)])
    return result
