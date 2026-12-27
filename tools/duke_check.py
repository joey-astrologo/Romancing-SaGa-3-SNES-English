"""Check Zweig registration, the declaration, prize and Grail quest."""
from . import duke as u, field_samples, town_choices_check, anemone_check, bracket, latin
from .trade_actions_check import trace,image
from .remaster import check


def native(before,cart):
    # Only the two-byte skip and call in each replaced span may change.
    start,end=u.gate.START,u.gate.END
    expected=bytearray(before[start:end])
    for k,(a,b) in u.SITES.items():
        expected[a-start:a-start+2]=bytes((0x4e,b-a-4))
        expected[b-start-2:b-start]=k.to_bytes(2,'big')
    check(cart[start:end]==expected,'Changed registration or prizes')
    slot=u.gate.f.slot(0x5cc)
    for a,b in ((slot,slot+5),(0x5c075,0x5caad),(0x5f669,0x5f69c),(0x3cd866,0x3cd871)):
        check(cart[a:b]==before[a:b],'Tournament or sampler changed')
    check(cart[0x5f66a:0x5f69c]==u.r.rom_bytes()[0x5f66a:0x5f69c],'Original random number routine')


def registration(before,cart):
    results=[[],[]]
    for key in ('no','back','help','signup','signup1','signup2'):
        tape,shots=u.replay(key)
        pair=[]
        for side,c in enumerate((before,cart)):
            path=u.folder(c,key)
            rows=anemone_check.kc.read(path,u.r.sha(c),tape,shots,29480)
            check(next(x[0] for x in rows if x[5]=='FB9799')=='29917','Menu frame')
            pair.append(rows)
            if key.startswith('signup'):
                roster=(path/'w30685.bin').read_bytes()[0x700:0x70c]
                check(len(set(roster))==12 and max(roster)==15 and rows[-1][1]=='B3B','Tournament draw')
                results[side].append(roster.hex())
        for a,b in zip(*pair):
            check(a[2:5]+a[7:8]+a[9:13]==b[2:5]+b[7:8]+b[9:13],'Registration state '+key+' '+a[0])
            if int(a[0])>=29917:
                check(a[5:9]==b[5:9],'Menu return '+key)
    check(all(len(set(x))==3 for x in results),'Draw did not vary')
    return results


def hall(before,cart):
    for mode in ('final','draw'):
        a,b=[bracket.folder(c,mode) for c in (before,cart)]
        log=trace(cart,b)
        check(trace(before,a)==log,'Hall transition '+mode)
        if mode=='draw':
            check(any(k=='battle' and n==1667 for n,k,v in log),'Tournament fight')
        else:
            check(any(k=='request' and v=='5D0' for n,k,v in log),'Announcement missing')
            im=image(b/'2250.png')
            actual={(x,y) for x in range(72,200) for y in range(79,111) if im.getpixel((x,y))==(255,255,255)}
            expected={(72+x,79+y) for x,y in latin.compose('    May the best win!',u.batch.FONT)[0]}
            check(actual==expected,'Round announcement pixels')


def verify(cart,*,parent=u.base,bank='4D'):
    before=parent.read()
    native(before,cart)
    lines,data=town_choices_check.directory(cart,u.groups(before,parent=parent),bank=bank)
    check(set(lines)=={n for row in u.LINES.values() for n in row},'Tournament inventory')
    shots={('closed','end'):[(82439,16,31)]}
    for key,n in (('singular',82450),('plural',82460)):
        shots[key,'page1']=[(82439,16,31)]
        shots[key,'page2']=[(n,16,31)]
        shots[key,'menu']=[(82471,96,135),(82473,96,151),(82475,96,167)]
    for i,item in enumerate([(82537,72,135),(82545,72,135),(82545,72,135,2),(82555,56,31),
                             (82563,16,135),(82563,16,135,2),(82563,16,135,3)],1):
        shots['award',f'page{i}']=[item]
    req=dict(award='7AF 7B0 7B1 7B2',singular='7AC 7AD',plural='7AC 7AD',closed='7AC')
    field_samples.verify(u,cart,lines,data,shots,req,dict(award=[(0xf474,0,16),(0xf486,0,16),(0xf4b0,0,15)]),
                         original=dict(award='',singular='B74',plural='B74',closed=''),waits={'award':2},
                         stops=dict(award='17',singular='11',plural='11'),before=before)
    for c in (before,cart):
        log=trace(c,u.folder(c,'award'))
        a,b=[bytes.fromhex(v) for _,k,v in log if k=='bag']
        check(a[:2]==b'\xff\0' and b==u.h('dd01')+a[2:],'Winner medal')
        check([v for _,k,v in log if k in ('offer','funds')]==['10000','10000 10000'],'Prize money')
        for key,expected in [('singular','F319 1'),('plural','4982 255')]:
            log=trace(c,u.folder(c,key))
            check([v for _,k,v in log if k=='plural']==[expected],'Party comparison')
    hall(before,cart)
    data['draws']=registration(before,cart)
    return data


SHA='2b47497479c878f9cbf76616919401eee425cac2d6dbd85ef5351aa658e2490d'


def comparisons(before,cart):
    pairs=[]
    def add(key,label,a,b=None):
        def shot(c,n):
            if key=='final':
                return bracket.folder(c,key)/'2250.png'
            return u.folder(c,key)/(n+'.png')
        pairs.append((label,shot(before,a),shot(cart,b or a)))
    for tick,label in [(29660,'Welcome to Zweig'),(29860,'Team invitation'),(30060,'Three choices'),
                       (30686,'The draw with identical inputs')]:
        add('signup',label,'t'+str(tick))
    add('final','May the best win!','2250')
    add('singular','Singular invitation · forced comparison','page2')
    for j,caption in enumerate(['Come forward','The medal','The engraving','10,000 aurums',
                                'One final prize','The vampire','The Grail'],1):
        add('award',caption,'page'+str(j-(j>=3)),'page'+str(j))
    return pairs


def review(cart):
    data=verify(cart)
    pairs=comparisons(u.base.read(),cart)
    body="""<aside>Compare Elder on the left with the tournament trial on the right.
    Registration accepts the same buttons on the same frames. Opponents vary.</aside>
    <p>The first four pairs replay the route to the guard in Snes9x. Moving the final
    button press by one or two frames produced three different draws on each build.
    All six had 12 distinct teams including the player. Confirming two frames later
    in the trial produced the same bracket as the original replay.</p>
    <p>The remaining images are Mesen captures. The hall test starts after registration
    and gives both builds the same draw. The singular invitation forces the original
    comparison to succeed. The award test starts after the final match in the opening room.
    Both versions added one medal, paid 10,000 aurums and set the same three quest flags.
    The medal speech needs a second manual page in English.</p>"""
    return 'The Zweig tournament',body,pairs,[('Progress',u.r.WORK/'cumin/progress.html')],data


if __name__=='__main__':
    import json
    before=u.base.read()
    cart=u.trial()
    proof=u.checkpoint.verify(before,u.base.SHA,u.changes(before),cart,SHA)
    title,body,pairs,links,data=review(cart)
    log=u.ROOT/'verified.json'
    log.write_text(json.dumps(dict(data,cartridge=proof),indent=2)+'\n')
    page=u.checkpoint.report(u.ROOT,title+' · trial',body,pairs,[('Checks',log)]+links,proof)
    (u.ROOT/'index.html').write_text(page)
