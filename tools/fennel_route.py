"""Two cold controller paths through the bedroom, event 842."""
import ctypes
from itertools import groupby
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import dill, throne_promise, throne_hair
from .remaster import check

storm,r,core=dill.storm,dill.r,dill.storm.core
ROOT=r.WORK/'fennel-route'
CONTROL=ROOT/'control'
HEROES=('katarina','monika')
OFFSETS=dict(katarina=0,monika=600)
LINES=(58609,58620,58629,58644,58654,58654,58654,58680,58692,58692,58708,58740,
       58767,58798,58809,58818,58818,58818,58834,58851,58857)
STAMPS=(4270,4348,4408,4468,4498,4588,4648,4678,5578,5638,5698,6418,
        6628,6960,7228,7288,7318,7348,7408,7652,7659)


def photos(hero):
    return STAMPS[:12] if hero=='monika' else STAMPS


def tape(hero,stop=8000,presses=()):
    """Times are zero-based and relative to Katarina. Later overrides win."""
    delta=OFFSETS[hero]
    limit=stop+delta
    if hero=='monika':
        data=bytearray(storm.keys(hero)[:limit])
        # yew_rumors applies the release after logging states.z. Its four
        # screenshots are taken 12 ticks after the first encounter at each wait.
        for stamp in (28090,28149,28203,28269):
            at=stamp-12
            if at<limit:
                data[at:min(limit,at+15)]=bytes([255])*min(15,limit-at)
    else:
        data=bytearray(next((x for x in [throne_promise.keys(n,core.button)] if x is not None),255)
                       for n in range(1,limit+1))
    check(len(data)==limit,'Requested controller tape exceeds recorded length')
    for tick in range(2609,2673):
        data[tick+delta]=storm.button(tick) or 255
    for start,end,key in presses:
        check(0<=start<end<=stop and (key==255 or 0<=key<16),'Invalid button override')
        data[start+delta:end+delta]=bytes([key])*(end-start)
    return bytes(data)


def capture(root,image,hero,*,points=(),presses=(),stop=8000,edit='',restore=None):
    """Capture an independent movie from power on. The stop frame is always saved."""
    check(all(0<t<=stop for t in points),'Capture beyond final tick')
    check(not edit or len(edit)<=8 and stop>4103,'Invalid edited-name test')
    check(restore is None or (edit and 4103<restore<stop),'Invalid name restoration tick')
    args=dict(edit=edit,restore=restore,hero=hero,points=sorted(set(points)|{stop}),presses=list(presses),stop=stop)
    throne_hair._capture(root/hero,image,r.sha(image),json.dumps(args),module='tools.fennel_route')
    (root/hero/'schedule.json').write_text(json.dumps(args,indent=2)+'\n')


def worker(digest,args):
    data=json.loads(args)
    hero=data['hero']
    delta=OFFSETS[hero]
    cart=Path('test.sfc').resolve()
    check(r.sha(cart.read_bytes())==digest,'Unexpected bedroom ROM')
    keys=tape(hero,data['stop'],data['presses'])
    frames={t+delta:f't{t}' for t in data['points']}
    lib=storm.s.t.k.road.a.library()
    edit=data.get('edit','')
    restore=data.get('restore')
    original=None
    if edit:
        from . import name_entry
        changed=name_entry.encode(edit.ljust(8))
    def press(frame,_):
        nonlocal original
        tick=frame-1
        if edit and tick-delta>=4103:
            ptr=lib.retro_get_memory_data(2)
            event=int.from_bytes(ctypes.string_at(ptr+0xd51b,2),'little')
            if tick-delta==4103:
                original=ctypes.string_at(ptr+0xf300,8)
                default='f1655e5150505050'if hero=='monika'else '8791a99650505050'
                check(original.hex()==default and event==0x842,'Different 842 entry name')
                ctypes.memmove(ptr+0xf300,changed,8)
            elif original and (tick-delta==restore if restore else event!=0x842):
                check(ctypes.string_at(ptr+0xf300,8)==changed,'Edited name changed')
                ctypes.memmove(ptr+0xf300,original,8)
                original=None
        if tick>=3400+delta:
            ram=ctypes.string_at(lib.retro_get_memory_data(2),131072)
            def read(p,n=2):
                return int.from_bytes(ram[p:p+n],'little')
            print(tick-delta,f'{read(0xd51b):03X}',f'{read(0x78,3):06X}',f'{read(0x7b):04X}',read(0x77,1),
                  f'{read(0xd51d,3):06X}',ram[0xd56d:0xd575].hex(),ram[0xf000],read(0x914),keys[tick],
                  ram[0xf300:0xf308].hex(),r.sha(ram[0xf000:0xf500]),f'{read(0xd0a7):03X}',read(0xd9aa),
                  read(0xd9ac),ram[0x76],read(0xf30a,4),read(0xf31a),
                  r.sha(ram[0xf000:0xf30a]+ram[0xf30e:0xf500]),f'{read(0xd520):04X}',r.sha(ram),file=log)
        return None if keys[tick]==255 else keys[tick]
    with open('field.tsv','w') as log,patch.object(core,'button',press),patch.dict(core.NATURAL,{'field-katarina':frames}):
        core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-katarina')


def read(root,hero,*,digest=None):
    folder=root/hero
    schedule=json.loads((folder/'schedule.json').read_text())
    if digest:
        check((folder/'sha256.txt').read_text().strip()==digest,'Unexpected bedroom cartridge')
    report=json.loads((folder/'core.json').read_text())
    delta=OFFSETS[hero]
    check(schedule['hero']==hero and report['frames']==schedule['stop']+delta and report['core']=='Snes9x'
          and report['captures']=={str(t+delta):f't{t}'for t in schedule['points']},'Wrong controller session')
    keys=tape(hero,schedule['stop'],schedule['presses'])
    rows={}
    for t,line in enumerate((folder/'field.tsv').read_text().splitlines(),3400):
        row=line.split()
        check(len(row)==21 and int(row[0])==t and int(row[9])==keys[t+delta],'Bad input or frame number')
        rows[t]=row
    check(len(rows)==schedule['stop']-3400,'Truncated bedroom recording')
    return rows


def inspect(root,hero,*,minimum=4):
    rows=read(root,hero)
    holds=[]
    events=[(next(g),event)for event,g in groupby(rows,key=lambda t:rows[t][1])]
    for pc,group in groupby((t for t in rows if rows[t][1]=='842'),key=lambda t:rows[t][2]):
        series=list(group)
        if len(series)>=minimum:
            holds.append((pc,series[0],series[-1]))
    live=[(t,x[5],x[6][:2*(int(x[3],16)-0xd56d)])for t,x in rows.items()if x[1]=='842'and x[2]=='7ED56D']
    return dict(events=events,holds=holds,live=live)


def later(hero):
    if hero=='katarina':
        return tuple(throne_promise.KATARINA)
    frames=json.loads((dill.FINAL/'routes/monika/core.json').read_text())['captures']
    return tuple(sorted(int(k)-600 for k in frames if int(k)>8600))


def record(root,image,*,long=True):
    from concurrent.futures import ThreadPoolExecutor
    def task(hero):
        frames=later(hero) if long else ()
        capture(root,image,hero,points=photos(hero)+(8000,)+frames,stop=frames[-1]if frames else 8000)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(task,HEROES))


LONG=ROOT/'long'


def match(x):
    return x[1],x[7],x[8],*x[12:16],x[17],x[18]


def transitions(rows):
    return [value for value,group in groupby(map(match,rows.values()))]


def compare(root,hero,*,baseline=None):
    """Summarize timing, state and first differences without masking divergent outcomes."""
    new=read(root,hero)
    if baseline is None:
        baseline=LONG if max(new)>=8000 else CONTROL
    old=read(baseline,hero,digest=dill.SHA)
    summary=inspect(root,hero)
    def find(data):
        end=next((n for n,row in data.items()if n>=4103 and row[1]!='842'),None)
        return end
    a,b=find(old),find(new)
    offset=None if a is None or b is None else b-a
    columns={'event':1,'pc':2,'rng':8,'buttons':9,'partyClock':11,'map':12,'x':13,
             'y':14,'active':15,'clock':16,'funds':17,'party':18,'wram':20}
    def diff(start,shift):
        result={}
        for t in range(start,min(max(old)+1,max(new)+1-shift)):
            for tag,n in columns.items():
                if tag not in result and old[t][n]!=new[t+shift][n]:
                    result[tag]=(t,t+shift,old[t][n][:14],new[t+shift][n][:14])
        return result
    summary.update(exit=b,delta=offset,first=diff(3400,0))
    if offset is not None:
        summary['post']=diff(a,offset)
        same=min(max(old),max(new)-offset)
        summary['path']=transitions({t:x for t,x in old.items()if t<=same})==transitions(
            {t:x for t,x in new.items()if t<=same+offset})
    return summary


def gate(root,image):
    from . import loanne_gate as g
    timing=[(17229,18940,255)]+[(t-1,t+3,8)for t in g.q.ADVANCE]
    capture(root,image,'katarina',points=photos('katarina')+tuple(g.SHOTS),presses=timing,stop=18940)

PINS={'katarina':('6cc9220830ba395086bbe334f8bf6f01a06997bf67e264114e19878a8ed04d6e',
                   'b05b9e39f1e0b3c675fd29f93bc0e1f535265f77f70dcb48e91c0ec0b3b4680c'),
      'monika':('4adb7fb7fbe2769e28e60bd5814131aedaf56fe52e95628a416028dacb99b816',
                'a15e5731429d17804e1127ef522e18d29fda0ca33b787664df3df6f12c397c80')}
WAITS=(0xed6,0xeea,0xf06,0xf1b,0xf58,0xf87,0xf93,0xfad,0xfcb,0xffa,0x102d,
       0x1080,0x10e3,0x10eb,0x1100,0x110f,0x111f)
EXITS=(4350,4410,4470,4500,4590,4650,4680,5580,5640,5700,6420,6630,7230,7290,7320,7350,7410)
LIVE=(0x07,0x06,0x30,0xfd,0x05,0xfd,0x07,0xfc,0x06,0x05,0x06,0x06,0x07,0x06)
RAW={7:'8791a996',6:'a49787',0x30:'cfd984b0ae',0xfd:'21162166',5:'a18785aa',0xfc:'552129ed'}


def baseline(rows,hero,image,records):
    short=hero=='monika'
    end=6434 if short else 7659
    branch='843' if short else 'B48'
    check([t for t,x in rows.items()if x[1]=='842']==list(range(4103,end)) and
          rows[4103][2]=='FC0EA1'and rows[end][1]==branch,'Changed bedroom branch')
    check(image[0x3c1038:0x3c104c]==bytes.fromhex('3336aa084336810236b80736ba0736360f36370c')
          and image[0x3c1146:0x3c1149]==bytes.fromhex('320b48'),'Changed story commands')
    expected=['FC1038','FC1149']if short else ['FC1038','FC103D','FC1040','FC1043','FC1046','FC1049','FC104C']
    check([rows[6433+i][2]for i in range(len(expected))]==expected,'Wrong guard selection')
    hits=[]
    calls=[]
    pcs=set()
    for t in range(4103,end):
        row=rows[t]
        pc=int(row[2],16)
        if pc==0x7ed56d:
            caller=int(row[5],16)-0xc00000
            code,name=image[caller-2:caller]
            raw='f1655e51'if short and name==6 else RAW[name]
            check(code==0x4a and row[6].startswith(raw) and int(row[3],16)==0xd56d+len(raw)//2
                  and row[19]=='1149'and row[4]=='1','Wrong native name')
            calls.append(name)
        if row[4]=='1':
            check(0x7ed56d<=pc<=0x7ed575,'Unexpected nested bedroom script')
            continue
        check(0xfc0ea1<=pc<0xfc1149 and row[3]=='1149'and row[4]=='0','Wrong bedroom limit')
        pcs.add(pc-0xc00000)
        if image[pc-0xc00000]==0x2c and rows[t+1][2]!=row[2]:
            check(rows[t-1][9]=='8'and int(rows[t+1][2],16)==pc+1,'Missing A advance')
            hits.append((pc&65535,t))
    check(hits==list(zip(WAITS,EXITS))[:11 if short else 17],'Unexpected wait count or timing')
    check(tuple(calls)==LIVE[:11 if short else 14],'Wrong replacement tokens')
    labels=[line for line,record in records.items()if record['event']==0x842 and record['start']in pcs]
    check(labels==list(dict.fromkeys(LINES[:len(photos(hero))])),'Missing native dialogue')
    return dict(labels=labels,calls=calls,waits=hits,exit=end,branch=branch)


def verify_gate(root):
    reference=dill.FINAL/'palace/Katarina-trial'
    rows=read(root,'katarina',digest=dill.SHA)
    original=(reference/'field.tsv').read_text().splitlines()
    check(len(original)==18940,'Incomplete gate tape')
    for t,x in rows.items():
        cols=[x[i]for i in (0,1,12,13,14,2,3,15,4,6,8,11,20,10)]
        check(cols+[x[9] if x[9]!='255'else 'None']==original[t].split(),f'Changed gate route at {t}')
    photos=json.loads((reference/'core.json').read_text())['captures']
    check(all((reference/f'{name}.png').read_bytes()==(root/'katarina'/f't{t}.png').read_bytes()
              for t,name in photos.items()),'Changed gate pictures')
    return len(photos)


def verify():
    image=dill.read()
    records=storm.source.source(image)
    result={}
    for hero in HEROES:
        control=read(CONTROL,hero,digest=dill.SHA)
        later=read(LONG,hero,digest=dill.SHA)
        check(all(later[t]==row for t,row in control.items()),'Divergent cold traces')
        for root,pin in zip((CONTROL,LONG),PINS[hero]):
            check(r.sha((root/hero/'field.tsv').read_bytes())==pin,'Changed native trace')
        check(all((CONTROL/hero/f't{t}.png').read_bytes()==(LONG/hero/f't{t}.png').read_bytes()
                  for t in (*photos(hero),8000)),'Divergent cold pictures')
        result[hero]=baseline(control,hero,image,records)
        if hero=='monika':
            ref=dill.FINAL/'routes/monika'
            for line in (ref/'dialogue.tsv').read_text().splitlines():
                parts=line.split()
                t=int(parts[0])-600
                if t>=3400:
                    check(parts[1:]==[later[t][i]for i in (1,2,3,4,8,11)],f'Different Monika state at {t}')
            pictures=json.loads((ref/'core.json').read_text())['captures']
            stamps=[(int(t)-600,name)for t,name in pictures.items()if int(t)>8600]
            check(len(stamps)==39 and all((ref/f'{name}.png').read_bytes()==(LONG/hero/f't{t}.png').read_bytes()
                                           for t,name in stamps),'Changed Monika campaign images')
            check(later[36399][1]=='B3E' and later[36399][8]=='109','Wrong Monika outcome')
        else:
            check(later[18069][1]=='496'and later[18069][8]=='560','Wrong Katarina outcome')
    result['gate']=verify_gate(ROOT/'gate')
    return result

COMMON=(5573,5606,5628,5654,5687,6419)
TAIL=(7379,7600,7647)
VISITS=(4270,4348,4408,4438,4498,4528,4558,4588,4648,4678,5572,5605,5627,5653,5686,6418,
        6628,6960,7228,7288,7318,7378,7599,7678)
NATIVE_PAGE=(0,1,2,2,3,3,4,5,6,7,8,9,9,10,10,11,12,13,14,16,17,18,19,20)


def inputs(hero):
    times=COMMON if hero=='katarina' else (*COMMON[:4],5686,6419)
    taps=[(5562,6424,255),*((t,t+4,8)for t in times)]
    if hero=='katarina':
        taps.extend([(7360,7663,255),*((t,t+4,8)for t in TAIL)])
    return taps


def translated(hero):
    return VISITS if hero=='katarina' else VISITS[:14]+(5685,6418)


def trial(root,image,hero,*,edit='',long=False):
    points=translated(hero)+(8000,)
    if hero=='katarina':
        points+=(7700,)
    if long:
        points+=later(hero)
    capture(root,image,hero,points=points,presses=inputs(hero),edit=edit,stop=max(points))

# The coordinates refer to the first newly visible row on each pause.
BOXES=((24,135),(16,39),(24,135),(24,167),(16,39),(16,55),(16,135),(16,167),
       (16,151),(16,55),(64,119),(64,119),(64,135),(16,15),(16,47),(88,119),
       (16,63),(32,71),(72,119),(56,119),(56,135),(72,119),(72,119),(144,127))
CASES=('normal','I','Li','same','WWWWWWWW')
STUDY='64f0fc9128c747e76793f0f14fd6be2a03dff44681bf38a8bba5c5d4c9106f2a'


def spelling(case,hero):
    if case=='same':
        return hero.capitalize()
    if case=='normal':
        return 'Katarina' if hero=='katarina' else 'Luna'
    return case


def record_trial(root,image,*,workers=2):
    from concurrent.futures import ThreadPoolExecutor
    def job(config):
        case,hero=config
        trial(root/case,image,hero,edit=''if case=='normal'else spelling(case,hero),long=case=='normal')
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(job,[(case,hero)for case in CASES for hero in HEROES]))


def visible(pages):
 rows=[page for msg in pages.values()for page in msg]
 guard=(16,39,rows[4][-1:]+rows[5])
 monika=(64,119,rows[11][-1:]+rows[12])
 before={
  1:[(24,135,rows[0])],
  2:[(16,39,rows[1])],
  3:[(16,39,rows[1]),(24,135,rows[2][1:])],
  5:[(16,39,rows[4][-1:])],
  6:[guard], 7:[guard,(16,135,rows[6])],
  8:[guard,(16,135,rows[7][-1:])],
  9:[(16,39,rows[5][-1:]),(16,135,rows[7][-1:]+rows[8])],
  12:[(64,119,rows[11][-1:])],
  13:[monika],
  14:[monika,(16,15,rows[13])],
  20:[(56,119,rows[19][-1:])]}
 return [[(*xy,row)]+before.get(i,[]) for i,(xy,row) in enumerate(zip(BOXES,rows))]


def all_visible(folder,hero,spelled,pages):
    """Verify the complete white ink plane, including retained rows and other speakers."""
    from PIL import Image
    count=0
    for stamp,frame in zip(translated(hero),visible(pages)):
        with Image.open(folder/f't{stamp}.png')as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Wrong bedroom resolution')
        actual={(i%256,i//256)for i,v in enumerate(im.getdata())if v==(255,255,255)}
        expected=set()
        for x,y,lines in frame:
            for n,line in enumerate(lines):
                text=line.replace(hero.capitalize(),spelled)
                points,width=storm.a.name_window.latin.compose(text,storm.a.batch.FONT)
                expected.update((x+i,y+16*n+j)for i,j in points)
                count+=1
        check(actual==expected,f'Unexpected ink on {hero}/{spelled}/{stamp}')
    return count


def ink(folder,hero,spelled,pages):
    from PIL import Image
    font=storm.a.batch.FONT
    rows=[page for message in pages.values()for page in message]
    check(len(rows)==len(BOXES)==len(VISITS),'Missing bedroom pages')
    count=0
    gaps=[]
    for stamp,(x,y),lines in zip(translated(hero),BOXES,rows):
        with Image.open(folder/f't{stamp}.png')as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Wrong bedroom video mode')
        for row,line in enumerate(lines):
            text=line.replace(hero.capitalize(),spelled)
            expected,width=storm.a.name_window.latin.compose(text,font)
            check(width<=256-x,'Bedroom line outside screen')
            seen={(i,j)for i in range(width)for j in range(16)
                  if im.getpixel((x+i,y+16*row+j))==(255,255,255)}
            check(expected==seen,f'Bedroom ink mismatch for {hero}/{spelled} at {stamp} on {text}')
            for prefix in ('Wait, ','Lady ','Lord ','to Lord ','Let me go to ','Baron '):
                if line.startswith(prefix):
                    cut=storm.a.batch.width(prefix.rstrip())
                    gap=min(i for i,j in seen if i>=cut)-max(i for i,j in seen if i<cut)-1
                    check(gap==5,f'Name spacing at {stamp} is {gap}')
                    gaps.append(gap)
            count+=1
    return count,len(gaps)


def trial_event(rows,hero,case,info,image):
    from . import name_entry
    start,limit=info['events'][0x842]
    monika=hero=='monika'
    end=6434 if monika else 7659
    check([t for t,x in rows.items()if x[1]=='842']==list(range(4103,end))and
          rows[end][1]==('843'if monika else 'B48'),'Wrong bedroom exit')
    expected='f1655e5150505050'if monika else '8791a99650505050'
    active=expected if case=='normal'else name_entry.encode(spelling(case,hero).ljust(8)).hex()
    check(all(row[10]==(active if 4103<=t<end else expected)for t,row in rows.items()),
          'Name change outside bedroom')
    branch=int(rows[6433][2],16)
    check(image[branch:branch+20]==bytes.fromhex('3336aa084336810236b80736ba0736360f36370c')and
          image[limit-3:limit]==bytes.fromhex('320b48'),'Changed bedroom decisions')
    if not monika:
        check([int(rows[t][2],16)-branch for t in range(6434,6440)]==[5,8,11,14,17,20],
              'Missing bedroom flag update')
    visits={}
    calls=[]
    for t in range(4103,end):
        x=rows[t]
        pc=int(x[2],16)
        if x[4]=='0':
            check(start<=pc<limit and int(x[3],16)==limit&65535,'Wrong relocated bedroom cursor')
            visits.setdefault(pc,[]).append(t)
            continue
        check(x[4]=='1' and 0x7ed56d<=pc<=0x7ed575 and int(x[19],16)==limit&65535,
              'Unexpected nested script')
        if pc==0x7ed56d:
            ret=int(x[5],16)
            actor=info['calls'][ret]
            raw=RAW[actor]
            offsets=(0,2,4)if actor==0xfd else range(1+len(raw)//2)
            check(image[ret-2:ret]==bytes((0x4a,actor))and int(rows[t-1][2],16)==ret-2,
                  'Wrong name slot or call')
            for i,off in enumerate(offsets):
                v=rows[t+i]
                check(v[6].startswith(raw)and int(v[2],16)==pc+off and
                      int(v[3],16)==0xd56d+len(raw)//2 and int(v[5],16)==ret,'Wrong live name')
            check(int(rows[t+len(offsets)][2],16)==ret,'Missing live return')
            calls.append(ret)
    expected=[pc for pc,actor in info['calls'].items()if (not monika or pc<branch)
              and not (monika and actor==6 or not monika and case!='normal'and actor==7)]
    check(calls==expected,'Different name branch')
    waits=[pc for key,page,pc in info['waits']if not monika or pc<branch]
    check(len(waits)==(15 if monika else 21),'Unexpected English wait count')
    for pc in waits:
        hits=visits[pc]
        check(image[pc]==0x2c and hits==list(range(hits[0],hits[-1]+1))and len(hits)>=4
              and rows[hits[-1]-1][9]=='8'and int(rows[hits[-1]+1][2],16)==pc+1,
              f'Unexpected advance at {pc:06X}')
    return len(calls),set(visits)&set(info['marks'])


def trial_path(rows,old,hero,case):
    def signature(t,row):
        name=case!='normal'and row[1]=='842'
        fields=(1,7,8,12,15,16,17)
        if not name:
            fields+=(10,11,18)
        if row[1]!='842':
            fields+=(2,3,4,13,14)
        return tuple(row[i]for i in fields)
    check(all(signature(t,y)==signature(t,old[t])for t,y in rows.items()),'Changed bedroom route or party')
    for col in (13,14):
        def moves(data):
            return [k for k,g in groupby(data[t][col]for t in rows)]
        check(moves(old)==moves(rows),'Different bedroom movement')
    return sum(x[13:15]!=old[t][13:15]for t,x in rows.items())


def flame(folder):
    """The wall fire animates at a different phase, but no window remains."""
    from PIL import Image,ImageChops
    count=[]
    for t,lo,box in ((7700,ROOT/'tail',(84,83,92,92)),(8000,CONTROL,(148,14,156,23))):
        with Image.open(folder/f't{t}.png')as a,Image.open(lo/'katarina'/f't{t}.png')as b:
            delta=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
        count.append(sum(rgb!=(0,0,0) for rgb in delta.getdata()))
        delta.paste((0,0,0),box)
        check(delta.getbbox()is None,f'Katarina after 58857 differs at {t}')
    return count


def verify_trial(root,image,info,pages):
    digest=r.sha(image)
    seen=set()
    cases={}
    for hero in HEROES:
        old=read(LONG,hero,digest=dill.SHA)
        for case in CASES:
            parent=root/case
            folder=parent/hero
            rows=read(parent,hero,digest=digest)
            schedule=json.loads((folder/'schedule.json').read_text())
            check(schedule['presses']==[list(x)for x in inputs(hero)]and
                  schedule['edit']==(''if case=='normal'else spelling(case,hero))and
                  schedule['stop']==(later(hero)[-1]if case=='normal'else 8000),'Wrong trial schedule')
            live,marks=trial_event(rows,hero,case,info,image)
            seen.update(marks)
            lines,gaps=ink(folder,hero,spelling(case,hero),pages)
            visible_count=all_visible(folder,hero,spelling(case,hero),pages)
            drift=trial_path(rows,old,hero,case)
            windows=flame(folder)if hero=='katarina'else []
            if case=='normal':
                check(all((folder/f't{t}.png').read_bytes()==(LONG/hero/f't{t}.png').read_bytes()
                          for t in later(hero)),'Different late route pictures')
            cases[f'{case}/{hero}']=dict(live=live,marks=len(marks),lines=lines,gaps=gaps,
                                         visible=visible_count,motion=drift,fire=windows,last=rows[max(rows)][1])
    check(seen==set(info['marks']),'Missing bedroom markers')
    return dict(sha256=digest,markers=len(seen),cases=cases)


def gallery(root=ROOT):
    """Self-contained Japanese baseline. The integrated review lives separately."""
    from base64 import b64encode
    times={h:dict(zip(photos(h),LINES))for h in HEROES}
    out=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Loanne · Original bedroom dialogue</title><style>
body{background:#151f2d;color:#e1eaf5;font:17px/1.5 system-ui;margin:2em auto;max-width:1040px;padding:0 1em}
h1,h2{color:#ffd893;font-family:Georgia,serif}h2{margin-bottom:.5em}p{max-width:80ch}
img{width:100%;height:auto;image-rendering:pixelated}figure{margin:0}figcaption{color:#c3d5e6}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
@media(max-width:640px){section{grid-template-columns:1fr}}
</style><h1>Katarina and Monika in Loanne</h1>
<p>Original bedroom dialogue on Dill. Both Snes9x routes start at power-on.
Katarina uses the default name. Monika’s route types Luna through character creation.
The 600-frame difference includes that keyboard input.</p>
<p>Both routes share nine records. After Monika leaves, Katarina alone
arranges a decoy. The final seven records appear only on her route.</p>''']
    def view(frame,hero,folder=CONTROL):
        pic=b64encode((folder/hero/f't{frame}.png').read_bytes()).decode()
        label='Katarina' if hero=='katarina'else 'Monika · Luna'
        out.append(f'<figure><figcaption>{label} · frame {frame+OFFSETS[hero]}</figcaption>'
                   f'<img alt="{label} at tick {frame}" width=256 height=224 loading=lazy src="data:image/png;base64,{pic}"></figure>')
    for at,line in zip(STAMPS,LINES):
        if line==58767:
            out.append('<h2>The two paths separate</h2><section>')
            for hero in HEROES:
                view(8000,hero)
            out.append('</section><p>Monika has left for Sinon. The remaining scenes follow Katarina.</p>')
        out.append(f'<h2>Steam {line}</h2><section>')
        for hero in HEROES:
            if at in times[hero]:
                view(at,hero)
        out.append('</section>')
    out.append('<h2>The last reply</h2><section>')
    for frame in (7668,7684):
        view(frame,'katarina',ROOT/'tail')
    out.append('</section><p>The previous controller pulse finishes before the last line appears. '
               'The next pulse begins at tick 7679, and the box is gone at 7684.</p>')
    path=root/'index.html'
    path.write_text('\n'.join(out+['</html>']))
    return path


if __name__=='__main__':
    worker(*sys.argv[1:])
