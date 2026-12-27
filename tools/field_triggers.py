"""References from map zones and F8 movement orders outside the field archive."""
from collections import Counter,defaultdict
import struct
from . import field_inventory as audit,citron_scene as stats
from .remaster import check

BASE=0x380000
SHIP=(0xae6,0xae8,0xaea,0xaec,0xaee,0xaf0)
SINGLE={0x1c,0x1f,0x20,0x22,*range(0x24,0x2c),0x2e,0x2f,0x30,0x32,0x33,0x3a,0x3b,
        0x3e,0x42,0x43,0xff}
TRIPLE={9,0x16,0x1a,0x21,0x23,0x41}


def movements(cart):
    table=struct.unpack_from('<640H',cart,BASE)
    check(table==tuple(sorted(table)) and table[0]==0xe105 and table[-2:]==(0xff44,0xff44),
          'Movement bounds')
    handlers=struct.unpack_from('<68H',cart,0x70aa)
    operations=Counter()
    starts=set()
    jumps=set()
    calls=[]
    for i,(pos,end) in enumerate(zip(table,table[1:])):
        while pos<end:
            starts.add(pos)
            k=cart[BASE+pos]
            size=1 if k in SINGLE else 3 if k in TRIPLE else 2
            check((k==255 or k<len(handlers) and k!=0x40) and pos+size<=end,'Movement boundary')
            if not operations[k] and k!=255:
                p=handlers[k]
                # Most handlers call one of three cursor increments at C0:5740.
                sig=b'\x60' if k==0x3b else bytes((0x20,(0x40,0x4c,0x5d)[size-1],0x57))
                check(sig in cart[p:p+26],f'Movement width {k:X}')
            operations[k]+=1
            if k==8:
                jumps.add(table[i]+cart[BASE+pos+1])
            if k==0x16:
                target=struct.unpack_from('<H',cart,BASE+pos+1)[0]&4095
                check(target<0x27e and table[target]<table[target+1],'Movement transfer')
            if k in (9,0x41):
                command=int.from_bytes(cart[BASE+pos+1:BASE+pos+3],'big')
                if command<0xc00:
                    calls.append((i,pos,k,command))
            pos+=size
    check(jumps<=starts,'Movement jump into operand')
    check([(i,c)for i,_,_,c in calls if i>=0x274]==list(enumerate(SHIP,0x274)),'Ship orders')
    return calls,operations


def verify(cart):
    stock=audit.r.rom_bytes()
    zones=[]
    old=[]
    check(list(stats.actors(cart,triggers=zones))==list(stats.actors(stock,triggers=old)) and zones==old,
          'Changed map zones or actors')
    for a,z in ((0x3e85,0x3ee1),(0xa9ac,0xa9c9),(0x5740,0x576c),(0x678f,0x67fd),(0x70aa,0x7132),
                (0x380000,0x380500),(0x38e105,0x38ff44)):
        check(cart[a:z]==stock[a:z],f'Changed movement or zone code {a:X}')
    calls,ops=movements(cart)
    targets={j for _,_,_,j in calls}|{j for _,_,j in zones}
    spans=audit.spans(cart)
    entries,_=audit.town_choices.archive()
    native=targets-spans.keys()
    visited=set()
    pending=list(native)
    text=set()
    while pending:
        i=pending.pop()
        if i in visited or i in spans:
            continue
        visited.add(i)
        e=entries[i]
        p=e['start']
        check(e['length'] and stock[p:p+e['length']]==cart[p:p+e['length']],f'Native trigger {i:03X}')
        for op,args,_ in e['ops']:
            if audit.windows.Op(0,op).glyph:
                text.add(i)
            if op in (-1,-2,0x30,0x32):
                pending.extend(args)
    check(text=={0x572}-spans.keys(),'Unexpected native trigger text')
    check(all(not entries[i].get('empty') for i in targets),'Trigger refers to reused slot')
    by_script=defaultdict(list)
    for i,p,k,j in calls:
        by_script[f'{j:03X}'].append(f'{i:03X} at F8:{p:04X}')
    for start,p,j in zones:
        by_script[f'{j:03X}'].append(f'zone {start:04X} at F8:{p&65535:04X}')
    return dict(operations=sum(ops.values()),queued=ops[9],interaction=ops[0x41],
                movement_calls=len(calls),zones=len(zones),targets=len(targets),
                native=sorted(f'{i:03X}' for i in native),native_paths=len(visited),
                literal=sorted(f'{i:03X}' for i in text),references=dict(sorted(by_script.items())))


def indirect(cart,commands):
    """Check the relative random destinations and the queued menu action words."""
    entries,_ = audit.town_choices.archive()
    spans = audit.spans(cart)
    stock = audit.r.rom_bytes()
    check(cart[0x3b62:0x3b64] == b'\xed\x2e' and cart[0x2eed:0x2f14] == stock[0x2eed:0x2f14]
          and cart[0x2ea3:0x2eed] == stock[0x2ea3:0x2eed], 'Changed destination handlers')
    def native(i):
        entry = entries[i]
        a = entry['start']
        b = a+entry['length']
        check(i not in spans and cart[a:b] == stock[a:b], f'Changed native destination {i:03X}')
        return entry.get('ops',())
    ranges = {}
    tables = {}
    for i,e in enumerate(entries):
        ops = e.get('ops',())
        original = [args[0] for k,args,_ in ops if k==0x4f16]
        actions = [list(args) for k,args,_ in ops if k==0x30]
        if i in commands:
            a,b = spans[i]
            d = cart[audit.offset(a):audit.offset(a)+b-a]
            found = []
            queued = []
            for p,marked in commands[i].items():
                if marked:
                    continue
                if d[p:p+2]==b'\x4f\x16':
                    found.append(d[p+2])
                elif d[p]==0x30:
                    check(len(queued)<len(actions),'Extra queued menu')
                    count = len(actions[len(queued)])
                    queued.append(list(struct.unpack_from(f'>{count}H',d,p+1)))
            check(found==original and queued==actions, f'Changed indirect routing {i:03X}')
        elif original or actions:
            native(i)
        if original:
            ranges[i] = original
        if actions:
            tables[i] = actions
    check(len(ranges)==9 and sum(map(len,ranges.values()))==10 and
          set(tables)=={0x478,0x4f6,0x528,0xbfb}, 'Unexpected conditional transfers')
    # Zero continues in the caller. Other values are offsets from the current ID.
    targets = {i+j for i,limits in ranges.items() for j in range(1,max(limits))}
    control = targets - spans.keys()
    check(control=={0x5bd,0x5be,0x5bf},'Unknown native random target')
    check(all(any(commands[i].values()) for i in targets-control),'Missing random dialogue')
    for i in (0x5bc,*control):
        calls = {j for k,args,_ in native(i) if k in (-1,-2) for j in args}
        check(calls==set(range(0x5c0,0x5c4)), 'Professor encounter order')
    # Unselected destinations either execute original game logic or return immediately.
    native_actions = {j for rows in tables.values() for row in rows for j in row if j<0xc00 and j not in spans}
    for i in native_actions | set(range(0x5c0,0x5c5)):
        check(not any(audit.windows.Op(0,k).glyph for k,_,_ in native(i)),
              f'Native action with lettering {i:03X}')
    return dict(random_sites=sum(map(len,ranges.values())),random_targets=len(targets),
                random_text=len(targets-control),menu_tables=sum(map(len,tables.values())),
                queued_words=sum(len(row) for rows in tables.values() for row in rows))
