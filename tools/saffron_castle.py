"""Compare power-on play, assisted names and slow input for the two castle layouts."""
import json
from . import saffron as s
from .remaster import check

ROOT,castle,a,r,t=s.ROOT,s.castle,s.a,s.r,s.t
BASELINE='f6aa9f8806abe1edaba9be31eacb25cbe08686de9f9570a47c0456f172288dfb'
EARLY={'A':'d083498a31e26e9f755c668f83816e48792a1ae6daa7f21bd75376113338c3e6',
       'C':'8e018c3f133c1ba07a8c59fe33ac31da2f061e1c3009ead9128db8c76032e55a'}
TRACES={'A':'5cd124d470b4fb4b8ed52447ff3fbd0d30129c56e825e964c7e8045a528dd2a7',
        'C':'eb6c73898920b096722ed3a92c71b38fece31db2720db9f95c253f49d47e7a5f'}


def recording(folder,digest,frames):
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text()==digest and meta['frames']==t.STOP and
          meta['route']=='field-thomas' and meta['core']=='Snes9x' and
          meta['captures']=={str(i):f't{i}' for i in frames},'Wrong castle footage')
    check(all((folder/f't{i}.png').is_file() for i in frames),'Missing castle image')


def slow(folder,digest,layout):
    ref=castle.ROOT/'slow-natural'
    check((folder/'sha256.txt').read_text()==digest,'Wrong slow capture')
    check(castle.margins(folder/'t73140.png')==castle.MARGINS[layout],'Moved entrance')
    taps=[]
    tape=castle.reading_tape()
    with (ref/'field.tsv').open() as old,(folder/'field.tsv').open() as new:
        for k in range(72870,77160):
            x,y=next(old).split(),next(new).split()
            check(len(y)==17 and int(y[0])==k and int(y[-1])==tape[k],'Missing slow frame')
            if 72896<=k<73383:
                check(x[:5]+x[7:9]+x[12:15]==y[:5]+y[7:9]+y[12:15],'Gate changed party or movement')
            else:
                check(x[:-2]==y[:-2],'Changed slow handoff')
            if k>=73900 and tape[k]==t.core.A and tape[k-1]==255:
                taps.append(k)
        check(not new.read() and not old.read(),'Extra slow frames')
    check(len(taps)==16 and taps[-1]+97==76776,'Unexpected slow presses')
    check(castle.verify_text(folder,castle.SLOW_SHOTS)==32,'Slow text differs')
    return len(taps)


def assisted(folder,layout,digest,visit):
    presses=slow(folder/'slow',digest,layout)
    names={}
    for key in castle.EXTENDED:
        path=folder/key
        check((path/'sha256.txt').read_text()==digest,'Wrong name build')
        names[key]=castle.verify_names(path,visit,key)
        for tick in castle.edit_frames(key):
            shot=f't{tick}.png'
            check((path/shot).read_bytes()==(castle.ROOT/('assist-'+key)/shot).read_bytes(),
                  'Changed edited spelling or layout')
    return dict(presses=presses,names=names)


def compare(control,folder,gate,visit,extra,*,pidona=False):
    points=gate['pauses']+[pc for _,_,pc in visit['waits']]+extra[0]['pauses']+extra[-1]['pauses']
    waits={f'{pc:06X}':[] for pc in points}
    inputs=s.road.readable(t.tape())
    check(r.sha(inputs)=='8ca058535558885414cd9f1ba48d76a9f9ef0a70f6daabb4091a8de22267a977','Changed inputs')
    money=[]
    wins=[]
    with (control/'field.tsv').open() as old,(folder/'field.tsv').open() as new:
        for k,button in enumerate(inputs):
            x,y=next(old).split(),next(new).split()
            check(len(y)==15 and int(y[0])==k and int(y[-1])==button and
                  x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],f'Changed gameplay at {k}')
            if x[5:7]!=y[5:7] or x[8]!=y[8]:
                castle_event=72896<=k<109503 and y[1] in ('4D8','4D9','B4B','B49','4E1','4E2')
                port_event=pidona and 119350<=k<122974 and y[1] in ('4C9','4CB','B4B','B49','73F','73D')
                check(castle_event or port_event,f'Unrelated cursor change at {k}')
            if y[5] in waits:
                waits[y[5]].append(k)
            if 109157<=k<109503:
                for original,pc in zip(('FB5071','FB50A3'),extra[-1]['pauses']):
                    check((x[5]==original)==(int(y[5],16)==pc),'Victory confirmation shifted')
                if k==109198:
                    check(x[5]=='FB5069' and int(y[5],16)==extra[-1]['pauses'][0]-8,
                          'Victory cue shifted')
            if k in s.road.RAM:
                raw=(folder/f'w{k}.bin').read_bytes()
                check(r.sha(raw)==y[13] and r.sha(raw[0xf000:0xf500])==y[12],'Stale memory sample')
                if k in t.RAM:
                    t.check_ram(k,raw)
            if k>=36999:
                if y[1]=='B45':
                    wins.append(k)
                if not money or money[-1][1]!=int(y[11]):
                    money.append((k,int(y[11])))
        check(not old.read() and not new.read() and y[1:5]==['531','000','216','168'],'Wrong street return')
    check(tuple(wins)==t.RESULTS and tuple(money)==t.PURSE,'Changed results or funds')
    welcome=list(zip(castle.VISIT_STARTS,castle.VISIT_PAGES))
    welcome[2]=(74044,74074)
    bounds=[(73019,73207),*welcome,(75302,75360),(75391,75420),(109200,109310),(109373,109500)]
    check(list(waits.values())==[list(range(start,end+1)) for start,end in bounds],
          'Changed castle wait or cue')
    return dict(wins=wins,money=money,frames=len(inputs),pauses=bounds,samples=len(s.road.RAM))


def verify(layout,root=ROOT):
    image=s.build(layout)
    digest=s.JOINED[layout]
    base=s.road.parent()
    folder=root/'castle'/layout
    control=root/'paired/control'
    early=root/'paired'/layout
    recording(control,a.menu.CLEAN,s.SHOTS+castle.JAPANESE)
    recording(early,s.VISIT[layout],s.SHOTS+castle.VISIT_PAGES)
    recording(folder,digest,s.SHOTS+castle.VISIT_PAGES)
    check(r.sha((folder/'field.tsv').read_bytes())==TRACES[layout] and
          r.sha((control/'field.tsv').read_bytes())==BASELINE and
          r.sha((early/'field.tsv').read_bytes())==EARLY[layout],'Changed castle control')
    visit=castle.compile_visit(base,native=True)
    extra=s.events(base)+[s.victory.compile_event(a.read(),paired=True)]
    gate=castle.gate_info(image)
    summary=compare(control,folder,gate,visit,extra)
    summary['sha256']=digest
    summary['routing']=castle.verify_probes(folder,base,image,additional=extra)
    check(summary['routing']==dict(slots=3072,bank53=3429,bank55=391,samples=229379),'Incomplete marker probes')
    summary['margins']=castle.margins(folder/'t73140.png')
    check(summary['margins']==castle.MARGINS[layout],'Incorrect gate alignment')
    summary['rows']=castle.verify_text(folder)
    for stamp,lines in zip((109295,109481),s.victory.ROWS):
        for row,line in enumerate(lines):
            castle.check_row(folder/f't{stamp}.png',line,87+row*16)
            summary['rows']+=1
    check(summary['rows']==39,'Missing castle dialogue')
    for i in castle.VISIT_PAGES:
        src=f't{i}.png'
        check((folder/src).read_bytes()==(castle.ROOT/'single-A'/src).read_bytes(),'Welcome changed')
    for i in s.SHOTS:
        src=f't{i}.png'
        if i not in (73140,109295,109481,t.STOP):
            check((folder/src).read_bytes()==(control/src).read_bytes(),f'Changed frame {i}')
    summary['street']=a.street(folder,control)
    summary['reading']=assisted(root/'names'/layout,layout,digest,visit)
    return summary


def gallery(root=ROOT):
    from html import escape
    clock=castle.verify_reading()
    check(clock['native']==clock['natural']==(16,76776),'Wrong confirmation count')
    summary={key:verify(key,root) for key in s.JOINED}
    left=root/'paired/control'
    right=root/'castle/A'
    def picture(path,tick,label):
        src=(path/f't{tick}.png').relative_to(root)
        check((root/src).is_file(),'Missing castle picture')
        label=escape(label)
        return f'<figure><figcaption>{label} · {tick:,}</figcaption><a href="{src}"><img loading="lazy" src="{src}" alt="{label}"></a></figure>'
    def pair(title,before,after):
        return f'<h2>{escape(title)}</h2><section>'+picture(left,before,'Anise with revised reader')+picture(right,after,'English trial')+'</section>'
    pieces=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Castle Leonid · Thomas’s journey</title>
<style>body{margin:auto;max-width:1120px;padding:4%;background:#14232f;color:#f6eee2;font:17px/1.6 system-ui}
h1,h2{font:normal 1.85em Georgia;color:#fbd6a3}h1{font-size:clamp(2.4em,6vw,4.5em);margin:.3em 0}
h2{border-top:1px solid #526470;padding-top:1em}a,small,figcaption{color:#9bdbd2}p{max-width:76ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:1.2em}
figure{margin:0}img{width:100%;image-rendering:pixelated}</style>
<main><small>ROMANCING SAGA 3 / SAFFRON / PRIVATE TEST</small><h1>Castle Leonid</h1>
<p>Thomas enters the castle, hears the count’s advice and returns for news from Loanne. The entrance, audience and victory report use eight Steam text records and two pauses. “Velcome” follows Steam’s spelling.</p>
<p>Both layouts passed the full 137,415-frame replay from power-on. The gallery uses A for the later scenes. Both give the same 13 audience pages and two victory pages. The <a href="../snow-leonid/gate.html">earlier entrance comparison</a> also includes a flush-left option.</p>
<h2>The entrance</h2><section>''']
    for key,note in [('A','A · 26 px left, 41 right'),('C','C · 34 px left, 33 right')]:
        pieces.append(picture(root/'castle'/key,73140,note))
    pieces.append('''</section><p>For the audience, one tap every three seconds exposed an extra confirmation after the count’s introduction. The updated speaker change takes 16 presses in total, just like Japanese. Control returns at frame 76,776 on both slow runs. The regular controller replay below advances more quickly.</p>''')
    for i,(before,after) in enumerate(zip(castle.JAPANESE,castle.VISIT_PAGES),1):
        pieces.append(pair(f'Audience · {i} of 13',before,after))
    pieces.append('<h2>Edited names</h2><p>These assisted captures substitute Monika in the saved approach. Ten spellings passed the checks for word spacing and attached punctuation on all three lines.</p><section>')
    for key in ('Monika','I','Luna','WWWWWWWW'):
        pieces.append(picture(root/'names/A'/key,castle.edit_frames(key)[0],key))
    pieces.append('</section><p>The next two pairs come from the full power-on run after the party visits the cave. Both versions reach the prompts at frames 109,200 and 109,373 and leave the scene on the same frame.</p>')
    pieces.append(pair('The news from Loanne',109295,109295))
    pieces.append(pair('The return journey',109481,109481))
    pieces.append(pair('Through Myules',115609,115609))
    pieces.append(pair('The inn quest in Pidona',135415,135415))
    pieces.append(pair('Outside the inn',t.STOP,t.STOP))
    pieces.append('''<p>Party, player position, money, clock and random state agree across the full run. Three pedestrians at the right and behind the low wall account for 803 pixels of difference in the final picture. The English capture matches the earlier Clove street picture exactly.</p>
<p><a href="castle.json">Measurements</a> · <a href="../../docs/saffron-castle.md">Verification notes</a> · <a href="../anise/field/index.html">Current Anise build</a></p></main></html>''')
    (root/'castle.json').write_text(json.dumps(summary,indent=2)+'\n')
    (root/'castle.html').write_text(''.join(pieces))
    return summary
