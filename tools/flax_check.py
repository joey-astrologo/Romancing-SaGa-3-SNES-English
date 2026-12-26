"""Full walk and return plus the seven alternate visitors at the shared doorway."""
from . import flax as u, gon_run as gon, firefly_run as audience, foxglove_follow_check as visitors
from . import anemone_check as earlier, gon_check
from .remaster import check

F,r=u.FINAL,u.r


def branches():
    count=frames=0
    info=visitors.v.event(u.n.read())
    seen=set()
    for key in visitors.u.ALL[1:]:
        pair=[]
        tape,shots=visitors.u.inputs(key,True)
        old=u.l.FINAL/'visitors'/key/'trial'
        new=F/'visitors'/key/'trial'
        for path,digest in ((old,u.l.SHA),(new,u.SHA)):
            pair.append(earlier.kc.read(path,digest,tape,shots,visitors.u.START))
        earlier.compare(pair)
        check(all(x[5:9]==y[5:9]for x,y in zip(*pair)if int(x[0])>=139963),'Changed visitor after greeting')
        for tick in [*shots,len(tape)]:
            name=f't{tick}.png'
            check((old/name).read_bytes()==(new/name).read_bytes(),'Changed visitor '+key)
        visitors.ink(new,pair[1],key,info)
        seen.update(int(x[5],16)for x in pair[1])
        count+=len(visitors.panels(key,info))
        frames+=len(pair[1])
    check(set(info['marks'])<=seen and count==76,'Missed a voice')
    return dict(visits=len(visitors.u.ALL)-1,panels=count,frames=frames)


def cold():
    tape,shots=u.cold_inputs()
    path=F/'return'
    rows=earlier.kc.read(path,u.SHA,tape,shots,0)
    first=F/'thomas/Luna/trial'
    _,scenes=audience.inputs(True)
    old=u.n.FINAL/'journey/trial'
    # Four extra confirmations. After the third victory the walk changes
    # between the western exit and the gate. All gate inputs stay fixed.
    check([i for i,(x,y)in enumerate(zip(tape,gon.inputs()))if x!=y and not 165206<=i<168850]==
          [t+i for t in audience.EXTRA for i in range(3)],'Different controller inputs')
    def match(left,right,lo,hi,ticks):
        check(len(lo)==len(hi),'Short replay')
        earlier.compare([lo,hi])
        for t in ticks:
            name=f't{t}.png'
            check((left/name).read_bytes()==(right/name).read_bytes(),'Changed image '+str(right/name))
    scene=[line.split()for line in (first/'field.tsv').read_text().splitlines()]
    stop=gon.ENTRY
    match(first,path,scene[:stop-audience.START],rows[audience.START:stop],scenes)
    original=earlier.kc.read(F/'original',u.SHA,gon.inputs(),gon.SHOTS,gon.ENTRY)
    ref=earlier.kc.read(old,u.n.SHA,gon.inputs(),gon.SHOTS,gon.ENTRY)
    check(original==ref,'Original route changed when resumed in Flax')
    match(old,F/'original',ref,original,gon.SHOTS+[gon.END])
    after=[t for t in shots if t>gon.ENTRY]
    control=earlier.kc.read(F/'control',u.l.SHA,tape,after,gon.ENTRY)
    check(rows[gon.ENTRY][13]==control[0][13]==r.sha((path/'w150060.bin').read_bytes()),'Wrong gate checkpoint')
    match(F/'control',path,control,rows[gon.ENTRY:],after+[gon.END])
    check([int(row[0])for row in rows[gon.ENTRY:]if row[1]=='B45']==[155427,157510,163739],
          'Different fights')
    check(rows[-1][11]=='2624'and rows[-1][1:5]==['B3A','010','120','288']and
          (path/f'w{gon.END-1}.bin').read_bytes()[0xf4c5]==0x48,'Wrong Old Town outcome')
    gon_check.lettering(path)
    return dict(frames=len(rows),screens=len(shots)+1,cross=len(original)+len(control))
