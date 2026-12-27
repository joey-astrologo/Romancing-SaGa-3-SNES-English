"""Khalid's Battle Prep screen, including the two high-resolution help lists."""
from contextlib import closing
import sqlite3
from . import heliotrope as base,checkpoint,army_forms as forms,army_calls as calls,army_castle,latin,batch,name_entry
from .remaster import check

r,raw,word=base.r,forms.raw,forms.word
ROOT=r.WORK/'tactics'
CODES={**name_entry.CODES,'’':0x6c,'?':0x6d}
FONT={**batch.FONT,'+':(batch.FONT['±'][0],batch.FONT['±'][1][:10])}
TABLE=0x4f60
CODE=0x7420
BANK=0x4e0000
DRAFTS={0:'These are my tactics...',14:'Hold the line with a small force and spare the rear guard.',
        19:'Do nothing.'}


def source(cart):
    check(r.sha(cart[0x3db000:0x3db826])=='7846bf1fbdaab5489d1c2f4c80d83592b280a75fb5bda5ea698b9e174527e5dd','Tactics sources')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        data={(c,i):s for c,i,s in db.execute("select category,id,en from strings where category like 'army_%' or category='system'")}
        names={i:s for i,s in db.execute("select slot,unity_en from slots where category='characters' and slot<96")}
    def system(i):
        return data['system',i].strip()
    text={**DRAFTS,1:system(1141)+'\n'+system(1142),2:system(1141)+'\n'+system(1143)}
    for i in range(1,12):
        text[i+2]=data['army_formation_help',i]
    for i in range(12,16):
        text[i+3]=f'Formation {i}'
    for slot,idx in enumerate(calls.rosemary_orders.IDS[1:45],1):
        # Slot 24 is the SFC trebuchet unit. The arrow and rock help
        # in slots 23 and 24 agree with the English Steam descriptions.
        text[slot+19]=data['army_order_help',idx or 34].strip()
    check(set(text)==set(range(64)) and len(names)==96,'Tactic sources')
    return text,names,(system(1145),system(1146)),army_castle.roles(cart),system(1140)


def width(s):
    return sum(latin.letter(ch,FONT)[1] for ch in s)


def wrap(s):
    if '\n' in s:
        a,b=s.split('\n')
    elif width(s)<=222:
        a,b=s,''
    else:
        options=[(s[:k],s[k+1:])for k,ch in enumerate(s) if ch==' ']
        a,b=min(options,key=lambda pair:max(map(width,pair)))
    check(max(width(a),width(b))<=222,'Long help '+s)
    return a,b


def pixels(s,n,center=False):
    if not s:
        return set()
    left=(16*n-width(s)+1)//2 if center else 0
    ink={(x-1+left,y)for x,y in latin.compose(s,FONT)[0]}
    check(all(0<=x<16*n and 0<=y<16 for x,y in ink),'Oversize '+s)
    return ink


def cells(s,n,center=False,shift=0):
    data=bytearray(n*32)
    for x,y in pixels(s,n,center):
        x+=shift
        check(x<16*n,'Cell shift')
        data[x//16*32+y//8*16+(x//8%2)*8+y%8]|=128>>(x%8)
    return bytes(data)


def changes(cart):
    check(r.sha(cart)==base.SHA,'Wrong tactics parent')
    check(r.sha(cart[0x5b264:0x5c075])=='fb07106a9f1de5b52fde006cb35c4f4fe8321fdaf218b7d3e656b18786d196b7','Tactics reader')
    check(r.sha(cart[0x5f5be:0x5f65d])=='6dbe8d6988d457e7bc784573b7b7aaa5ef37183998d791237f75366b7085e80d','Menu map')
    text,names,labels,ranks,suffix=source(cart)
    stock=r.rom_bytes()
    gaps=[]
    for a,z in [(0x1000,0x8100),(0x9000,0xc800),(0xd480,0xff00)]:
        gaps+=checkpoint.mirror_gaps(stock,cart,0x4e,a,a+1,span=(a,z))
    edits=[]
    def put(pc,data):
        edits.append((pc,cart[pc:pc+len(data)],bytes(data)))
    def replace(addr,end,data):
        check(len(data)<=end-addr,'Routine length '+hex(addr))
        put(addr,data.ljust(end-addr,b'\xea'))
    def reserve(pos,n):
        a,z=next((a,z) for a,z in gaps if a<=pos and pos+n<=z)
        gaps.remove((a,z))
        gaps.extend([(a,pos),(pos+n,z)])
    table=bytearray(0x5360-TABLE)
    code=name_entry.assemble('tactics')
    reserve(TABLE,len(table))
    reserve(CODE,len(code))
    put(BANK+CODE,code)
    used={}
    def store(data):
        if data not in used:
            pos=checkpoint.fit(gaps,len(data))
            put(BANK+pos,data)
            used[data]=pos
        return word(used[data])
    def entry(addr,i,data):
        k=addr+2*i-TABLE
        check(0<=k<=len(table)-2 and not any(table[k:k+2]),'Table collision')
        table[k:k+2]=store(data)
    def row(addr,i,data):
        entry(addr,i,b''.join(store(data[k:k+32])for k in range(0,len(data),32)))
    for i,s in text.items():
        row(TABLE,i,b''.join(cells(line,14)for line in wrap(s)))
    lists=calls.names(cart)
    for i,s in lists[67].items():
        row(0x4fe0,i,cells(s,6,True))
    for i in range(32):
        row(0x5042,i,cells(lists[6].get(i,'Test'),6,True))
    row(0x5082,0,b''.join(cells(s,4) for s in labels)+cells('Page',3,False,20))
    def encode(s):
        return bytes(CODES[ch] for ch in s)+b'\0'
    for i,s in enumerate(ranks):
        entry(0x5084,i,encode(s+' '))
    for i,s in names.items():
        entry(0x5094,i,encode(s))
    entry(0x5154,0,encode('’s '+suffix))
    for ch,num in CODES.items():
        ink,advance=latin.letter(ch,FONT)
        entry(0x5160,num,bytes([advance]+[sum(128>>x for x,v in ink if v==y)for y in range(16)]))
    put(BANK+TABLE,table)
    # C5:BFFD and C5:C039 dispatch orders and formations. Keep FF blanks.
    for pc,dest in [(0x5c00b,0x4fe0),(0x5c047,0x5042)]:
        check(cart[pc:pc+2]==raw('0a0a'),'List index')
        replace(pc,pc+26,raw('0a aa bf')+word(dest)+raw('4e aa a90600 8506 2220744e fa2860'))
    # Use both pairs of the heading map records for the English words.
    for pc,start in [(0x5f5be,0x384),(0x5f5ca,0x394),(0x5f613,0x384),(0x5f62c,0x394)]:
        check(cart[pc+2:pc+4]==raw('02ff')and cart[pc+8:pc+12]==raw('01ff2a00'),'List headers')
        # The focused cursor occupies the two cells before the list.
        if pc>=0x5f613:
            shift=2 if pc==0x5f613 else 1
            for pos in (pc,pc+6):
                put(pos,bytes([cart[pos]-shift]))
        put(pc+4,word(start))
        put(pc+8,raw('02ff')+word(start+8))
    # The final three heading cells hold Page, before the native
    # current/maximum counters. Keep the arrow off the last digit.
    put(0x5bdda,b'\x08')
    put(0x5bdea,word(0x3a4))
    replace(0x5b314,0x5b333,raw('c220 a9203c 8d242b a9c002 8d262b 640a a90b00 8506 af82504e aa 2220744e'))
    # The native help dispatcher has already cleared both rows and checked FF.
    replace(0x5ba7e,0x5bac5,raw('2200774e 48 a95033 8d242b a90007 8d262b 6410 a96a02 850e e220 a9058508 a90e850c 204ed8 e608e608 204ed8 c220 fa 640a a91c00 8506 2220744e 2055f9 a9208d252b'))
    # Draw and map one centered banner with the live name and rank.
    replace(0x5bb24,0x5bbbb,raw('e220 a90a8506 a9028508 a41a840a a000008410 a0b003840e a90c850c 204ed8 a90a8508 a9028509 6407 a90c8506 209de6 2055f9 60'))
    replace(0x5b361,0x5b38e,raw('2260754e'))
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
