"""Compare all five recent verses, classic tales, optional ending and normal menu handoff."""
from . import minstrel as u,story_space_check as space,field_samples,cartridge_audit,town_choices_check as town,latin
from .trade_actions_check import image,trace
from .remaster import check

SONGS={'loanne':0x8c6,'vanguard':0x8c7,'aunus':0x8c8,'bune':0x8c9,'alloces':0x8ca}
REQUESTS={k:f'{n:03X}' for k,n in SONGS.items()}
REQUESTS.update(recent='8BF 8C5 8C7 8C0 B39 B3A B3B',old='8C1 8C0 B39 B3A B3B')
WAITS=dict(loanne=3,vanguard=3,aunus=3,bune=3,alloces=2,ferdinand=3,recent=3)
DELTAS={**{k:[(0xf4ae,0,16)] for k in ('more','stop')},
        **{k:[(0xf48a,0,10)] for k in ('old','recent')}}


def selectors(cart,scene=u):
    path=scene.folder(cart,'reader')/'selector'
    check((path/'sha256.txt').read_text()==u.r.sha(cart),'Selector image')
    rows=(path/'lookups.tsv').read_text().splitlines()
    expected=[]
    for n,_,a,b in u.town.sfc.event_ranges(u.r.rom_bytes()):
        lo,bank,hi=u.space.event_direct.SLOT.unpack_from(cart,0x410000+n*5)
        if not bank:
            bank,lo,hi=0xc0+(a>>16),a&65535,b&65535
        expected.append(f'{n:03X}\t{bank:02X}\t{lo:04X}\t{hi:04X}\t1')
    check(len(rows)==len(expected)==3072,'Incomplete lookups')
    for a,b in zip(rows,expected):
        check(a==b,'Selector '+a+' should be '+b)
    return len(rows)


def screens(lines):
    result={}
    def screen(k,name,*items):
        parts=[]
        for n,j,x,y in items:
            parts.extend((x,y+16*i,line) for i,line in enumerate(lines[n]['pages'][j-1]))
        result[k,name]=parts
    for i in range(1,6):
        screen('sea',f'page{i}',(17484,i,8,15))
        screen('more',f'page{i}',(17538,i,8,15))
        screen('more',f'page{i+7}',(17596,i,8,15))
    for i,n in enumerate(u.LINES[0x8c2],1):
        screen('ferdinand',f'page{i}',(n,1,8,15))
    for i in range(1,4):
        screen('relics',f'page{i}',(17753,i,8,15))
    for key in ('more','stop'):
        screen(key,'page6',(17576,1,16,31))
        screen(key,'page7',(17576,2,16,31))
        screen(key,'menu',(17576,2,16,31),(17584,1,96,135),(17586,1,96,151))
    screen('dora','page5',(17538,5,8,15))
    screen('classic','page1',(17427,1,16,15))
    screen('new','page1',(17646,1,16,15))
    for key,i in {**SONGS,'recent':0x8c7}.items():
        window=[]
        for j,n in enumerate(u.LINES[i],1):
            page,=lines[n]['pages']
            window=(window+list(page))[-4:]
            name=f'beat{j}' if j<len(u.LINES[i]) else ('page2' if key=='recent' else 'page1')
            result[key,name]=[(16,15+16*y,s.replace('@',u.NAMES.get(key,''))) for y,s in enumerate(window)]
    for key in ('old','recent'):
        result[key,'page3']=[(16,31 if key=="old" else 15,"I'm still working on it,")]
    return result


def verify(cart):
    before=u.base.read()
    data=space.verify(cart)
    data['selectors']=selectors(cart)
    check(cartridge_audit.paging(cart)=={1:61,2:84},'Help data')
    survey=cartridge_audit.survey(cart)
    groups=u.groups(before)
    lines={}
    data['regions']={}
    for bank,ids in u.BANKS.items():
        partial,stats=town.directory(cart,{n:groups[n] for n in ids},bank=bank,survey=survey)
        lines.update(partial)
        data['regions'][bank]=stats
        check(stats['blocks']==data['hits'][bank],'Marker count '+bank)
    check(len(lines)==35 and set(lines)=={n for ids in u.LINES.values()for n in ids},'Missing verse')
    samples={}
    for k,(_,picks,_,_) in u.CASES.items():
        menus=([3] if k in ('old','recent') else [2]) if picks else []
        samples[k]=field_samples.compare(u,before,cart,k,menus,REQUESTS,DELTAS,{},WAITS,{})
        logs=[trace(c,u.folder(c,k)) for c in (before,cart)]
        beats=[[v for _,kind,v in log if kind=='beat'] for log in logs]
        check(beats[0]==beats[1],'Beat changes '+k)
        if k in ('old','recent'):
            for name in ('page1','menu'):
                a,b=[image(u.folder(c,k)/(name+'.png')) for c in (before,cart)]
                for j,(x,y) in enumerate(zip(a.getdata(),b.getdata())):
                    if x!=y:
                        check(k=='old' and name=='menu' and 151<=j//256<167 and
                              x==(255,239,239) and y==(255,231,231),'Selected-row pulse')
            for i in (4,5):
                a=image(u.folder(before,k)/f'page{i-int(k=="recent")}.png')
                b=image(u.folder(cart,k)/f'page{i}.png')
                diff={(j%256,j//256) for j,(x,y) in enumerate(zip(a.getdata(),b.getdata())) if x!=y}
                check(diff==({(21,49),(21,57)} if k=='recent' else set()) and
                      all(max(a.getpixel(p)+b.getpixel(p))<64 for p in diff),'Recruitment background')
    shots=screens(lines)
    pixels=0
    for (k,name),parts in shots.items():
        im=image(u.folder(cart,k)/(name+'.png'))
        seen={(p%256,p//256) for p,c in enumerate(im.getdata())
              if c[0]==255 and c[1]==c[2] and (c[1]==255 or name=='menu')}
        expected={(x+i,y+j) for x,y,s in parts if s for i,j in latin.compose(s,u.batch.FONT)[0]}
        check(im.size==(256,224) and seen==expected,
              f'{k} {name} missing {len(expected-seen)}, extra {len(seen-expected)}')
        pixels+=len(seen)
    data.update(samples=samples,screens=len(shots),pixels=pixels,records=len(lines),events=len(groups))
    return data
