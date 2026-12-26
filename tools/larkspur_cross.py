"""Crossed travel plans in the Loanne pub, on Carnation."""
from contextlib import closing
import sqlite3
import json
from . import carnation as b,cartridge
from .remaster import check

f,p,h,r=b.f.a.f,b.f.c,b.f.a.h,b.r
ROOT=r.WORK/'larkspur-cross'
REGIONS=((0x755870,0x755cb0,(0x46a,)),(0x755d78,0x756098,(0x47f,0x480)),(0x7560c0,0x756650,(0x473,)))
JOBS={0x46a:(49018,49036,49051,49059),0x473:(49407,49422,49449,49463,49471),
      0x47f:(49775,49787,49794,49805),0x480:(49812,49822,49834)}
PRE={49018:'4d',49036:'28',49051:'29',49059:'28',49407:'4d',49422:'28',49449:'29',49463:'28',49471:'29',
     49775:'4d28',49787:'29',49794:'282526',49798:'26',49805:'312a2a2f0480',49812:'',
     49822:'2a41000302172f4b0329',49830:'41000203172f',49834:'2a4b0429'}
POST={0x46a:'2a2a363300480003ff6e0117202b20',0x473:'2a2a363400480003ff6e0117202b20',0x47f:'',
      0x480:'2a480003033c01172040000217204000010b39400002320b39'}
FAREWELL=(('I hope that we','will cross paths','again some day.'),)
TAKE=(('Yeah.','You take care.'),)
PAGES={
 49018:(("@, I've",'decided I will journey','to Pidona.'),('Want to come?',)),
 49036:(("Ludwig and I don't",'exactly have a','pleasant history.'),('Going would be more',"trouble than it's worth.")),
 49051:(('That is most','unfortunate.'),*FAREWELL),
 49059:TAKE,
 49407:(("@, I'm",'headed north.'),("How 'bout it, want to",'come with me?')),
 49422:(('Khalid, my grandfather','has been pushing me to','continue my studies in'),
        ("Pidona. I'll be leaving",'soon. Would you care to','join me on the trip?')),
 49449:(("Ludwig and I don't",'exactly have the most','pleasant history.'),
        ("I don't think it'd be",'in either of our','best interests'),('for me to go.',)),
 49463:(('Unfortunate, but','understandable.'),*FAREWELL),
 49471:TAKE,
 49775:(("Ellen, I've decided I",'want to go to Pidona.'),),
 49787:(("I see... It's gonna",'be lonely without','you around.'),),
 49794:(('Want to come?','Farewell.'),),
 49805:(('Smell ya later,','@!'),),
 49812:(("But I can't just leave",'Sarah all alone.'),),
 49822:(("I'll come with you. I'd",'really love the chance','to see Pidona!'),),
 49834:(('Yeah, all right.',"Let's go!"),)}
NAMES={1:'Ellen',2:'Sarah',3:'Thomas',4:'Khalid',128:'Ludwig',250:'Want to come?'}
NATIVE={0x46a:(0x2404,0x248e),0x473:(0x2795,0x2847),0x47f:(0x2b35,0x2b7c),0x480:(0x2b7c,0x2be8)}


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rows=list(db.execute("""select line,ja_cells,en_cells from messages where line between 49018 and 49059
           or line between 49407 and 49471 or line between 49775 and 49834 order by line"""))
        for category,pairs in (('characters',NAMES),('places',{0:'Pidona'})):
            for idx,name in pairs.items():
                at,raw,en=db.execute('select offset,raw,unity_en from slots where category=? and slot=?',(category,idx)).fetchone()
                check(en==name and base[at:at+len(raw)]==raw,'Wrong fixed pub name')
    check(base[0x3cd9cd:0x3cd9eb]==h('33a9470b8c33a9224e024e0369c22e7dc26933a956752e33a9442e2ec55d'),
          'Changed voice suffix')
    rev.update({'*member $00':h('3900'),'*place $00':h('3b00'),'へ':h('9e'),'勉':h('23a3'),'一':h('e5')})
    tokens={f'*NPCname ${idx:02X}':name for idx,name in NAMES.items()}
    tokens.update({'*member $00':'@','*place $00':'Pidona'})
    native={}
    check({k for k,j,e in rows}==set(PAGES)|{49430,49798,49830},'Wrong crossed plans records')
    for k,j,e in rows:
        jp=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols([v for v in json.loads(j)if not v.startswith(';')]))
        native[k]=h(PRE.get(k,''))+jp
        text=''.join(tokens.get(c,c)for c in json.loads(e)).replace('*newline',' ')
        parts=[' '.join(g.split())for g in text.split('*pause')if g.strip()]
        check(parts==[' '.join(g)for g in PAGES.get(k,())],f'Changed English {k}')
        n=len(PAGES.get(k,()))
        if k in (49794,49805,49822,49830):
            n=int(k==49830)
        check(text.count('*pause')==n,'Changed Steam pause')
    for n,(lo,end)in NATIVE.items():
        keys=JOBS[n]
        raw=b''.join(native[k]for k in sorted(native)if keys[0]<=k<=keys[-1])+h(POST[n])
        src=base[0x3b0000+lo:0x3b0000+end]
        if n==0x473:
            # The original B8B supplies んだ for Thomas. The remaster stores this directly.
            src=src.replace(h('ee580b8be7'),h('ee587dc2e7'))
        check(src==raw,f'Wrong source {n:X} {src.hex()} vs {raw.hex()}')
    return tuple(k for k,j,e in rows)


def event(base):
    check(r.sha(base)==b.SHA,'Expected Carnation')
    lines=source(base)
    edits,events,marks,waits,paths=[],{},[],{},{}
    free=p.free(b.f.n.read())
    for first,stop,scripts in REGIONS:
        check((first,stop)in free and base[first:stop]==r.rom_bytes()[first-0x400000:stop-0x400000],'Occupied gap')
        data=bytearray()
        def pc():
            return first+len(data)
        for n in scripts:
            start=pc()
            check(base[f.slot(n):f.slot(n)+5]==bytes(5),'Reserved event')
            for line in JOBS[n]:
                paths[line]=[]
                data.extend(h('284f402526'if line==49794 else PRE[line]))
                for page,rows in enumerate(PAGES[line]):
                    if page or line in (49051,49059,49449,49463,49471):
                        data.extend(h('4f40'))
                    for i,text in enumerate(rows):
                        if i:
                            data.extend(h('2426'if line==49794 else'24'))
                        count=(f.batch.width(text.replace('@','WWWWWWWW'))+15)//16
                        check(1<=count<=8 and len(rows)<=3,'Plan line overflow')
                        if '@'in text:
                            template=bytes(255 if ch=='@'else 128+f.batch.CODES[ch]for ch in text)
                            blocks=[bytes([0x50+k,255])+template for k in range(count)]
                        else:
                            blocks=cartridge.encode_blocks(text,count,f.batch.FONT,limit=8)
                        for block in blocks:
                            paths[line].append(pc())
                            marks.append(pc())
                            data.extend(block)
                    # Keep the invitation's first and final input gates aligned.
                    data.extend(h('4e0150')*{49775:8,49794:10}.get(line,0))
                    if line==49822:
                        data.extend(h(PRE[49830]))
                    waits[line,page]=pc()
                    if line not in (49794,49805):
                        data.append(0x2c)
            data.extend(h(POST[n]))
            events[n]=(start,pc())
            edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Crossed plans too long')
        offset=p.LOW+(first-0x750000)//8
        bits=bytearray((len(data)+7)//8)
        for m in marks:
            if first<=m<pc():
                bits[(m-first)//8]|=1<<(m%8)
        check(base[offset:offset+len(bits)]==bytes(len(bits)),'Occupied lower bitmap')
        edits.extend([(first,bytes(data)),(offset,bytes(bits))])
    return dict(events=events,marks=marks,edits=edits,waits=waits,paths=paths,lines=lines)


def build(base):
    return p.q.yew.join(base,base,event(base)['edits'])


SHA='b16d0f458f52d733600f6b504e702916caefb2179cdb248a48344b9a3251b269'
FINAL=ROOT/SHA[:8]
