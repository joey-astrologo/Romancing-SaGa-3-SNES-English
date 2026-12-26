"""Check every Military proposal, refusal, failure, research award and return on the paired tapes."""
import json
from PIL import ImageChops
from . import hibiscus_military as m,hibiscus_military_run as run,hibiscus_policy_check as policy
from .remaster import check

r,ROOT=m.r,m.ROOT/'final'
SOURCE={0:(0x91d,'FC5D2F',137156),1:(0x91e,'FC5DBE',137148),3:(0x91c,'FC5CAF',137147)}
PANEL=(16,143,240,207)
CHOICE=(152,55,248,87)


def ink(text,dx=0,dy=0):
    if not text:
        return set()
    return {(dx+x,dy+y)for x,y in m.batch.latin.compose(text,m.batch.FONT)[0]}


def expect(image,box,wanted):
    w=box[2]-box[0]
    found={(i%w,i//w)for i,c in enumerate(image.crop(box).getdata())if c==(255,255,255)}
    check(wanted==found,f'Incorrect message mask {len(found)} vs {len(wanted)}')


def buttons(image,labels,selected):
    for i,text in enumerate(labels):
        bullet=text.startswith('・')
        want=ink(('・ '+text[1:])if bullet else text,-int(bullet))
        box=(152,55+i*16,248,71+i*16)
        found={(j%96,j//96):c for j,c in enumerate(image.crop(box).getdata())if c[0]==255 and abs(c[1]-c[2])<=3}
        check(found.keys()==want and len(set(found.values()))==1,'Incorrect button '+text)
        check((next(iter(found.values()))[1]<255)==(selected==i),'Wrong selection '+text)


def visuals(paths,case,tape,shots,award):
    script=SOURCE[case.row][0]
    num,rows,yes,upper,lower=m.PROPOSALS[script]
    lines=[*rows,'・ '+m.PRICE[1:]]
    seen=set()
    for tick in (*shots,len(tape)):
        a,b=[policy.pixel(d/f't{tick}.png')for d in paths]
        delta=ImageChops.difference(a,b)
        if tick in (137310,137415):
            buttons(b,(upper,lower),int(case.choice==1 and tick==137415))
            expect(b,PANEL,set().union(*(ink(t,0,16*i)for i,t in enumerate(lines))))
            delta.paste((0,0,0),PANEL)
            delta.paste((0,0,0),CHOICE)
            seen.update((num,yes,yes+2))
        if tick==137500:
            want=set().union(*(ink(t,0,16*i)for i,t in enumerate(lines[-3:])))
            expect(b,PANEL,want|ink('Insufficient',0,48)|ink('funds!',64,48))
            delta.paste((0,0,0),PANEL)
            seen.add(54730)
        if award and tick==137725:
            expect(b,PANEL,ink(m.first(award))|ink(m.END,0,16))
            delta.paste((0,0,0),PANEL)
            seen.add(m.AWARDS[award][0])
        check(delta.getbbox()is None,f'Other screen changes {paths[1]} {tick} {delta.getbbox()}')
    return sorted(seen)


def outcome(case,award,before,after):
    paid=case.choice==0 and not case.short
    start=49999 if case.short else 50000
    fee=50000 if paid else 0
    check(policy.funds(before)==start and policy.funds(after)==start-fee,'Wrong debit')
    expected=bytearray(before[0xf4cf:0xf4d8])
    flags=bytearray(before[0xfad9:0xfaeb])
    if award:
        rank,initial,extra=run.AWARDS[award]
        offsets=(0xfae1,0xfae2,0xfae3,0xfaea)
        check(bytes(before[i]for i in offsets)==bytes.fromhex(initial)and before[0xf4d7]==rank*16,
              'Wrong known abilities')
        for i,mask in zip(offsets,bytes.fromhex(extra)):
            flags[i-0xfad9]|=mask
        expected[0]|=0x20
        expected[8]+=16
    elif paid and case.row==3:
        flags[0xfae4-0xfad9]|=128
        expected[0]|=1
    elif paid and case.row==0:
        flags[:2]=m.h('1c10')
        expected[0]|=16
    check(after[0xf4cf:0xf4d8]==expected and after[0xfad9:0xfaeb]==flags,'Incorrect Military flags')
    return dict(before=start,charged=fee,after=start-fee,flags=flags.hex())


def pair(root,name,case,info):
    paths=[root/side/name for side in ('control','trial')]
    tape,shots=run.plan(case)
    (a,old),(b,new)=[policy.panel.trace(d,sha,tape,shots)for d,sha in zip(paths,(m.PARENT,m.SHA))]
    event,pc,tick=SOURCE[case.row]
    at=lambda n:f"{info['positions'][n]:06X}"
    check(policy.wait(a,pc)==policy.wait(b,at(event))==tick,'Moved proposal')
    award=int(name[5:],16)if name.startswith('award')else None
    pause=None
    if award:
        pause=policy.wait(a,'FC5FE2')
        check(pause==policy.wait(b,at(0x930)),'Moved award input')
    if case.short:
        notice=info['events'][0x936][1]-3
        check(policy.wait(a,'FC627F')==policy.wait(b,f'{notice:06X}'),'Changed rejection timing')
    # Only the final 22 drawing ticks of each award change script ownership.
    for x,y in zip(a,b):
        check(x[:1]+x[2:5]+x[7:13]+x[14:]==y[:1]+y[2:5]+y[7:13]+y[14:],
              'Scene, clock, RNG, saved state or input changed '+name+' '+x[0])
        if award and pause-22<=int(x[0])<pause:
            check((x[1],y[1])==('930',f'{award:X}'),'Different grant or result')
        else:
            check(x[1]==y[1],'Changed event sequence')
        n=int(y[1],16)
        if n in info['events']:
            lo,hi=info['events'][n]
            check(lo<=int(y[5],16)<=hi and int(y[6],16)==hi&65535,'Wrong translated cursor')
        elif n==0x90e and x[5:7]!=y[5:7]:
            # The interpreter retains the debit helper's ID after it returns.
            # Check both cursors at the exact same offset of the proposal tail.
            lo,hi=info['events'][event]
            check(at(event)<=y[5]and int(y[5],16)<=hi and int(y[6],16)==hi&65535 and
                  int(x[5],16)-int(pc,16)==int(y[5],16)-int(at(event),16) and
                  int(x[6],16)-int(pc[2:],16)==hi-int(at(event),16),'Different payment continuation')
        else:
            check(x[5:7]==y[5:7],'Changed unrelated event')
    for n,ram in new.items():
        check(old[n][0xf000:0xfb00]==ram[0xf000:0xfb00],'Changed Military state '+str(n))
    grant=outcome(case,award,new[137415],new[len(tape)-1])
    ids=visuals(paths,case,tape,shots,award)
    return dict(name=name,proposal=f'{event:X}',selection=tick,award=pause,records=ids,**grant,
                frames=len(a),screens=len(shots)+1)


def routes(root,cart,info):
    current=m.council.redbud
    reference=current.prev.FINAL/'safety/routing/selector'
    check((reference/'sha256.txt').read_text().strip()==current.prev.SHA and
          (root/'selector/sha256.txt').read_text().strip()==m.SHA,'Changed selector captures')
    council=m.policy.event(m.policy.parent())
    want=(reference/'lookups.tsv').read_text().splitlines()
    for layer in (council,info):
        for n,(lo,hi)in layer['events'].items():
            want[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(len(want)==3072 and want==(root/'selector/lookups.tsv').read_text().splitlines(),'Wrong selector response')
    marks=current.verify_markers(cart,[*current.prev.fields(),council,info])
    return policy.routing.probes(root/'bank',m.SHA,marks)


def verify(root=ROOT):
    base=m.parent()
    info=m.event(base)
    cart=(root/'test.sfc').read_bytes()
    check(m.build(base)==cart and r.sha(cart)==m.SHA,'Different Military image')
    probes=routes(root,cart,info)
    visits=[pair(root,name,case,info)for name,case in run.cases()]
    check({i for row in visits for i in row['records']}==set(m.RECORDS)|{m.DISABLED},'Missing text')
    return dict(parent=m.PARENT,trial=m.SHA,events=info['events'],records=m.RECORDS,
                disabled=[m.DISABLED],marks=len(info['marks']),visits=visits,probes=probes,
                **{key:sum(v[key]for v in visits)for key in ('frames','screens')})


def capture(root,cart):
    run.batch(root,{'trial':cart},run.cases())


def joined(root,cart,digest,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong combined image')
    for pc,raw in m.event(m.parent())['edits']:
        check(cart[pc:pc+len(raw)]==raw,'Changed Military edit')
    data=verify(reference)
    for name,case in run.cases():
        tape,shots=run.plan(case)
        dest=root/'trial'/name
        policy.panel.trace(dest,digest,tape,shots)
        for file in ['core.json','field.tsv',*[f't{i}.png'for i in [*shots,len(tape)]]]:
            check((dest/file).read_bytes()==(reference/'trial'/name/file).read_bytes(),'Changed '+name+' '+file)
    return dict(data,parent=m.SHA,trial=digest)


def gallery(data,root=ROOT):
    from .fennel_preview import STYLE,pic
    check(data['trial']==m.SHA and len(data['visits'])==24,'Wrong Military gallery')
    items=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Military</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / LOANNE / ASSISTED SNES9X VISITS</small>
<h1>Military spending and research</h1>
<p>Three proposals cost 50,000 aurums each. The trial preserves the price, the first frame of each selection and the award pauses. Select a picture to open the original capture.</p>
<aside>Both columns replay the same inputs from Julian’s throne. These checks supply the work flag, treasury and prerequisite state for the original commands. They don’t establish the order a campaign would earn these rewards.</aside>
<nav><a href="#choices">Confirmations</a><a href="#awards">Research</a><a href="#short">Insufficient funds</a></nav>''']
    def pair(name,tick,title):
        items.append(f'<p>{title}</p><section>'+''.join(pic(root,root/s/name/f't{tick}.png',label)
                     for s,label in [('control','Before'),('trial','English')])+'</section>')
    items.append('<h2 id="choices">Confirmations</h2>')
    pair('hire-yes',137415,'Mercenaries · Hire')
    pair('study-no',137415,'Tactics R&amp;D · Not now')
    pair('deploy-no',137415,"Castle defense · Don’t deploy")
    pair('deploy-yes',138100,'After deployment · zero funds left')
    items.append('<h2 id="awards">Research results</h2><p>The paired recordings set the existing knowledge flags before picking the action. The game chooses the result. The trial gives exactly the same new ability in each case.</p>')
    for code,(line,word)in m.AWARDS.items():
        if code==0x92e:
            items.append('<aside>The SFC grants Info Leak L5. Its Steam event text is commented out, so this entry is tracked separately from the active Steam messages.</aside>')
        pair(f'award{code:X}',137725,f'{code:X} · {word} · Steam {line}')
    items.append('<h2 id="short">Insufficient funds</h2><p>This is a forced edge case. The recording lowers the treasury to 49,999 after the prompt opens. The English notice starts on its own line. Both versions return on the same frame without charging the player.</p>')
    pair('hire-short',137500,'After the longer offer scrolls by one line')
    pair('study-short',137500,'Without scrolling')
    items.append('<p><a href="results.json">Sources, timing, payments and flag changes</a></p></main></html>')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(items))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
