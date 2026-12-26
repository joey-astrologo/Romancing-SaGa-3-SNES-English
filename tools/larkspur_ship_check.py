"""Verify the deck, both attendants, two Julian talks and the cargo scene."""
from itertools import groupby
from . import larkspur_ship_run as u,anemone_check as field,larkspur_ship_timing as timing
from .remaster import check

s,r=u.s,u.r
START={'crew':165391,'guard':165330,'cabin':163312,'stairs':163623,'hold':163558,'repeat':163558}
VISITS={'crew':[('4B2',165391,165570)],'guard':[('4B6',165330,165509)],'cabin':[('4B7',163312,163491)],
        'stairs':[('4B8',163623,163706)],'repeat':[('4B5',163558,164215),('4B5',164278,164935)],
        'hold':[('4B5',163558,164215),('4B8',164543,164549),('4BA',164549,166518)]}
PANELS={165514:[(16,39,48138,0)],163435:[(96,103,48240,0)],165453:[(16,103,48232,0)],
        163875:[(16,63,48205,0)],164082:[(48,79,48219,0),(96,79,48222,0)],164135:[(48,79,48224,0)],
        164537:[(16,71,48205,0)],164804:[(48,79,48219,0),(96,79,48222,0)],
        165081:[(16,71,48329,0)],165316:[(16,71,48329,1)],165587:[(16,87,48354,0)],
        165725:[(32,111,48365,0)],166441:[(96,135,48271,0)]}


def visit(folder,key,digest,*,english=True,aligned=False):
    tape,shots=u.plan(key,aligned=aligned)
    rows=field.kc.read(folder,digest,tape,shots,u.START)
    check(rows[0][13]==u.RAM and r.sha((folder/f'w{u.START}.bin').read_bytes())==u.RAM,'Changed starting state')
    expected=[]if key=='cabin'else [('4B9',163255,163403)]
    live=[(who,int(g[0][0]),int(g[-1][0])+1)for (who,active),v in groupby(rows,key=lambda x:(x[1],x[7]))
          if active=='1'and (g:=list(v))]
    check(live==expected+VISITS[key],'Different route '+key)
    for t in shots:
        if t in PANELS and english:
            field.ink(folder,t,[(x,y,s.TEXT[n].split('/')[j].split('|'))for x,y,n,j in PANELS[t]])
    return rows


def joined(folder,cart,digest,*,reference=s.FINAL):
    check(r.sha(cart)==digest,'Wrong cumulative cartridge')
    s.p.check_reader(cart)
    for addr,data in s.event(s.parent.read())['edits']:
        check(cart[addr:addr+len(data)]==data,'Changed ship scripts')
    total=shots=0
    for k in u.ROUTES:
        prior=reference/'trial'/k
        replay=folder/k
        a=visit(prior,k,s.SHA)
        b=visit(replay,k,digest)
        check(a==b,'Different joined route '+k)
        total+=len(b)
        for photo in prior.glob('t*.png'):
            check(photo.read_bytes()==(replay/photo.name).read_bytes(),'Different ship screen')
            shots+=1
    return dict(visits=len(u.ROUTES),frames=total,screens=shots)


def routing(root,info):
    from . import larkspur_pool_check as probe,lotan_check
    before=s.parent.FINAL/'pool'
    table=(before/'cpu/routes.bin').read_bytes()
    check(r.sha(table)=='4348f2ee8919044e1dcab8cd7777a93b744d4f7ca237a7e5e619a981ad3c2352'and
          (before/'cpu/sha256.txt').read_text()==s.parent.SHA,'Different Purslane markers')
    marks=[s.p.FIRST+i for i,bit in enumerate(table[-65536:])if bit==49]
    check(len(marks)==804 and not set(marks).intersection(info['marks']),'Changed previous marks')
    cart=s.build(s.parent.read())
    check(r.sha(cart)==s.SHA,'Wrong voyage trial')
    marks+=info['marks']
    s.p.validate(cart,marks)
    d=root/'routing'
    reference,old=probe.trace(before/'cpu',s.parent.SHA)
    actual,new=probe.trace(d/'cpu',s.SHA)
    expected=bytearray(reference)
    additions=set(info['marks'])
    for i,(bank,offset,depth)in enumerate(probe.CASES):
        if bank==0x73 and depth<16 and s.p.FIRST+offset in additions:
            expected[i]=49
    for pc in additions:
        expected[len(expected)-65536+pc-s.p.FIRST]=49
    check(actual==expected,'Changes outside the new marks')
    check(all(x-y in (0,40,-40)for i,(x,y)in enumerate(zip(new,old))if actual[i]==reference[i]),
          'Timing changed outside voyage')
    result=dict(probes=len(actual),hits=len(marks),legacy=reference[-131072:-65536].count(b'1'))
    expected=(before/'selector/lookups.tsv').read_text().splitlines()
    for n,(a,z)in info['events'].items():
        expected[n]=f'{n:03X}\t73\t{a&65535:04X}\t{z&65535:04X}\t1'
    check((d/'selector/sha256.txt').read_text()==s.SHA and
          (d/'selector/lookups.tsv').read_text().splitlines()==expected,'Changed script selector')
    lotan_check.selector(expected)
    return dict(result,selectors=len(expected))


HOLD={'trial':'a40f2f4fd96320ef6b210c142fdae2d8ea4cdca8f78008c99ee4e45f84f55b93',
      'control':'4a0ce17edd9d6c4937e76aecaf79a083170374f783e9618d7cbc0e41b7300e53',
      'align':'07ae8ba43d8d7249843e3a8ba4175e921c3284471fa8c54f140fb31d627f9744'}


def lamps(root,t):
    from PIL import Image
    photos=[(root/tag/'hold'/f't{t}.png').read_bytes()for tag in HOLD]
    check(photos[1]==photos[2]and r.sha(photos[0])=='aed809252381b50fe16564f2bec6777c7dc2409a2a1c84d635be3d12e4862c51'and
          r.sha(photos[1])=='4d9936b8d15e34af5bbc2ec447e449d941936b3f5899c001746b3717816423b8','Changed cabin phase')
    with Image.open(root/'trial/hold'/f't{t}.png')as a,Image.open(root/'control/hold'/f't{t}.png')as b:
        diff={(i%256,i//256)for i,(x,y)in enumerate(zip(a.getdata(),b.getdata()))if x!=y}
        check(len(diff)==50 and all((204<=x<=210 and 35<=y<=40)or(92<=x<=98 and 59<=y<=64)
                                   for x,y in diff),'Non-lamp output changed')


def hold(root,a,b):
    c=visit(root/'align/hold','hold',s.SHA,aligned=True)
    for side,sha in HOLD.items():
        check(r.sha((root/side/'hold/field.tsv').read_bytes())==sha,'Different voyage phase')
    check([int(z[0])for x,z in zip(a,c)if x[14]!=z[14]]==[165357,165358,165359,165369,165370,165371],
          'Changed second advance')
    for i,(x,y,z)in enumerate(zip(a,b,c)):
        t=int(x[0])
        check(x[:5]+x[7:8]+x[9:10]+x[11:12]==z[:5]+z[7:8]+z[9:10]+z[11:12],'Different aligned route')
        before=a[i-12]if 166026<=t<166310 else x
        check(y[2:5]==before[2:5],'Unexpected map timing')
        if x[12]!=y[12]:
            check(166026<=t<166360,'Persistent change after hold')
        if x[12]!=z[12]:
            check(166310<=t<166348 and
                  int(x[10])%0x1000000==int(z[10])%0x1000000,'Unexpected aligned clock')
    for t in [164215,164276,166365,len(b)+u.START-1]:
        buffers=[]
        for tag,rows in [('control',a),('trial',b),('align',c)]:
            m=(root/tag/'hold'/f'w{t}.bin').read_bytes()
            check(r.sha(m)==rows[t-u.START][13],'Different hold memory')
            buffers.append(m)
        x,y,z=buffers
        check(x[0xef00:0xfb00]==y[0xef00:0xfb00]==z[0xef00:0xfb00],'Changed party after dialogue')
        check(x[0xd9aa:0xe3aa]==z[0xd9aa:0xe3aa] and x[0xd9e0:0xe3aa]==y[0xd9e0:0xe3aa],
              'Actor position or movement changed')
    lamps(root,len(b)+u.START)


def verify(root=s.FINAL):
    info=s.event(s.parent.read())
    result=routing(root,info)
    seen=set()
    total=screens=0
    for key in u.ROUTES:
        old,new=root/'control'/key,root/'trial'/key
        a=visit(old,key,s.parent.SHA,english=False)
        b=visit(new,key,s.SHA)
        if key=='hold':
            hold(root,a,b)
        for x,y in zip(a,b):
            t=int(x[0])
            check(x[:2]+x[7:8]+x[9:10]+x[11:12]+x[14:]==y[:2]+y[7:8]+y[9:10]+y[11:12]+y[14:],
                  'Changed input, event, control, random cursor or cash')
            if key!='hold':
                check(x[2:5]+x[10:13]==y[2:5]+y[10:13],'Changed party, time or route')
            if t<START[key]:
                check(x==y,'Changed approach')
                continue
            if x[8]!=y[8]:
                check(0x7ed56d<=int(x[5],16)<=0x7ed572 or key=='hold'and 166026<=t<166038,
                      'Unexpected lookup or stack')
            pc=int(y[5],16)
            check(any(lo<=pc<=hi and int(y[6],16)==hi%65536 for lo,hi in info['events'].values()),
                  'Wrong continuation')
            seen.add(pc)
        total+=len(a)
        for t in [*u.plan(key)[1],len(a)+u.START]:
            if t in PANELS:
                screens+=1
            if (t not in PANELS and key!='hold')or t==164135:
                check((old/f't{t}.png').read_bytes()==(new/f't{t}.png').read_bytes(),'Changed field image')
    check(set(info['marks'])<=seen,'Untested voyage text')
    return dict(result,frames=total,panels=screens,visits=len(u.ROUTES),durations=timing.verify(root))


def gallery(root=s.FINAL):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Monika sails for Zweig</title><style>{STYLE}</style><main>
<small>MONIKA · THE VOYAGE · Snes9x</small><h1>Monika sails for Zweig</h1>
<p>Six scenes add nine Steam records. Compare the Purslane control on the left to the English trial on the right.
Each picture links to the full capture.</p><aside>The earlier cave test moves a flame and sets Monika’s role.
From there, the controller returns to Loanne, visits Mikhail twice and accepts the proposal.
The ship recordings share that arrival state.</aside>''']
    def pair(k,t,caption=''):
        html.append('<p>'+caption+'</p><section>')
        for side,title in [('control','Purslane'),('trial','English trial')]:
            html.append(pic(root,root/side/k/f't{t}.png',f'{title} · {t:,}'))
        html.append('</section>')
    html.append('<h2>Passengers and crew</h2>')
    pair('crew',165514,'4B2 · Steam 48138 · The sailor names Zweig, place 14 in hexadecimal.')
    pair('guard',165453,'4B6 · Steam 48232 · The guard calls Monika “Milady.”')
    pair('cabin',163435,'4B7 · Steam 48240 · The Japanese attendant compliments Monika. Steam praises the sea instead. Retain this for editorial review.')
    html.append('<h2>Julian’s report</h2><p>The two Steam sentences fit on one screen with the original advance. A second tap 61 ticks after control returns reaches Julian again in both versions.</p>')
    pair('hold',163875,'4B5 · Steam 48205')
    pair('hold',164082,'Steam 48219 + 48222 · The hesitation keeps its timed break.')
    pair('hold',164135,'Steam 48224 · Existing English, unchanged. Fully visible for 37 refreshes, about 0.62 seconds.')
    html.append('<details><summary>Second conversation and early return</summary>')
    pair('repeat',164537,'The next exchange opens one row lower.')
    pair('stairs',163879,'Returning upstairs before speaking to Julian leaves the cargo scene inactive.')
    html.append('</details><h2>In the hold</h2>')
    pair('hold',165081,'4BA · Steam 48329 · First advance')
    pair('hold',165316,'Steam 48329 · Second advance')
    pair('hold',165587,'Steam 48354 · Both versions leave the complete line visible for 135 refreshes, about 2.25 seconds. The English text takes twelve more frames to draw. Review this pace before release.')
    pair('hold',165725,'Steam 48365 · Existing English, held for 71 refreshes.')
    pair('hold',166441,'Return to 4B8 · Steam 48271')
    html.append('<h2>Back in the cabin</h2><p>Same input, same control return at 166,518. Two lamps are at different points in their animation. The extra recording advances the cargo report twelve ticks earlier and matches the first image exactly.</p><section>')
    for key,title in [('control','Purslane'),('trial','Same inputs'),('align','Earlier cargo advance')]:
        html.append(pic(root,root/key/'hold/t166735.png',title+' · 166,735'))
    html.append('</section><details><summary>Approach through the palace, still partly in Japanese</summary><section>')
    for t,title in [(153968,'After the audience'),(155295,'Brother’s room'),(157694,'Proposal'),(162444,'Aboard')]:
        html.append(pic(root,root/f'approach/t{t}.png',title+f' · {t:,}'))
    return ''.join(html)+'</section></details></main></html>'
