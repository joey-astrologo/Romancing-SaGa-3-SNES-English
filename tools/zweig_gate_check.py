"""Test the two translated branches and pin registration to an unchanged bracket."""
from . import zweig_gate_run as u,anemone_check as field
from .fennel_preview import header,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT
SHA='9d947f13d8f17175710c67c35eb2a320feadb19c2f6454907317a6db663a5dbc'
STOP=dict(help=30937,signup=30686,monika=30570,no=30163,back=30090,solo=30163,finished=29698)
HELP=[30280,30480,30680,30880]
MONIKA={30240:(103,t.PAGES[82770][0]),30334:(103,(*t.PAGES[82770][0],'...')),
        30440:(103,t.PAGES[82774][0]),30554:(111,t.PAGES[82780][0])}


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==SHA,'Wrong guard trial')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Wrong explanation or refusal')
    slot=t.f.slot(0x5cc)
    for cart in (control,image):
        check(cart[slot:slot+5]==bytes(5)and cart[t.START:t.END]==base[t.START:t.END]and
              cart[0x5c240:0x5c393]==base[0x5c240:0x5c393]and cart[0x5f66a:0x5f69c]==base[0x5f66a:0x5f69c],
              'Registration or random draw changed')
    ticks=0
    seen=set()
    for key in u.CASES:
        tape,shots=u.inputs(key)
        lo=0 if key=='walk'else u.GATE
        pair=[]
        for name,cart in [('base',control),('trial',image)]:
            folder=root/name/key
            rows=field.kc.read(folder,r.sha(cart),tape,shots,lo)
            if lo:
                expected=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
                if key in u.MODS:
                    addr,old,new=u.MODS[key]
                    check(expected[addr]==old,'Unexpected seed')
                    expected[addr]=new
                check(r.sha(expected)==rows[0][13]and (folder/f'w{lo}.bin').read_bytes()==expected,
                      'Wrong branch start')
                check([int(x[0])for x in rows if x[7]=='1']==list(range(29494,STOP[key])),'Return changed')
            pair.append(rows)
        ticks+=len(rows)
        before,after=root/'base'/key,root/'trial'/key
        pcs=field.compare(pair)
        check(all(a[8]==b[8]for a,b in zip(*pair)),'Wrong event depth')
        english=HELP if key=='help'else MONIKA if key=='monika'else ()
        for tick in [*shots,len(tape)]:
            if tick in english:
                if key=='help':
                    i=HELP.index(tick)
                    check(int(rows[tick-lo][5],16)==info['waits'][82703][i],'Wrong pause')
                    field.ink(after,tick,[(16,103,t.PAGES[82703][i])])
                else:
                    y,lines=MONIKA[tick]
                    field.ink(after,tick,[(64,y,lines)])
            else:
                check((before/f't{tick}.png').read_bytes()==(after/f't{tick}.png').read_bytes(),'Unexpected picture')
        if not english:
            check(pair[0]==pair[1],'Changed control '+key)
        if key=='signup':
            ram=(after/f'w{len(tape)-1}.bin').read_bytes()
            check(r.sha(ram)==rows[-1][13]and ram[0x700:0x70c]==t.h('0c030702040a000f0605080b')and
                  rows[-1][1]=='B3B','Different draw')
        if key=='monika':
            for first,last in [(30289,30354),(30505,30566)]:
                same=rows[first-lo][5]
                check([int(x[0])for x in rows if x[5]==same]==list(range(first,last+1)),'Wrong automatic hold')
        seen.update(pcs.intersection(info['marks']))
    check(seen==set(info['marks']),'Missing lettering')
    return dict(pairs=len(u.CASES),ticks=ticks,marks=len(seen),panels=len(HELP)+len(MONIKA))


def gallery(root=ROOT):
    out=[header('The duke’s tournament','PRIVATE PLAYTEST').replace('FENNEL','ZWEIG'),
         '<aside>These Snes9x visits begin on the Myules route. Sail to Zweig and speak to the guard. '
         'The greeting, registration menu and bracket remain Japanese.</aside>']
    def pair(key,tick):
        out.append('<section>'+pic(root,root/f'base/{key}/t{tick}.png',f'Before · {tick:,}')+
                   pic(root,root/f'trial/{key}/t{tick}.png',f'After · {tick:,}')+'</section>')
    out.append('<h2>Tournament?</h2><p>The second choice leads to four manual pages. Steam omits the Japanese explanation of elimination combat. Review during editing.</p>')
    for tick in [30114,*HELP]:
        pair('help',tick)
    out.append('<h2>The guard recognizes Monika</h2><p>The assisted visit sets the Monika story flag. '
               'The original party stays on screen. The last automatic reply has 62 ticks after the text is drawn. '
               'Review reading speed during polish. Both parties move back on the original frame.</p>')
    for tick in [*MONIKA,len(u.inputs('monika')[0])]:
        pair('monika',tick)
    out.append('<h2>Registration control</h2><p>The ordinary registration path gives the same 12-team draw and identical memory at every sample.</p>')
    pair('signup',len(u.inputs('signup')[0]))
    return ''.join(out)+'</main></html>'
