"""Live-name and refusal tests in Myules. The ordinary use case starts at power-on."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import rosemary_pub_party as d, parsley_pub_check as c
from .remaster import check

r,a=d.r,d.a
ROOT=d.ROOT/'paired'
REFERENCE=r.WORK/'tarragon/pub'
ENTRY=22888
GROUPS={f'party{n}':tuple(range(n,min(n+5,42)))for n in range(0,42,5)}
NAMES=dict(tiny='I',short='Li',custom='Luna',same='Katarina',wide='WWWWWWWW')
SLOTS={**GROUPS,**{n:(7,)for n in NAMES},'robin':(13,),'minstrel':(17,),'remove':(1,)}
ROUTES=('natural','cancel','back',*SLOTS)
ACCEPT=('natural','robin','minstrel','remove')


def shots(mode):
    if mode=='natural':
        return c.FRAMES
    if mode in ACCEPT:
        return {22983:'member',23250:'refusal',23400:'end'}
    if mode=='cancel':
        return {22960:'member',23002:'second',23400:'end'}
    return {22983:'member',23400:'end'}


def keys(mode,t,old):
    if mode=='cancel'and 22973<=t-1<22976:
        return a.CORE.DOWN
    if mode not in (*ACCEPT,'cancel')and 23010<=t-1<23013:
        return 0
    return c.together(t,old)


def edits(mode):
    if mode not in SLOTS:
        return {}
    result={0xf319:bytes([1+len(SLOTS[mode])])}
    for j,slot in enumerate(SLOTS[mode],1):
        actor=18 if 33<=slot<=40 else slot
        result[0xf000+128*j]=bytes([slot,actor])
    if mode in NAMES:
        result[0xf300]=d.name_entry.encode(NAMES[mode]).ljust(8,b'P')
    return result


def worker(digest,mode,state=None):
    lib=a.library()
    run=a.CORE.run
    check(mode in ROUTES and bool(state)==(mode!='natural'),'Wrong Myules movie')
    offset=ENTRY if state else 0
    def observe(*args,**kwargs):
        old=a.CORE.button
        def step(frame,hero):
            t=frame+offset-1
            if frame==1 and state:
                raw=Path(state).read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),'Invalid controller checkpoint')
            if t==ENTRY and not state:
                raw=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(raw,len(raw)),'Could not retain member checkpoint')
                Path('entry.bin').write_bytes(raw.raw)
            ram=lib.retro_get_memory_data(2)
            if t==ENTRY+1:
                for pos,data in edits(mode).items():
                    ctypes.memmove(ram+pos,data,len(data))
            if t in (ENTRY,22900,23010,23250,23399):
                Path(f'w{t}.bin').write_bytes(ctypes.string_at(ram+0xf000,0x500))
            return old(frame+offset,hero)
        with patch.object(a.CORE,'button',step):
            run(*args,**kwargs)
    pictures={i-offset:v for i,v in shots(mode).items()}
    with patch.object(a.CORE,'run',observe),patch.object(c.pub.p,'keys',lambda t,old:keys(mode,t,old)),\
            patch.object(c.pub.p,'KATARINA',pictures):
        c.pub.p.cold(digest)


def capture(folder,image,mode):
    state=[]if mode=='natural'else[str((folder/'natural/entry.bin').resolve())]
    c.pub.h._capture(folder/mode,image,r.sha(image),mode,*state,module='tools.rosemary_pub_check')


def record(folder,base,trial,*,workers=2):
    check(trial==d.build(base),'Wrong candidate')
    def run(side,image):
        for mode in ROUTES:
            capture(folder/side,image,mode)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run,('control','trial'),(base,trial)))
    c.pub.p.probes(folder,trial)


def read(path,digest,mode):
    core=json.loads((path/'core.json').read_text())
    start=0 if mode=='natural' else ENTRY
    screens=shots(mode)
    rows=[line.split()for line in (path/'field.tsv').read_text().splitlines()]
    check((path/'sha256.txt').read_text().strip()==digest and core['core']=='Snes9x' and
          core['route']=='field-katarina'and core['frames']==len(rows)==max(screens)-start and
          core['captures']=={str(t-start):label for t,label in screens.items()}and
          all(len(x)==15 and int(x[0])==t and (t<ENTRY or x[-1]==str(keys(mode,t+1,a.CORE.button)))
              for t,x in enumerate(rows,start)),'Different recording '+mode)
    for tick in (ENTRY,22900,23010,23250,23399):
        data=(path/f'w{tick}.bin').read_bytes()
        check(len(data)==1280 and rows[tick-start][11]==r.sha(data)and data[0x31a:0x31c]==b'\x34\x08',
              'Wrong funds or party')
        if tick==22900:
            for pos,v in edits(mode).items():
                check(data[pos-0xf000:pos-0xf000+len(v)]==v,'Changed assisted inputs')
    return rows[ENTRY-start:]


def ink(path,photo,lines,focus=0):
    from PIL import Image
    expected={}
    for j,line in enumerate(lines):
        x,y=(67,127)if photo=='refusal'else(16,111+16*j)
        expected.update({(x+u,y+v):j==focus for u,v in d.latin.compose(line,a.batch.FONT)[0]})
    with Image.open(path/(photo+'.png'))as im:
        check(im.size==(256,224) and im.format=='PNG','Invalid screenshot')
        actual={(i%256,i//256):g!=255 for i,(red,g,b)in enumerate(im.convert('RGB').getdata())
                if red==255 and abs(g-b)<=2 and (photo!='refusal' or i//256>=118)}
    check(expected==actual,'Wrong Bold or highlight '+str(path/photo))
    return len(actual)


def inspect(rows,mode,names,translated):
    def at(t):
        return rows[t-ENTRY]
    check(at(22908)[1:2]==['B2D'] and at(22908)[5]==('5354D8'if translated else 'FCC5FD')and
          at(22909)[5:9]==['FCC636','C666','1','2'],'Different list call')
    slots=SLOTS.get(mode,(37,))
    raw=[names[i][1].rstrip(b'P') for i in slots]
    if mode in NAMES:
        raw=[d.name_entry.encode(NAMES[mode])]
    buffers=[x for x in rows if x[5]=='7ED56D']
    check(len(buffers)==len(raw)and all(x[8]=='3'and int(x[6],16)==0xd56d+len(v)and
          bytes.fromhex(x[9]).startswith(v)for x,v in zip(buffers,raw)),'Not a live party name')
    wait=[int(v[0])for v in rows if v[5]==('5354FC'if translated else 'FCC605')]
    check(wait==list(range(wait[0],23012))and at(23012)[5]==('5354FD'if translated else'FCC606'),
          'Lost menu input')
    events=[(int(v[0]),v[1])for i,v in enumerate(rows)if i and int(v[0])>23012 and v[1]!=rows[i-1][1]]
    if mode in ('natural','robin','minstrel'):
        delta={'natural':0,'robin':2,'minstrel':4}[mode]
        check(events==[(23206,'B31'),(23212+delta,'4D0'),(23217+delta,'B32')],
              'Different refusal')
    elif mode=='remove':
        check(events==[(23206,'B31'),(23257,'B36'),(23260,'B3A')],'Changed removal')
    else:
        check(not events,'Unexpected confirmation')
    released=next(int(v[0])for v in rows if int(v[0])>23013 and v[7]=='0')
    if mode=='natural':
        check(at(23228+int(translated))[5:9]==['FB496B','498A','1','0']and
              released==23326+int(translated),'Changed Tatyana delay')
    return wait[0],released


def verify(folder,base,trial,*,reference=REFERENCE):
    check(d.build(base)==trial,'Wrong party trial')
    digest=r.sha(trial)
    info=d.event(base)
    report=dict(sha256=digest,parent=r.sha(base),marks=len(info['marks']),
                routing=c.routing(folder,digest,info,reference),cases={})
    names=d.source()
    for mode in ROUTES:
        before,after=(folder/side/mode for side in ('control','trial'))
        left,right=read(before,r.sha(base),mode),read(after,digest,mode)
        if mode=='natural':
            rows=(reference/'trial/two/field.tsv').read_text().splitlines()
            check((before/'field.tsv').read_text().splitlines()==rows and
                  (after/'field.tsv').read_text().splitlines()[:22908]==rows[:22908] and
                  (before/'entry.bin').read_bytes()==(after/'entry.bin').read_bytes(),'Different cold journey')
            entry=left[0]
        check(left[0]==right[0]==entry and left[:22908-ENTRY]==right[:22908-ENTRY],'Early divergence')
        check(all(u[:5]==v[:5] and u[10:12]==v[10:12] and u[13:]==v[13:]and
                  (u[7]==v[7]or (mode=='natural' and u[0]=='23326'))for u,v in zip(left,right)),
              'Changed gameplay '+mode)
        slots=SLOTS.get(mode,(37,))
        count=0 if mode=='remove' else len(slots)
        check((after/'w23399.bin').read_bytes()[0x319]==1+count,'Changed post-dialogue party size')
        timings=[inspect(rows,mode,names,i) for i,rows in enumerate((left,right))]
        extra=sum({9:2,17:1}.get(slot,0)for slot in slots)
        check(timings[1][0]-timings[0][0]==3+extra and timings[1][1]-timings[0][1]==int(mode=='natural'),
              'Wrong delay '+mode)
        expected=[k for k in info['marks']if k>=d.SLOTS[0xb2d]]
        if mode=='natural':
            expected+=[k for k in info['marks']if k<d.SLOTS[0xb2d]]
        check([int(x[5],16)for x in right if int(x[5],16)in info['marks']]==expected,
              'Wrong party blocks '+mode)
        changed={name for name in shots(mode).values()
                 if (after/(name+'.png')).read_bytes()!=(before/(name+'.png')).read_bytes()}
        check(changed==({'member','refusal'}if mode=='natural'else
                        {'member','second'}if mode=='cancel'else {'member'}),'Changed pictures '+mode)
        lines=([NAMES[mode]] if mode in NAMES else [names[i][2]for i in slots])+[d.CANCEL]
        text={'member':ink(after,'member',lines)}
        if mode=='cancel':
            text['second']=ink(after,'second',lines,1)
        if mode=='natural':
            text['refusal']=ink(after,'refusal',['No way!'],None)
        report['cases'][mode]=dict(timing=timings,ink=text,pictures=len(shots(mode)),party=count+1)
    return report


def gallery(folder=ROOT):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · Tatyana stays</title><style>{STYLE}</style><main>
<small>MYULES · PRIVATE Snes9x STUDY</small><h1>Tatyana stays</h1>
<p>Katarina recruits Tatyana, who calls herself Souffle, and returns to the pub.
The bartender can offer to part with a companion. Tatyana has other ideas.</p>
<nav><a href="#route">Controller route</a><a href="#back">Cancel</a>
<a href="#aliases">Party labels</a><a href="#typed">Edited names</a>
<a href="#others">Other outcomes</a></nav>
<h2 id="route">From power-on</h2>
<p>These two runs use the same controller inputs from boot. The member name is read from
the party. The Steam cancellation line takes three extra ticks to draw. The
same press chooses Souffle, and the centered reply closes one tick later.</p>''']
    def pair(mode,key,title):
        html.append('<h3>'+title+'</h3><section>')
        for side,label in (('control','Before'),('trial','After')):
            html.append(pic(folder,folder/side/mode/(key+'.png'),label))
        html.append('</section>')
    pair('natural','member','The party list · Steam 16035 and 16008')
    pair('natural','refusal','Tatyana’s answer · Steam 16146')
    pair('natural','end','Both characters remain in the party')
    html.append('''<h2 id="back">Changing your mind</h2><p>Two more recordings per cartridge
resume at the counter. Pressing Down and confirming the last row has the same
outcome as pressing B. Both routes retain two party members and 2,100 aurums.</p>''')
    pair('cancel','second','On second thought...')
    html.append('''<h2 id="aliases">Assisted party lists</h2><p>Each checkpoint temporarily sets
party slots to test live substitution. These examples include duplicates and
combinations that ordinary play cannot produce. The last three lists cover all
eight dessert names. Every letter and highlight is checked against the Bold font.</p><section>''')
    for mode,ids in GROUPS.items():
        html.append(pic(folder,folder/'trial'/mode/'member.png',f'Name IDs {ids[0]}–{ids[-1]}'))
    html.append('''</section><h2 id="typed">Assisted keyboard names</h2><p>These tests put
the player’s name in an eligible member slot. The existing keyboard renderer
handles the typed letters. It keeps the same left edge as the stock names.</p><section>''')
    for mode,label in NAMES.items():
        html.append(pic(folder,folder/'trial'/mode/'member.png',label))
    html.append('''</section><h2 id="others">Other outcomes</h2><p>These assisted comparisons
check the original Robin and Minstrel refusals, which stay in Japanese in this
trial. A separate test confirms that an ordinary companion can leave.</p>''')
    pair('robin','refusal','Robin')
    pair('minstrel','refusal','Minstrel')
    pair('remove','end','Ellen leaves the party')
    html.append('</main></html>')
    (folder/'index.html').write_text(''.join(html))


if __name__=='__main__':
    worker(*sys.argv[1:])
