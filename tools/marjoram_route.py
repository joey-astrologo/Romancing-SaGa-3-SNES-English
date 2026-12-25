"""Read every translated row at the Loanne door on fast and slow schedules."""
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
import json
from . import marjoram as m, fennel_route as tape
from .remaster import check

r=m.r
ROOT=m.FINAL/'door'
TICKS=(8460,8490,8520,8550,8610,8640)
SLOW=tuple(range(8520,8971,90))
EXTRA=(9008,9010,9400)+tape.later('katarina')
NATIVE=(0,1,2,2,3,4)


def plan(case):
    taps=SLOW if case=='reader' else m.door.TICKS if case=='control' else TICKS
    keys=tape.inputs('katarina')
    if case=='reader':
        keys+=[(8420,8990,255),*((t-1,t+3,8)for t in taps)]
        # Reproduce the original walk only after the last A press.
        data=tape.tape('katarina',9400)
        for value,group in groupby(range(8660,9400),data.__getitem__):
            times=list(group)
            keys.append((times[0]+330,times[-1]+331,value))
    if case=='town':
        from . import fennel_input
        edits=fennel_input.town(m.read())
        keys=[(n,n+1,255 if k is None else k)for n,k in sorted(edits.items())]
        taps=TICKS[:4]+(8600,8640)
    rest=(9338,9340,9730)if case=='reader'else EXTRA
    return keys,taps+rest


def record(folder=ROOT,cases=('reader','normal','control','story','town')):
    def capture(case):
        image=m.f.read() if case=='control'else m.read('story')if case=='story'else m.read()
        keys,shots=plan(case)
        tape.capture(folder/case,image,'katarina',points=shots,presses=keys,stop=max(shots))
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(capture,cases))


def ink(path,n):
    from PIL import Image
    rows=[page for record in m.PAGES.values() for page in record]
    top=((),rows[1],rows[1],rows[1],rows[4],rows[4][-1:]+rows[5])
    bottom=(rows[0],rows[0],rows[0][-1:]+rows[2],*([rows[2][-1:]+rows[3]]*3))
    expected=set()
    count=0
    gaps=[]
    for x,y,box in ((80,39,top[n]),(96,135,bottom[n])):
        for k,line in enumerate(box):
            glyphs,width=m.p.a.name_window.latin.compose(line,m.p.a.batch.FONT)
            check(width<=128,'Door row overflow')
            if 'Lady Monika' in line:
                edge=m.p.a.batch.width(line.split(' Monika')[0])
                gaps.append(min(a for a,b in glyphs if a>=edge)-max(a for a,b in glyphs if a<edge)-1)
            expected.update((x+u,y+16*k+v)for u,v in glyphs)
            count+=1
    with Image.open(path)as im:
        actual={(i%256,i//256)for i,v in enumerate(im.convert('RGB').getdata())if v==(255,)*3}
        check(im.size==(256,224)and actual==expected,'Incorrect visible text on '+str(path))
    check(all(g==5 for g in gaps),'Changed gap before Monika')
    return count,len(gaps)


def verify(folder=ROOT):
    info=m.event(m.f.read())
    base=tape.read(folder/'control','katarina',digest=m.f.SHA)
    m.door.verify()
    for i,t in enumerate(m.door.TICKS,1):
        check((m.door.ROOT/f'page{i}.png').read_bytes()==(folder/'control/katarina'/f't{t}.png').read_bytes(),
              'Different Japanese door control')
    check((folder/'control/katarina/field.tsv').read_bytes()==
          (m.f.FINAL/'bedroom/normal/katarina/field.tsv').read_bytes(),'Wrong Fennel trace')
    result={}
    for case in ('normal','story','reader','town'):
        digest=m.DIGESTS['story'] if case=='story'else m.SHA
        data=tape.read(folder/case,'katarina',digest=digest)
        path=folder/case/'katarina'
        keys,points=plan(case)
        schedule=json.loads((path/'schedule.json').read_text())
        check(schedule['presses']==list(map(list,keys)) and schedule['points']==list(points)
              and not schedule['edit'] and schedule['restore'] is None,'Wrong door movie')
        shift=330 if case=='reader' else 0
        check([t for t,row in data.items()if row[1]=='400']==list(range(8243,9009+shift))
              and data[9009+shift][1]=='401' and data[9275+shift][1]=='40D','Shifted later event')
        start,limit=info['events'][0x400]
        walk=[int(data[t][2],16) for t in range(8243,9009+shift)]
        check(set(info['marks'])<=set(walk) and
              [k for k,g in groupby(walk)if k in info['waits']]==info['waits'],'Door blocks or waits missing')
        calls=[t for t,row in data.items()if row[1]=='400'and row[4]=='1']
        check(len(calls)==4 and [int(data[t][2],16) for t in calls]==list(range(0x7ed56d,0x7ed571))
              and all(data[t][3]=='D570' and int(data[t][5],16)==info['calls'][0]
                      and data[t][6].startswith('a49787')and int(data[t][19],16)==limit&65535 for t in calls)
              and int(data[calls[-1]+1][2],16)==info['calls'][0],'Wrong live Monika')
        visible=gaps=0
        for n,(stamp,pc) in enumerate(zip(points,info['waits'])):
            hits=[t for t in range(8243,9009+shift) if int(data[t][2],16)==pc]
            check(len(hits)>=4 and hits==list(range(hits[0],stamp+1)) and data[stamp-1][9]=='8'
                  and int(data[stamp+1][2],16)==pc+1,'Lost door advance')
            count,gap=ink(path/f't{stamp}.png',n)
            visible+=count
            gaps+=gap
        for tick,row in data.items():
            if shift and 8420<=tick<8971:
                check(row[7:9]+row[10:11]+row[12:16]+row[17:19]==
                      base[8420][7:9]+base[8420][10:11]+base[8420][12:16]+base[8420][17:19],
                      'Slow reading changed the party or field')
                continue
            prev=base[tick-(shift if tick>=8971 else 0)]
            # A slower reader accumulates additional game-clock ticks.
            fields=[1,6,7,8,10,12,13,14,15,17,18]
            if not shift:
                fields.extend((11,16))
            if tick>=9009+shift:
                fields.extend((2,3,4))
            check(all(row[i]==prev[i]for i in fields),'Door state changed '+case+' '+str(tick))
        if not shift:
            for t in EXTRA:
                check((path/f't{t}.png').read_bytes()==(folder/'control/katarina'/f't{t}.png').read_bytes(),
                      'Changed picture after door')
        result[case]=dict(sha256=digest,visible=visible,gaps=gaps,markers=len(info['marks']),
                          waits=len(info['waits']),next=9009+shift,later=0 if shift else len(EXTRA))
    check((folder/'normal/katarina/field.tsv').read_bytes()==(folder/'story/katarina/field.tsv').read_bytes(),
          'Knee Split changed the door replay')
    return result


def gallery(folder=ROOT):
    from html import escape
    from .fennel_preview import pic,STYLE
    proof=verify(folder)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Marjoram · The chancellor at the door</title><style>{STYLE}</style>
<main><small>LOANNE / MARJORAM / 400</small><h1>At the bedroom door</h1>
<p>Katarina has just dressed the maid as Monika. Now she has to keep the chancellor out.
Compare the previous cartridge on the left with the new English conversation on the right.</p>
<aside>4 Steam passages · 6 pauses · 93 text blocks</aside>
<p>Steam splits the third passage into two pauses, so the same Japanese picture appears twice.
The chancellor reads Monika’s name from the game on his first turn. Steam spells it out in the last passage.
Both leave five pixels after “Lady”.</p>''']
    lines=[(line,rows) for line,parts in m.PAGES.items() for rows in parts]
    for i,(t,(line,rows))in enumerate(zip(TICKS,lines)):
        original=m.door.TICKS[NATIVE[i]]
        page.extend([f'<h2>{i+1} / 6 · Steam {line}</h2><p>{escape(" ".join(rows))}</p><section>',
                     pic(folder,folder/'control/katarina'/f't{original}.png','Fennel · Japanese'),
                     pic(folder,folder/'normal/katarina'/f't{t}.png','Marjoram · English'),'</section>'])
    page.append('''<h2>Taking time to read</h2><p>On the normal controller recording, Katarina reaches the next scene at tick 9,009 on both cartridges. A second recording spaces A presses 90 frames apart. The game waits for all six presses and continues at tick 9,339. Every visible line was checked against Bold on both recordings.</p><section>''')
    page.extend([pic(folder,folder/'reader/katarina/t8880.png','A longer pause before the last page'),
                 pic(folder,folder/'reader/katarina/t8970.png','The last line rolls up as the reply continues'),
                 '</section></main></html>'])
    (folder/'index.html').write_text(''.join(page))
    return proof


if __name__=='__main__':
    record()
