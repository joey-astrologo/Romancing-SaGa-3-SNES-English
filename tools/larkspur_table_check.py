"""Exact Steam pages, live keyboard names and Sarah's recruitment timing."""
from PIL import Image,ImageChops
from . import larkspur_table_run as u,anemone_check as field
from .remaster import check

s,b,r,ROOT=u.s,u.b,u.r,u.s.FINAL

def probes(root=ROOT,*,record=False):
    from . import larkspur_pub_check as pub
    return pub.probes(root,record=record,overlay=s)


ORIGINS={50016:(48,39),50028:(80,135),50040:(96,135),50053:(64,39),50073:(96,135),
         50100:(96,135),50111:(80,135),50117:(48,39),50128:(80,135),50146:(48,39),50160:(80,135)}
DEPTH={'Luna':43,'stock':43,'Thomas':51,'I':31,'WWWWWWWW':59}
RETAIN={50028:(50016,0),50040:(50016,0),50117:(50111,0),50128:(50117,2),50146:(50128,2),50160:(50146,4)}
NATIVE_PC=(0x2dbd,0x2dcc,0x2def,0x2e04,0x2e19,0x2e2e,0x2e57,0x2e69,0x2e77,
           0x2e9b,0x2ea5,0x2eba,0x2ec8,0x2ef4,0x2f0b,0x2f1d,0x2f2a)


def screen(line,page,name):
    words=next(pages for lo,hi,i,pages in s.GROUPS if i==line)[page]
    return (*ORIGINS[line],tuple(t.replace('@','Thomas'if name=='stock'else name)for t in words))


def markers(folder,rows,info,name):
    lo,end=info['events'][0x484]
    hits={int(x[5],16)for x in rows if x[1]=='484'}
    check(all(lo<=pc<=end for pc in hits)and set(info['marks'])<=hits,'Missed Thomas script')
    check(all(int(x[6],16)==end&65535 for x in rows if x[1]=='484'),'Wrong Thomas limit')
    waits=info['pauses']
    check(len(waits)==23,'Missing Steam advance')
    framed=[*waits[:15],(info['holds'][8][0]+2,50128,0),*waits[15:]]
    for tick,(pc,line,page)in zip(u.plan(True)[1],framed):
        idx=tick-u.START
        check(all(int(row[5],16)==pc for row in rows[idx:idx+12]),'Missed page '+str(tick))
        items=[screen(line,page,name)]
        if line in RETAIN:
            items.append(screen(*RETAIN[line],name))
        field.ink(folder,tick,items)
    for addr,n in (*info['holds'],(lo+dict(info['edits'])[lo].index(s.h('2b40')),64)):
        check(sum(int(x[5],16)==addr+2 for x in rows)==2*n+2,'Wrong scripted delay')


def read(folder,name,digest,translated):
    keys,shots=u.plan(translated)
    rows=field.kc.read(folder,digest,keys,shots,u.START)
    ram=bytearray((u.STATE.parent/f'w{u.START}.bin').read_bytes())
    ram[0xf300:0xf308]=u.names.encoded(3,name)
    check(rows[0][13]==r.sha(ram)and (folder/f'w{u.START}.bin').read_bytes()==ram,
          'Wrong input checkpoint')
    events=[(int(row[0]),row[1])for prev,row in zip(rows,rows[1:])if prev[1]!=row[1]]
    check(events==[(115690,'482'),(115691,'484'),(120070,'B39'),(120072,'B3A'),(120079,'B3B')]
          and all(int(x[7])==int(115690<=int(x[0])<120082)for x in rows),'Changed Thomas exit')
    end=(folder/f'w{len(keys)-1}.bin').read_bytes()
    check(rows[-1][2:5]==['05A','192','168']and end[0xf300:0xf308]==ram[0xf300:0xf308]and
          ram[0xf080]==0 and end[0xf080]==2 and end[0xf482:0xf486]==s.h('10ac1000'),'Missed Sarah')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong joined Thomas digest')
    for pos,raw in s.event(b.read())['edits']:
        check(cart[pos:pos+len(raw)]==raw,'Wrong Thomas overlay')
    tape,shots=u.plan(True)
    for name in u.NAMES:
        left=reference/name/'trial'
        right=folder/name
        check(read(right,name,digest,True)==read(left,name,s.SHA,True),'Changed joined Thomas trace '+name)
        for item in ['core.json',*[f't{n}.png'for n in [*shots,len(tape)]]]:
            check((left/item).read_bytes()==(right/item).read_bytes(),'Changed Thomas picture '+name+' '+item)
    return dict(names=len(u.NAMES),screens=len(u.NAMES)*(len(shots)+1),frames=len(u.NAMES)*(len(tape)-u.START))


def lamps(root,name,end):
    def image(path):
        with Image.open(path)as im:
            check(im.size==(256,224),'Bad pub dimensions')
            return im.convert('RGB')
    before,after=[image(root/name/k/f't{end}.png')for k in ('control','trial')]
    lamp=root/'lamps'
    check(image(lamp/f'frame{end}.png').tobytes()==before.tobytes(),'Unmatched lamp control')
    d=ImageChops.difference(before,after)
    short=name in ('I','WWWWWWWW')
    check(sum(bool(any(p)) for p in d.getdata())==(62 if short else 58),'Wrong lamp pixel count')
    reference=image(lamp/('frame120447.png'if short else'frame120423.png'))
    for box in ((104,44,111,51),(104,56,111,63),(218,36,230,47)):
        check(reference.crop(box).tobytes()==after.crop(box).tobytes(),'Changed lamp pattern')
        d.paste((0,0,0),box)
    check(not d.getbbox(),'Changed ending outside lamp animation')


def verify(root=ROOT):
    info=s.event(b.read())
    report=probes(root)
    check(read(root/'lamps','Luna',b.SHA,False)==read(root/'Luna/control','Luna',b.SHA,False),
          'Changed animation trace')
    extra=[t+i for j,t in enumerate(u.presses())if j not in s.NATIVE for i in range(3)]
    for name in u.NAMES:
        left,right=root/name/'control',root/name/'trial'
        a=read(left,name,b.SHA,False)
        z=read(right,name,s.SHA,True)
        field.compare((a,z))
        check([int(x[0])for x,y in zip(a,z)if x[14]!=y[14]]==extra,'Changed advance time')
        stack=[(x,y)for x,y in zip(a,z)if x[8]!=y[8]]
        check(len(stack)==DEPTH[name]and all(x[1]=='484'and x[8]=='1'and y[8]=='0'and
              0x7ed56d<=int(x[5],16)<=0x7ed575 for x,y in stack),'Wrong native substitution')
        for t,pc in zip(u.plan(False)[1],NATIVE_PC):
            check(int(a[t-u.START][5],16)==0xfb0000+pc,'Missed Japanese counterpart')
        for t in [*u.plan(False)[1],len(u.plan(False)[0])-1]:
            before,after=[(p/f'w{t}.bin').read_bytes()for p in (left,right)]
            check(before[0xf000:0xfb00]==after[0xf000:0xfb00],'Changed inventory')
        markers(right,z,info,name)
        lamps(root,name,len(u.plan(True)[0]))
    for tick in [*u.plan(True)[1],len(u.plan(True)[0])]:
        a,z=[(root/name/'trial'/f't{tick}.png').read_bytes()for name in ('stock','Thomas')]
        check(a==z,'Typed and stock Thomas differ')
    return dict(report,pairs=len(u.NAMES),frames=len(u.NAMES)*(len(u.plan(True)[0])-u.START),
                panels=len(u.NAMES)*24,marks=len(info['marks']))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas visits Sarah · Loanne</title><style>{STYLE}</style><main>
<small>LOANNE / 482 → 484 / SNES9X</small><h1>Thomas visits Sarah</h1>
<p>Thomas walks around the table to talk to Sarah. The controller entered Luna at the keyboard. The screenshots below resume that run without changes to the party or quest flags. Select a picture for the original capture.</p>
<p>Steam splits some sentences into shorter exchanges. The left column repeats the Japanese page that corresponds to each English passage. The holds in the argument stay in the script, including the automatic continuation at 118,626.</p>''']
    labels=['Thomas’s plan','Sarah asks to come','Ellen objects','Sarah argues back','Why?','The wider world',
            'Ellen’s answer','Go to Pidona','A warning','The last word','Ellen leaves','Sarah apologizes','Thomas replies',
            'The argument','Thomas asks why','Sarah hesitates · timed','What Sarah wanted','The interruption','Reassurance',
            'An offer','Ellen’s concern','Reason','Hope','Sarah’s answer','Sarah joins the party']
    # Every English advance has a corresponding Japanese text page or segment.
    source=(0,1,2,3,4,5,6,7,7,7,8,9,10,11,12,13,13,13,14,15,15,15,15,16,17)
    for i,(title,idx)in enumerate(zip(labels,source)):
        out.append(f'<h2>{i+1:02} · {title}</h2><section>')
        for side,en,j in [('control',False,idx),('trial',True,i)]:
            tape,shots=u.plan(en)
            tick=(*shots,len(tape))[j]
            out.append(pic(root,root/'Luna'/side/f't{tick}.png',f'{"After"if en else"Before"} · {tick:,}'))
        out.append('</section>')
    out.append('<h2>Name checks · assisted</h2><p>The following variants replace the eight name bytes at the checkpoint. The original name and the same keyboard spelling produce identical pictures throughout. All references to the player use the live name.</p>')
    for pair in [('stock','Thomas'),('I','WWWWWWWW')]:
        out.append('<section>')
        for name in pair:
            out.append(pic(root,root/name/'trial/t116143.png','Default Thomas'if name=='stock'else name))
        out.append('</section>')
    return ''.join(out)+'<p>All five pairs return to play at 120,082. In the final picture only the animated fire and lights change phase.</p></main></html>'
