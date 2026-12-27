"""Search Steam passages in the installed field text without inferring branch execution."""
from bisect import bisect_right
from collections import defaultdict
from contextlib import closing
from difflib import SequenceMatcher
from importlib import import_module
import json
import re
import sqlite3

from . import blackberry, cumin_progress, field_inventory, project_progress, prologue
from .remaster import check

r=blackberry.r
TOKEN=re.compile(r'\[\*[^\]]+\]')
TAG=re.compile(r'\[\*(?:end)?(?:male|female|julian|thomas|sarah|ellen|mikhail|khalid|catalina|monica)\]')
DELEGATED={0x85d:(0x977,),0xa77:(0x972,),0xa8f:(0x972,),0x5cc:tuple(blackberry.story.duke.SITES)}
EARLY=('training fusion residents town_choices voyages recruits fairies captain launch anchors '
       'shorts moses professor minstrel contracts dragon east huang').split()


def compact(text):
    return ''.join(text.replace('⏸','').split())


def bindings():
    groups=[]
    ledger={}
    cumin_progress.render(history=groups,ledger=ledger)
    check(ledger==json.loads((r.WORK/'cumin/coverage.json').read_text()) and ledger['build']=='Blackberry',
          'Changed coverage ledger')
    events=set(ledger['scripts'])
    records=set(ledger['records'])
    source=defaultdict(set)
    grouped=defaultdict(set)
    for ids,lines in groups:
        for n in lines:
            (source if len(ids)==1 else grouped)[n].update(ids)
    for i,n in zip(prologue.IDS,prologue.LINES):
        source[n].add(i)
    for name in [*EARLY,*(b.module for b in project_progress.STORY_BUILDS)]:
        index=import_module('.'+name,__package__).LINES
        for i,lines in index.items():
            for n in (lines,) if isinstance(lines,int) else lines:
                if n in records:
                    source[n].add(i)
    check(source.keys()|grouped.keys()==records and len(records)==3022 and len(events)==1220,
          'Incomplete source index')
    archive,_=field_inventory.town_choices.archive()
    starts=[e['start'] for e in archive]
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        messages={n:en for n,en in db.execute('select line,en from messages') if n in records}
        # A short Japanese string can recur in many scripts. Only use the match
        # to narrow an existing group, never to override a direct source binding.
        for n,p,z in db.execute('select line,offset,size from candidates'):
            if n in grouped:
                i=bisect_right(starts,p)-1
                if i in grouped[n] and p+z<=starts[i]+archive[i]['length']:
                    source[n].add(i)
    check(messages.keys()==records,'Steam ledger mismatch')
    index={n:sorted(source[n] or grouped[n]) for n in records}
    check(set().union(*map(set,index.values()))<=events,'Foreign script')
    # The early release credited both sides of the cabin sequence together.
    # A repeated Japanese byte sequence in 4BF is weaker than the original bounds.
    from . import larkspur_storm as storm
    for n,(a,b) in storm.source(storm.parent()).items():
        where,=[i for i,(lo,hi) in storm.BOUNDS.items() if lo<=a<b<=hi]
        index[n]=[where]
    return messages,index


def excerpt(text,needle):
    # Keep a readable context including nearby words, even for a failed equality check.
    if not needle:
        return text[:180]
    visible=[i for i,c in enumerate(text) if not c.isspace() and c!='⏸']
    body=compact(text)
    start=body.find(needle)
    if start<0:
        m=SequenceMatcher(None,needle,body,autojunk=False).find_longest_match()
        start=max(0,m.b-m.a)
    return text[visible[max(0,start-15)]:visible[min(len(visible)-1,start+len(needle)+15)]+1] if visible else ''


def special(cart,messages,flat,calls):
    """Validate the exceptions with independent source and installed evidence."""
    from . import professor, yew_caldawing as wing, pidona_port as port
    cases={}
    def record(n,i,status,note,reading):
        cases[n]=status,i,note,reading
    dance=''.join(messages[n] for n in professor.DANCE)
    check(0x7a6 in calls[0x5b8] and compact(dance)==flat[0x7a6],'Changed timed sequence')
    for n in professor.DANCE:
        record(n,0x7a6,'Called script','All 63 timed fragments match in order.',messages[n])
    for n,old,new in [(53373,'I saw here,','I was here,'),(53392,"e've","We've"),
                       (64869,'Vangaurd','Vanguard')]:
        i=0x51e if n==64869 else 0x8c
        corrected=messages[n].replace(old,new)
        check(messages[n].count(old)==1 and compact(corrected) in flat[i],'Check logged correction')
        record(n,i,'Logged correction',f'Already installed · {old} → {new}',corrected)
    for n,i in [(27840,0xa89),(27849,0xa8a),(28485,0xaa5),(28494,0xaa6)]:
        text=messages[n]
        check(text.startswith('. ') and compact(text[2:]) in flat[i],'Workshop suffix')
        record(n,i,'Joined text','The item panel supplies the preceding punctuation. Review the join.',text[2:])
    first,last=messages[44002].split('⏸\n')
    check(compact(first) in flat[0x22] and compact(last) in flat[0x20],'Split introduction')
    record(44002,0x20,'Joined text','022 supplies the introduction only on first meeting.',first+' '+last)
    detail=wing.compile_events()
    for pc,key in [(wing.START,'script'),(wing.SHARED,'shared'),(0x536200,'masks')]:
        check(cart[pc:pc+len(detail[key])]==detail[key],'Shared forest line or enemy mask')
    for n,pages in [(60840,wing.PAGES[:1]),(60829,wing.PAGES[1:])]:
        text=' '.join(line for page in pages for line in page)
        check(compact(text)==compact(messages[n]),'Forest wording')
        record(n,0x851,'Joined text','850 and 851 share a row. The enemy uses a separate mask.',text)
    slots=port.source()
    masks=b''.join(port.ticket_masks(name,len(raw.rstrip(b'P'))) for _,raw,name in (slots[i] for i in port.SLOTS))
    check(cart[port.MASKS:port.MASKS+len(masks)]==masks,'Pidona destination masks')
    record(63605,0x4f6,'Joined text','Place mask and fare digits are separate.',f'{port.DEST[0]}: {port.FARES[0]}')
    from . import batch, camp_supplies, name_window
    for pc,text,k,z in [(0x6748c0,'Monika!?',0,3),
                        (0x67ea20,"Godwin's main forces were",0,5),
                        (camp_supplies.CODE+64,camp_supplies.layout()[61252][4][0],6,11)]:
        masks=name_window.default_masks(text,batch.FONT,12)[64*k:64*z]
        check(cart[pc:pc+len(masks)]==masks,f'Shared row masks {pc:06X}')
    for n,i,slot in [(59057,0x845,'Monika!?'),(61252,0x853,'Podorui, either'),(62887,0x412,"Godwin's main")]:
        line=messages[n].replace(slot,'@')
        check(slot in messages[n] and compact(line) in flat[i],f'Native insertion at {n}')
        record(n,i,'Substitution','Separate renderer at @. Check the live result in context.',line)
    return cases


def compare(cart,texts,references):
    messages,index=bindings()
    calls=defaultdict(set)
    for target,parents in references.items():
        for i in parents:
            if target in texts:
                calls[i].add(target)
    flat={i:compact(v) for i,v in texts.items()}
    letters={i:''.join(c for c in v.casefold() if c.isalnum()) for i,v in flat.items()}
    known=special(cart,messages,flat,calls)
    repeated=defaultdict(list)
    results=[]
    for n,en in sorted(messages.items()):
        ids=index[n]
        targets=sorted({j for i in ids for j in DELEGATED.get(i,(i,))})
        check(targets and set(targets)<=texts.keys(),f'No installed script for {n}')
        linked=sorted(set().union(*(calls[i] for i in targets))-set(targets))
        needle=compact(en)
        repeated[needle].append(n)
        parts=[compact(v) for v in TOKEN.split(en) if compact(v)]
        words=''.join(c for c in needle.casefold() if c.isalnum())
        hit=[i for i in targets if needle in flat[i]]
        if TAG.search(en):
            status='Branch'
        elif TOKEN.search(en):
            status='Substitution'
        elif hit:
            status='Text found' if len(ids)==1 else 'Group hit'
        elif any(needle in flat[i] for i in linked):
            hit=[i for i in linked if needle in flat[i]]
            status='Called script'
        elif words and any(words in letters[i] for i in targets):
            status='Case or punctuation'
        else:
            status='Inspect'
        search=targets+linked if status in ('Branch','Substitution','Called script') else targets
        fragments=[s for s in parts if not any(s in flat[i] for i in search)]
        if status=='Inspect':
            elsewhere=[i for i,v in flat.items() if needle in v]
            if elsewhere:
                status='Other script'
        else:
            elsewhere=[]
        key=max(fragments or parts,key=len,default='')
        def score(i):
            v=flat[i]
            if key in v:
                return len(key)
            return SequenceMatcher(None,key,v,autojunk=False).find_longest_match().size
        event=hit[0] if hit else max(search,key=score)
        note=''
        if n in known:
            status,event,note,context=known[n]
            elsewhere=[]
            fragments=[]
        else:
            context=excerpt(texts[event],key)
        if n==48473:
            note='Ship cabin · original bytes locate this passage in 4BE. The neighboring 4BF shares the release group.'
        results.append(dict(line=n,status=status,events=[f'{i:03X}' for i in ids],event=f'{event:03X}',
                            steam=en,context=context,note=note,elsewhere=[f'{i:03X}' for i in elsewhere],
                            fragments=len(parts),unmatched=len(fragments),hits=sum(flat[i].count(needle) for i in hit)))
    for row in results:
        row['shared']=[n for n in repeated[compact(row['steam'])] if n!=row['line']]
    return results
