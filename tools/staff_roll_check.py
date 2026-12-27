"""Guard staff order, Mode 7 letters and the timing of all seventeen battle clips."""
from . import staff_roll as u
from .trade_actions_check import trace,image
from .remaster import check
r=u.r


def alignment(cart):
    # FD:A900 indexes a private font. The three SFC heading lines on the
    # final page are joined (and reordered in English) in Steam record 849.
    words=u.source()
    offsets=u.unpack_from('<70H',cart,0x3da800)
    mapping={}
    check(words[849][0]=='$制作総指揮／シナリオ／ゲームデザイン','Original director roles')
    for _,_,slot,_,ids,_ in u.rows(cart):
        jp=''.join(words[i][0].lstrip('$')for i in ids).replace(' ','')
        if slot in (65,66,67):
            jp=jp.split('／')[slot-65]
        if slot==8:
            check(jp.endswith('小泉今日冶'),'Koizumi spelling')
            jp=jp[:-1]+'治'
        data=cart[0x3da900+offsets[slot]:0x3da900+offsets[slot+1]].replace(b'P',b'')
        check(len(jp)==len(data) and all(mapping.setdefault(x,ch)==ch for x,ch in zip(data,jp)),
              'Original staff name or role '+str(slot))
    check(len(mapping)==156,'Staff glyph inventory')
    return mapping


def timing(old,new,cart):
    check([(k,v)for _,k,v in old]==[(k,v)for _,k,v in new],'Staff roll order')
    source=[f'{k} {slot} {cart[0x17ed8e+2*k]} {y}'for _,k,slot,y,_,_ in u.rows(cart)]
    def times(log):
        def ticks(key):
            return [t for t,k,_ in log if k==key]
        check(log[:4]==[(0,'sram','8192'),(771,'request','800'),(832,'request','846'),(833,'start','AF1')]
              and [v for _,k,v in log if k=='line']==source,'Staff roll fixture')
        page,hold,fade,battle,done=[ticks(key)for key in ('page','hold','fade','battle','done')]
        check(len(hold)==len(fade)==len(page)==18 and len(battle)==17 and done==[log[-1][0]]
              and all(b-a==180 for a,b in zip(hold,fade)) and all(b-a==30 for a,b in zip(fade,battle)),
              'Staff hold or fade')
        return [a-b for a,b in zip(page[1:],battle)]+[done[0]-fade[-1]]
    check(times(old)==times(new),'Battle or logo playback')
    drift=[b-a for (a,key,_),(b,_,_) in zip(old,new)if key=='hold']
    check(drift==[0,0,-1,-2,-2,-3,-4,-4,-5,-6,-10,-11,-13,-13,-12,-13,-12,-12]
          and (old[-1][0],new[-1][0])==(14803,14791),'Staff transition timing')
    return drift


def screen(im,ink):
    check(im.size==(256,224) and set(im.getdata())=={(0,0,0),(255,255,255)},'Credit contrast')
    actual={(n%256,n//256)for n,v in enumerate(im.getdata())if v[0]}
    check(actual==ink,'Staff lettering')
    return len(actual)


def verify(cart):
    before=u.base.read()
    alignment(cart)
    for pc,_,data in u.changes(before):
        check(cart[pc:pc+len(data)]==data,'Staff patch')
    for lo,hi in [(0x2fd6f,0x2ff6e),(0x17ea3c,0x17ee0b),(0x3cb26b,0x3cb2ae)]:
        check(cart[lo:hi]==before[lo:hi],'Changed staff sequence')
    paths=[u.folder(c)for c in (before,cart)]
    drift=timing(*(trace(c,p)for c,p in zip((before,cart),paths)),cart)
    lines=list(u.cards(cart))
    pixels=[]
    for i in range(1,19):
        ink={(x,8*y+j-1)for page,_,_,y,_,_,points,_,_ in lines if page==i for x,j in points}
        pixels.append(screen(image(paths[1]/f'page{i}.png'),ink))
    changes=[]
    for key in [f'battle{i}'for i in range(1,18)]+['end']:
        a,b=[image(p/f'{key}.png')for p in paths]
        check(a.size==b.size==(256,224),'Staff vignette')
        changes.append(sum(x!=y for x,y in zip(a.getdata(),b.getdata())))
    check(changes==[0,0,425,1395,703,3001,1912,357,0,1279,0,471,5995,145,0,3322,781,11212],
          'Changed animation sample')
    return dict(cards=len(pixels),rows=len(lines),white_pixels=sum(pixels),hold_frames=180,
                transition_deltas=drift,animation_pixel_deltas=changes)
