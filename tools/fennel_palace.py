"""Loanne bedroom, 842. Monika leaves and Katarina prepares a decoy."""
import struct
from . import dill as d, name_entry
from .remaster import check

r,a,encode=d.r,d.storm.a,d.storm.encode
ROOT=r.WORK/'fennel-palace'
LO,HI=d.storm.source.RANGES[0x842]
START,END=0x53b900,0x53c300
SLOT=0x410000+0x842*5
PAGES={
58609:(('Katarina,','I have the worst news!'),),
58620:(('Why, whatever is the','matter, Milady?'),),
58629:(('I just overheard','Baron Godwin and','the chancellor'),('meeting in secret...',)),
58644:(('No good can come of','those vile scum','colluding.'),("I'll send word to","Lord Mikhail at once.")),
58654:(('Wait, Katarina.','Let me go to Mikhail.'),('If I stay here, the Baron would','scoop me up before daybreak.'),
       ('Katarina,','I would ask you to remain and buy','me as much time as possible.')),
58680:(('As you wish, Milady.',),),
58692:(('Katarina...',),('I promise that my','brother will set things','right once he returns.'),('Have faith and','stay strong.')),
58708:(('May your horse be swift and','your path clear.'),('I pray fortune delivers you safely',"to Lord Mikhail's camp, Milady.")),
58740:(('Lady Monika,','I fear for what this','means for our land...'),),
58767:(('First things first. I','need a stand-in for','Lady Monika.'),),
58798:(('How may I be','of service,','Lady Katarina?'),),
58809:(('Put this on and','lay in that bed.'),),
58818:(('B-but this is',"Lady Monika's",'nightgown...'),("and that's Milady's bed!","I-I couldn't begin to...")),
58834:(("I'll explain later.",'Just please—hurry!'),),
58851:(('Now, not a peep.',),),
58857:(('Y-yes, Milady.',),),
}
NAMES={5:'Mikhail',6:'Monika',7:'Katarina',0xfd:'Baron',0x30:'Godwin'}
ACTORS={5:'a18785aa',6:'a49787',7:'8791a996',0xfd:'21162166',0x30:'cfd984b0ae'}
AREAS={START:(END,'8b26f9d02c1fa4f7152b2df92720d040d650a17079ee0d611e44b6f37f690529'),
       0x67a200:(0x67ab00,'b697d0042c3c9480055c2441226ca7d8a1187372c8d51f571d678032d457cdfc'),
       0x67b300:(0x67bb00,'3a3307ac3ebd4c333f02e8829f9f63f99a000d946edd65daa23b5c56a61c9b7a'),
       0x67c210:(0x67cb00,'f72d12fe5b3e1b0f6fea042b4022e7ddbab49dc4eb9a2072c344ec6eca75363a')}
LIVE={'Katarina,':(7,0),'Wait, Katarina.':(7,1),'Katarina...':(7,0),'Lady Monika,':(6,2),
      'Lady Monika.':(6,2),'Lady Katarina?':(7,2),"Lady Monika's":(6,2),
      'Lord Mikhail at once.':(5,1),'Let me go to Mikhail.':(5,3),"to Lord Mikhail's camp, Milady.":(5,2)}


def guard(base):
    stock=r.rom_bytes()
    check(base[LO:HI]==stock[LO:HI] and base[SLOT:SLOT+5]==bytes(5) and
          r.sha(base[LO:HI])=='247a431cc781b7f5160e74acab8215e813ac9cd404206b458cffd4df4ce9c89e','Wrong bedroom script')
    for lo,(hi,digest)in AREAS.items():
        check(base[lo:hi]==stock[lo-0x400000:hi-0x400000] and r.sha(base[lo:hi])==digest,'Occupied bedroom space')
    for k in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,0x410000+5*k)
        check(all(bank<<16|lo>=end or bank<<16|hi<start for start,(end,_)in AREAS.items()),'Event overlap')
    check(base[0x5d3009:0x5d300b]==bytes.fromhex('b01a') and base[0x5d302b:0x5d302f]==bytes(4)
          and base[0x67443b:0x67443f]==bytes.fromhex('5c2a2154'),'Changed branch')
    for actor,h in ACTORS.items():
        at=0x3d1480+actor*8
        check(base[at:at+8]==bytes.fromhex(h).ljust(8,b'P'),'Changed name')


def event(base,*,pages=PAGES,finish=True):
    guard(base)
    records={key:v for key,v in d.storm.source.source(base).items()if v['event']==0x842}
    check(list(records)==list(pages),'Missing lines')
    data,table,bitmap=bytearray(),bytearray(),bytearray((END-START)//8)
    marks,waits,calls,starts=[],[],{},{}
    masks={0x67b300:bytearray(),0x67c210:bytearray()}
    def pc():
        return START+len(data)
    def block(v):
        marks.append(pc())
        data.extend(v)
    def named(text,actors,first):
        blocks=encode(text)
        size=sum(2 if k==0xfd else len(bytes.fromhex(ACTORS[k])) for k in actors)
        shape=a.name_window.default_masks(text,a.batch.FONT,max(len(blocks),size+first))
        for v in blocks[:first]:
            block(v)
        for k in actors:
            raw=bytes.fromhex(ACTORS[k])
            data.extend([0x4a,k])
            calls[pc()]=k
            n=2 if k==0xfd else len(raw)
            payload=shape[first*64:(first+n)*64]
            if k==0xfd:
                payload=b''.join(bytes(64)+payload[j:j+64]for j in (0,64))
            at=next(addr for addr,v in masks.items() if addr+len(v)+len(payload)<=AREAS[addr][0])
            table.extend(struct.pack('<HHH2s2s',pc()&65535,(at+len(masks[at]))&65535,0xd56d+len(raw),raw[:2],raw[-2:]))
            masks[at].extend(payload)
            first+=n
        for v in blocks[first:]:
            block(v)
    def emit(text):
        if text=='Baron Godwin and':
            named(text,(0xfd,0x30),0)
        elif text in LIVE:
            actor,first=LIVE[text]
            if actor==5 or key>58740 and actor==6:
                named(text,(actor,),first)
                return
            index=len(data)
            data.extend([0x4f,0x5c,actor,0,0])
            named(text,(actor,),first)
            data.extend([0x4e,0])
            branch=len(data)
            data[index+3:index+5]=bytes([branch-index-5])*2
            line=text.replace(NAMES[actor],'@')
            tpl=bytes(0xfe if c=='@'else 128+tuple(a.batch.FONT).index(c)for c in line)
            for i in range((a.batch.width(line.replace('@','WWWWWWWW'))+15)//16):
                block(bytes([0x50+i,0xff])+tpl)
            data[branch-1]=len(data)-branch
        else:
            for v in encode(text):
                block(v)
    cursor=LO
    for key,parts in pages.items():
        record=records[key]
        en=''.join(record['english'])
        for actor,name in NAMES.items():
            en=en.replace(f'*NPCname ${actor:02X}',name)
        check([' '.join(t.split()) for t in en.replace('*newline',' ').strip().rstrip().removesuffix('*pause').split('*pause')]==
              [' '.join(p)for p in parts],f'Steam mismatch {key}')
        data.extend(base[cursor:record['start']])
        starts[key]=pc()
        cursor=record['end']
        for i,rows in enumerate(parts):
            for j,row in enumerate(rows):
                if i or j or key==58629:
                    data.append(0x24)
                check(a.batch.width(row.replace('Katarina','WWWWWWWW').replace('Monika','WWWWWWWW'))<=
                      (208 if key in (58654,58708)else 96 if key==58857 else 128),'Too wide '+row)
                emit(row)
            if key in (58609,58798,58857) or not finish and key==58851:
                continue
            if key==58680:
                data.append(0x24)
            waits.append((key,i,pc()))
            data.append(0x2c)
    data.extend(base[cursor:HI])
    limit=pc()
    check(limit<END and len(marks)==len(set(marks)) and len(table)<=240,'Bedroom overflow')
    for pos in marks:
        v,w=divmod(pos-START,8)
        bitmap[v]|=1<<w
    code=name_entry.assemble('fennel_palace')
    check(len(code)<0x300,'Oversized name code')
    edits=[(SLOT,d.t.b.sinon.castle.slot_data(START,limit)),(START,bytes(data)+b'\0'),
           (0x5d300a,b'\x20'),(0x5d302b,bytes.fromhex('5c00a267')),(0x67443b,bytes.fromhex('5c80a367')),
           (0x67a200,code),(0x67a500,struct.pack('<HH',limit&65535,len(table))),
           (0x67a510,bytes(table)),(0x67a600,bytes(bitmap)),*((k,bytes(v))for k,v in masks.items())]
    return dict(events={0x842:(START,limit)},marks=marks,waits=waits,calls=calls,starts=starts,edits=edits)


def apply(base,**options):
    return d.t.b.q.a.join(base,base,event(base,**options)['edits'])
