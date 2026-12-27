"""Check Gwayne's decisions, the Young Boy's replies and the party change."""
from . import dragon as u,field_samples,town_choices_check as town
from .trade_actions_check import trace,image
from .remaster import check

WEAK='6E9 6EA'+' 6ED'*12
REQUESTS=dict(offer=WEAK,again=WEAK,strong='6E9 6EA 6ED 6EB 6EC',warning='6E8',
              sarah='091',short='091',long='091',join='091 B39 B3A B3B')
DELTAS=dict(offer=[(0xf4c1,0,2)],strong=[(0xf4c2,0,16)],join=[(0xf486,0,10),(0xf4d3,0,2)])


def screens():
    shots={}
    for k in ('challenge','warning'):
        shots[k,'page1']=[(39495,16,135)]
    for j,(n,p) in enumerate(((39505,1),(39505,2),(39513,1)),2):
        shots['challenge',f'page{j}']=[(n,56,15,p)]
    for j,(n,p) in enumerate(((39548,1),(39555,1),(39560,1),(39566,1),(39576,1),(39583,1),
                              (39589,1),(39589,2),(39597,1),(39597,2),(39619,1)),1):
        x,y={39576:(96,135),39619:(56,15)}.get(n,(24,15))
        shots['offer',f'page{j}']=[(n,x,y,p)]
    shots['again','page1']=[(39619,56,15)]
    shots['strong','page1']=[(39739,56,15)]
    shots['strong','page2']=[(39739,56,15,2)]
    shots['warning','page2']=[(39527,56,15)]
    for k in u.NAMES:
        shots[k,'page1']=[(53531,16,31)]
        for j in (1,2):
            shots[k,f'page{j+1}']=[(53531,16,31),(53427,96,135,j)]
        shared=[(53439,16,135)]
        for j,(n,y) in enumerate(((53446,15),(53448,31),(53452,47))):
            shots[k,['page4','beat2','beat3'][j]]=list(shared)
            shared.append((n,16,y))
        shots[k,'page5']=shared
        shots[k,'page6']=[(53458,16,135)]
        shots[k,'menu']=[(53458,16,135),(53462,16,151),(53464,16,167)]
        if k!='short':
            shots[k,'page7']=[(53473,16,15)]
            shots[k,'end' if k=='long' else 'page8']=[(53473,16,15,2)]
        if k in ('sarah','join'):
            for j in (1,2):
                shots[k,f'page{8+j}']=[(53473,16,15,2),(53489,16,135,j)]
    return shots


def verify(cart):
    before=u.base.read()
    lines,data=town.directory(cart,u.groups(before),bank=u.BANK)
    shots=screens()
    check({n for pieces in shots.values() for n,*_ in pieces}==set(lines)|{53531,39527,39739},'Passage coverage')
    lines.update({53531:dict(pages=(('Just leave me alone!',),)),
                  39527:dict(pages=(('Stay your tongue! Or','perhaps you would','prefer to be lunch?'),)),
                  39739:dict(pages=(('Hmph.',),('I cannot deny that',"you're a bit stronger",'than you were.')))})
    data=field_samples.verify(u,cart,lines,data,shots,REQUESTS,DELTAS,waits={k:3 for k in u.NAMES},
                              stops={k:v[:2] for k,v in u.STOPS.items()},names=u.NAMES)
    for k in u.CASES:
        for c in (before,cart):
            log=trace(c,u.folder(c,k))
            check([v for _,t,v in log if t=='beat']==(['32']*3 if k in u.NAMES else []),'Story pauses '+k)
            check([v for _,t,v in log if t=='skill']==(['40'] if k=='strong' else []),'Skill fixture '+k)
    a,b=[image(u.folder(c,'challenge')/f'page{p}.png') for c,p in [(before,3),(cart,4)]]
    check(a.tobytes()==b.tobytes(),'Gwayne challenge changed')
    return data
