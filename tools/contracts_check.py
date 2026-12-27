"""Prove the contract payouts and bank, storeroom and shop outcomes in both cartridges."""
from . import contracts as u,field_samples,town_choices_check as town
from .trade_actions_check import trace
from .remaster import check

REQUESTS=dict(stanleydefeat='030',farosdefeat='71E',dolphin='890 88D',purchase='88D',anna='8A4',
              lord='8A8',withdraw='8A7',partial='8A7 8A9',limit='8A7 8AA',decline='8A7')
DELTAS=dict(stanleydefeat=[(0xf4d9,0,1)],stanleyvictory=[(0xf4d9,0,2)],
            farosdefeat=[(0xf4d9,0,2)],farosvictory=[(0xf4d9,0,1)],anna=[(0xf4e4,0,64)],
            purchase=[(0xf4b8,2,3),(0xf51f,0,63),*((i,0,255) for i in range(0xf520,0xf524)),(0xf524,30,240)])


def screens():
    shots={}
    def page(k,p,n,j=1,x=16,y=15):
        shots[k,'page'+str(p) if isinstance(p,int) else p]=[(n,x,y,j)]
    for side,offer,accept,no,pay,cry,reward,cheer,loss in [
            ('stanley',73252,73263,73265,73273,73279,73306,73311,73320),
            ('faros',63284,63295,63297,63305,63311,63339,63343,63351)]:
        count=1 if side=='stanley' else 2
        for outcome in ('pass','victory','defeat'):
            k=side+outcome
            for j in range(1,count+1):
                page(k,j,offer,j)
            shots[k,'menu']=[(offer,16,15,count),(accept,96,135),(no,96,151)]
            if outcome=='pass':
                continue
            page(k,count+1,pay,y=31)
            page(k,count+2,cry,y=31)
            if outcome=='defeat':
                page(k,'end',loss,y=31)
            else:
                page(k,count+3,reward)
                if count==1:
                    page(k,5,reward,2)
                page(k,'end',cheer)
    page('dolphin',1,70268,x=72,y=135)
    page('dolphin',2,70275,x=72,y=135)
    page('purchase',1,70275)
    page('purchase','end',70289)
    page('special',1,70334,x=72,y=135)
    page('poor','end',70302,y=135)
    page('sold','end',70382,x=72,y=135)
    page('anna',1,70435,y=31)
    page('anna',2,70449,y=31)
    for k in ('card','full','lord','bank'):
        page(k,1,70467)
        page(k,'end' if k=='bank' else 2,70467,2)
    for k in ('full','card'):
        page(k,3,70485)
        page(k,4,70485,2)
        page(k,'end' if k=='card' else 5,70485,3)
    page('full','end',70504)
    page('lord',3,70557)
    page('lord','end',70557,2)
    for k in ('withdraw','partial','decline'):
        page(k,1,70516,y=31)
        shots[k,'menu']=[(70516,16,31),(70520,96,135),(70522,96,151)]
    page('limit','end',70587)
    return shots


def balances(before,cart,key):
    start=u.FUNDS.get(key,(500,0))
    expected={'withdraw':(10000,1500),'partial':(1200,0),'purchase':(400,0)}.get(key,start)
    payments=[]
    if key.endswith(('victory','defeat')):
        payments=[1500 if key.startswith('stanley') else 1000]*(2 if key.endswith('victory') else 1)
        expected=(start[0]+sum(payments),0)
    def account(c):
        log=trace(c,u.folder(c,key))
        check([int(v) for _,t,v in log if t=='offer']==payments,'Payout '+key)
        check([v for _,t,v in log if t=='shop']==(['4'] if key=='purchase' else []),'Shop '+key)
        check(sum(t=='fixture' for _,t,v in log)==int(bool(payments)),'Battle fixture '+key)
        return [bytes.fromhex(v) for _,t,v in log if t=='account']
    a,b=account(cart)
    check([a,b]==account(before) and len(a)==len(b)==0x150,'Wallet or inventory differs '+key)
    def money(s):
        return int.from_bytes(s[:2],'little'),int.from_bytes(s[2:6],'little')
    check(money(a)==start and money(b)==expected,'Unexpected balance '+key)
    if key in ('purchase','card'):
        check(a[16:18]==b'\xff\0' and b[16:18]==bytes([31 if key=='purchase' else 244,1]),'Item '+key)
    elif key in u.STOPS:
        # Shop and storeroom entry initialize empty slots to FF.
        check(all(b[i]==255 and b[i+1]==0 for i in range(16,80,2)),'Empty bag '+key)
    else:
        check(a[6:]==b[6:],'Inventory '+key)
    return dict(initial=start,final=expected,payments=payments)


def verify(cart):
    before=u.base.read()
    lines,data=town.directory(cart,u.groups(before),bank=u.BANK)
    shots=screens()
    check({n for pieces in shots.values() for n,*_ in pieces}==set(lines)|{70587},'Missing translation')
    lines[70587]=dict(pages=(('You have 10,000 aurums on you.','There is no need to withdraw more.'),))
    data=field_samples.verify(u,cart,lines,data,shots,REQUESTS,DELTAS,
                              stops={k:v[:2].upper() for k,v in u.STOPS.items()})
    data['balances']={k:balances(before,cart,k) for k in u.CASES}
    return data
