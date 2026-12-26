"""Measure both Yarmouth choices, Steam wording and each of the eight voices."""
from itertools import groupby
from PIL import Image
from . import freesia_run as t, latin, poppy_check
from .fennel_preview import pic, STYLE
from .remaster import check

r,q,ROOT=t.r,t.q,t.ROOT
PEOPLE=('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')
# Coordinates are the native text origins, including the baseline shift.
PANELS={
    28010:(79395,0,16,79),28210:(79405,0,16,79),28420:(79439,0,48,71),
    28620:(79459,0,16,79),28990:(79475,0,16,79),29500:(79495,0,16,103),
    29870:(79507,0,16,79),30270:(79520,0,16,79),30580:(79520,1,16,79),
    30880:(79532,0,16,103),31180:(79538,0,16,79),31480:(79550,0,16,103),
    31730:(37349,0,48,71),31950:(37349,1,48,71),33850:(79169,0,16,103),
    34120:(79169,1,16,103),34380:(79186,0,16,87),34620:(79198,0,16,143),
    35380:(79234,0,16,103),35680:(79241,0,40,143),35950:(79254,0,96,103),
    36600:(79295,0,40,111),37040:(79305,0,24,55),37380:(79321,0,16,87),
    37670:(79329,0,40,111),37820:(79329,1,40,111),37970:(79329,2,40,111),
    38120:(79329,3,40,111),38270:(79342,0,16,119),38570:(79348,0,16,87),
    38870:(79354,0,40,111),39170:(79361,0,40,111),39470:(37310,0,96,103),
}
CHOICE=(79418,79421,79424,79427,79430,79433,79439,79436)


def lettering(info,role,n):
    p=info['pages']
    if n in (28420,28470):
        top=CHOICE[role]
        return (top,79442),p[top][0]+p[79442][0],48,71
    if n in (35950,35990):
        return (79254,79256),p[79254][0]+p[79256][0],96,103
    line,j,x,y=PANELS[n]
    if n==39470 and role<4:
        line=37315
    if line==37349:
        return (line,),('Robin...',)+(info['voices'][role]if j else ()),x,y
    if n in (28620,28990):
        return (*q.LAUGHS,79475),('Ha Ha Ha Ha',)+(p[79475][0]if n==28990 else ()),x,y
    return (line,),p[line][j],x,y


def ink(path,info,role,n):
    lines,rows,x,y=lettering(info,role,n)
    expected={(x+u,y+v+16*j) for j,row in enumerate(rows)for u,v in latin.compose(row,q.batch.FONT)[0]}
    if n in (28620,28990) and info['compact']:
        expected={(i,j)for i,j in expected if j>=y+16}
        expected.update((x+u+17*k,y+v)for k in range(4)for u,v in latin.compose('Ha',q.batch.FONT)[0])
    if n==28620:
        expected={(i,j)for i,j in expected if i<64}  # only the first three blocks have been drawn
    with Image.open(path)as im:
        check(im.size==(256,224)and im.format=='PNG','Unexpected screen format')
        pixels=list(im.convert('RGB').getdata())
    # The selected option pulses from red to white. The neutral letters are solid white.
    palette={(255,255,255)}
    if n in (28420,35950,28470,35990):
        palette.update({(255,238,238),(255,246,246),(255,105,106),(255,24,24)})
        if n in (28470,35990):
            check(all((pixels[256*j+i]==(255,255,255))==(j<y+16)for i,j in expected),
                  'Wrong selected answer')
    actual={(i%256,i//256)for i,v in enumerate(pixels)if v in palette}
    check(actual==expected,'Incorrect lettering '+str(path)+' '+str(sorted(actual^expected)[:5]))
    return lines


def gameplay(a,b):
    check(len(a)==len(b),'Trace length')
    for x,y in zip(a,b):
        check(x[0]==y[0]and x[2:5]==y[2:5]and x[7]==y[7]and x[9:13]==y[9:13],
              'Map, position, dialog, random numbers, timer, funds or party changed at '+x[0])
        if x[1]!=y[1] or x[8]!=y[8]:
            check(28220<int(x[0])<=32300 and x[1]in ('B75','B9E') and y[1]=='633' and
                  x[8]in ('0','1') and y[8]=='0','Different event outside pronoun and verb calls')
        if x[14]!=y[14]:
            check(any(k<=int(x[0])<k+3 for k in t.EXTRA)and x[14]=='255'and y[14]=='8','Unexpected press')


def timing(info,rows):
    # Check every scripted pause, both menu cursors, and both end-of-script waits.
    starts={}
    for pc in info['pauses']+info['menus']:
        ticks=[int(x[0])for x in rows if int(x[5],16)==pc]
        check(ticks and ticks==list(range(ticks[0],ticks[-1]+1))and
              ticks[-1]-1 in t.TAPS+t.EXTRA and ticks[-1]-ticks[0]>=60,'Unexpected pause '+hex(pc))
        starts[ticks[-1]-1]=ticks[0]
    check(set(starts)==set(t.TAPS+t.EXTRA)-{32000,32240,39500},'Missing wait')
    return min(k-v for k,v in starts.items())


def pair(root,case,info,hashes,marks,seen):
    cold=case=='cold'
    role=t.BRANCHES.get(case)
    role=6 if role is None else role
    d=root if cold else root/case
    data=[]
    for label,sha in zip(('base','trial'),hashes):
        lo,tape,shots=t.inputs(case,label=='trial')
        samples=shots+list(t.CHECKPOINTS)if cold else shots
        rows,ram=poppy_check.read(d/label,sha,tape,shots,samples,lo)
        check(all(w[0xf4be]==role for w in ram.values()),'Wrong A9 speaker')
        at_home=len(tape)>33000
        check(rows[-1][2:5]==(['0E9','168','240'] if at_home else ['371','192','224'])and
              rows[-1][11]=='1800' and ram[len(tape)-1][0xf4d1]==(6 if at_home else 4),
              'Lost trigger or fare')
        stop=[int(v[0])for i,v in enumerate(rows)if i and v[7]=='0'and rows[i-1][7]=='1']
        check(stop[-1]=={'warehouse':31655,'home':39257}.get(case,39506 if at_home else 32006),
              'Wrong input return')
        data.append(rows)
    gameplay(*data)
    used={int(x[5],16)for x in rows}
    marks.update(used)
    for (kind,i),path in info['paths'].items():
        active=lo<33000 and role==i and (kind=='choice' or case!='warehouse')
        check(used.intersection(path)==(set(path)if active else set()),'Wrong pronoun or answer')
    for n in shots:
        if n in (32190,39630):
            continue
        seen.update(ink(d/'trial'/f't{n}.png',info,role,n))
    if case not in ('cold','male'):
        check((d/'base'/f't{len(tape)}.png').read_bytes()==(d/'trial'/f't{len(tape)}.png').read_bytes(),
              'Changed return screen')
    if cold:
        check((d/'base/t32190.png').read_bytes()==(d/'trial/t32190.png').read_bytes(),'Warehouse exit')
        return len(rows),len(shots)-2,timing(info,rows)
    return len(rows),len(shots),None


def routing(root,hashes,info):
    def read(folder,name,file):
        check((folder/name/'sha256.txt').read_text().strip()==hashes[folder==root],'Wrong routing image')
        return (folder/name/file).read_bytes()
    old,new=[read(f,'selector','lookups.tsv').decode('ascii').splitlines()for f in (root/'base',root)]
    check(len(old)==3072,'Incomplete selector')
    for n,(a,b) in info['events'].items():
        old[n]=f'{n:03X}\t42\t{a&65535:04X}\t{b&65535:04X}\t1'
    check(old==new,'Unexpected selector')
    old,new=[bytearray(read(f,'markers','routes.bin'))for f in (root/'base',root)]
    check(len(old)==73730,'Incomplete marker probe')
    for pc in info['marks']:
        i=pc-0x420000
        check(old[i]==48,'Marker collision')
        old[i]=49
    check(old==new,'Marker mismatch')


def verify(root=ROOT,base=None,trial=None,*,compact=False):
    from . import freesia_beats
    if base is None:
        base=q.parent()
    if trial is None:
        trial=q.build(base,compact=compact)
    hashes=(r.sha(base),r.sha(trial))
    check(hashes==(q.PARENT,freesia_beats.SHA if compact else t.SHA) and q.build(base,compact=compact)==trial,'Unverified pair')
    info=q.event(base,compact=compact)
    routing(root,hashes,info)
    marks,seen=set(),set()
    results=[pair(root,case,info,hashes,marks,seen)for case in ('cold',*t.BRANCHES)]
    check(seen==set(q.LINES)and marks.issuperset(info['marks']),'Missing line or block')
    phase,ram=poppy_check.read(root/'phase',hashes[1],t.route(True)+bytes([255])*2,
                                [39632],[39632],33530)
    for n in (39630,39700):
        check((root/'phase'/f't{n+2}.png').read_bytes()==(root/'base'/f't{n}.png').read_bytes(),
              'House animation did not match')
    later=bytearray((root/'base/w39699.bin').read_bytes()[0xf000:0xf500])
    later[0x30d]+=2  # two additional video frames on the running play clock
    check(phase[-1][7]=='0' and phase[-1][12]==r.sha(later),'Phase check changed party')
    return dict(parent=hashes[0],sha256=hashes[1],records=sorted(seen),events=sorted(info['events']),
                marks=len(info['marks']),pairs=len(results),frames=sum(row[0]for row in results),
                shots=sum(row[1]for row in results),minimum=results[0][2])


def joined(root,cart,reference=ROOT):
    """A combined pilot may change unrelated code. Require exact cold replay output."""
    check((root/'trial/sha256.txt').read_text().strip()==r.sha(cart),'Wrong joined image')
    for path in (reference/'trial').iterdir():
        if path.suffix in ('.png','.tsv','.bin','.json'):
            check((root/'trial'/path.name).read_bytes()==path.read_bytes(),'Joined drift '+path.name)
    check((root/'trial.keys').read_bytes()==t.route(True),'Joined inputs changed')
    return len(t.route(True))


def gallery(root=ROOT):
    info=q.event(q.parent())
    result=['<!doctype html><html lang="en"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>Robin in Yarmouth · Freesia</title><style>'+STYLE+'</style>',
            '<main><small>ROMANCING SAGA 3 / FREESIA</small><h1>Robin in Yarmouth</h1>',
            '<p>Katarina takes the ferry from Pidona. She interrupts a drug deal and finds the '
            'Dophore Group trying to evict a family. Both visits start on one controller route '
            'from power-on. All images are Snes9x captures. Open any image for the original pixels.</p>',
            '<nav><a href="#house">The family</a><a href="#answers">Other answers</a>'
            '<a href="#voices">Other speakers</a><a href="#phase">Animation check</a></nav>',
            '<aside>40 Steam records across seven events include four lines already in Azalea, '
            'four timed beats of laughter, and a single record for all eight Robin reactions. '
            'Katarina’s lines come from the game. The alternate speaker tests change one story byte.</aside>',
            '<h2>At the warehouse</h2>']
    def panel(case,n,before=None):
        folder=root if case=='cold'else root/case
        role=t.BRANCHES.get(case)
        ids,_,_,_=lettering(info,6 if role is None else role,n)
        name='Steam '+', '.join(map(str,ids))
        m=n if before is None else before
        result.append('<section>'+pic(root,folder/'base'/f't{m}.png',f'Azalea · frame {m}')+
                      pic(root,folder/'trial'/f't{n}.png',f'{name} · frame {n}')+'</section>')
    for n in PANELS:
        if n==33850:
            result.append('<h2 id="house">At the family’s house</h2>')
        if n==28620:
            result.append('<p>Four timed laughs precede Robin’s introduction. The first pair shows the draw '
                          'in progress. The second shows the complete speech.</p>')
        if n==37670:
            result.append('<p>Steam divides the reassurance into four pages. The controller presses A twice '
                          'more during the original interval. The matching Azalea pages repeat below.</p>')
        panel('cold',n,{37820:37970,38120:37970}.get(n))
    result.append('<h2 id="answers">Looking the other way</h2><p>These checkpoint replays move the cursor '
                  'down. Both versions skip the final aside and restore control on the same frame.</p>')
    for case,n in [('warehouse',28470),('home',35990)]:
        panel(case,n)
    result.append('<h2 id="voices">Seven alternate speakers</h2><p>Assisted replays start from Katarina’s '
                  'saved approach. Only the voice selector changes. The protagonist sprite stays the same. '
                  'Steam and the original use opposite ordering for Monika and Katarina.</p>')
    for case,role in t.VOICES.items():
        result.append('<h3>'+PEOPLE[role]+'</h3>')
        panel(case,28420)
        panel(case,31950)
    result.append('<h3>Alternate house aside</h3>')
    panel('male',39470)
    result.append('<h2 id="phase">Return to play</h2><p>Control returns at frame 39,506 on both routes. '
                  'Two additional advances briefly pause the room animation. Compare the lamp and villager '
                  'at the top of the screen. Two frames later the entire scene matches Azalea.</p><section>')
    for label,n,text in [('base',39700,'Azalea'),('trial',39700,'Freesia'),('phase',39702,'Freesia · animation match')]:
        result.append(pic(root,root/label/f't{n}.png',f'{text} · frame {n}'))
    result.append('</section></main></html>')
    return '\n'.join(result)


if __name__=='__main__':
    print(verify())
    (ROOT/'index.html').write_text(gallery())
