"""Measure the bedside dialogue, alternate call stacks, pauses and flag transitions."""
from . import pidona_watch_run as u, pidona_story_check as prev
from .remaster import check
from .fennel_preview import STYLE,pic

r,g,ROOT=u.r,u.g,u.ROOT
j=g.jonquil
BEATS=((143260,66),(143530,100),(143641,66),(143714,66),(143793,130),(144863,132))
STARTS=(141766,142053,142325,142624,143333,145025,145164,145534,145916,
        146331,146723,146925,147123,147254,147383,147515)


def screens():
    charl=(67302,0,16,47)
    sob=(67322,0,16,55)
    but=(67324,0,16,71)
    panels={143310:[charl],143450:[charl,(67304,0,16,63)],
            143590:[(67312,0,16,31),(67315,0,16,47)],
            143690:[sob],143760:[sob,but],143910:[sob,but,(67327,0,16,87)],
            144920:[(67363,0,16,39)],145090:[(67381,0,16,159)],
            145475:[(67402,0,16,31)],145875:[(67411,0,32,127)],146275:[(67418,0,32,127)]}
    for n,frames,x,y in [(67270,(142010,142280,142575,142880),16,15),(67425,(146675,146875,147075),16,15),
                         (67441,(147221,147347,147475),16,159),(67450,(147875,148275),64,135)]:
        for i,t in enumerate(frames):
            panels[t]=[(n,i,x,y)]
    return panels


def ink(folder,key,info):
    from PIL import Image
    for frame,items in screens().items():
        t=u.at(key,frame)
        want={(x+a,y+16*j+b)for n,i,x,y in items for j,row in enumerate(info['pages'][n][i])
              for a,b in prev.latin.compose(g.align(n,row),g.f.batch.FONT)[0]}
        with Image.open(folder/f't{t}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            got={(i%256,i//256)for i,c in enumerate(im.convert('RGB').getdata())if c==(255,255,255)}
        check(got==want,f'Ink {folder} {t}: {sorted(want^got)[:4]}')


def background(root,key,t):
    from PIL import Image
    data=[]
    for side in ('base','trial'):
        with Image.open(root/key/side/f't{t}.png')as im:
            data.append(list(im.convert('RGB').getdata()))
    # The two wall flames can have different animation phases.
    check(all((112<=i%256<128 and 48<=i//256<64)or(224<=i%256<240 and 56<=i//256<72)
              for i,(x,y)in enumerate(zip(*data))if x!=y),'Changed map or characters at '+str(t))


def conditions(key,folder,rows,english,info):
    last=rows[-1]
    def step(frame):
        return rows[u.at(key,frame)-int(rows[0][0])]
    def ram(t):
        return (folder/f'w{t}.bin').read_bytes()
    if key=='walk':
        check(step(138437)[2]=='003'and step(139633)[1]=='54D'and last[1]=='552','Changed approach')
        return
    early=ram(141660)
    depth=int(key=='nested')
    start=bytearray((folder.parent.parent/'walk'/folder.name/'w139572.bin').read_bytes())
    for a,(old,new)in u.s.flags('remain').items():
        check(start[a]==old,'Changed door')
        start[a]=new
    check(r.sha(start)==rows[0][13]and early[0xf4c4:0xf4c6]==bytes([1,74])and early[0xf489]==3,
          'Wrong quest setup')
    check(step(141740)[1]==('568'if depth else'55F')and step(141741)[1]=='560'and
          step(141741)[8]==str(depth)and step(144853)[1]==('56A'if key=='items'else'560')and
          step(144854)[1]=='561'and step(144854)[8]==str(1+depth),'Changed caller chain')
    for t,count in BEATS:
        if english and t==143530:
            t+=4
        pc=step(t)[5]
        check([int(x[0])for x in rows if x[5]==pc]==list(range(u.at(key,t),u.at(key,t)+count)),
              'Changed automatic timing at '+str(t))
    if english:
        cursors={int(x[5],16)for x in rows}
        check(cursors.issuperset(info['marks']),'Unseen glyphs')
        check(len(STARTS)==len(info['pauses'])and all(int(step(t)[5],16)==pc and int(step(t-1)[5],16)!=pc
               for t,(_,pc)in zip(STARTS,info['pauses'])),'Changed wait')
    end=147926 if key=='same'and english else 147919
    check(step(end)[5]==('FB7FAD'if key=='items'else'4D6691'if english else'FB7B4C')and
          step(end)[8]==str(depth),'Wrong return address')
    if key=='items':
        check(step(147920)[1:6]==['572','301','120','112','FB80C7']and last[1]=='B3A'and last[5]=='FB7FB2',
              'Missing dream item follow-up')
    elif key=='nested':
        check(step(147920)[5]=='FB7E2D'and last[5]=='FB7E41','Wrong outer return')
    else:
        check(last[5]==('4D6694'if english else'FB7B4F'),'Wrong final cursor')
    w=ram(int(last[0]))
    back=149059 if key=='items'else 148306
    check(step(back-1)[7]=='1'and step(back)[7]==last[7]=='0'and last[8]=='0'and
          last[2:5]==['301','120','112']and last[9]=='177'and last[11]=='2620'and
          w[0xf319]==1 and w[0xf489]==0 and w[0xf4c4:0xf4c6]==bytes([3,78 if key in ('items','nested')else 77]),
          'Changed final state '+key)


def same(root,before,after):
    # Only the flags at the end of the script can differ with the unshifted final page.
    for t in u.FLAGS:
        a,b=[(root/'same'/s/f'w{t}.bin').read_bytes()[0xf000:0xf500]for s in ('base','trial')]
        i=t-u.s.DOOR
        check(r.sha(a)==before[i][12]and r.sha(b)==after[i][12]and
              a[0x4c4:0x4c6]==bytes([3,74 if t==147919 else 77])and
              b[0x4c4:0x4c6]==bytes([3 if t==147926 else 1,74])and
              a[:0x4c4]+a[0x4c6:]==b[:0x4c4]+b[0x4c6:],'Unexpected flag difference')
    a,b=u.FLAGS.start-u.s.DOOR,u.FLAGS.stop-u.s.DOOR
    check(all(x[:5]==y[:5]and x[7]==y[7]=='1'and x[9:12]==y[9:12]
              for x,y in zip(before[a:b],after[a:b])),'Changed final hold')
    prev.wc.gameplay(before[:a]+before[b:],after[:a]+after[b:])


def verify(root=ROOT,*,control=None,image=None,reference=None):
    parent=j.read()
    info=g.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=g.build(parent)
        check(r.sha(image)==u.SHA,'Wrong watch trial')
    check(all(image[a:a+len(raw)]==raw and control[a:a+len(raw)]==parent[a:a+len(raw)]
              for a,raw in info['edits']),'Wrong watch layer')
    ticks=panels=0
    for key in u.ALL:
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,shots=u.inputs(key,en)
            rows=prev.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            conditions(key,folder,rows,en,info)
            if reference:
                prior=reference/key/side
                check((folder/'field.tsv').read_bytes()==(prior/'field.tsv').read_bytes(),'Changed recording')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(prior/shot.name).read_bytes(),'Changed capture')
            pair.append(rows)
        before,after=pair
        ticks+=len(after)
        if key=='walk':
            check(before==after,'Different power-on route')
            if root==ROOT:
                check(r.sha((folder/'field.tsv').read_bytes())==prev.PREFIX,'Changed walk')
            continue
        begin=(141740 if key=='nested'else 141741)-u.s.DOOR
        check(before[:begin]==after[:begin],'Changed preceding script')
        if key=='same':
            same(root,before,after)
        else:
            prev.wc.gameplay(before,after)
            check(all(a[1]==b[1]and a[8]==b[8]for a,b in zip(before,after)),'Different events or stack')
        ink(folder,key,info)
        panels+=len(screens())
        for frame in (141660,u.at(key,145475),len(tape)):
            background(root,key,frame)
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(info['marks']))


def probes(root=ROOT):
    parent=j.read()
    info=g.event(parent)
    cart=g.build(parent)
    marks=j.s.v.prev.verify_markers(cart,[*j.fields(),info])
    check(r.sha(cart)==u.SHA and(root/'selector/sha256.txt').read_text()==u.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(j.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    prev.lotan_check.selector(lines)
    return dict(selectors=len(lines),cursors=prev.qc.probes(root/'bank',u.SHA,marks,kitchen=True),marks=len(marks))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Staying with Muse</title><style>{STYLE}</style><main>
<small>PIDONA / OLD TOWN / Snes9x</small><h1>Staying with Muse</h1>
<p>The two cartridges share the same controller route from power-on to the house. Each image opens at its original 256 × 224 resolution.</p>''']
    def show(key,*panels):
        out.append('<section>')
        for side,t,label in panels:
            out.append(pic(root,root/key/side/f't{t}.png',f'{label} · {t:,}'))
        out.append('</section>')
    def compare(t,title,*,key='remain',original='Before',trial='After'):
        out.append(f'<p>{title}</p>')
        show(key,('base',t,original),('trial',t,trial))
    show('walk',('trial',139185,'Approach from Old Town'),('trial',139572,'Outside the house'))
    out.append('''<h2>Choosing to stay · assisted</h2>
<p>Three quest values change at the door to make the later visit available. Thomas then walks up to the bed and selects the first answer. No changes are made to the party or inventory.</p>''')
    compare(141660,'The original menu and answer stay in place.')
    out.append('<h2>560 · The warning</h2><p>67270 uses two additional A presses to fit the full Steam text. Both versions finish the warning with the same button press.</p>')
    for i,(a,b)in enumerate(((142010,142280),(142575,142880))):
        show('remain',('base',b,f'Original {i+1}/2'),('trial',a,f'English {2*i+1}/4'))
        show('remain',('trial',b,f'English {2*i+2}/4'))
    out.append('''<h2>Children at the bedside</h2>
<p>The original pauses and fades run automatically after the second picture pair. The reaction in 67315 begins its 100-frame hold four frames later. The next hold starts at the same time. The sobs keep their own third line.</p>''')
    for t,label in [(143310,'67302 · Calling Charl'),(143450,'67304 · The news'),(143590,'67312 and 67315 · Disbelief'),
                    (143690,'67322 · First sob'),(143760,'67324 · Interrupted reply'),(143910,'67327 · Third row'),
                    (144920,'67363 · Centered farewell during the transition to 561')]:
        compare(t,label)
    out.append('''<h2>561 · Muse wakes</h2>
<p>67393 is a pause on the previous speech. The earlier English line 67402 stays exactly as it was.</p>''')
    for t,label in [(145090,'67381 and 67393 · An announcement'),(145475,'67402 · Mitch'),(145875,'67411 · Reassurance'),
                    (146275,'67418 · Gratitude'),(146675,'67425 · The serum')]:
        compare(t,label)
    show('remain',('trial',146875,'67425 · Additional page'),('trial',147075,'67425 · The earring'))
    show('remain',('base',147075,'67425 · Original second pause'),('base',147475,'67441 · Original answer'))
    show('remain',('trial',147221,'67441 · First page'),('trial',147347,'67441 · Second page'))
    show('remain',('trial',147475,'67441 · Last page'))
    compare(147875,'67450 · Maximus')
    compare(148275,'67450 · The last question waits for A.')
    compare(148960,'Control returns at 148,306 on both cartridges. The only visible difference here is the animation of the two torches.')
    out.append('''<h2>Alternative callers · assisted</h2>
<p>These two checks point the running script at the original call instructions. They test the nested return and dream cleanup with Thomas’s existing inventory. They do not establish a route through the dream.</p>''')
    compare(148960,'568 → 560 → 561 · Returning through two script levels',key='nested')
    compare(149600,'56A → 561 → 572 · After the original item check',key='items')
    return ''.join(out)+'</main></html>'
