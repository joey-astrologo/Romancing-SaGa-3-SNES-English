"""Check the four detours in the palace event and its timed dialogue."""
from . import impostor as u,field_samples,residents_check
from .trade_actions_check import trace
from .remaster import check


def boundary(before,cart):
    start,end=residents_check.bounds(before,0xb59)
    check((start,end)==(0x555200,0x555b6f)==residents_check.bounds(cart,0xb59),'Palace bounds')
    expected=bytearray(before[start:end])
    for i,(lo,hi,_)in u.SPANS.items():
        a=u.ORIGIN+lo-start
        expected[a:a+4]=i.to_bytes(2,'big')+bytes([0x4e,hi-lo-4])
    check(expected==cart[start:end],'Changed palace call or skip')


def screens():
    last=[(71953,16,23),(71959,16,39)]
    shots={'beat1':[(71792,16,39)],'beat2':[(71809,24,79)],'beat3':[(71837,16,39)],
           'beat9':last,'realization':last,'beat11':[(72014,96,63)],
           'beat12':[(72014,96,63),(72018,96,95)],'beat13':[(72032,88,143)]}
    pages=[[(71820,16,55)],[(71829,16,111)],[(71837,16,39),(71842,16,55)],
           [(71847,16,39)],[(71856,16,39)],[(71869,16,39)],[(71869,16,39,2)],
           [(71880,16,55)],[(71880,16,55,2)],[(71913,16,135)],
           [(71913,16,135),(71924,16,23)],
           *[[(71924,16,23),(71936,16,135,j)] for j in range(1,4)],
           [(71953,16,23)],[(71999,16,135)],[(71999,16,135,2)]]
    shots.update({f'page{j}':p for j,p in enumerate(pages,1)})
    return {(k,name):parts for k in u.CASES for name,parts in shots.items()}


def verify(cart):
    before=u.base.read()
    boundary(before,cart)
    lines,data=u.voices.directory(u,cart,u.groups(before))
    check({n for n,row in lines.items()if '@' in row['en']}=={71829,71913},'Live name')
    data.update(records=len(lines),helpers=len(u.SPANS))
    def cases(v):
        return dict.fromkeys(u.CASES,v)
    field_samples.verify(u,cart,lines,data,screens(),cases('96C 96D 96E 96F'),
                         cases([(0xf484,0,1),(0xf546,41,54)]),original=cases(''),
                         waits=cases((12,13)),stops=cases('11'),names=u.NAMES)
    check(data['captured_records']==len(lines)==19,'Missing palace line')
    for key in u.CASES:
        names=[]
        for j,c in enumerate((before,cart)):
            log=trace(c,u.folder(c,key))
            names.append([v for _,kind,v in log if kind=='name'])
            check([v for _,kind,v in log if kind=='leader']==['7'],'Palace leader')
            check([v for _,kind,v in log if kind=='handoff']==['555AE7'],'Palace exit')
            beats=[int(v)for _,kind,v in log if kind=='beat']
            check(beats==[32+48*j,64,48,32,32,128,16,28,32]+[32]*j+[32+24*j,32,64,64],'Palace pace')
            check(log[-1][1:]==('done',str(15+j*2)),'Palace pages')
        check(names[0]==names[1] and len(names[1])==1,'Changed palace name')
        pcs=[int(v[:6],16) for _,kind,v in log if kind=='op']
        for i,(lo,hi,_)in u.SPANS.items():
            a=u.ORIGIN+lo
            start,end=residents_check.bounds(cart,i)
            call=pcs.index(a)
            back=pcs.index(a+2)
            check(pcs[call+1]==start and all(start<=v<end for v in pcs[call+1:back])
                  and pcs[back+1]==u.ORIGIN+hi,'Palace return')
    return data
