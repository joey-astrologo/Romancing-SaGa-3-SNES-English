"""Recheck both travel announcements and both decisions at Ellen's table."""
from . import crocus_sisters_run as u, cumin_travel as travel, cumin_sisters_run as living
from . import pidona_workshop_check as wc, latin
from .remaster import check
from .fennel_preview import STYLE,pic

g,r,ROOT=u.g,u.r,u.ROOT
WALK='6ee93607af31577506b9e84aefd203a7cc59ae2cb0defc80ad8b67a1b1998325'
RED={(150,0):(255,89,90),(150,1):(255,113,115),(225,0):(255,8,8),(225,1):(255,16,16)}
WHITE=(255,255,255)


def actor(name):
    return {'stock':'Sarah','typed':'Sarah','walk':'Luna'}.get(name,name)


def screens(key):
    role,answer,gap,name=key
    # The longer answer has already scrolled by one row on returning to 47C.
    trip=travel.LINES[0x490 if role=='thomas'else 0x492][4][-2:]
    p=g.PAGES
    seq=[(page,trip)for page in p[49674]]
    seq.append((p[49674][-1],p[49686][0]+p[49688][0]))
    if answer:
        seq.extend(((),page)for page in p[49695])
        seq.extend([(p[49705][0][:-1]+(actor(name)+'?',),p[49695][-1]),
                    (p[49705][1],p[49695][-1]),(p[49705][1],p[49719][0])])
    else:
        seq.append(((),p[49745][0]))
        seq.extend((page,p[49745][0])for page in p[49750])
    return seq


def ink(path,key,shots):
    from PIL import Image
    role,answer,gap,name=key
    pairs=screens(key)
    check(len(shots)==len(pairs),'Wrong page count')
    for j,(t,(top,bottom))in enumerate(zip(shots,pairs)):
        expected={}
        for x,y,lines in ((32,39,top),(64,135,bottom)):
            for i,row in enumerate(lines):
                color=RED[(gap,answer)]if j==3 and x==64 and i==answer else WHITE
                for a,b in latin.compose(row,g.f.batch.FONT)[0]:
                    expected[x+a,y+i*16+b]=color
        with Image.open(path/f't{t}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Unexpected picture')
            got={(i%256,i//256):c for i,c in enumerate(im.convert('RGB').getdata())
                 if c[0]==255 and abs(c[1]-c[2])<5}
        check(got==expected,'Ink or highlight mismatch '+str(path)+' at '+str(t))
    return len(pairs)


def walk(root,base,image,classic):
    tape=u.approach(classic)+u.s.moves('w50')
    shots=u.walk_shots(classic)
    entry=len(tape)-50
    a,b=[root/'walk'/side for side in ('base','trial')]
    check((a/'field.tsv').read_bytes()==(b/'field.tsv').read_bytes(),'Changed Sarah walk')
    if root==ROOT:
        check(r.sha((a/'field.tsv').read_bytes())==WALK,'Different cold control')
    for t in shots+[len(tape)]:
        check((a/f't{t}.png').read_bytes()==(b/f't{t}.png').read_bytes(),'Changed journey image')
    for folder,cart in ((a,base),(b,image)):
        rows=wc.kc.read(folder,r.sha(cart),tape,shots,0)
        check(rows[37000][2]=='253'and rows[53959][2]=='2A3'and rows[entry-297][2]=='05A'
              and rows[-1][1:5]==['B5D','05A','240','208'],'Wrong Sarah route')
        last=(folder/f'w{entry}.bin').read_bytes()
        check(r.sha(last)==rows[entry][13]and last[0xf319]==1 and last[0xf482:0xf485]==g.h('11c110')
              and last[0xf300:0xf308]==living.encoded('Sarah','Luna')and last[0xf000]==2 and
              last[0xf4be]==4 and last[0xda92:0xda94]==g.h('0477'),'Wrong tavern')
        del rows
    return len(tape)


def check_case(root,key,base,image,info,classic):
    role,answer,gap,name=key
    entry=len(u.approach(classic))
    turn,start,taps,extra=u.schedule(key,True,classic)
    tom=role=='thomas'
    trip='490'if tom else'492'
    party=3 if tom else 4
    speak=start+gap+(6 if tom else 5)
    end=taps[-1]+(23 if answer else 78)
    pair=[]
    for trial,cart in ((False,base),(True,image)):
        path=u.folder(root,key,trial)
        tape,shots=u.inputs(key,trial,classic)
        rows=wc.kc.read(path,r.sha(cart),tape,shots,entry)
        def step(t):
            return rows[t-entry]
        def ram(t):
            return (path/f'w{t}.bin').read_bytes()
        first=bytearray((root/'walk'/path.name/f'w{entry}.bin').read_bytes())
        spelling=living.encoded('Sarah','Luna'if name=='walk'else name)
        first[0xf300:0xf308]=spelling
        check(rows[0][13]==r.sha(first),'Unexpected checkpoint edits')
        recruited=ram(turn+880)
        tags=g.h('11ca10'if tom else'11c1a0')
        check(recruited[0xf319]==2 and recruited[0xf080]==party and recruited[0xf482:0xf485]==tags
              and step(start+2)[1]=='477'and step(start+3)[1]=='47B'and step(speak)[1]=='47C'
              and step(speak+1)[1]=='47D'and step(speak+2)[1]==trip,'Wrong invitation')
        check(step(speak)[5]==('4F83C8'if trial else'FB2A11')and
              step(taps[4]-15)[5]==('4F84A7'if trial else'FB2A59'),'Missing menu')
        last=ram(len(tape)-1)
        check(step(end-1)[7]=='1'and step(end)[7]=='0'and rows[-1][1:5]==
              ['B3C'if answer else'47E','05A','240','168']and rows[-1][7:9]==['0','0']
              and last[0xf319]==2+answer and last[0xf080]==party and last[0xf100]==answer
              and last[0xf482:0xf485]==bytes([0x1a if answer else 0x10])+tags[1:]
              and last[0xf300:0xf308]==spelling,'Changed ending '+str(key))
        if not answer:
            check(step(taps[4]+9)[1]=='47E','Missed refusal')
        elif trial:
            name_at=taps[6]+(20 if gap==150 else 19)
            pc=info['name']
            check(int(step(name_at)[5],16)==pc and int(step(name_at+1)[5],16)==
                  pc+(5 if name=='stock'else 18),'Changed name selection')
        pair.append(rows)
    before,after=pair
    wc.gameplay(before,after)
    check(all(a[1]==b[1]for a,b in zip(before,after))and
          [int(a[0])for a,b in zip(before,after)if a[14]!=b[14]]==[t+j for t in extra for j in range(3)],
          'Changed caller or input')
    length=2 if name=='stock'else len(actor(name))
    expected=[(taps[6]+15+i,0x7ed56d+i,'1','0')for i in range(length+1)]if answer else[]
    check([(int(a[0]),int(a[5],16),a[8],b[8])for a,b in zip(before,after)if a[8]!=b[8]]==expected,
          'Unexpected name stack')
    return len(after),ink(path,key,shots[6:]),{int(x[5],16)for x in after}


def verify(root=ROOT,*,control=None,image=None,classic=False):
    parent=g.parent()
    info=g.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=g.build(parent)
        check(r.sha(image)==u.SHA,'Wrong sisters hash')
    source=control
    if control[g.primula.TABLE:g.primula.TABLE+g.primula.SIZE]!=bytes(g.primula.SIZE):
        source=g.primula.install(control)
    check(all(image[a:a+len(raw)]==raw and source[a:a+len(raw)]==parent[a:a+len(raw)]
              for a,raw in info['edits']),'Unexpected sisters layer')
    ticks=walk(root,control,image,classic)
    panels=0
    seen=set()
    for key in u.CASES:
        count,drawn,cursors=check_case(root,key,control,image,info,classic)
        ticks+=count
        panels+=drawn
        seen.update(cursors)
    check(seen.issuperset(info['marks'])and all(pc in seen for _,pc in info['pauses']),'Unreached script')
    return dict(pairs=len(u.CASES),natural=8,assisted=len(u.NAMES),ticks=ticks,panels=panels,
                marks=len(info['marks']),waits=len(info['pauses']))


def gallery(root=ROOT,*,classic=False):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sarah and Ellen · Loanne tavern</title><style>{STYLE}</style><main>
<small>LOANNE / TAVERN / Snes9x</small><h1>Sarah and Ellen</h1>
<p>Sarah uses the keyboard name Luna on the controller route. Starting from power-on, she reaches Loanne, chooses a travelling companion, then asks her sister to join. The original and trial use the same movement and menu inputs. The trial adds one page turn to Ellen’s first reply and another to Sarah’s invitation.</p>''']
    def shot(path,t,label):
        return pic(root,path/f't{t}.png',f'{label} · {t:,}')
    def section(*items):
        out.append('<section>'+''.join(items)+'</section>')
    def view(key,index,trial,label):
        _,frames=u.inputs(key,trial,classic)
        path=u.folder(root,key,trial)
        return shot(path,frames[index],label)
    def compare(key,i,j,label):
        out.append('<p>'+label+'</p>')
        section(view(key,i,False,'Before'),view(key,j,True,'After'))
    folder=root/'walk/trial'
    first,last=(105841,196861)if classic else(64000,214505)
    section(shot(folder,first,'Sarah in the forest'),shot(folder,last,'Entering the tavern'))
    tom=('thomas',1,150,'walk')
    khalid=('khalid',1,150,'walk')
    out.append('''<h2>Two invitations</h2>
<p>Both choices lead to the same conversation through a different travel reply. The line above each announcement is still Japanese in event 47B.</p>''')
    section(view(tom,1,True,'Tom’s invitation'),view(khalid,1,True,'Khalid’s invitation'))
    section(view(tom,5,True,'490 · Pidona with Tom'),view(khalid,5,True,'492 · North with Khalid'))
    out.append('<h2>47C · Ellen objects</h2>')
    compare(tom,6,6,'49674 · Opening question')
    compare(tom,7,7,'49674 · The warning')
    section(view(tom,8,True,'Additional page'))
    no=('thomas',0,150,'walk')
    compare(no,8,9,'49686 · First answer')
    compare(khalid,8,9,'49688 · Second answer')
    out.append('<h2>47E · Going separate ways</h2>')
    for i,t in enumerate(('49745 · Sarah speaks up','49750 · Ellen reacts','49750 · Their parting words')):
        compare(no,9+i,10+i,t)
    out.append('<h2>47C · Asking Ellen to join</h2>')
    compare(khalid,9,10,'49695 · An invitation')
    section(view(khalid,11,True,'Additional page'))
    for i,t in enumerate(('49695 · An appeal to her sister','49705 · Ellen uses the player name','49705 · Ellen agrees','49719 · Thanks')):
        compare(khalid,10+i,12+i,t)
    out.append('<h2>Back in control</h2><p>After the first answer the original companion remains in the party. The second answer adds Ellen as the third party member.</p>')
    for key,label in ((no,'Two characters'),(khalid,'Three characters')):
        end=len(u.inputs(key,True,classic)[0])
        section(*(shot(u.folder(root,key,v),end,('After'if v else'Before')+' · '+label)for v in (False,True)))
    out.append('''<h2>49705 · Assisted spelling checks</h2>
<p>These six continuations change only the spelling stored for the party leader before the first invitation. The name and question mark use the same Bold spacing as Luna above.</p>''')
    for a,b in (('stock','typed'),('I','Li'),('WW','WWWWWWWW')):
        section(*(view(('thomas',1,150,z),13,True,{'stock':'Default Sarah','typed':'Typed Sarah'}.get(z,z))for z in (a,b)))
    return ''.join(out)+'</main></html>'
