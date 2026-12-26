"""Replay the lead-in to Ellen's two invitations and the solo fallback."""
from . import aster_sinon as s, aster_sinon_probe as gate, latin
from .crocus_sisters_check import wc
from .fennel_preview import header,pic
from .remaster import check

TICKS={'solo':(214886,215036),'thomas':(216023,216173),'khalid':(215903,216053)}


def ink(path,solo,base):
    from PIL import Image
    expected=set()
    for i,row in enumerate(s.LINES):
        if i==2 and not solo:
            continue
        x,y=(64,135)if i==2 else (32,39+16*i)
        expected.update((x+a,y+b)for a,b in latin.compose(row,s.batch.FONT)[0])
    if not solo:
        with Image.open(base)as im:
            expected.update((i%256,i//256)for i,c in enumerate(im.convert('RGB').getdata())
                            if i//256>=128 and c==(255,255,255))
    with Image.open(path)as im:
        got={(i%256,i//256)for i,c in enumerate(im.convert('RGB').getdata())if c==(255,255,255)}
        check(im.size==(256,224)and got==expected,'Unexpected lettering '+str(path))


def branch(root,case,digest,marks):
    tape,shots=s.inputs(case)
    paths=[root/case/tag for tag in ('base','trial')]
    rows=[wc.kc.read(path,sha,tape,shots,s.u.ENTRY)for path,sha in zip(paths,(s.a.SHA,digest))]
    for a,b in zip(*rows):
        check(a[:5]+a[7:8]+a[9:13]+a[14:]==b[:5]+b[7:8]+b[9:13]+b[14:]and
              (a[1]=='47B'or a[5:9]==b[5:9]),'Changed game at '+a[0])
    for trial,lines in enumerate(rows):
        active=[t for t in lines if t[1]=='47B']
        check(len(active)==dict(solo=497,thomas=153,khalid=152)[case]and
              [t[5]for t in active if t[8]=='1']==['7ED56D','7ED56E','7ED56F','7ED570'],
              'Lost Sinon substitution')
        if trial:
            seen={int(t[5],16)for t in active}
            check(seen.intersection(marks)==set(marks[:15 if case=='solo'else 10]),'Missing block')
        check([t[1]for t in lines if t[1]in ('47C','47D','490','492','47E')][:3]==
              dict(solo=[],thomas=['47C','47D','490'],khalid=['47C','47D','492'])[case],'Wrong companion')
    last=[(path/f'w{len(tape)-1}.bin').read_bytes()for path in paths]
    check(last[1][0xf319]==dict(solo=1,thomas=3,khalid=2)[case],'Party changed')
    check(all(0x1f77<=i<=0x1f7a or case=='solo'and(0x78<=i<=0x7c or 0xc800<=i<=0xd700)
              for i,(a,b)in enumerate(zip(*last))if a!=b),'Unexpected final WRAM')
    pictures=[f't{tick}.png'for tick in shots+[len(tape)]]
    check([int(name[1:-4])for name in pictures if (paths[0]/name).read_bytes()!=(paths[1]/name).read_bytes()]
          ==list(TICKS[case]),'Changed other screens')
    for i,tick in enumerate(TICKS[case]):
        ink(paths[1]/f't{tick}.png',case=='solo'and i==1,paths[0]/f't{tick}.png')
    if root!=s.FINAL:
        for name in ['field.tsv',*pictures]:
            check((paths[1]/name).read_bytes()==(s.FINAL/case/'trial'/name).read_bytes(),'Battle changed '+case)
    return len(rows[1])


def verify(root=s.FINAL,image=None):
    if image is None:
        image=s.build(s.a.read())
        check(s.r.sha(image)==s.SHA,'Changed Sinon image')
    digest=s.r.sha(image)
    cpu=gate.verify(root,digest)
    old=s.a.FINAL/'sisters/walk/trial'
    new=root/'walk/trial'
    tape=s.u.approach()+s.u.s.moves('w50')
    check(new.with_suffix('.keys').read_bytes()==tape and (new/'sha256.txt').read_text()==digest and
          (old/'sha256.txt').read_text()==s.a.SHA,'Wrong walk')
    for name in ['field.tsv','core.json',*[f't{x}.png'for x in s.u.walk_shots(False)+[len(tape)]]]:
        check((new/name).read_bytes()==(old/name).read_bytes(),'Walk changed '+name)
    marks=s.event(s.a.read())['marks']
    return dict(walk=len(tape),cpu=cpu,marks=len(marks),frames={c:branch(root,c,digest,marks)for c in s.CASES})


def gallery(root):
    out=[header('Ellen’s first reply','LOANNE TAVERN').replace('FENNEL','PETUNIA'),
         '<p>Sarah visits alone or brings a companion. Each pair uses identical inputs. '
         'The town still comes from the game’s place table.</p>']
    for case in s.CASES:
        out.append('<h2>'+case.title()+'</h2>')
        for tick in TICKS[case]:
            out.append('<section>'+''.join(pic(root,root/case/tag/f't{tick}.png',label)
                       for tag,label in [('base','Aster'),('trial','English')])+'</section>')
    return ''.join(out)+'</main>'
