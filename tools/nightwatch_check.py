"""Verify the original attack timing, party branches and localized callouts."""
from . import nightwatch as u,field_samples,residents_check
from .trade_actions_check import trace
from .remaster import check


def verify(cart):
    before=u.base.read()
    groups=u.groups(before)
    lines,data=u.voices.directory(u,cart,groups)
    for i,(_,tail) in groups.items():
        _,end=residents_check.bounds(cart,i)
        check(cart[end-len(tail):end]==tail,'Night watch exit')
    handoffs={'retreat':'2A'}
    waits={'retreat':1}
    paths={}
    shots={('retreat','beat1'):[(73559,96,31)]}
    changes={}
    for key in u.CASES:
        if key=='retreat':
            expected=[64]
        else:
            k=int(key[-1])
            solo=key=='one3'
            paths[key]='870 871 885' if solo else (
                '86F 885 885 BD6 '+{0:'BD7',1:'BD7',2:'BD8',4:'',7:'BD9'}[k]+' 870 871 885 885')
            handoffs[key]='19'
            waits[key]=9 if solo else 10
            changes[key]=[(0xf4a2,0,17),(0xf4a4,77,65)]
            expected=[32,64,32]+([] if solo else [16,16,16,32])+[64,32,32,64,32,16,28]
            shots[key,'page1']=[(40355,72,135)]
            if not solo:
                shots[key,'page2']=[({0:37610,1:37610,2:37615,4:37605,7:37620}[k],56,23)]
            for j in ([8,9] if solo else [12,13]):
                shots[key,f'beat{j}']=[((40489,min(k,4)),56,39)]
        for c in (before,cart):
            log=trace(c,u.folder(c,key))
            check([int(v)for _,t,v in log if t=='beat']==expected,'Ambush timing')
            check(int(log[-1][2])=={'retreat':0,'one3':1}.get(key,2),'Ambush input count')
            pc=int(next(v for _,t,v in log if t=='handoff'),16)
            _,last=residents_check.bounds(c,0x3b if key=='retreat' else 0x870)
            if pc>0xc00000:
                pc-=0xc00000
                last-=0xc00000
            check(pc<last and c[pc:pc+2]==u.h('2a17' if key=='retreat' else '190f'),'Ambush handoff')
    data.update(records=7)
    field_samples.verify(u,cart,lines,data,shots,paths,changes,original={k:v+' BB4'for k,v in paths.items()},
                         waits=waits,stops=handoffs)
    check(data['captured_records']==11,'Missing night watch variant')
    return data
