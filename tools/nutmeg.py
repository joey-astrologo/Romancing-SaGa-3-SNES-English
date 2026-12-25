"""Join Pidona quest dialogue, Settings, Headbutt and Impale over Cinnamon."""
from . import cinnamon_actions as battle, cinnamon_menus as settings
from . import pidona_rooms as rooms, pidona_clue as clue
from .remaster import check

c=rooms.c
s,r=c.s,c.r
ROOT=r.WORK/'nutmeg/trial'


def images():
    base=rooms.SOURCE.read_bytes()
    check(r.sha(base)==c.REPAIR,'Wrong Cinnamon image')
    join=s.redwood.yew.join
    first=battle.edits(base)
    second=battle.impale_edits(join(base,base,first))
    effects=first+second
    menu=settings.edits(base)
    check(r.sha(join(base,base,effects))==battle.SHA and r.sha(join(base,base,menu))==settings.SHA,
          'Changed action or menu overlay')
    def apply(rom,layer):
        if layer in ('rooms','clue'):
            return s.redwood.h.myules.catalpa.add_scene(rom,base,rooms if layer=='rooms' else clue)[0]
        return join(rom,base,{'menu':menu,'battle':effects}[layer])
    parts=('rooms','clue','menu','battle')
    def assemble(skip=None,reverse=False):
        out=base
        for layer in (reversed(parts) if reverse else parts):
            if layer!=skip:
                out=apply(out,layer)
        return out
    full=assemble()
    check(full==assemble(reverse=True) and r.sha(join(base,base,menu+effects))==
          r.sha(apply(apply(base,'menu'),'battle')),'Overlapping Nutmeg changes')
    controls={name:assemble(skip=name) for name in parts}
    check(all(apply(image,name)==full for name,image in controls.items()),'Invalid Nutmeg control')
    return {'test':full,**{'no-'+k:v for k,v in controls.items()}}


def prepare(root=ROOT):
    group=images()
    root.mkdir(parents=True,exist_ok=True)
    for key,data in group.items():
        path=root/(key+'.sfc')
        if not path.exists():
            with path.open('xb') as f:
                f.write(data)
        check(path.read_bytes()==data,'Different image at '+str(path))
    return {key:r.sha(data) for key,data in group.items()}


DIGESTS={'test':'29177d3b9a8d536f281cc149c95b8f63bf1a64194089a5bad0903467d98932a6',
         'no-rooms':'e998455bcb76c31bc5a5525ca36c24ec948b5dc2402057b9170cfc2c1a0dbd87',
         'no-clue':'964a936ad50967a47698b65a996685ab2df131663fa7b0afefa1c00f4cf904c0',
         'no-menu':'67e68d0f7d48fa195ee5005922b43927bd200e9d4a1cc7669cea13a4e4a08c08',
         'no-battle':'939659b66dfbd67e7da01e4c771c955d6bf4c4f59315dd409915a4f9f8dc20d9'}
SHA=DIGESTS['test']


def read(key='test',root=ROOT):
    data=(root/(key+'.sfc')).read_bytes()
    check(r.sha(data)==DIGESTS[key],'Unexpected Nutmeg image')
    return data


def record(layer,root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    data=read(root=root)
    parent=read('no-'+layer,root)
    target=root/layer
    if layer=='rooms':
        rooms.record(target,parent,data)
    if layer=='clue':
        clue.record(target,parent,data,parent=r.sha(parent),candidate=SHA)
    if layer=='menu':
        settings.replay(target,parent,data)
        print(settings.verify(target,parent,data))
    if layer=='battle':
        with ThreadPoolExecutor(2) as pool:
            jobs=[pool.submit(battle.palace,target/k/'palace',rom) for k,rom in
                  [('control',parent),('wide',data)]]
            for job in jobs:
                job.result()
        print(battle.verify_palace(target,parent,data,write=True))


def scenes(base):
    from . import cinnamon_suite
    town=cinnamon_suite.scenes(base)
    original=rooms.SOURCE.read_bytes()
    initial=set(town['bits'])
    for part,count in ((rooms,55),(clue,133)):
        more=part.compile_event(original)
        marks=set(more['marks'])
        check(len(marks)==count and marks.isdisjoint(town['bits'])
              and set(more['bits'])==initial|marks and town['events'].keys().isdisjoint(more['events'])
              and all(any(lo<=a<hi for lo,hi in more['events'].values()) for a in marks),
              'Overlapping Pidona quest records')
        town['events'].update(more['events'])
        town['marks'].extend(marks)
        town['bits']=sorted(set(town['bits'])|marks)
    check(len(town['events'])==51 and len(town['bits'])==2765,'Incomplete Nutmeg routing')
    return town


def ledger():
    result={v[2]:k for k,v in clue.DATA.items()}
    result.update({line:0x87e if line==40928 else 0x86c for line in rooms.source()})
    check(len(result)==10 and len(set(result.values()))==7,'Missing quest dialogue')
    return result


if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        record(name)
