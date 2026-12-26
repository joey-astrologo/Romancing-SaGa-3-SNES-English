"""Isolate a hardware-sensitive tournament draw from the two safe guard replies."""
from . import zweig_gate_check as gate
from .fennel_preview import header,pic
from .remaster import check

t,r,u=gate.t,gate.r,gate.u
ROOT=t.ROOT/'draw'
DRAWS={'stock':'0c030702040a000f0605080b','redirect':'0e09080502000a0c040f030d','original':'0c08010203000b0405090f0a'}


def variants():
    cart=t.parent.read()
    check(cart[0x5f67c:0x5f688]==t.h('6f3721006f3e21006f3c2100'),'Changed tournament video reads')
    override=t.f.event_direct.SLOT.pack(t.START&65535,0xfb,t.END&65535)
    return {'stock':cart,'redirect':t.p.q.yew.join(cart,cart,[(t.f.slot(0x5cc),override)]),
            'original':t.p.q.yew.join(cart,cart,t.event(cart,True)['edits'])}


def record(root):
    tape,shots=u.inputs('signup')
    for name,cart in variants().items():
        u.c.capture(root/name,cart,tape,shots,state=t.ROOT/'paired/base/walk/s29480.bin',ram=[u.GATE,*shots,30109,30223])


def verify(root=ROOT):
    tape,shots=u.inputs('signup')
    for name,cart in variants().items():
        path=root/name
        rows=gate.field.kc.read(path,r.sha(cart),tape,shots,u.GATE)
        if name=='stock':
            reference=rows
        else:
            for x,y in zip(reference,rows):
                check(x[0]==y[0]and x[2:5]+x[7:8]+x[9:13]+x[14:]==y[2:5]+y[7:8]+y[9:13]+y[14:],'Changed gameplay')
            if name=='redirect':
                check(all((root/'stock'/f't{tick}.png').read_bytes()==(path/f't{tick}.png').read_bytes()
                          for tick in shots),'Changed Japanese menu')
        check(rows[29917-u.GATE][5]!=rows[29916-u.GATE][5]and rows[30222-u.GATE][1]=='B3B','Wrong menu')
        ram=(path/f'w{len(tape)-1}.bin').read_bytes()
        check(r.sha(ram)==rows[-1][13]and ram[0x700:0x70c].hex()==DRAWS[name],'Unexpected draw')
    return DRAWS


def gallery(root=ROOT):
    verify(root)
    out=[header('Why registration is on hold','PRIVATE STUDY').replace('FENNEL','ZWEIG'),
         '<aside>All three visits start from the same Fuchsia checkpoint and use the same controller presses. '
         'They reach the menu on frame 29,917 and the tournament on 30,222. The original game samples the '
         'SNES video counters to shuffle the opponents.</aside>',
         '<h2>First control · same Japanese words</h2><p>The right cartridge takes an extra lookup path to the '
         'original Japanese script. Even that can change the draw. Look for the party’s pink sprite.</p>']
    def show(names,ticks):
        for tick in ticks:
            out.append('<section>'+''.join(pic(root,root/name/f't{tick}.png',caption)for name,caption in names)+'</section>')
    show([('stock','Original lookup'),('redirect','Extra lookup · Japanese')],[30060,30686])
    out.append('<h2>Experimental English registration</h2><p>These pictures come from an isolated trial. '
               'The playable build retains the original draw on this route.</p>')
    show([('stock','Fuchsia'),('original','Experimental · held')],[*u.inputs('signup')[1],30686])
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (ROOT/'index.html').write_text(gallery())
