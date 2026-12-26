"""Verify contact with the child, trader branches, timing of the map grant and exact ink."""
from . import hyacinth_run as u, anemone_check as old
from .fennel_preview import header,pic
from .remaster import check

m,r,ROOT=u.a,u.r,u.ROOT
SHA='5853dd32de469cd6ac4d8182ba736ba67281aa2a4ac851d8f24962bcf34efc12'
WINDOW={'bed':(0x625,40554,40625,143),'merchant':(0x624,41378,41576,15),
        'late':(0x627,41378,41576,15),'trade':(0x626,41438,41762,31),'known':(0x626,41438,41762,31)}


def fire():
    path=ROOT/'base'
    lo,tape,_=u.inputs('trade',False)
    u.c.capture(path/'earlier',m.parent.read(),tape[:-1],[],state=path/'walk'/f's{lo}.bin')


def exit_image(key,left,right):
    if key not in ('known','trade'):
        check(left.read_bytes()==right.read_bytes(),'Exit changed '+key)
        return
    from PIL import Image,ImageChops
    lo,tape,_=u.inputs('trade',False)
    path=ROOT/'base/earlier'
    old.kc.read(path,m.parent.SHA,tape[:-1],[],lo)
    check((path/'t41937.png').read_bytes()==right.read_bytes(),'Unexpected fireplace frame')
    with Image.open(left)as a,Image.open(right)as b:
        d=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
        check(d.getbbox()==(234,68,246,79)and sum(c!=(0,0,0)for c in d.getdata())==32,'New exit pixels')


def grant(folder,rows,known):
    for t in range(41450,41472):
        w=(folder/f'w{t}.bin').read_bytes()
        check(r.sha(w)==rows[t-u.HALL][13] and w[0xf470]==(16 if known or t>=41460 else 0),
              'Changed Lance timing at '+str(t))


def verify(root=ROOT,*,control=None,image=None):
    parent=m.parent.read()
    info=m.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=m.build(parent)
        check(r.sha(image)==SHA,'Wrong Hyacinth')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==parent[a:a+len(d)]for a,d in info['edits']),
          'Changed town edits')
    count=frames=0
    seen=set()
    for key in u.CASES:
        pair=[]
        for en,cart in [(False,control),(True,image)]:
            side=root/('trial'if en else'base')
            lo,tape,shots=u.inputs(key,en)
            folder=side/key
            rows=old.kc.read(folder,r.sha(cart),tape,shots,lo)
            pair.append(rows)
            if not lo:
                continue
            state=bytearray((side/'walk'/f'w{lo}.bin').read_bytes())
            check(state[0xf4d6]==state[0xf470]==0,'Different starting stage')
            if key=='late':
                state[0xf4d6]=4
            if key=='known':
                state[0xf470]=16
            check(r.sha(state)==rows[0][13]and tape[:lo]==(side/'walk.keys').read_bytes()[:lo],'Different approach')
            n,start,end,y=WINDOW[key]
            check([int(a[0])for a in rows if a[1]==f'{n:X}'and a[7]=='1']==list(range(start,end)),
                  'Wrong window '+key)
            if key=='bed':
                check(tape.index(8,lo)==40619 and rows[start-lo][14]!='8','Child requires A')
            if n==0x626:
                grant(folder,rows,key=='known')
            last=(folder/f'w{len(tape)-1}.bin').read_bytes()
            check(last[0xf319]==2 and rows[-1][9]=='560'and last[0xf470]==(16 if n==0x626 else 0)
                  and rows[-1][7]=='0','Unexpected outcome')
        before,after=pair
        frames+=len(after)
        check(len(before)==len(after)and all(a[8]==b[8]for a,b in zip(*pair)),'Wrong duration or depth')
        pcs=old.compare(pair)
        left,right=(root/s/key for s in ('base','trial'))
        exit_image(key,left/f't{len(tape)}.png',right/f't{len(tape)}.png')
        if not lo:
            check(before==after and all((left/f't{t}.png').read_bytes()==(right/f't{t}.png').read_bytes()
                  for t in shots),'Changed cold approach')
            continue
        seen.update(pcs&set(info['marks']))
        if key=='bed':
            check((left/'t40280.png').read_bytes()==(right/'t40280.png').read_bytes(),'Different bedroom')
            shots=shots[1:]
        pages=m.PAGES[m.LINES[n]]
        check(len(shots)==len(pages),'Missing page')
        for i,t in enumerate(shots):
            check(int(after[t-lo][5],16)==info['waits'][n][i],'Changed page '+key)
            old.ink(right,t,[(16,y,pages[i])])
            count+=1
    check(seen==set(info['marks'])and count==7,'Short coverage')
    return dict(pairs=len(u.CASES),frames=frames,panels=count,marks=len(seen),grant=41460)


def gallery(root=ROOT):
    out=[header('After the eviction','YARMOUTH').replace('FENNEL','HYACINTH'),
         '<aside>Walk back into the house after the rescue and visit the two traders. '
         'Only the later excuse and the repeat map check use assisted story flags.</aside>']
    for name,key,t in [('Approaching the bed','bed',40280),('On contact, before pressing A','bed',40614),
                       ('The trader','merchant',41530),('After the story advances · assisted','late',41530),
                       ('Lance appears on the map','trade',41582),('Where to find Lance','trade',41742),
                       ('Lance already on the map · assisted','known',41742),('Back in control','trade',41938)]:
        orig=41742 if t==41582 else t
        out.append('<h2>'+name+'</h2><section>'+pic(root,root/f'base/{key}/t{orig}.png',f'Before · {orig:,}')+
                   pic(root,root/f'trial/{key}/t{t}.png',f'English · {t:,}')+'</section>')
    return ''.join(out)+'<p>One extra tap turns the page. Both versions unlock Lance on frame 41,460. The fire animation finishes one frame apart.</p></main></html>'
