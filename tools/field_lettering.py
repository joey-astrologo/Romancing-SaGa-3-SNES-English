"""Read the installed Bold blocks in address order, independent of the layout compiler."""
from collections import Counter
from . import batch, citron_scene, field_inventory as field, field_speakers, hoard, latin, prologue
from .remaster import check

LETTERS=tuple(batch.FONT)
# A two-pixel space in the optional military report.
SPACE=0xd6
SPECIAL={0x551:{9:'4e03294e0128'},0x56b:{54:'4e024e0146',62:'4e024e0146'}}


def substitutions(event,raw):
    """Return a readable template and the test values for its single live slot."""
    if event in hoard.ITEMS:
        for tag in '@#%':
            if hoard.MARKS[tag] in raw:
                raw=raw.replace(hoard.MARKS[tag],b'\xff')
                return 'Item',raw,[hoard.substitute(tag,i) for i in range(255)]
        raise ValueError('Unknown item binding')
    if 253 in raw and event not in citron_scene.MEMBERS:
        check(event in (*hoard.MONEY,*citron_scene.STATS,0x5a7,0x5ab),'Unknown number reader')
        cap=255 if event in citron_scene.STATS[1:] else 65535
        # All decimal digits have equal advances. Include both extremes of each length.
        check(len({batch.width(c) for c in '0123456789'})==1,'Revisit digit bounds')
        values=sorted({0,cap,*[n for i in range(5) for n in (10**i-1,10**i) if n<=cap]})
        return 'Number',raw.replace(b'\xfd',b'\xff'),list(map(str,values))
    return 'Name',raw.replace(b'\xfe',b'\xff').replace(b'\xfd',b'\xff'),[
        'I','Luna','JulianA','Monika','WWWWWWWW']


def template(event,pc,raw,cells):
    kind,data,values=substitutions(event,raw)
    check(data.count(255)==1 and all(128<=c<SPACE or c==255 for c in data),'Invalid live row')
    line=''.join('@' if c==255 else LETTERS[c-128] for c in data)
    def ink(value):
        pixels,_=latin.compose(line.replace('@',value),batch.FONT)
        return max((x for x,y in pixels),default=-1)+1
    width,value=max((ink(v),v) for v in values)
    check(width<=16*cells,f'Clipped {kind} in {event:03X} at {pc:06X} · {line} · {value}')
    return dict(event=f'{event:03X}',pc=f'{pc:06X}',kind=kind,line=line,example=value,
                values=len(values),ink=width,room=16*cells)


def validate_skips(event,data,ops):
    """Allow branches onto a decoded boundary or the shared final byte of a known skip."""
    count=0
    for p,marked in ops.items():
        if marked or data[p]!=0x4e:
            continue
        count+=1
        dest=p+2+data[p+1]
        if dest in ops or dest==len(data):
            continue
        pattern=bytes.fromhex(SPECIAL.get(event,{}).get(p,''))
        check(pattern and data.startswith(pattern,p) and dest==p+len(pattern)-1 and dest+1 in ops,
              f'Skip into operand at {event:03X}+{p:X}')
    return count


def gates(event,data,ops):
    """Both exits from a three-byte test must start on command boundaries."""
    count=0
    for p,marked in ops.items():
        if not marked and data[p] in (0x33,0x45):
            check(p+3 in ops and (p+5 in ops or p+5==len(data)),f'Misaligned test at {event:03X}+{p:X}')
            count+=1
    return count


def decode(event,start,data,ops,live,joins,counts):
    # Positions come from the selected marker bits, never from a blind search for $50.
    text=[]
    prev=None
    pending=None
    span=0
    def finish():
        if pending:
            live.append(template(event,*pending))
    for p,marked in ops.items():
        if not marked:
            op=data[p] if data[p]!=0x4f else 0x4f00+data[p+1]
            if op in field.windows.SUBSTITUTIONS:
                counts['native substitutions']+=1
                text.append('@')
            elif op in (0x24,0x2c,0x2e,0x26):
                text.append('\n')
            continue
        j=p+1
        while j<len(data) and data[j]>=128:
            j+=1
        raw=data[p+1:j]
        index=data[p]-80
        check(0<=index<16,'Bad marker')
        if raw.startswith(b'\xff'):
            if not index:
                finish()
                pending=[start+p,raw[1:],0]
                _,body,_=substitutions(event,raw[1:])
                text.append(''.join(LETTERS[v-128] if v<SPACE else '@' for v in body))
            check(pending and pending[1]==raw[1:] and pending[2]==index,'Broken live row sequence')
            pending[2]+=1
            counts['live blocks']+=1
            prev=None
            continue
        finish()
        pending=None
        if not raw:
            check(not index and event in (0x846,0x849,0x84a),'Unexpected empty marker')
            counts['empty blocks']+=1
            prev=None
            continue
        check(max(raw)<SPACE or (event==0x977 and max(raw)==SPACE),'Foreign Bold glyph')
        counts['fixed blocks']+=1
        x=-index
        first=raw[0]
        adjacent=prev and prev[0]==p
        seam=prev and prev[1:]==(first,x+16)
        if seam:
            span+=1
            counts['seams']+=1
            if not adjacent:
                counts['interrupted seams']+=1
        elif prev and adjacent:
            # A block can begin a separate line or be spaced deliberately.
            _,code,pos=prev
            check(code in (128,SPACE) or pos+batch.WIDTHS[code-128]<=16,'Lost continuation')
            check(first in (128,SPACE) or x>=-1,'Clipped leading letter')
        if not seam:
            span=1
        counts['longest run']=max(counts['longest run'],span)
        check(span<=14,f'Overlong continuous Bold line at {start+p:06X}')
        if not seam and index and first not in (128,SPACE):
            joins.append([f'{event:03X}',f'{start+p:06X}',data[max(p-5,0):p].hex(),index])
        for k,code in enumerate(raw):
            char=' ' if code==SPACE else LETTERS[code-128]
            check(x<16 or char==' ',f'Invisible glyph at {start+p:06X}')
            if not (k==0 and seam) and (x>=0 or k==0):
                text.append(char)
            if char!=' ' or x<16:
                prev=(j,code,x)
            x+=2 if code==SPACE else batch.WIDTHS[code-128]
    # The final 't' crosses a subroutine return. The shared row and its
    # continuation in 851 are compared byte for byte in translation_sources.
    if event==0x850:
        check(prev==(len(data),128+batch.CODES['t'],13),'Changed shared forest seam')
    elif prev and prev[0]==len(data):
        _,code,pos=prev
        check(code in (128,SPACE) or pos+batch.WIDTHS[code-128]<=16,f'Truncated final letter {event:03X} {prev}')
    finish()
    return ''.join(text)


def read(cart,*,references=None):
    commands={}
    residual,stats=field.scan(cart,commands=commands,references=references)
    spans=field.spans(cart)
    for regions,_,marks in field_speakers.sources():
        for i,(a,b) in regions.items():
            check(i not in commands,'Duplicate speaker')
            commands[i]={p-a:True for p in sorted(marks) if a<=p<b}
            spans[i]=a,b
    live,joins,counts=[],[],Counter()
    texts=dict(zip(prologue.IDS,prologue.PAGES))
    for i,ops in commands.items():
        a,b=spans[i]
        data=cart[field.offset(a):field.offset(a)+b-a]
        counts['skips']+=validate_skips(i,data,ops)
        counts['tests']+=gates(i,data,ops)
        texts[i]=decode(i,a,data,ops,live,joins,counts)
    counts['residual scripts']=len(residual)
    counts['blocks']=sum(counts[k+' blocks'] for k in ('fixed','empty','live'))
    check(counts['blocks']==stats['marked']+312,'Unaccounted lettering')
    return texts,dict(counts=dict(counts),live=live,joins=joins,
                      native={f'{i:03X}':len(v) for i,v in residual.items()})
