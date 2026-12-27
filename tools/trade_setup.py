"""First-time company setup, defensive acquisition and residual business entries."""
from contextlib import closing
import sqlite3
from struct import pack
from . import wisteria as base,checkpoint,teak_suffix
from .remaster import check
f,r=base.results.f,base.r
ROOT=r.WORK/'trade-setup'
PREFIX='Start a company in '
DRAFT={50:'!',83:'Negotiation',161:'Yay!',162:'Boring!',163:"I'm bored...",
       321:'?',324:'Choose a company name.'}
PLACEHOLDERS={101:'6',102:'7',103:'Tactic 0',106:'Tactic 3',123:'Description 6',124:'Description 7',
              233:'46',234:'47',281:'Description 46',282:'Description 47'}
for i in (448,449,457,460,475,485,487,502,509):
    PLACEHOLDERS[i]='Description '+str(i-448)
RETIRED={1:'Grouped amounts',2:'Grouped amounts',3:'Grouped amounts',53:'Town count',
         55:'Rank heading',59:'Negotiation subject',60:'Skill resistance',61:'Takeover subject'}
ROUTES={'name':'.arrralaba..','wide':'.arrrrab.','cycle':'.a'+'r'*14+'llrrb.',
        'cancel':'.ra..','raid':'+addaaruaaa....a.a.a.a.a....a....'}


def labels():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=dict(db.execute("select slot,decoded from descriptions where section='business'"))
        warning=db.execute("select en from strings where category='system' and id=1051").fetchone()[0]
    check(tuple(rows[i] for i in range(173,187))==teak_suffix.JAPANESE,'Title slots')
    check(warning.split()==['{ART_NAME}','accepted','a','shady','deal!'] and
          rows[354]=='買収工作を受けています！！','Takeover warning')
    names={173+i:teak_suffix.title('',i) for i in range(1,14)}
    return {**DRAFT,**PLACEHOLDERS,**names,354:' '.join(warning.split()[1:])}


def layout(cart):
    prefix=f.name_entry.assemble('trade_setup',defines=['PREFIX'])
    suffix=f.name_entry.assemble('trade_setup',defines=['SUFFIX'])
    underline=f.name_entry.assemble('trade_setup')
    check(len(prefix)<=0x2b and len(suffix)<=43 and len(underline)<0x50,'Title code')
    parts={0x9880:f.encoded(PREFIX),0x9900:underline,0x98a0:f.name_entry.assemble('trade_defense')}
    gaps=[(0x9950,0x9db0)]
    edits=[(0x6c1be6,bytes.fromhex('6416a51c'),bytes.fromhex('20a098ea')),
           (0x44bde,bytes(len(prefix)),prefix),
           (0x4bd93,cart[0x4bd93:0x4bdbe],suffix.ljust(43,b'\xea'))]
    for i,label in labels().items():
        data=f.encoded(label)
        p=checkpoint.fit(gaps,len(data))
        parts[p]=data
        edits.append((0x6c6240+2*i,bytes(2),pack('<H',p)))
    return parts,edits


def changes(cart):
    check(r.sha(cart)==base.SHA,'Company setup parent')
    parts,edits=layout(cart)
    def patch(pos,b,c=''):
        old,new=bytes.fromhex(b),bytes.fromhex(c)
        check(len(new)<=len(old),'Setup opcode')
        edits.append((0x40000+pos,old,new.ljust(len(old),b'\xea')))
    patch(0xbc88,'206a3a','20de4b')
    patch(0xadf1,'a93d0020a83aa9330020a83a')
    patch(0xae6b,'a9370020a83a')
    for addr in (0xae65,0xa6eb):
        patch(addr,'a9380020a83a','a9310020a83a')
    patch(0xacf3,'20473d','20003c')
    patch(0xaeb8,'a900f3a27e0820fb3918ad94fa290f0069ad0020a83a','20427b')
    return edits+list(f.guarded(cart,parts))


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,mode):
    return ROOT/r.sha(cart)[:8]/mode


def capture(cart,mode):
    f.teak_trade.capture(folder(cart,mode),cart,script='trade_setup.lua',
        extra=dict(RS_PANEL=mode,RS_PANEL_KEYS=ROUTES[mode],RS_TRADE_SCRIPT=str(r.TEST/'business.lua'),
                   RS_ACTION_SCRIPT=str(r.TEST/'trade_panels.lua')))


AUDIT=('info','towns','learned','options','groups','capital','raid')
def audit(cart,mode):
    from . import trade_panels
    keys=ROUTES[mode] if mode in ROUTES else trade_panels.ROUTES[mode]
    script='trade_setup.lua' if mode in ROUTES else 'trade_panels.lua'
    f.teak_trade.capture(folder(cart,'audit-'+mode),cart,script='trade_audit.lua',
        extra=dict(RS_PANEL=mode,RS_PANEL_KEYS=keys,RS_TRADE_SCRIPT=str(r.TEST/'business.lua'),
            RS_ACTION_SCRIPT=str(r.TEST/'trade_panels.lua'),RS_AUDIT_SCRIPT=str(r.TEST/script)))
