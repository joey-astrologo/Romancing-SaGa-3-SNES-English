"""Reconcile the original Japanese byte matches left outside the Damson story count."""
from bisect import bisect_right
from collections import Counter,defaultdict
from contextlib import closing
from functools import lru_cache
import json
import sqlite3

from . import batch,field_inventory as scan,field_progress,impostor
from .remaster import check

r=scan.r
ROOT=r.WORK/'bilberry'
LEDGER='c02e788ec7fa84286d2c1a3cf61d6612ffa6eae25b11964c5bad7ca9cd9528ca'
# The matched Japanese string is embedded in a different line in each case.
CONTEXT={
    (19621,0x1e):'from the beginning', (21431,0x68):'and run?',
    (50549,0x6ab):'I apologize for not expressing my gratitude.',
    (7818,0x5b0):'I have a new prototype', (7818,0x5cf):'the tournament',
    (82475,0x65c):"Don't instigate", (82475,0x722):'return to Sinon',
    (82475,0x84c):'I need...a horse!', (82475,0xa2b):"I won't let you fall"}
TRIAL={0x572,0x5cc,0x5d0}
PORTS={38742,57959,63644,81055}
ODD={0x8d:0xa69,0x8e:0xa6a,0xbf:0x9a8,0x4f5:0x924,0x58a:0x70c,0x58b:0x70d,
     0x803:0x803,0x8cc:0xa77,0x98f:0x8cb}


def norm(text):
    return ''.join(text.replace('⏸','').replace('・','').split()).casefold()


def fixed_text(data,commands):
    """Read fixed Bold letters once across tile seams. Never guess a variable expansion."""
    alphabet=tuple(batch.FONT)
    chars=[]
    for p,marked in commands.items():
        if not marked:
            continue
        x=0x50-data[p]
        j=p+1
        while j<len(data) and data[j]>=128:
            code=data[j]-128
            if code>=len(alphabet):
                chars.append('@')
                break
            if x>=0:
                chars.append(alphabet[code])
            x+=batch.WIDTHS[code]
            j+=1
    return ''.join(chars)


def numbers(groups,entries,messages,matches):
    # The six kana encode A–F in these three-character strings. Steam's mes
    # labels give a separate cross-check on the identified number series.
    check(groups['unconfirmed']==ODD.keys(),'Unexpected three-symbol group')
    codes=(*range(0x2300,0x230a),0x54,0xc8,0x5c,0xc5,0x52,0x6c)
    for i,number in ODD.items():
        check([op for op,_,_ in entries[i]['ops']]==[codes[int(c,16)]for c in f'{number:03x}'],
              'Changed numeric pattern')
    exact=set()
    for n,i,_,_ in matches:
        if i not in ODD:
            continue
        label,_,en=messages[n]
        if label==f'mes{ODD[i]:03x}':
            exact.add(i)
        check(not en or en.startswith('@') or en==messages[n][1],'Unexpected translated triple')
    check(exact=={0x8d,0x8e,0x58a,0x58b,0x8cc,0x98f},'Irregular Steam indices')
    return sorted(f'{i:03X}'for i in exact)


def collect():
    raw=(ROOT/'damson.json').read_bytes()
    check(r.sha(raw)==LEDGER,'Wrong baseline coverage')
    log=json.loads(raw)
    records=set(log['records'])
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        messages={n:(label,jp,en)for n,label,jp,en in db.execute('select line,label,ja,en from messages')}
        rows=db.execute('select line,offset,size from candidates order by offset,line').fetchall()
    entries,_=scan.town_choices.archive()
    pos=[e['start'] for e in entries]
    current=defaultdict(list)
    matches=[]
    for n,p,z in rows:
        i=bisect_right(pos,p)-1
        check(i>=0 and p+z<=pos[i]+entries[i]['length'],'Cross-event source match')
        if n in records:
            current[i].append((n,p,z))
        else:
            matches.append((n,i,p,z))
    groups=field_progress.original_inventory(set(log['scripts']))
    return messages,entries,current,matches,groups


def verify(cart,commands):
    messages,entries,current,matches,groups=collect()
    unconfirmed=numbers(groups,entries,messages,matches)
    spans=scan.spans(cart)
    stock=r.rom_bytes()
    nums=groups['unconfirmed']|groups['indexed']
    @lru_cache(None)
    def text(i):
        extra={0xb59:tuple(impostor.SPANS),0xa77:(0x972,),0xa8f:(0x972,)}
        result=[]
        for j in (i,*extra.get(i,())):
            if j in (0xa77,0xa8f):
                a=entries[j]["start"]
                check(cart[a:a+3]==bytes.fromhex("260972"),"Missing forge helper")
                continue
            a,z=spans[j]
            d=cart[scan.offset(a):scan.offset(a)+z-a]
            result.append(fixed_text(d,commands[j]))
        return norm(' '.join(result))
    def seen(i,s):
        phrase=norm(s.replace('[*NPCname $06]','Monika'))
        return phrase and phrase in text(i)
    def classify(n,i,p,z):
        if i in nums:
            return 'number'
        if i in TRIAL:
            return 'Loquat'
        if i in (0x48e,0x48f):
            return 'dormant'
        if i>=0xb74:
            check(i in (0xb8f,0xb9a,0xba0,0xbf0,0xbf1,0xbf2),'Unknown speech helper')
            return 'helper'
        if n in PORTS:
            check(seen(i,'Leave.'),'Missing port exit')
            return 'port exit'
        if (n,i) in CONTEXT:
            check(seen(i,CONTEXT[n,i]) and stock[p-1]!=0x26,'Incorrect scene context')
            return 'within dialogue'
        en=messages[n][2]
        if not norm(en) or n==5832:
            check(text(i),'No host for split text')
            return 'fragment'
        if seen(i,en):
            return 'same wording'
        for alt,start,length in current[i]:
            if start<=p and p+z<=start+length and seen(i,messages[alt][2]):
                return 'other wording'
        raise ValueError(f'Unresolved Steam match {n} at {i:03X} / {p:X}')
    rows=[(n,f'{i:03X}',f'{p:06X}',classify(n,i,p,z))for n,i,p,z in matches]
    recruitment=Counter()
    for n,i,p,z in matches:
        if n==80511:
            check(stock[p-1]==0x26,'Recruitment outside menu')
            labels=[s for s in ('Add to party.','Recruit.') if seen(i,s)]
            check(len(labels)==1,'Unresolved recruitment')
            recruitment[labels[0]]+=1
    for i in (0x636,0x63b):
        check(seen(i,'Robin out!'),'Robin farewell')
    for i in (0x6e3,0x6e4):
        check(seen(i,'Talk it out.'),'Buné answer')
    from . import fusion
    for i,options in ((0x984,fusion.SHORT),(0x985,fusion.TOPICS)):
        check(all(seen(i,x) for x in options),'Anna topics')
    return dict(records=len({n for n,*_ in rows}),counts=Counter(row[-1]for row in rows),
                recruitment=recruitment,number_labels=unconfirmed,rows=rows)


def choices(cart,commands):
    """Compare command 26 sites, counting shared name lists at each original call site."""
    spans=scan.spans(cart)
    entries,_=scan.town_choices.archive()
    old=Counter({i:sum(op==0x26 for op,_,_ in e.get('ops',()))for i,e in enumerate(entries)})
    new=Counter()
    delegated=Counter()
    for i,positions in commands.items():
        a,z=spans[i]
        data=cart[scan.offset(a):scan.offset(a)+z-a]
        for p,marked in positions.items():
            if marked or data[p]!=0x26:
                continue
            new[i]+=1
            if positions.get(p+1):
                continue
            delegated[i]+=1
            if i in (0x4c2,0x4c6,0x4f6):
                check(data[p+1]==0x3b,'Place label')
            elif i==0x48e:
                check(p>0x6f and data[0x6f]==0x2e,'Discarded invitation')
            elif i==0x633:
                check(data[p+1:p+3]==bytes.fromhex('33a9'),'Speaker choice')
            else:
                q=p+1
                while not positions.get(q) and data[q] in (0x50,0xe6):
                    q+=1
                check(positions.get(q),'Indented choice')
    check(delegated=={0x48e:2,0x4c2:1,0x4c6:1,0x4f6:8,0x633:1,0x90b:2,0x95f:4},
          'Different shared menu rows')
    # Zweig's registration stays at 5CC and delegates all three rows to 7AD.
    moved = 0x7ad in spans
    if moved:
        check(cart[0x3b976d:0x3b976f]==bytes.fromhex('4e28') and
              cart[0x3b9797:0x3b9799]==bytes.fromhex('07ad'), 'Zweig menu call')
    check(new-old==({0x7ad:3} if moved else {}) and old-new=={0x494:2,0x5cc:3,0x8f9:2,0xa1a:5,0xa76:1,0xa77:1,
                                    0xa8e:1,0xa8f:1,0xb2e:5,0xb2f:6},'Unexplained menu count')
    for i,first in [(0xb2e,1),(0xb2f,0)]:
        e=entries[i]
        d=cart[e['start']:e['start']+e['length']]
        check([d[p+1:p+3]for p,k in enumerate(d)if k==0x26]==
              [bytes((0x39,j))for j in range(first,6)],'Party name list')
    a,z=spans[0xa1a]
    check(bytes.fromhex('0b2e312a2f') in cart[a:z],'Dismissal name list')
    for i,target in [(0xa76,0x970),(0xa77,0x972),(0xa8e,0x971),(0xa8f,0x972)]:
        e=entries[i]
        check(bytes([38])+target.to_bytes(2,'big') in cart[e['start']:e['start']+e['length']]
              and any(commands[target].values()),'Smith menu helper')
    for pc,labels in [(0x3b3407,[0x5364d5,0x5364ff]),(0x3c55b4,[0x53cc00,0x53cc10])]:
        check(cart[pc:pc+2]==b'\x4f\x5c' and
              all(cart[x:x+2]==b'\x26\x50' and cart[x+2]>=128 for x in labels),'Speaker menu redirect')
    return dict(original=sum(old.values()),selected=sum(new.values()),direct=sum(new.values())-sum(delegated.values()),
                delegated=sum(delegated.values()),name_rows=16,forge=4,redirects=4,trial=0 if moved else 3)
