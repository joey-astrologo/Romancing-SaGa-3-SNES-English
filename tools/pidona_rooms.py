"""Pidona's quest-specific room offer and the reply before the upstairs scene."""
import json
import re
from unittest.mock import patch
from . import pidona_inn as route
from .remaster import check

r,c=route.r,route.c
p=c.s.port
ROOT=route.ROOT.parent/'rooms'
SOURCE=c.FIXED/'test.sfc'
START=0x533000
BITMAP=0x540600
NATIVE={0x86c:(0x3c396d,0x3c39c5,'71e90e1075498b65a20f2e883378773decbf969a10e2628f6d9f6dc0c592cfcb'),
        0x87e:(0x3c411d,0x3c4190,'9154af4021d88f1582c801cdbf2a19cdcce87778064548f4875681ad5362e114')}
GREETING=('Welcome! Care to kick','off your boots at our','fine establishment?')
CHOICES=("Let's stay the night.",'Make it free.','Leave.')


def compile_event(base,compact=True):
    source()
    check(r.sha(base)==c.REPAIR,'Expected corrected Cinnamon')
    check(r.sha(base[START:START+768])=='e4fa0f8fa6064bdc8169c2fa796a26458d165eb973baf6e93a16afb93d736351'
          and base[START:START+768]==r.rom_bytes()[0x133000:0x133300]
          and not any(base[BITMAP:BITMAP+96])
          and not re.search(rb'[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f].[\x30-\x32]\x53',base,re.S),
          'Occupied room space')
    for key,(lo,hi,digest) in NATIVE.items():
        entry=p.g.f.TABLE+5*key
        check(r.sha(base[lo:hi])==digest and not any(base[entry:entry+5]),'Changed Pidona inn script')
    check(base[0x3bbc:0x3bbe]==b'\xac\x33' and
          base[0x33ac:0x340b]==r.rom_bytes()[0x33ac:0x340b],'Missing compact numeric command')
    marks=[]
    buf=bytearray()
    def pc():
        return START+len(buf)
    def native(lo,hi):
        buf.extend(base[0x3c0000+lo:0x3c0000+hi])
    def say(text):
        count=(p.a.batch.width(text)+15)//16
        for block in p.a.cartridge.encode_blocks(text,count,p.a.batch.FONT,limit=8):
            marks.append(pc())
            buf.extend(block)
    for i,line in enumerate(GREETING):
        if i:
            buf.append(0x24)
        say(line)
    native(0x3980,0x3982)
    returns=[]
    for row,(t,index,command) in enumerate([("It'll be 2 aurums for",2,bytes.fromhex('4f4300')),
                                             ("the 2 of you.",1,base[0x3c3982:0x3c3986])]):
        if row:
            buf.append(0x24)
        if compact:
            n=(p.a.batch.width(t)+15)//16
            for j,block in enumerate(p.a.cartridge.encode_blocks(t,n,p.a.batch.FONT,limit=8)):
                if j==index:
                    buf.extend(command)
                    returns.append(pc())
                else:
                    marks.append(pc())
                    buf.extend(block)
        else:
            say(("It'll be","for the")[row])
            buf.extend(command)
            say(('aurums','of you.')[row])
    native(0x399b,0x39a8)
    for i,label in enumerate(CHOICES):
        if i:
            buf.extend(bytes.fromhex('2426'))
        say(label)
    native(0x39bb,0x39c5)
    events={0x86c:(START,pc())}
    buf.append(0)
    second=pc()
    native(0x411d,0x4125)
    say('Okay.')
    buf.append(0x24)
    say('Come this way.')
    native(0x4131,0x4190)
    events[0x87e]=(second,pc())
    buf.append(0)
    check(len(buf)<=768,'Room overflow')
    bits=sorted(p.p.x.markers(base)+marks)
    return dict(events=events,marks=marks,script=bytes(buf),bits=bits,returns=returns)


def build(base,compact=True):
    info=compile_event(base,compact)
    mask=bytearray(96)
    for pc in info['marks']:
        i,bit=divmod(pc-START,8)
        mask[i]|=1<<bit
    entries=[(p.g.f.TABLE+5*k,p.a.event_direct.SLOT.pack(lo&65535,0x53,hi&65535))
             for k,(lo,hi) in info['events'].items()]
    if compact:
        entries.extend(reader(base,info))
    return c.s.redwood.yew.join(base,base,[(START,info['script']),(BITMAP,mask),*entries])


def reader(base,info):
    import tempfile,subprocess
    from pathlib import Path
    check(base[0x5dd01f:0x5dd023]==bytes.fromhex('5c2a2154') and
          r.sha(base[0x5de600:0x5dee00])=='683e0c388406b82685326bcd5e1b5f49f9f4c017d064877340fcb6e12493a0f5'
          and not re.search(rb'[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f].[\xe6-\xed]\x5d',base,re.S),
          'Occupied inline number reader')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'link').write_text('[objects]\ncode.o\n')
        price,guest=info['returns']
        subprocess.run(['wla-65816','-D',f'PriceReturn={price&65535}','-D',f'CountReturn={guest&65535}',
                        '-D',f'RoomLimit={info["events"][0x86c][1]&65535}','-o','code.o',
                        r.ROOT/'asm/pidona_rooms.asm'],cwd=tmp,check=True)
        subprocess.run(['wlalink','-b','link','code.bin'],cwd=tmp,check=True)
        code=(d/'code.bin').read_bytes()
    # The first column includes the preceding word's tail. Use a blank
    # neighbor for overflow digits, which never occur for one to six guests.
    masks=bytearray()
    for text,slot in [("It'll be {} aurums for",2),("the {} of you.",1),("  {}  0",0)]:
        for digit in range(10):
            line=text.format(digit)
            n=(p.a.batch.width(line)+15)//16
            masks.extend(p.a.name_window.default_masks(line,p.a.batch.FONT,n)[slot*64:slot*64+64])
    check(len(code)<=128 and len(masks)==1920,'Inline number overflow')
    return [(0x5dd01f,bytes.fromhex('5c00e65d')),(0x5de600,code),(0x5de680,masks)]


SHA='c5be2d1b00d005d6718f14718d24189aa73179894c0e87f46d72a0d63b8f848c'
AREAS=tuple((p.g.f.TABLE+5*n,p.g.f.TABLE+5*n+5) for n in NATIVE)+(
    (START,START+768),(BITMAP,BITMAP+96),(0x5dd01f,0x5dd023),(0x5de600,0x5dee00))
MODES=route.MODES+route.EXTRA


def capture(folder,image,mode,side):
    args=[] if mode=='cold' else [str((folder/'cold/entry.bin').resolve()),side]
    route.pub.h._capture(folder/mode,image,r.sha(image),mode,*args,module='tools.pidona_inn')


def record(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    def run(side,data):
        for mode in MODES:
            capture(root/side,data,mode,side)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(run,side,data) for side,data in [('base',base),('edit',image)]]
        jobs.append(pool.submit(p.p.probes,root,image))
        for job in jobs:
            job.result()


def source():
    """Match both Steam languages to the original SFC text and controls."""
    from contextlib import closing
    import sqlite3
    lines=route.records()
    original=r.rom_bytes()
    ranges=tuple(p.a.sfc.event_ranges(original))
    for key,(lo,hi,_) in NATIVE.items():
        check(ranges[key][2:]==(lo,hi),'Moved Pidona speech')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rev=p.a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
        rev.update({'泊':bytes.fromhex('22b1'),'*putNumber $12':bytes.fromhex('4f2a11ef'),
                    '*putNumber $00':bytes.fromhex('3def00')})
        texts=[db.execute('SELECT ja_cells,en_cells FROM messages WHERE line=?',(i,)).fetchone() for i in lines]
    jp=[b''.join(p.a.sfc.control(x) or rev[x] for x in p.a.sfc.symbols(json.loads(j))) for j,_ in texts]
    check(jp[0]==original[0x3c396d:0x3c399b] and b'\x26'.join(jp[1:4])==original[0x3c39a8:0x3c39bb]
          and jp[4]==original[0x3c4125:0x3c4132],'Wrong Pidona original')
    check([x for x in json.loads(texts[0][1]) if x]==[' '.join(GREETING),'*pause','*newline',
          "It'll be ",'*putNumber $00',' aurums for the ','*putNumber $12',' of you.','*pause']
          and tuple(json.loads(e)[0] for _,e in texts[1:4])==CHOICES,'Wrong Steam wording')
    return lines


def lettering(d,mode):
    from . import latin
    def box(x,y,labels,chosen=None):
        return {(x+i,y+16*j+v):j==chosen for j,line in enumerate(labels)
                for i,v in latin.compose(line,p.a.batch.FONT)[0]}
    price,count=(6,4) if mode=='quote' else (2,2)
    top=box(72,15,(GREETING[-1],f"It'll be {price} aurums for",f"the {count} of you."))
    pos={'free':1,'gift':1,'leave':2}.get(mode,0)
    bottom=box(96,135,("I don't have that much.",)) if mode=='short' else box(96,135,CHOICES,pos)
    expected={'welcome':box(72,15,GREETING),'choice':{**top,**bottom}}
    if mode in ('gift','free'):
        expected['reply']=box(72,15,('Okay.','Come this way.'))
    for key,ink in expected.items():
        check(p.fare_ink(d/(key+'.png'))==ink,'Changed ink or selection '+mode+'/'+key)
    return {k:len(v) for k,v in expected.items()}


def movie(d,digest,mode,edit):
    start=0 if mode=='cold' else route.ENTRY
    meta=json.loads((d/'core.json').read_text())
    rows=[line.split() for line in (d/'field.tsv').read_text().splitlines()]
    check((d/'sha256.txt').read_text().strip()==digest and meta['route']=='field-katarina'
          and meta['frames']==len(rows)==30360-start and meta['core']=='Snes9x'
          and meta['captures']=={str(t-start):k for t,k in route.shots(mode).items()}
          and all(len(v)==15 and int(v[0])==i and v[14]==str(route.keys(i+1,mode,route.pub.a.CORE.button))
                  for i,v in enumerate(rows,start)),'Different inn controller route')
    special=mode not in ('cold','ordinary')
    upstairs=mode in ('free','gift')
    paid=mode in ('paid','ordinary')
    stay=paid or mode=='cold'
    cost=2 if paid else 0
    cash=1 if mode=='short' else 2100
    stop=29991 if upstairs else 29849 if stay else 29229
    final=['305','104','168'] if upstairs else ['006','208','176' if stay else '168']
    route_ids=['86B','881','86C' if special else '882']
    if upstairs:
        route_ids+=['87E','885','880']
    elif stay:
        route_ids+=['87F','885','883','8F9']
    elif mode=='short':
        route_ids+=['884']
    tail=rows[28771-start:]
    check([v[1] for i,v in enumerate(tail) if not i or v[1]!=tail[i-1][1]]==route_ids and
          all(int(v[7])==int(int(v[0])<stop) for v in tail) and tail[-1][2:5]==final,'Changed room or release')
    snapshots=[]
    for tick in (28771,29201,30360):
        buf=(d/f'w{tick}.bin').read_bytes()
        end=tick==30360
        wp=1 if (paid or mode=='gift') and not end else 26
        check(len(buf)==131072 and r.sha(buf)==rows[tick-start-1][12] and
              (buf[0xf000],buf[0xf080],buf[0xf319],buf[0xf483],buf[0xf4c5])==(7,37,2,0,int(end and upstairs))
              and buf[0xf014:0xf01c]==bytes([145,0,145,0,10,10,wp,26])
              and int.from_bytes(buf[0xf31a:0xf31c],'little')==cash-int(end)*cost,'Wrong inn state')
        snapshots.append(buf[0xef30:0x10000])
    if special:
        guests,amount=('2304','2306') if mode=='quote' else ('2302','2302')
        digits=[v[9][:2*(int(v[6],16)-0xd56d)] for v in tail if v[5]=='7ED56D']
        check(digits==([amount,guests] if edit else [guests,'20002000'+amount]),'Wrong live digits')
        def wait_at(pc,lo,hi):
            check([int(v[0]) for v in tail if v[5]==pc]==list(range(lo,hi+1)),'Changed pause '+pc)
        wait_at(*(('53306A',28810,28920) if edit else ('FC3980',28803,28920)))
        if mode!='short':
            wait_at(*(('5330F6',28969,29220) if edit else ('FC39BB',28975,29220)))
        if upstairs:
            wait_at(*(('533129',29240,29430) if edit else ('FC4131',29244,29430)))
    return rows,snapshots,dict(frames=len(rows),events=route_ids,release=stop,position=final,
                               money=[cash,cash-cost],wp=[1 if paid or mode=='gift' else 26,26],
                               b7=int(upstairs),quest=special)


def verify(root=ROOT/'paired',base=None,image=None):
    original=SOURCE.read_bytes()
    base=original if base is None else base
    trial=build(original)
    image=trial if image is None else image
    check(r.sha(trial)==SHA and c.s.redwood.yew.join(base,original,[(a,trial[a:b]) for a,b in AREAS])==image
          and (root/'test.sfc').read_bytes()==image,'Wrong inn overlay')
    info=compile_event(original)
    info['bits']=sorted(p.p.x.markers(base)+info['marks'])
    with patch.object(p.p,'compile_event',return_value=info):
        routing=p.p.verify_probes(root,base,image)
    cases={}
    for mode in MODES:
        a,b=[root/k/mode for k in ('base','edit')]
        left,old,history=movie(a,r.sha(base),mode,False)
        right,new,v=movie(b,r.sha(image),mode,True)
        check(old==new and v==history,'Changed party, route or quest outcome')
        if not v['quest']:
            check(left==right,'Shared inn changed')
            same=route.shots(mode).values()
        else:
            for x,y in zip(left,right):
                refusal=mode=='short' and 28947<=int(x[0])<28955
                check((x[1:2]+y[1:2]==['86C','884'] if refusal else x[1]==y[1]) and
                      x[:1]+x[2:5]+x[7:8]+x[10:12]+x[13:]==y[:1]+y[2:5]+y[7:8]+y[10:12]+y[13:],
                      'Changed inn gameplay '+mode+'/'+x[0])
            v['ink']=lettering(b,mode)
            same=['end','night'] if v['b7'] else ['end']
        for label in same:
            check((a/(label+'.png')).read_bytes()==(b/(label+'.png')).read_bytes(),'Room picture changed')
        cases[mode]=v
    return dict(sha256=r.sha(image),parent=r.sha(base),routing=routing,lines=source(),cases=cases)


def gallery(root=ROOT/'paired'):
    v=verify(root)
    native=ROOT/'native'
    control=build(SOURCE.read_bytes(),compact=False)
    check((native/'test.sfc').read_bytes()==control and
          (native/'free/sha256.txt').read_text().strip()==r.sha(control),'Missing native number comparison')
    def pair(heading,description,left,right,a='Before',b='English'):
        def picture(key,title):
            check((root/(key+'.png')).is_file(),'Missing room picture')
            return f'<figure><figcaption>{title}</figcaption><a href="{key}.png"><img src="{key}.png" alt="{title} · {heading}"></a></figure>'
        return f'<h2>{heading}</h2><p>{description}</p><section>'+picture(left,a)+picture(right,b)+'</section>'
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · A room for two</title>
<style>body{{font:17px/1.55 system-ui;background:#112933;color:#ffefd3;max-width:1080px;margin:auto;padding:4%}}
p{{max-width:74ch}}a,small,figcaption{{color:#99dfd0}}h1,h2{{font:normal 2em Georgia}}h1{{font-size:clamp(3em,7vw,4.6em);margin:.2em 0}}
h2{{padding-top:.8em;border-top:1px solid #42606a}}figure{{margin:0}}img{{width:100%;image-rendering:pixelated}}
section{{display:grid;gap:1.2em;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}}
div{{overflow:auto}}table{{width:100%;border-collapse:collapse}}td,th{{padding:.5em;text-align:right;border-bottom:1px solid #42606a}}th:first-child{{text-align:left}}</style>
<main><small>PIDONA / NINE PAIRED EMULATOR RUNS</small>
<h1>A room for two</h1><p>Katarina and Souffle usually see two choices. The extra option requires a story clue. These tests briefly supply two quest flags at the counter. The <a href="../../../pidona-clue/rooms/index.html">longer route</a> earns the clue at the shop.</p>
{pair('A different welcome','The special greeting uses Steam’s wording. The first pause comes seven frames later.','base/free/welcome','edit/free/welcome')}
{pair('Make it free.','The three choices appear six frames earlier. The middle choice wins a free stay and leaves the party upstairs.','base/free/choice','edit/free/choice')}
{pair('Spacing around live numbers','The first trial kept the original fixed cells. The second uses the same Bold lettering as the dialogue with five pixels between words. Both are emulator captures.','../native/free/choice','edit/free/choice','A · Original spacing','B · Compact spacing')}
{pair('Which number goes where?','A display test changes the price to six aurums and the count to four. The price comes first in English. The test cancels with B.','base/quote/choice','edit/quote/choice')}
{pair('The invitation','The innkeeper’s reply uses both lines of Steam record 40928. The same button press advances both recordings.','base/free/reply','edit/free/reply')}
{pair('Where the party wakes up','With one weapon point left, both stays restore 26 WP. Only the paid stay deducts two aurums.','edit/paid/end','edit/gift/end','Paid · At the counter','Free · Upstairs')}
{pair('One aurum left','The game checks the price before offering a choice. Even the free option requires enough cash to cover the stay.','base/short/choice','edit/short/choice')}
<div><table><thead><tr><th>Case</th><th>Aurums</th><th>WP</th><th>Control returns at frame</th></tr></thead><tbody>'''
    for mode,label in zip(MODES,('Normal visit','Free','Short of money','Leave','Paid','Free with low WP','B','Test quote and B','Ordinary with low WP')):
        row=v['cases'][mode]
        def change(key):
            return ' → '.join(map(str,row[key]))
        page+=f"<tr><th>{label}</th><td>{change('money')}</td><td>{change('wp')}</td><td>{row['release']:,}</td></tr>"
    page+='</tbody></table></div><p><a href="results.json">Timing and state checks</a></p></main></html>'
    (root/'index.html').write_text(page)
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')
