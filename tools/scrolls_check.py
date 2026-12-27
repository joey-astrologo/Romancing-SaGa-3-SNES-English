"""Compare the original and translated choice paths, scroll flags, payments and text."""
from . import scrolls as u,field_samples,latin
from .trade_actions_check import trace,image
from .remaster import check


def screens(lines):
    shots={}
    def pages(key,*items):
        for j,parts in enumerate(items,1):
            shots[key,f'page{j}']=parts
    for k in ('absent','alone'):
        shots[k,'end']=[]
    pages('muse',[(14854,72,135)],[(14879,64,39)])
    pages('charl',[(14891,72,135)],[(14921,64,39)])
    pages('both',[(14891,72,135)],[(14921,32,47)])
    for k,n in [('cargo',69287),('goods',69336)]:
        shots[k,'end']=[(n,64,135)]
    pages('reward',[(76355,16,135)],[(76364,16,15)],[(76372,16,135)])
    for k in ('ake','akeno'):
        shots[k,'menu']=[(40852,16,55),(40856,16,71),(40858,16,87)]
    for k in ('village','villageno'):
        pages(k,[(40880,16,31)])
        shots[k,'menu']=[(40880,16,31),(40886,96,135),(40888,96,151)]
    sarah=(50262,16,31)
    ellen=(50272,96,135)
    tom=(50288,16,15,2)
    reply=(50319,32,47,2)
    pages('sisters',[sarah],[sarah,ellen],[sarah,ellen,(50280,96,151)],[(50288,16,15)],
          [tom],[tom,(50305,16,135)],[(50319,32,47)],[reply],[reply,(50333,64,135)])
    pages('sinon',[(63418,64,39)],[(63429,16,135)],[(63431,16,135)],[(63447,16,23)],
          [(63460,72,135)],[(63464,48,39)],[(63470,72,135)])
    for k,(i,*_) in u.CASES.items():
        if i==0xae3:
            shots[k,'end']=[((76439,int(k[-1])),16,135)]
        if 0x99f<=i<=0x9a2:
            token=(u.LINES[i][0],int(k[-1]))
            first=(token,16,135)
            y=135+16*len(lines[token]['pages'][0])
            pages(k,[first],[first,(token,16,y,2)])
    return shots


def payments(key,rows):
    start,end=map(bytes.fromhex,rows)
    balance,reserve={'reward':(10000,175),'cargo':(1175,0),'goods':(2175,0)}[key]
    check(len(start)==336 and start[:6]==(175).to_bytes(6,'little') and
          end==balance.to_bytes(2,'little')+reserve.to_bytes(4,'little')+start[6:],'Delivery '+key)


def verify(cart):
    before=u.base.read()
    lines,data=u.voices.directory(u,cart,u.groups(before))
    data.update(records=len({v['number']for v in lines.values()}))
    changes=dict(cargo=[(0xf46c,0,32)],goods=[(0xf471,0,16)],sisters=[(0xf483,202,10)],sinon=[(0xf4aa,160,176)],
                 reward=[(0xf4d6,15,13),(0xf4d8,16,32),(0xf546,41,19)],ake=[(0xf546,41,11)],akeno=[(0xf546,41,11)])
    original={}
    for k,(i,*_) in u.CASES.items():
        if i==0xae3 or 0x99f<=i<=0x9a2:
            role=int(k[-1])
            original[k]=('B75 'if i==0xae3 else '')+'B85'+(' B86'if role==7 else '')
            if i==0xae3:
                changes[k]=[(0xf4d6,15,13),(0xf4d8,(16,48,80)[role%3],(240,208,224)[role%3])]
            else:
                changes[k]=[(0xf4cb,0,1<<(i-0x99f)),(0xf4fa,0,4)]
        logs=[trace(c,u.folder(c,k))for c in (before,cart)]
        for kind in ('fixture','beat','account'):
            a,b=[[v for _,t,v in log if t==kind]for log in logs]
            check(a==b,'Changed '+kind+' '+k)
            if kind=='account' and k in ('cargo','goods','reward'):
                payments(k,b)
            if kind=='beat':
                check(b==(['32'] if k in ('sisters','sinon') else []),'Timing '+k)
        if k=='sinon':
            expected={(16+x,135+y)for x,y in latin.compose('I-I',u.batch.FONT)[0]}
            for name in ('beat1','wait'):
                im=image(u.folder(cart,k)/(name+'.png'))
                check({(p%256,p//256)for p,c in enumerate(im.getdata())if c==(255,255,255)}==expected,'Stammer')
    shots=screens(lines)
    field_samples.verify(u,cart,lines,data,shots,{},changes,original=original,
                         waits=dict.fromkeys(('sisters','sinon','ake','akeno'),1),
                         stops={k:v[:2].upper()for k,v in u.STOPS.items()})
    seen={n for parts in shots.values()for n,*_ in parts}
    check({lines[n]['number']for n in seen}==set(sum(u.LINES.values(),())),'Unpictured passage')
    check(all(n[0]in u.SPELLS for n in lines.keys()-seen),'Missing voice')
    return data
