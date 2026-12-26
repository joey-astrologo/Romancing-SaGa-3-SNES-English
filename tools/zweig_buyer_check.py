"""Verify actual prices, highlighted options, receipts and the no-sale paths."""
from . import zweig_buyer_run as u, anemone_check as field, latin
from .fennel_preview import header,pic
from .remaster import check
t,r,ROOT=u.t,u.r,u.ROOT
SHA='56d3bc5587182b7105909bc0c24849d16e809359fe2076e631d2827531636820'
MENU=(t.SELL,t.ASK,t.REFUSE)
PRICES=(200,300,350,375)


def ink(path,tick,items):
    from PIL import Image
    expected={(x+a,y+16*j+b,red)for x,y,rows,red in items for j,text in enumerate(rows)
              for a,b in latin.compose(text,t.f.batch.FONT)[0]}
    with Image.open(path/f't{tick}.png')as im:
        actual={(i%256,i//256,v!=(255,255,255))for i,v in enumerate(im.convert('RGB').getdata())
                if v[0]==255 and abs(v[1]-v[2])<=3}
        check(im.size==(256,224)and expected==actual,'Wrong buyer text '+path.name+' '+str(tick))


def panels(key):
    stock,stage,actions=u.CASES[key]
    rumor=[(16,119,t.ROWS[81136],False)]
    if not actions:
        return {29540:(rumor,None)}
    n=max(0,(stock>>4)-(stock&15))
    words=tuple(row.replace('@',str(200*n))for row in t.ROWS[81160])
    out={29540:([(16,119,words[:1],False)],200*n),29740:([(16,119,words,False)],200*n)}
    for i,action in enumerate(actions):
        lines=MENU if i or stage==7 else MENU[1:]if stage==15 else MENU[::2]
        pick=t.REFUSE if action=='n'else t.ASK if action=='h'else t.SELL
        at=30140+i*600
        out[at]=([(24,127+16*j,(text,),text==pick)for j,text in enumerate(lines)],PRICES[i]*n)
        if action=='h':
            amount=PRICES[min(i+1,3)]*n
            rows=t.ROWS[81257]if i==3 else (*t.ROWS[81231],t.ROWS[81237][0].replace('@',str(amount)))
            out[at+200]=([(24,119,rows,False)],amount)
        if action=='s':
            out[at+400]=(rumor,None)
    return out


def transaction(pair,key):
    stock,stage,actions=u.CASES[key]
    sale=actions.endswith('s')
    rounds=min(actions.count('h'),3)
    lookups=[29587,*[30207+i*600 for i in range(rounds)]]if actions else[]
    depth=[(int(x[0]),int(x[5],16),x[8],y[8])for x,y in zip(*pair)if x[8]!=y[8]]
    check(depth==[(tick+i,0x7ed56d+2*i,'2','1')for tick in lookups for i in range(6)],
          'Changed number substitution '+key)
    if sale:
        t0=30193+600*rounds
        price=PRICES[rounds]*(stock>>4)
        end=t0+3+(6 if stock==0xf0 else 0)
        active=[*range(29385,end),*range(t0+192,t0+396)]
    else:
        t0,price=0,0
        active=list(range(29385,29589 if not actions else 32189 if key=='quit'else 30191))
    for rows in pair:
        check([int(x[0])for x in rows if x[7]=='1']==active,'Wrong control return '+key)
        check(all(int(x[11])==1600+price*(int(x[0])>=t0)for x in rows),'Wrong sale '+key)
    return stock|(stock>>4) if sale or key=='quit'else stock


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base,dynamic=True)
    if control is None:
        control=base
    if image is None:
        image=u.live.build(base)
        check(r.sha(image)==SHA,'Wrong stand-alone buyer')
    edits=info['edits']+u.live.reader(base)
    check(all(control[a:a+len(d)]==base[a:a+len(d)]for a,d in edits)
          and image==t.p.q.yew.join(control,control,edits),'Unexpected buyer patch')
    check(t.source(image)==t.source(control)and image[t.f.slot(0x5aa):t.f.slot(0x5aa)+5]==bytes(5),
          'Native payment changed')
    seen=set()
    ticks=screens=offers=0
    for key in ('walk',*u.CASES):
        tape,shots=u.inputs(key)
        lo=u.DOOR if key!='walk'else 0
        paths=[root/s/key for s in ('base','trial')]
        pair=[field.kc.read(p,r.sha(cart),tape,shots,lo)for p,cart in zip(paths,(control,image))]
        ticks+=len(pair[0])
        check(all((paths[0]/f't{i}.png').read_bytes()==(paths[1]/f't{i}.png').read_bytes()
                  for i in ([len(tape)]if lo else [*shots,len(tape)])),'Return picture changed')
        if not lo:
            check(pair[0]==pair[1],'Changed walk')
            continue
        seen.update(field.compare(pair).intersection(info['marks']))
        sold=transaction(pair,key)
        layers=panels(key)
        check(sorted(layers)==shots,'Missing screens')
        for path,rows in zip(paths,pair):
            initial=bytearray((path.parent/'walk'/f'w{lo}.bin').read_bytes())
            for at,(old,new)in u.setup(key).items():
                check(initial[at]==old,'Wrong initial count')
                initial[at]=new
            for tick in (lo,*shots,len(tape)-1):
                ram=(path/f'w{tick}.bin').read_bytes()
                check(r.sha(ram)==rows[tick-lo][13],'Unmatched buyer snapshot')
                if tick==lo:
                    check(ram==initial,'Wrong setup')
                elif tick in layers:
                    amount=layers[tick][1]
                    check(amount is None or int.from_bytes(ram[0xef01:0xef03],'little')==amount,
                          'Wrong offer '+key+' '+str(tick))
                else:
                    check(ram[0xf4ab]==sold,'Unexpected sold flag '+key)
        for tick,(items,amount)in layers.items():
            ink(paths[1],tick,items)
            screens+=1
            offers+=int(tick==29740 or (tick in (30340,30940,31540)))
    check(seen==set(info['marks']),'Missed price lettering')
    return dict(pairs=1+len(u.CASES),ticks=ticks,marks=len(seen),panels=screens,offers=offers)
