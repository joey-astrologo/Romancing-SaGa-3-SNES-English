"""Compile Steam negotiation sentences with native live-name operations."""
from contextlib import closing
import re
import sqlite3
from struct import pack
from . import calathea as base,checkpoint,trade_owners
from .remaster import check
r,f=base.r,base.panels.f
ROOT=r.WORK/'trade-actions'
TOKENS=('HERO','H_COMP_NAME','E_COMP_NAME','ART_NAME','T_SKILL','OWNER')
SPECIAL={104:'Intimidation',105:'Hearty Laugh'}
ROUTES={'smile':'+a.dddaaa....','capital':base.panels.ROUTES['capital']}


def sentences(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        en=dict(db.execute("select id,en from strings where category='trade_events' and en is not null"))
    rows={}
    def add(k,n):
        label=en[n]
        if n==88:
            # The second SFC immunity callback explicitly selects the parent.
            label=label.replace('{ART_NAME}','{OWNER}')
        prior,ids=rows.setdefault(k,(label,[]))
        check(prior==label,'Ambiguous action '+str(k))
        ids.append(n)
    for i in range(42):
        p,m,q,n=cart[0x2f1ed0+4*i:0x2f1ed4+4*i]
        if not m or m==6:
            continue
        check(p<20 and q<=20 and (q==20)==(i==36),'Unexpected negotiation function')
        side=41 if i>=18 else 0
        add(side+m,i+1)
        if q!=20:
            add(side+n,i+43)
    for i in range(87,91):
        add(min(84,82+i-87),i)
    check(len(rows)==68 and sum(len(ids) for _,ids in rows.values())==73,'Negotiation row count')
    return rows


def layout(cart):
    rows=sentences(cart)
    parts={0x2a00:f.name_entry.assemble('teak_president',defines=['COMPANY','SUFFIX','BID','HERO'])}
    gaps=[(0x2800,0x29e0),(0x3270,0x3440),(0x40d0,0x4250),(0x4340,0x45e0),
          (0x4b50,0x4d20),(0x50e0,0x5230),(0x5470,0x57e0),(0x5a20,0x5c20)]
    cache={}
    def store(data):
        if data not in cache:
            ptr=checkpoint.fit(gaps,len(data))
            parts[ptr]=data
            cache[data]=ptr
        return cache[data]
    directory=[0]*85
    for k,(label,ids) in rows.items():
        words=[]
        for token in re.split(r'(\{\w+\})',label):
            if token.startswith('{'):
                words.append(1+TOKENS.index(token[1:-1]))
            elif token:
                while f.batch.width(token)>256:
                    cut=max(i+1 for i,c in enumerate(token)if c==' ' and f.batch.width(token[:i+1])<=256)
                    words.append(store(f.encoded(token[:cut])))
                    token=token[cut:]
                words.append(store(f.encoded(token)))
        directory[k]=store(pack('<%dH'%(len(words)+1),*words,0))
    parts[0x2700]=pack('<85H',*directory)
    # The byte ID covers 255 names and FF is the blank cell.
    directory=cart[0x6c1800:0x6c1996]
    for _,name,_ in trade_owners.extra(cart).values():
        directory+=pack('<H',store(f.encoded(name)))
    parts[0x5820]=directory
    for i,label in SPECIAL.items():
        parts[0x6240+2*i]=pack('<H',store(f.encoded(label)))
    return parts


def changes(cart):
    check(r.sha(cart)==base.SHA,'Negotiation parent')
    code=f.name_entry.assemble('trade_actions')
    check(len(code)==0x4c64-0x4b8e and not any(code[0x7b:0xae]),'Negotiation code bounds')
    parts=layout(cart)
    edits=[(0x6c0000+p,bytes(2),parts.pop(p)) for p in (0x6240+2*i for i in SPECIAL)]
    edits.extend(f.guarded(cart,parts))
    def replace(pos,new):
        edits.append((pos,cart[pos:pos+len(new)],new))
    replace(0x44b72,bytes.fromhex('8e4b')*10)
    replace(0x44b8e,code[:0x7b])
    replace(0x44c3c,code[0xae:])
    # Relocate the name directory without changing the instruction lengths.
    flags=['FUNDS','PANELS']
    old=f.name_entry.assemble('trade_labels',defines=flags)
    new=f.name_entry.assemble('trade_labels',defines=flags+['OWNERS'])
    check(len(new)==len(old),'Property code length')
    for i,(a,b) in enumerate(zip(old,new)):
        if a!=b:
            edits.append((0x6c1b00+i,bytes([a]),bytes([b])))
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,mode):
    return ROOT/r.sha(cart)[:8]/mode


def capture(cart,mode):
    if mode=='owners':
        return f.teak_trade.capture(folder(cart,mode),cart,script='trade_firms.lua',extra=dict(
            RS_FIRMS='grid',RS_COMPANY_COUNT='255',RS_TRADE_SCRIPT=str(r.TEST/'business.lua')))
    keys=ROUTES.get(mode,ROUTES['capital'])
    f.teak_trade.capture(folder(cart,mode),cart,script='trade_actions.lua',
        extra=dict(RS_PANEL='learned' if mode=='smile' else mode,RS_PANEL_KEYS=keys,
            RS_TRADE_SCRIPT=str(r.TEST/'business.lua'),RS_ACTION_SCRIPT=str(r.TEST/'trade_panels.lua'),
            RS_ACTIONS=','.join(map(str,sorted(sentences(cart)))) if mode=='matrix' else ''))
