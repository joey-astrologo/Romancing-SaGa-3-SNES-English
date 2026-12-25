"""Myules solo menu, speaker branches and a second visit with Souffle."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import parsley_pub as p, myules_third as third
from .remaster import check

r,pub=p.r,p.pub
CONTROL=p.gate.parent.FINAL/'town/pub'
ROOT=p.ROOT/'paired'
ROLES=tuple(str(n)for n in range(8))
PULSES=(*range(20105,20111),*range(20125,20131))
FRAMES={19776:'chase',21950:'two',22400:'door',22690:'pub',22885:'choice',22970:'member',
        23160:'together',23236:'refusal',23400:'end'}
STEPS=((21960,72,4),(22040,80,7),(22130,87,4),(22230,160,6),(22400,35,4),
       (22540,170,4),(22720,15,7),(22738,4,4),(22750,3,8),(22830,3,5),
       (22890,3,8),(23010,3,8))


def together(frame,old):
    if frame<=21950:
        return third.keys(frame,old)
    return next((key for t,n,key in STEPS if t<=frame-1<t+n),None)


def worker(digest,mode,checkpoint='',pulse=''):
    lib=p.a.library()
    run=p.a.CORE.run
    assisted=mode in ROLES
    check(assisted or mode=='two','Unexpected pub recording')
    offset=pub.ENTRY if assisted else 0
    def observe(*args,**kwargs):
        base=p.a.CORE.button
        def step(frame,hero):
            if frame==1 and assisted:
                data=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(data,len(data)),'Bad pub checkpoint')
            tick=frame+offset-1
            w=lib.retro_get_memory_data(2)
            if assisted and tick in (20070,20280):
                role=ctypes.string_at(w+0xf4be,1)[0]
                old,new=(6,int(mode))if tick==20070 else (int(mode),6)
                check(role&15==old,'Different party speaker')
                ctypes.memmove(w+0xf4be,bytes([(role&240)|new]),1)
            if tick in ((20070,20280)if assisted else (21950,22885,23010,23236,23399)):
                Path(f'w{tick}.bin').write_bytes(ctypes.string_at(w+0xf000,0x500))
            return base(frame+offset,hero)
        with patch.object(p.a.CORE,'button',step):
            run(*args,**kwargs)
    shots={n-offset:v for n,v in pub.shots('cancel').items()}if assisted else FRAMES
    def keys(t,old):
        if pulse and t>=20100:
            return p.a.CORE.A if t==int(pulse) else None
        return pub.buttons(t,'cancel',old)if assisted else together(t,old)
    with patch.object(p.a.CORE,'run',observe),patch.object(pub.p,'keys',keys),patch.object(pub.p,'KATARINA',shots):
        pub.p.cold(digest)


def capture(folder,image,mode):
    if mode=='two':
        pub.h._capture(folder/mode,image,r.sha(image),mode,module='tools.parsley_pub_check')
    elif mode in ROLES:
        state=folder/'cold/entry.bin'
        pub.h._capture(folder/mode,image,r.sha(image),mode,str(state.resolve()),module='tools.parsley_pub_check')
    else:
        pub.capture(folder/mode,image,mode,None if mode=='cold' else folder/'cold/entry.bin')


def record(folder,base,trial,*,workers=2):
    from concurrent.futures import ThreadPoolExecutor
    check(p.build(base)==trial,'Different Myules trial')
    def job(direction):
        side,image=direction
        for mode in ('cold','two','cancel','other',*ROLES):
            capture(folder/side,image,mode)
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(job,(('control',base),('trial',trial))))
    pub.p.probes(folder,trial)


def record_edges(folder,base,trial):
    """Optional assisted single-button probes on the longest banter branch."""
    from concurrent.futures import ThreadPoolExecutor
    check(p.build(base)==trial,'Different pub comparison')
    def job(pair):
        path,image=pair
        for tick in PULSES:
            pub.h._capture(path/'edges'/str(tick),image,r.sha(image),'4',
                           str((path/'cold/entry.bin').resolve()),str(tick),module='tools.parsley_pub_check')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(job,((folder/'control',base),(folder/'trial',trial))))


def verify_edges(folder,base,trial):
    check(p.build(base)==trial,'Different pub comparison')
    outcome={}
    for tick in PULSES:
        samples=[]
        for side,image,ready in (('control',base,20107),('trial',trial,20127)):
            root=folder/side
            path=root/'edges'/str(tick)
            previous=read(root/'4',r.sha(image),'4')
            rows=[l.split()for l in (path/'field.tsv').read_text().splitlines()]
            check((path/'sha256.txt').read_text()==r.sha(image)and len(rows)==len(previous)and
                  rows[:20100-pub.ENTRY]==previous[:20100-pub.ENTRY]and
                  all(len(v)==15 and int(v[0])==t and v[-1]==('8'if t+1==tick else 'None')
                      for t,v in enumerate(rows[20100-pub.ENTRY:],20100)),'Different single-button test')
            stop=tick+9 if tick>=ready+2 else 20390
            check(all(v[1]=='B34' and int(v[7])==int(int(v[0])<stop) for v in rows[ready-pub.ENTRY:]),
                  'Different dismissal after single A')
            if stop==20390:
                check((path/'alternate.png').read_bytes()==(root/'4/alternate.png').read_bytes(),
                      'Early pulse damaged dialogue')
            samples.append(rows)
        check(all(u[2:5]==v[2:5]and u[9:12]==v[9:12]and u[13:]==v[13:] for u,v in zip(*samples)),
              'Changed gameplay during pulse')
        outcome[tick]=[rows[-1][7]=='0' for rows in samples]
    return outcome


def read(folder,digest,mode):
    if mode not in ('two','cold'):
        return pub.read(folder,digest,'cancel' if mode in ROLES else mode)
    shots=FRAMES if mode=='two' else pub.SHOTS
    core=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text()==digest and core['core']=='Snes9x' and
          core['route']=='field-katarina' and core['frames']==max(shots) and
          core['captures']=={str(n):v for n,v in shots.items()},'Different Myules movie')
    rows=[line.split()for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==max(shots) and all(len(x)==15 and int(x[0])==t for t,x in enumerate(rows)),
          'Incomplete pub recording')
    if mode=='two':
        check(all(x[-1]==str(together(int(x[0])+1,p.a.CORE.button)) for x in rows[18940:]),
              'Changed Tatyana controls')
    return rows


def ink(folder,key,role=None):
    from PIL import Image
    from . import latin
    def text(lines,x,y):
        return {(x+i,y+16*j+v)for j,line in enumerate(lines)for i,v in latin.compose(line,p.a.batch.FONT)[0]}
    expected=text((p.SOLO,),64,111)if role is None else (
        text((p.REPLY,),56,15)|text(p.BANTER[p.PARTS[role]],64,135))
    with Image.open(folder/(key+'.png'))as im:
        check(im.size==(256,224)and im.format=='PNG','Wrong screenshot')
        actual={(i%256,i//256)for i,v in enumerate(im.convert('RGB').getdata())if v==(255,255,255)}
    check(actual==expected,'Wrong pub text '+str(folder/key))
    return len(actual)


def routing(folder,digest,info,reference):
    for key in ('selector','markers53'):
        check((folder/key/'sha256.txt').read_text().strip()==digest,'Wrong probe cartridge')
    slots=(reference/'selector/lookups.tsv').read_text().splitlines()
    check(len(slots)==3072,'Incomplete original table')
    for n,(lo,hi)in info['events'].items():
        check(slots[n].startswith(f'{n:03X}\tFC\t'),'Wrong pub selector')
        slots[n]=f'{n:03X}\t53\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check((folder/'selector/lookups.tsv').read_text().splitlines()==slots,'Unexpected event transfer')
    data=bytearray((reference/'markers53/routes.bin').read_bytes())
    for pos in info['marks']:
        idx=pos-0x530000+1
        check(data[idx]==48,'Overlapping pub marker')
        data[idx]=49
    check(len(data)==229379 and (folder/'markers53/routes.bin').read_bytes()==data,'Changed dispatch')
    return len(data)


def party(before,after,rows):
    for t in (21950,22885,23010,23236,23399):
        name=f'w{t}.bin'
        data=(after/name).read_bytes()
        check(data==(before/name).read_bytes() and len(data)==1280 and data[0x80:0x82]==b'\x25\x12' and
              data[0x319:0x31c]==bytes.fromhex('02 34 08'),'Changed ally or funds')
    transitions=[(t,x[1])for t,x in enumerate(rows)if t>=22899 and rows[t-1][1]!=x[1]]
    check(transitions==[(22899,'4CF'),(22900,'B30'),(22908,'B2D'),(22909,'B2E'),(23206,'B31'),
                        (23212,'4D0'),(23217,'B32')] and rows[22900][5]=='535498' and
          rows[22904][5]=='FB490E' and rows[22970][5]=='FCC605' and rows[23236][5]=='FB496D' and
          rows[23325][7]=='1' and rows[23326][7]=='0','Changed Tatyana refusal')


def chat(rows,mode,role,translated):
    cold=mode=='cold'
    tick=20960 if cold else 20080
    offset=0 if cold else pub.ENTRY
    def at(t):
        return rows[t-offset]
    check(at(tick)[1]=='B33' and at(tick)[5]==('535228' if translated else 'FCC705'),
          'Wrong banter branch')
    grammar=((None,)*4+(30,25,10,None))[role] if translated else 8
    heard=[int(x[0]) for x in rows[tick-offset:] if x[5]=='FCDEB0']
    check(heard==([] if grammar is None else [tick+grammar]),'Wrong grammar suffix')
    reply=((30,)*4+(39,34,19,22))[role] if translated else (21 if role==7 else 18)
    ready=tick+reply+(8 if translated else 9)
    check(at(tick+reply-5)[5]=='5365E8' and at(tick+reply)[1]=='B34' and
          at(tick+reply)[5]==('535158' if translated else 'FCC710')and
          at(ready-1)[8]=='1','Wrong pub return')
    release=21159 if cold else 20324
    check(all(x[1]=='B34'and x[5]==('5365F2'if translated else'FC65F2')and x[8]=='0'and
              int(x[7])==(int(x[0])<release) for x in rows[ready-offset:]),'Wrong banter wait')
    return ready


def verify(folder,base,trial,*,reference=p.gate.ROOT/'local'):
    info=p.event(base)
    check(p.build(base)==trial,'Wrong pub image')
    digest=r.sha(trial)
    result=dict(sha256=digest,parent=r.sha(base),marks=len(info['marks']),
                dispatch=routing(folder,digest,info,reference),cases={})
    observed=set()
    for mode in ('cold','two','cancel','other',*ROLES):
        a,b=(folder/side/mode for side in ('control','trial'))
        left,right=read(a,r.sha(base),mode),read(b,digest,mode)
        shots=FRAMES if mode=='two'else pub.shots('cancel'if mode in ROLES else mode)
        check(all(u[2:5]==v[2:5] and u[7]==v[7] and u[9:12]==v[9:12] and u[13:]==v[13:]
                  for u,v in zip(left,right)),'Different position, RNG, party, buttons or activity '+mode)
        changed={name for name in shots.values()if (a/(name+'.png')).read_bytes()!=(b/(name+'.png')).read_bytes()}
        keys=[int(x[5],16) for x in right if int(x[5],16)in info['marks']]
        observed.update(keys)
        report=dict(frames=len(left),photos=len(shots),changed=sorted(changed))
        result['cases'][mode]=report
        if mode=='cold':
            check((a/'field.tsv').read_bytes()==(CONTROL/'cold/field.tsv').read_bytes()and
                  (a/'entry.bin').read_bytes()==(b/'entry.bin').read_bytes(),'Changed power-on route')
            start=left[pub.ENTRY]
            prefix=left[:18940]
            check(left[:20559]==right[:20559] and changed=={'alone','business'},'Wrong first visit')
            for rows,entry,pc in ((left,'FCC69E','FCC6B7'),(right,'535498','5354CF')):
                check(rows[20559][5]==entry and rows[20573][5]!=pc and
                      all(x[5]==pc and x[1]=='B30'and int(x[7])==(int(x[0])<20720)
                          for x in rows[20574:20801])and rows[20801][1]=='4CD','Wrong solo wait')
            report['solo']=ink(b,'alone')
        elif mode=='two':
            check(left[:18940]==prefix and left[:22900]==right[:22900]and not changed and not keys and
                  all(u[:5]==v[:5]and u[7:12]==v[7:12]and (22900<=t<22904 or u[5:7]==v[5:7])
                      for t,(u,v)in enumerate(zip(left,right))),'Different Tatyana route')
            party(a,b,right)
            continue
        else:
            check(left[0]==right[0]==start,'Wrong pub checkpoint')
            if mode=='other':
                check(left==right and left[20114-pub.ENTRY][1]=='8B9' and not changed and not keys,
                      'Different generic clue')
                continue
            check(left[:20080-pub.ENTRY]==right[:20080-pub.ENTRY]and changed=={'alternate'},
                  'Expected only banter to change')
        role=int(mode) if mode in ROLES else 6
        if mode in ROLES:
            for tick,expected in ((20070,role),(20280,6)):
                name=f'w{tick}.bin'
                data=(a/name).read_bytes()
                check(data==(b/name).read_bytes() and data[0x4be]&15==expected,'Wrong speaker')
        report['ready']=[chat(rows,mode,role,j) for j,rows in enumerate((left,right))]
        report['pixels']=ink(b,'business' if mode=='cold' else 'alternate',role)
        lo=info['starts'][p.PARTS[role]]
        hi=min(k for k in (*info['starts'].values(),info['events'][0xb33][1]) if k>lo)
        expected=[k for k in info['marks']if mode=='cold' and k>=p.SLOTS[0xb30]]
        expected.extend(k for k in info['marks']if lo<=k<hi)
        expected.extend(k for k in info['marks']if k<p.SLOTS[0xb33])
        check(keys==expected,'Different text path '+mode)
    check(observed==set(info['marks']),'Missed a pub block')
    return result


def gallery(folder=ROOT):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shared pub conversations · Myules</title><style>{STYLE}</style><main>
<small>MYULES / PRIVATE STUDY · B30 + B33 + B34</small><h1>At the counter</h1>
<p>Katarina can ask to part with someone, even when she’s the only person in
her party. She can also chat with the bartender. These paired Snes9x captures
show what happens on both choices. Click any frame to open it at native size.</p>
<nav><a href="#first">Traveling alone</a><a href="#roles">Other speakers</a>
<a href="#two">With Tatyana</a></nav>
<h2 id="first">Traveling alone</h2>
<p>Both runs start at power-on with the same buttons. The text finishes drawing
on the original frames, and the same A presses close the windows.</p>''']
    def pair(mode,key,title):
        html.append('<h3>'+title+'</h3><section>')
        for side,label in (('control','Before'),('trial','After')):
            prefix='Controller' if mode in ('cold','two')else'Assisted'
            html.append(pic(folder,folder/side/mode/(key+'.png'),prefix+' · '+label))
        html.append('</section>')
    pair('cold','alone','Part with ally · Steam 16101')
    pair('cold','business','Banter · Steam 16152 and 16172')
    html.append('''<h2 id="roles">What the other protagonists say</h2>
<p>The scene branches on the protagonist ID. To check all eight values in the
same setting, these recordings change just that flag on a checkpoint from the
first visit. Katarina’s sprite stays on screen. Four characters share the first
line. Sarah’s question takes the longest to draw, an extra 20 frames. The
bartender gives the same reply to everyone.</p>''')
    for mode,label in (('0','Julian, Thomas, Mikhail and Khalid'),('4','Sarah'),('5','Ellen'),('7','Monika')):
        pair(mode,'alternate',label)
    html.append('''<h2 id="two">Returning with Tatyana</h2>
<p>A second pair of controller runs recruits Tatyana before visiting the pub.
The solo response correctly stays out of the way. The member menu and refusal
remain in Japanese in this study. All nine captures match, and both characters
leave the dialogue together with 2,100 aurums.</p>''')
    pair('two','member','Choosing Souffle')
    pair('two','refusal','Tatyana refuses to leave')
    pair('two','end','Back at the counter')
    html.append('</main></html>')
    (folder/'index.html').write_text(''.join(html))


if __name__=='__main__':
    worker(*sys.argv[1:])
