"""Business announcements, acquisitions and the quarterly results screen."""
from contextlib import closing
import re
import sqlite3
from struct import pack
from . import asphodel as base,checkpoint
from .remaster import check
r,f=base.r,base.actions.f
ROOT=r.WORK/'trade-results'
SYSTEM={45:1046,46:952,48:1045,82:1339,284:1055,286:1056,288:1057,
        325:1047,326:1320,328:1322,329:1324,330:1305,332:1350,335:1121,336:1122,
        337:1124,340:1120,341:1123,342:1300,343:1301,344:1302,345:1127,346:1126,
        347:1128,348:1129,349:1130,350:1131,351:1321}
DRAFT={283:'First, go out and see the world.',285:"Let's work to make people happy.",
       287:'You have the power to change the world.',289:'You have nothing left to fear.',
       327:'You have acquired 1 trillion!',331:'Your partner lost a business:',
       338:'Silk has made its way from east to west.',339:'Ice keeps meat and fish fresh longer!'}
SALE='Your business was bought out for '
CALL='Those in the '
ROUTE='+addaaruaaa....a.a.a.a.a.a.a'


def messages():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        source=dict(db.execute("select id,ja from strings where category='system'"))
        original=dict(db.execute("select slot,decoded from descriptions where section='business'"))
        system={i:' '.join(s.split()) for i,s in db.execute(
            "select id,en from strings where category='system' and en is not null")}
    variants={328:'！',340:'食糧',345:'一文'}
    for i,n in SYSTEM.items():
        jp=original[i]
        if i==328:
            jp+=variants[i]
        elif i==340:
            jp=jp.replace('食料',variants[i])
        elif i==345:
            jp=jp.replace('ー文',variants[i])
        check(re.fullmatch(re.sub('<[0-9A-F]{4}>','.',jp),source[n]),'Quarter source '+str(i))
    result={i:(system[n],'system '+str(n))for i,n in SYSTEM.items()}
    result.update({i:(s,'SFC draft') for i,s in DRAFT.items()})
    def part(i,n,text):
        check(text in system[n],'Unexpected Steam fragment')
        result[i]=(text,'system '+str(n))
    result[47]=(system[953]+' / ','system 953 + separator')
    result[56]=(' .  . ','Earnings leader')
    result[320]=result[47]
    # The SFC displays this warning for 60 frames without asking a question.
    part(317,1021,'This will cut ties with partners.')
    part(52,1341,'.')
    part(84,1341,'You learned')
    part(70,1335,' aurums.')
    part(76,1333,'You requested funds from your partner(s).')
    part(333,1323,'The Abyss League now has ')
    part(334,1323,' businesses.')
    for i,n in [(71,1332),(74,1331)]:
        prefix=CALL+'{GL_NAME}'
        check(system[n].startswith(prefix) and ''.join(source[n].split())=='{GL_NAME}'+original[i],'Group call')
        part(i,n,system[n][len(prefix):])
    check(system[1335]==SALE+'{ART_SELL}'+result[70][0] and
          system[1341]==result[84][0]+' {T_SKILL}.' and
          system[1323]==result[333][0]+'{T_SCORE}'+result[334][0],'Steam sentences')
    return result


def layout(cart):
    parts={0x9180:f.encoded(SALE)}
    gaps=[(0x4340,0x45e0),(0x5480,0x57d0),(0x91b0,0x9340),(0x9480,0x9740)]
    def store(text):
        data=f.encoded(text)
        addr=checkpoint.fit(gaps,len(data))
        parts[addr]=data
        return pack('<H',addr)
    tails=[]
    edits=[]
    for i,(label,source) in sorted(messages().items()):
        if 347<=i<=351:
            cut=label.rindex('Pidona' if i!=351 else 'Dophore')
            tails.append(store(label[cut:]))
            label=label[:cut].rstrip()
        p=0x6c6240+2*i
        prior=cart[p:p+2]
        check(bool(int.from_bytes(prior,'little'))==(i in (71,82)),'Occupied results pointer')
        edits.append((p,prior,store(label)))
    parts[0x9160]=b''.join(tails)
    return parts,edits


def changes(cart):
    check(r.sha(cart)==base.SHA,'Results parent')
    parts,edits=layout(cart)
    code=f.name_entry.assemble('trade_results')
    check(code[30:34]==bytes.fromhex("4ca83a00") and len(code)<=0x69,'Results helpers')
    edits.append((0x43ca0,cart[0x43ca0:0x43ca0+len(code)],code))
    def patch(pos,b,c=''):
        old,new=bytes.fromhex(b),bytes.fromhex(c)
        check(len(old)>=len(new),'Results opcode')
        edits.append((0x40000+pos,old,new.ljust(len(old),b'\xea')))
    patch(0x22d3,'20a83a','20a03c')
    patch(0x4883,'a90800a2caaa20343ca9460020a83a','20f03c')
    patch(0x48f0,'18adf8aa29ff00','adf8aa20253c')
    patch(0x7751,'20893a','20c23c')
    patch(0x7771,'186869550020a83aa9a00085bfa9540020a83a','6820d03c')
    # Use the same live English name, aligned rank and town count as the board.
    patch(0xc6c7,'a900f3a27e08','4c427b')
    patch(0xc5fd,'a9370020a83a')
    patch(0xc637,'a9c50785bf','a9ae0785bf')
    patch(0xc692,'20fdc6','20f8c3')
    return edits+list(f.guarded(cart,parts))


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,mode):
    return ROOT/r.sha(cart)[:8]/mode


def capture(cart,mode):
    keys={'partners':'laa..b','news':ROUTE+'.a'*20,'funding':ROUTE[:12]}.get(mode,ROUTE)
    f.teak_trade.capture(folder(cart,mode),cart,script='trade_results.lua',
        extra=dict(RS_PANEL=mode,RS_PANEL_KEYS=keys,RS_TRADE_SCRIPT=str(r.TEST/'business.lua'),
                   RS_ACTION_SCRIPT=str(r.TEST/'trade_panels.lua')))
