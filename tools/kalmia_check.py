"""Paired Yarmouth scene and battle comparisons with no progression writes."""
import json
from . import kalmia_run as t, kalmia_probes as probes, grant_check, latin, poppy_check
from .fennel_preview import pic,STYLE
from .remaster import check

r,k,ROOT=t.r,t.k,t.ROOT
PEOPLE=('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')
# The speech in the other half remains on screen for the exchanges around the verdict.
BOXES={
    41430:(79761,0,16,143),41590:(79761,1,16,143),41740:(79761,2,16,143),
    41970:(79804,0,64,39),42200:(79830,0,96,39),42430:(79835,0,80,95),
    42565:(79842,0,96,71),42660:(79842,-1,96,71),42890:(79898,0,156,31),
    43132:(79912,0,96,135),43350:(79917,0,16,55),43580:(79928,0,96,39),
    44630:(79998,0,16,39),44730:(79998,1,16,39),44960:(80009,0,56,103),
    45880:(80082,0,96,15),46110:(80089,0,144,151),
    46198:(80094,0,96,15),46270:(80094,1,96,15),46340:(80094,2,96,15),
    46570:(80103,0,120,151),46800:(80108,0,96,15),46920:(80108,1,96,15),
    47030:(80108,2,96,15),47260:(80120,0,96,119),47490:(80126,0,16,71),
    47950:(80142,0,128,31),48180:(80162,0,96,63),48264:(80162,1,96,63),
    48870:(80215,0,96,71),49100:(80224,0,96,47),49330:(80224,1,96,47),
    49560:(80224,2,96,47),50020:(80272,0,80,39),
}
OTHER={46110:45880,46198:46110,46270:46110,46340:46110,46570:46340,46800:46570,
       46920:46570,47030:46570}


def expected(tick,info,role=6):
    n,j,x,y=BOXES[tick]
    rows=(info['voices'][n,role] if n in k.SPEAKERS else info['pages'][n])[j]
    return {(x+u,y+16*i+v)for i,line in enumerate(rows)for u,v in latin.compose(line,k.f.batch.FONT)[0]}


def ink(path,tick,info,role=6):
    wanted=expected(tick,info,role)
    if tick in OTHER:
        wanted.update(expected(OTHER[tick],info,role))
    actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(path))if v}
    check(actual==wanted,'Unexpected Robin ink '+str(path)+' '+str(sorted(wanted^actual)[:3]))


def read(folder,digest,tape,shots,lo):
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==digest and folder.with_suffix('.keys').read_bytes()==tape and
          meta['core']=='Snes9x'and meta['frames']==len(tape)-lo and
          meta['captures']=={str(n-lo):f't{n}'for n in [*shots,len(tape)]}and
          set(folder.glob('t*.png'))=={folder/f't{n}.png'for n in [*shots,len(tape)]},'Wrong recording')
    rows=[s.split()for s in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-lo and all(len(x)==15 and int(x[0])==i and int(x[14])==tape[i]
                                          for i,x in enumerate(rows,lo)),'Missing frame')
    for n in [*shots,len(tape)-1]:
        w=(folder/f'w{n}.bin').read_bytes()
        check(len(w)==131072 and rows[n-lo][12:14]==[r.sha(w[0xf000:0xf500]),r.sha(w)],'Wrong WRAM')
    return rows


def gameplay(a,b,role=6):
    check(len(a)==len(b),'Changed duration')
    for x,y in zip(a,b):
        check(x[0]==y[0]and x[2:5]==y[2:5]and x[7]==y[7]and x[9:13]==y[9:13],
              'Changed map, position, event, RNG, timer, funds or party at '+x[0])
        if x[1]!=y[1]or x[8]!=y[8]:
            n=int(x[0])
            # Mikhail dispatches two consecutive B4C animation calls one tick earlier.
            if role==2 and n in (42791,42794,42795,42798):
                check((x[5],y[5])=={42791:('E1AC2A','FCC999'),42794:('FCC99E','55E379'),
                                    42795:('E1AC2C','FCC999'),42798:('FCC99E','55E37B')}[n],
                      'Changed Mikhail transition')
                continue
            check((42460<=n<=43095 or 49820<=n<=50154)and
                  x[1]in ('BB6','B74','B75','B85','B86') and y[1]=='B4C' and y[8]=='0',
                  'Unexpected helper change')
        if x[1]=='638':
            check(x[5:9]==y[5:9],'Changed Robin stunt')


def battle(rows):
    check(rows[40924][1:5]==['636','0E6','208','288'] and rows[40948][2]=='0E2' and
          rows[50155][1]=='B39' and rows[50157][1]=='B3A' and rows[50163][1]=='B3C' and
          rows[54162][1]=='B40'and rows[54172][1]=='000'and rows[54161][11]=='1800',
          'Changed shop exit, party or battle')


def joined(folder,cart,reference=ROOT):
    """Compare a cold campaign to the independently recorded Kalmia candidate."""
    args=t.inputs('cold',True)
    a=read(reference/'trial',t.SHA,*args,0)
    b=read(folder/'trial',r.sha(cart),*args,0)
    check(all(x[:13]==y[:13]for x,y in zip(a,b)),'Joined replay mismatch')
    for n in [*args[1],len(a)]:
        check((folder/'trial'/f't{n}.png').read_bytes()==(reference/'trial'/f't{n}.png').read_bytes(),
              'Joined image changed at '+str(n))
    battle(b)
    return len(a)


def pulses(root,hashes):
    for label,pc,digest,cursor in [('trial',41646,hashes[1],'55DE5F'),('base',41563,hashes[0],'E1AAB0')]:
        for d in range(3):
            tick=pc+d
            tape=bytearray(t.tape(label=='trial')[:41745])
            tape[tick]=8
            rows,_=poppy_check.read(root/label/f'a{tick}',digest,bytes(tape),[],[41740],t.LO)
            check(rows[pc-t.LO-1][5]!=cursor and rows[pc-t.LO][5]==cursor and
                  (rows[-1][5]!=cursor)==(d==2),'Different first eligible advance')
    return 6


def pair(root,case,info,hashes,visited):
    cold=case=='cold'
    folder=root if cold else root/case
    role=t.VOICES.get(case,6)
    data=[]
    for english,label in enumerate(('base','trial')):
        tape,shots=t.inputs(case,english)
        d=folder/label
        rows=read(d,hashes[english],tape,shots,0 if cold else t.LO)
        check(all((d/f'w{tick}.bin').read_bytes()[0xf4be]==role for tick in shots),'Wrong voice')
        data.append(rows)
    gameplay(*data,role=role)
    cursors={int(v[5],16)for v in rows}
    visited.update(cursors)
    if cold or case in t.VOICES:
        for (line,key),path in info['paths'].items():
            check(cursors.intersection(path)==(set(path)if key==role else set()),'Wrong voice branch')
    count=0
    for tick in shots:
        if tick in BOXES:
            ink(d/f't{tick}.png',tick,info,role)
            count+=1
    if cold:
        for table in data:
            battle(table)
        for tick in (t.LO,*t.BATTLE,len(rows)):
            check((folder/'base'/f't{tick}.png').read_bytes()==(d/f't{tick}.png').read_bytes(),
                  'Changed shop or combat')
        for n,pc in info['pauses']:
            if n==79842 and pc!=0x55e332:
                continue
            ticks=[i for i,v in enumerate(rows)if int(v[5],16)==pc]
            check(len(ticks)>40 and ticks==list(range(ticks[0],ticks[-1]+1)) and
                  tape[ticks[-1]-1]==8,'Unobserved or split wait')
    if case in ('early','late'):
        at=41648 if case=='early'else 42060
        hold=[int(x[0])for x in rows if x[5]=='55DE5F']
        check(hold==list(range(41646,at+2))and tape[at]==8,'Final warning did not wait for A')
    return len(rows),count


def verify(root=ROOT):
    base=k.parent()
    info=k.event(base)
    trial=k.build(base)
    hashes=r.sha(base),r.sha(trial)
    check(hashes==(k.PARENT,t.SHA),'Wrong Kalmia pair')
    visited=set()
    pairs=[pair(root,case,info,hashes,visited)for case in ('cold','early','late',*t.VOICES)]
    check(visited.issuperset(info['marks']) and {v[0]for v in BOXES.values()}==set(k.LINES),
          'Missing text')
    return dict(parent=hashes[0],sha256=hashes[1],records=list(k.LINES),events=list(k.NATIVE),
                marks=len(info['marks']),frames=sum(n for n,_ in pairs),pairs=len(pairs),
                ink=sum(n for _,n in pairs),pulses=pulses(k.ROOT/'boundary',hashes),
                probes=list(probes.verify(root/'route',base,trial)))


def wrap_regression(root=ROOT):
    """Pin the observed one-column spill. The correction moves the first laugh four pixels left."""
    failed=k.ROOT/'v3/t42890.png'
    before={(i%256,i//256)for i,v in enumerate(grant_check.foreground(failed))if v}
    desired=expected(42890,k.event(k.parent()))
    shifted={(x+4,y)for x,y in desired}
    check(before=={(x,y)if x<240 else(96,y+16)for x,y in shifted} and
          len(before-shifted)==9 and max(x for x,y in desired)==236,'Wrong wrapped laugh evidence')
    return 9


def gallery(root=ROOT):
    out=['<!doctype html><html lang="en"><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>Two Robins · Kalmia</title><style>'+STYLE+'</style>',
         '<main><small>ROMANCING SAGA 3 / KALMIA</small><h1>Two Robins in Yarmouth</h1>',
         '<p>Katarina walks out of the weapon shop after seeing both disturbances. These are real Snes9x '
         'captures from two controller routes starting at power-on. Some Iris pages were already English. '
         'Open any image to inspect the original pixels.</p>',
         '<nav><a href="#polish">Spacing fix</a><a href="#trial">The trial</a>'
         '<a href="#fight">Battle</a><a href="#voices">Other speakers</a></nav>',
         '<aside>23 Steam records include seven earlier lines. Eight speakers each have two distinct remarks. '
         'The changed pauses let readers finish the warning before the thugs approach.</aside>',
         '<h2>Outside the shop</h2>']
    def pair(folder,n,m,topic):
        out.append('<section>'+pic(root,folder/'base'/f't{m}.png',f'Iris · frame {m}')+
                   pic(root,folder/'trial'/f't{n}.png',f'Kalmia · {topic} · frame {n}')+'</section>')
    pair(root,t.LO,t.LO,'shop')
    for n in t.PANELS:
        if n==42890:
            out.append('<h2 id="polish">Spacing review · the first laugh</h2>'
                       '<p>In the first English layout, the rightmost column of the exclamation mark at x = 240 '
                       'wrapped to x = 96 on the next line. Moving the line four pixels left keeps all nine '
                       'affected pixels on the first line. The right edge now ends at x = 236.</p>')
            out.append('<section>'+pic(root,k.ROOT/'v3/t42890.png','Diagnostic · 64 px indent · punctuation splits')+
                       pic(root,root/'trial/t42890.png','Selected · 60 px indent · punctuation stays together')+'</section>')
        if n==45880:
            out.append('<h2 id="trial">Robin on trial</h2><p>The crowd’s answer remains visible beneath '
                       'the judge’s speech. Extra English pages share a single Iris comparison where needed.</p>')
        pair(root,n,t.BASE.get(n,n),'Steam '+str(BOXES[n][0]))
    out.append('<h2 id="fight">The first backup battle</h2><p>The battle begins with the same party, '
               'money, random state and enemy. Repeated basic attacks lead to the original defeat. '
               'A winning playthrough is still open.</p>')
    for tick in (50710,52400,53300):
        pair(root,tick,tick,'same inputs')
    out.append('<h2 id="voices">Seven other speakers</h2><p>Assisted runs change the A9 voice selector '
               'at the shop checkpoint. The on-screen actor remains Katarina. Thomas and Mikhail have '
               'a second page in the first exchange.</p>')
    for case,role in t.VOICES.items():
        out.append('<h3>'+PEOPLE[role]+'</h3>')
        for tick in t.inputs(case,True)[1]:
            pair(root/case,tick,42660 if tick==42565 else tick,'Steam '+str(BOXES[tick][0]))
    return '\n'.join(out+['</main></html>'])


if __name__=='__main__':
    print(verify())
    wrap_regression()
    (ROOT/'index.html').write_text(gallery())
