"""Shipboard party statistics, map triggers and first staff card on Damson."""
import json
from . import field_triggers as triggers, citron_check as stats, rosemary_pub_party, teak_trade
from .story_images import DAMSON,CITRON
from .trade_actions_check import trace,image
from .remaster import check

u=stats.u
r=u.r
ROOT=r.WORK/'sloe'
PARTY=(24,34,14,30,17,9,2,0)
SLOTS=(5,4,3,2,1,5,5,0)


def folder(cart):
    return ROOT/'first'/r.sha(cart)[:8]


def capture(cart):
    path=folder(cart)
    if not (path/'sha256.txt').is_file():
        teak_trade.capture(path,cart,script='ending_ship.lua')


def route(log):
    expected=[0xae4,0xb2c,*([0x885]*6)]
    for i in range(0xae5,0xaef,2):
        expected.extend((i,i+1,*u.STATS))
    expected.extend((0xaf0,*u.STATS,*u.STATS,0xaf1,*u.STATS))
    check([int(v,16) for _,k,v in log if k=='request']==expected,'Wrong ship route')
    moves=[(j,v) for j,(_,k,v) in enumerate(log) if k=='order']
    check(len(moves)==6,'Ship movement count')
    for m,((j,v),target) in enumerate(zip(moves,triggers.SHIP)):
        check(v==f'{0xfe84+9*m:04X} {0x8274+m:04X}' and
              log[j+1]==(log[j][0]+1,'request',f'{target:03X}'),'Ship movement dispatch')
    holds=[(n,v.split()) for n,k,v in log if k=='hold']
    check([x[1:] for _,x in holds]==[[f'{0xf02f+128*s:04X}','0B2B'] for s in SLOTS],'Party slots')
    check(log[-1][1:]==('done','8') and log[-2]==(log[-1][0]-70,'staff','0'),'Staff handoff')
    return dict(requests=len(expected),panels=[n for n,_ in holds],staff=log[-2][0])


def ending(cart):
    from . import abyss_check,epilogue_check
    # Keep event data and the executable handoffs separate from the ship fixture.
    stock=r.rom_bytes()
    spans=triggers.audit.spans(cart)
    entries,_=u.town.archive()
    for i in (0xa22,0xa24):
        _,end=stats.residents_check.bounds(cart,i)
        z=triggers.audit.offset(end)
        check(cart[z-9:z]==u.h('19fe3372120a250ae4'),'Final battle handoff')
    for i in (0xae4,0xae5,0xae7,0xae9,0xaeb,0xaed,*range(0xb01,0xb1b),0xb2c):
        e=entries[i]
        a=e['start']
        check(i not in spans and
              cart[a:a+e['length']]==stock[a:a+e['length']],'Changed ending controller')
    check(stock[0x3cb01a:0x3cb09a].count(u.h('0af2'))==1 and
          stock[0x3cb098:0x3cb09c]==u.h('0b1b3680'),'Epilogue handoff')
    return dict(abyss=abyss_check.directory(cart)[1]['records'],
                epilogue=epilogue_check.directory(cart)[2]['records'],
                citron_markers=stats.check_directory(u.base.read(),cart))


def verify(cart):
    data=triggers.verify(cart)
    data['ending']=ending(cart)
    before=r.rom_bytes()
    data['japanese'],data['english']=[route(trace(c,folder(c))) for c in (before,cart)]
    check(data['japanese']['staff']==8377 and data['english']['staff']==8347,'Ship pace')
    names=[name for _,_,name in rosemary_pub_party.source()]
    panels=[]
    for i,(identity,slot) in enumerate(zip(PARTY,SLOTS),1):
        values=(80+slot,20+slot) if i<8 else (75,9,0,3)
        label=names[identity]
        want=stats.panel(label,128 if i in (1,5,7) else 8,values)
        im=image(folder(cart)/f'panel{i}.png')
        actual={(p%256,p//256) for p,v in enumerate(im.getdata()) if v==(255,255,255)}
        check(im.size==(256,224) and actual==want,f'Ship panel {i}')
        panels.append(dict(name=label,pixels=len(actual)))
    data['panels']=panels
    check(image(folder(cart)/'staff.png').tobytes()==
          image(u.ROOT/'maps'/CITRON.SHA[:8]/'staff/page1.png').tobytes(),'First staff card')
    return data


def report(cart,data):
    from .fennel_preview import header,pic
    before=folder(r.rom_bytes())
    after=folder(cart)
    out=[header('The voyage home','ENDING · SHIP').replace('/ FENNEL /','/ TRANSLATION /'),'''
    <nav><a href="#panels">Eight panels</a><a href="#triggers">Map references</a>
    <a href="verified.json">Measurements</a><a href="../cumin/progress.html#pace">Project progress</a></nav>
    <aside>Ending spoilers · Japanese v1.1 and Damson in Mesen</aside>
    <p>The test starts in the last part of AE4 with a six-person party and sample values.
    The game then loads the ship, moves the camera, chooses the panels and starts the credits
    on its own. The guest characters and values are test inputs. The final battle and earlier
    epilogues are outside this recording.</p>
    <p>All 132 event requests agree. The first staff card starts at frame 8,377 in Japanese
    and 8,347 in English. Each pair shows the same point in the scene, 25 frames into
    the panel hold. The last pair shows the first staff card after 70 frames.</p>
    <p>Separate checks on Damson verified the 23 <a href="../thistle/index.html">Abyss records</a>,
    76 <a href="../snowberry/index.html">epilogue records</a> and the
    <a href="../citron/index.html">statistics scripts</a>. The linked captures are from
    the earlier builds.</p>
    <h2 id="panels">The final party</h2>''']
    for i,name in enumerate([p['name'] for p in data['panels']]+['Staff'],1):
        key=f'panel{i}' if i<=8 else 'staff'
        out.append(f'<h3>{i} · {name}</h3><section>')
        for path,lang in ((before,'japanese'),(after,'english')):
            timing=data[lang]
            frame=timing['panels'][i-1]+25 if i<=8 else timing['staff']+70
            out.append(pic(ROOT,path/(key+'.png'),f'{lang.title()} · frame {frame:,}'))
        out.append('</section>')
    out.append('''<h2 id="triggers">Where the panels come from</h2>
    <p>Six ship movements launch the five companions and the closing group. The last
    one leads to the Young Boy, Sarah and the protagonist in this test. The party order
    determines which companions appear.</p>
    <p>Across the game, 28 movement calls and 16 map zones point to 41 distinct scripts.
    Following their native calls until the English replacements leaves one script with
    Japanese lettering, Muse’s dream inventory in 572. Its <a href="../loquat/index.html">timing trial</a>
    is separate. The table lists static references. Only the ship commands were exercised here.</p>
    <details><summary>Show field scripts and callers</summary><table>''')
    for target,refs in data['references'].items():
        out.append(f'<tr><th>{target}</th><td>{", ".join(refs)}</td></tr>')
    out.append('</table></details></main></html>')
    (ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(''.join(out))


if __name__=='__main__':
    cart=DAMSON.read()
    for img in (cart,r.rom_bytes()):
        capture(img)
    report(cart,verify(cart))
