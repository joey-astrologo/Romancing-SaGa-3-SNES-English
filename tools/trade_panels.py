"""Business information, partnerships and funding menu strings."""
from contextlib import closing
import sqlite3
import re
from . import impatiens as base,checkpoint,teak_president
from .remaster import check
r,f=base.r,base.f
ROOT=r.WORK/'trade-panels'
SOURCES={'goods':(186,116),'goods_help':(234,256),'town_help':(509,256),
         'industry_help':(448,256),'trade_actions':(84,116),'trade_action_help':(106,256)}
SYSTEM={19:965,20:966,21:967,22:968,23:969,24:970,26:1025,27:1026,28:1027,
        29:975,30:977,31:981,32:978,35:996,36:995,37:997,38:965,39:999,40:978,
        42:1005,43:1006,64:1087,65:1110,66:1111,75:1336,77:1338,78:1340,79:1337,
        80:1342,81:1343,82:1339,290:990,292:1313,294:991,305:979,306:980,
        318:1032,319:1031,323:1040}
LOCAL={33:'Capital Bonus:',34:'Production Bonus:',41:'This is a list of',44:'Description',
       57:'all ',67:'The president',68:'The proprietor',71:' business, now is the time to come together!',
       137:' talked to everyone in the company.',153:': The representatives are calming down.',
       291:' items our company deals in.',307:'Location: ',322:'Give up being a merchant?'}
AFTER=', what are your wishes?'
TOWN='to the north.'
CALL='Those in the '


def messages(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        jp={i:s for i,s in db.execute("select slot,decoded from descriptions where section='business'")}
        out={}
        def add(i,en,source,limit=256):
            check(jp[i] and i not in out and 0<f.batch.width(en)-1<=min(limit,255),'Panel '+str(i))
            start=0x3d7800+2*i
            check(cart[start:start+2]!=cart[start+2:start+4],'Empty business pointer')
            out[i]=(jp[i],en,source)
        for category,(start,limit) in SOURCES.items():
            for n,ja,en in db.execute('select id,ja,en from strings where category=? order by id',(category,)):
                if category=='trade_actions' and n==42:
                    continue
                i=start+n
                check(re.fullmatch(re.sub('<[0-9A-F]{4}>','.',jp[i]),ja),'Business pair '+str(i))
                text=' '.join(en.split())
                if i==523:
                    check(text.endswith(' '+TOWN),'Town split')
                    text=text[:-len(TOWN)-1]
                add(i,text,category+' '+str(n),limit)
        system=dict(db.execute("select id,en from strings where category='system'"))
        for i,n in SYSTEM.items():
            text=system[n].rstrip(': ')
            if i==305:
                text+=': '
            if i==294:
                text=' '+text
            add(i,text,'system '+str(n))
        check(system[1311]=='President {HERO}'+AFTER and ' '.join(system[1331].split())==CALL+'{GL_NAME}'+LOCAL[71],'Steam prompts')
        check(' '.join(system[1314].split())==LOCAL[41]+' '+LOCAL[57]+'{I_SCORE}'+LOCAL[291],'Goods count')
        for i,text in LOCAL.items():
            add(i,text,'Composite or SFC')
        return out


def layout(cart):
    rows=messages(cart)
    code=f.name_entry.assemble('teak_president',defines=['PARTNERS'])
    check(len(code)<0x390 and len(AFTER)==23,'Partner question')
    parts={0x8fc0:code,0x8c30:bytes(teak_president.CHARS[c]for c in AFTER),
           0x8c50:f.encoded(TOWN),0x8c68:f.encoded(CALL)}
    gaps=[(0x6678,0x6850),(0x6870,0x6970),(0x69f0,0x6b50),(0x6b80,0x6bf0),
          (0x6d80,0x6e50),(0x6e70,0x6fb0),(0x7440,0x76e0),(0x7d00,0x7df0),
          (0x7e20,0x8080),(0x8900,0x8c00),(0x8ca0,0x8f50),(0x9380,0x9750),
          (0x9890,0x9dc0),(0x9df0,0x9f40),(0x5c80,0x5ee0),(0x5fd0,0x6200)]
    edits=[]
    cache={}
    for i,(_,label,_) in rows.items():
        if label not in cache:
            data=f.encoded(label)
            addr=checkpoint.fit(gaps,len(data))
            parts[addr]=data
            cache[label]=addr
        edits.append((0x6c6240+2*i,bytes(2),cache[label].to_bytes(2,'little')))
    code=f.name_entry.assemble('trade_columns')
    check(len(code)<=128,'Column code')
    parts[0x3f00]=code
    return parts,edits


def changes(cart):
    check(r.sha(cart)==base.SHA,'Trade panels parent')
    parts,edits=layout(cart)
    def change(a,b,c):
        old,new=bytes.fromhex(b),bytes.fromhex(c)
        check(len(old)>=len(new),'Panel opcode')
        edits.append((0x40000+a,old,new.ljust(len(old),b'\xea')))
    old=f.name_entry.assemble('trade_labels',defines=['FUNDS'])
    new=f.name_entry.assemble('trade_labels',defines=['FUNDS','PANELS'])
    check(len(old)==len(new) and old[0x500:]==new[0x500:],'Trade font entry')
    for i,(a,b) in enumerate(zip(old,new)):
        if a!=b:
            edits.append((0x6c1b00+i,bytes([a]),bytes([b])))
    change(0xc2b5,'a91900a21d00','5cc08f6c')
    for redraw in (0xb921,0xbaa2):
        change(redraw,'a91900a21d0020c53a','20b5c2')
    # Reuse the live company title in the 11-cell player ranking entry.
    change(0x99af,'a900f3a27e0820fb39ad94fa290f001869ad0020a83a','20427b')
    change(0x8272,'20473d','20003c')
    change(0x99d8,'ad4ef5a200009b20c701a90200a2000a20343ce6bf','20a4c5')
    change(0x93b0,'20a83a','200d3c')
    bridge=f.name_entry.assemble('trade_panels')
    check(len(bridge)<=0x27,'Town and funding code')
    edits.append((0x43c0d,cart[0x43c0d:0x43c0d+len(bridge)],bridge))
    for pos,arg in [(0x48c2,'f8'),(0x49c7,'9d')]:
        change(pos,'18ad'+arg+'aa29ff00','ad'+arg+'aa20253c')
    # Only the hand's sprite coordinates change. The selection index
    # and scroll logic are still in the original routines.
    for pos,n in ((0x884b,3),(0x89ce,6)):
        change(pos,'1868b8'*n,'0d5dad'*n)
    change(0x8878,'a91885d9','a90d85d9')
    change(0x7e7d,'a93085d9a98085da','a91885d9a98485da')
    change(0x902e,'a91485d9a98085da','a90e85d9a98685da')
    change(0x9480,'a92085d9a98085da','a91885d9a98485da')
    # Use only the tiles already reserved for each heading.
    def columns(start,end,tiles):
        return b''.join((0x2300+tiles[x] if x in tiles else 0x2000).to_bytes(2,'little')
                        for x in range(start,end))
    spans={2:0xa0,3:0xa2,6:0xa4,7:0xa6,8:0xa8,9:0xaa,10:0xac,
           16:0xae,17:0xc0,18:0xc2,24:0xc4,25:0xc6,26:0xc8,27:0xca,28:0xcc,29:0xce}
    parts[0x3f80]=columns(1,32,spans)
    parts[0x3fc0]=columns(5,19,{5:0xc0,6:0xc2,10:0xc4,11:0xc6,15:0xc8,16:0xca,17:0xcc,18:0xce})
    change(0x991c,'a9006485dc','5c003f6c')
    change(0x97ac,'bf0b9ac40aa8a20500','5c503f6c')
    change(0x97e5,'a20500','a20600')
    change(0x9a0b,'69006e00730089008e009300','68006d00720088008d009200')
    change(0x4cbc,'a93b0020a83a','5c683f6c')
    for i,(old,n) in {29:(0x88,0x80),30:(0xc0,0xa0),31:(0x100,0xf0),32:(0x140,0x120),
            36:(0x4e,0x48),37:(0x86,0x84),38:(0xa8,0xa0),39:(0xe4,0xe0),
            43:(0x130,0x120),44:(0x160,0x140)}.items():
        edits.append((0x43af3+4*i,old.to_bytes(2,'little'),n.to_bytes(2,'little')))
    for i,n in {19:8,20:81,21:160,22:264,23:337,24:416}.items():
        old=16+(i-19)%3*80+256*((i-19)//3)
        edits.append((0x43af3+4*i,old.to_bytes(2,'little'),n.to_bytes(2,'little')))
    return edits+list(f.guarded(cart,parts))


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


ROUTES={'info':'aaabrarab','list':'aabrab','towns':'adadbradbrad','options':'larabral.',
        'group':'+addaaruaaa..','capital':'+a.ddaaruaaa..','bounds':'adadbradbrad','learned':'arrarrrddd','groups':'arardd'}


def capture(cart,mode):
    folder=ROOT/r.sha(cart)[:8]/('test-'+mode)
    f.teak_trade.capture(folder,cart,script='trade_panels.lua',
        extra={'RS_PANEL':mode,'RS_PANEL_KEYS':ROUTES[mode],'RS_TRADE_SCRIPT':str(r.TEST/'business.lua')})
