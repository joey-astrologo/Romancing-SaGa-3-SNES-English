"""The servant, pink-clad man and jeweler on the way to Pidona's free-night offer."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import re
import sqlite3
import sys
from unittest.mock import patch

from . import cinnamon, pidona_street as street
from .remaster import check

a,g,p,r=street.a,street.g,street.p,street.r
ROOT=r.WORK/"pidona-clue"
SOURCE=cinnamon.FIXED/"test.sfc"
PARENT=cinnamon.REPAIR
START=0x533bc0
QUESTION=("You're interested in","House Claudius's daughter?")
# Start, limit, Steam line, label, fixed commands before and after text, width, pages.
DATA={
    0x52d:(0x3b670d,0x3b6724,65520,"__0948","33b78f4e053333cc052e4d","",9,
           (("I'm literally run","off my feet!"),)),
    0x52e:(0x3b6724,0x3b6758,65527,"pimes11","4f24","35b684",14,
           (("If you seek someone from House Claudius,","look for the man in pink at the pub."),)),
    0x52f:(0x3b6758,0x3b6794,65548,"__0949","3333cc4e02053033b72f053034b6840530","36b701",14,
           (QUESTION,("...If you wish to learn more, head to the","nearby shop and ask for a Pidona jewel."))),
    0x530:(0x3b6794,0x3b67a5,65561,"pimes12","4d","",9,
           (("Lord Ludwig is","just so amazing!"),)),
    0x88a:(0x3c42c7,0x3c4309,70242,"__1005","1b033333cc4e022e2e33b7114e022e2e4f0fec4e022e2e4b01","37b7",14,
           (QUESTION,("If you wish to learn more, go to the","inn and ask for a free night's stay."))),
}


QUEST={65515:"checkFlag $<fpidona>$8F",65517:"checkFlag $<fthomas>$CC",65518:"<pimes11>",
       65536:"setBit $<fbeve01>$84",65540:"checkFlag $<fthomas>$CC",65543:"checkFlag $<fpidona>$2F",
       65545:"checkBit $<fbeve01>$84",65556:"setFlag $<fpidona>$01",70229:"PidonaShop",
       70230:"checkFlag $<fthomas>$CC",70233:"checkFlag $<fpidona>$11",70236:"checkInventory $EC;ピドナジュエル",
       70250:"inc $<fpidona>",40244:"checkFlag $<fthomas>$CC",40247:"checkFlag $<fpidona>$22",40248:"<pidinn1>"}


def source():
    org=r.rom_bytes()
    events=tuple(a.sfc.event_ranges(org))
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        commands=db.execute("SELECT line,command FROM events WHERE line IN ("+
                            ",".join("?"for _ in QUEST)+")",tuple(QUEST))
        check({n:op.strip()for n,op in commands}==QUEST and
              org[0x3c3959:0x3c3965]==bytes.fromhex("3333cc4e024e0533b722086c"),"Wrong quest flags")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        rev.update({"泊":bytes.fromhex("22b1"),"へ":bytes.fromhex("9e")})
        check(db.execute("SELECT decoded,archive_en,unity_en FROM slots WHERE category='items' AND slot=236")
              .fetchone()==("ピドナジュエル","Pidona Jewel","Pidona Jewel"),"Wrong jewel")
        for event,(lo,hi,line,label,head,tail,_,pages)in DATA.items():
            tag,j,e=db.execute("SELECT label,ja_cells,en_cells FROM messages WHERE line=?",(line,)).fetchone()
            check(label==tag,"Wrong Pidona label")
            jp=json.loads(j)
            expected=[" ".join(pages[0])]
            if len(pages)>1:
                if event==0x52f:
                    expected[0]+=" "
                expected.append("*pause")
                if event==0x88a:
                    expected.append("*newline")
                expected.append(" ".join(pages[1]))
            if tail:
                check(jp.pop()=="*pause","Wrong source ending")
                expected.append("*pause")
            script=(bytes.fromhex(head)+b"".join(a.sfc.control(s)or rev[s]for s in a.sfc.symbols(jp))+
                    bytes.fromhex(tail))
            check(events[event][2:]==(lo,hi)and org[lo:hi]==script,f"Wrong Japanese {line}")
            check([s for s in json.loads(e)if s]==expected,f"Wrong Steam {line}")
    return org


def compile_event(base):
    org=source()
    check(base[START:0x533f00]==base[0x133bc0:0x133f00]==org[0x133bc0:0x133f00]and
          r.sha(base[START:0x533f00])=="30e0f353dc21f85c8f4f2afcff158c4effe9dfe0d55b2351a4e2f3208e0faa66",
          "Clue space occupied")
    operands=rb"[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](?:[\xc0-\xff]\x3b|[\x00-\xff][\x3c-\x3e])\x53"
    check(not re.search(operands,base)and not re.search(operands,org),"Clue range referenced")
    check(r.sha(base[0x533a00:START])=="be7bf4a9322a9e0bb06a0dd76e6d1ea1592990c3a7c15239d44a044a6643c561",
          "Changed neighboring army masks")
    bits=p.x.markers(base)
    check(len(bits)==2577 and not any(base[0x540778:0x5407e0]),"Changed clue bitmap")
    marks=[]
    events={}
    pauses={}
    script=bytearray()
    for event,(lo,hi,_,_,head,tail,width,pages)in DATA.items():
        slot=g.f.TABLE+5*event
        check(base[lo:hi]==org[lo:hi]and base[slot:slot+5]==bytes(5),"Changed clue event")
        begin=START+len(script)
        script.extend(bytes.fromhex(head))
        auto=False
        first=True
        for i,page in enumerate(pages):
            if i:
                pauses[event]=START+len(script)
                script.append(0x2c)
            for row in page:
                if not first and not auto:
                    script.append(0x24)
                count=(a.batch.width(row)+15)//16
                check(count<=width,"Clue row too long")
                auto=count==width
                first=False
                for block in a.cartridge.encode_blocks(row,count,a.batch.FONT,limit=14):
                    marks.append(START+len(script))
                    script.extend(block)
        script.extend(bytes.fromhex(tail))
        events[event]=(begin,START+len(script))
        script.append(0)
    check(len(script)<=0x340,"Clue overflow")
    return dict(events=events,marks=marks,bits=sorted(bits+marks),script=bytes(script),pauses=pauses)


def build(base):
    check(r.sha(base)==PARENT,"Expected Cinnamon")
    info=compile_event(base)
    out=bytearray(base)
    out[START:START+len(info["script"])]=info["script"]
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for pc in info["marks"]:
        i,bit=divmod(pc-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="23fb199c7557afc68a9a8123c7045c3cf497ab61850462fb05392ddfc7cfe340"
AREAS=tuple((g.f.TABLE+5*n,g.f.TABLE+5*n+5)for n in DATA)+((START,0x533e85),(0x540778,0x5407d0))
ENTRY=29157
STEPS=((27792,249,'d'),(28041,65,'l'),(28106,136,'u'),(28346,81,'u'),(28427,49,'l'),
       (28489,3,'a'),(28600,3,'a'),(28720,3,'a'),(28840,3,'a'),(28960,3,'a'),
       (29101,44,'u'),(29159,3,'a'),(29330,3,'a'),(29360,90,'d'),
       (29625,58,'d'),(29683,56,'r'),(29739,120,'d'),(30040,91,'d'),(30131,62,'r'),
       (30193,65,'u'),(30391,152,'u'),(30543,100,'r'),(30661,76,'d'),(30737,135,'r'),
       (30872,85,'u'),(30986,24,'d'),(31010,40,'l'),(31050,3,'a'),(31420,3,'a'),
       (31470,40,'r'),(31510,56,'d'),(31566,152,'l'),(31718,105,'d'),(31967,11,'d'),
       (31978,224,'l'),(32202,90,'u'),(32432,109,'u'),(32549,3,'a'),(32672,3,'a'),
       (32716,3,'u'),(32771,3,'a'),(32856,3,'a'),(32961,3,'b'),(33020,3,'b'),
       (33490,97,'d'),(33740,54,'d'),(33794,88,'r'),(33882,65,'u'),
       (34100,170,'u'),(34270,3,'a'),(34420,3,'a'))
MODES=("cold","clue","nosale","nohint")
STATES=(29158,29325,31046,31405,32540,32953,33425,34269,34700)


def shots(mode):
    result=[26930,29157,29295,30390,31045,31205,32540,32841,32953,34090,34410,34700]
    if mode in ("clue","nosale"):
        result.append(31405)
    if mode=="clue":
        result.extend((33197,33425))
    return sorted(result)


def keys(tick,old,mode):
    if tick<=27240:
        return street.keys(tick,old,True)
    if mode in ("clue","nosale") and 31220<=tick<31223:
        return a.CORE.A
    if mode=="clue" and (33250<=tick<33253 or 33450<=tick<33453):
        return a.CORE.A
    if mode=="nosale" and 32856<=tick<32859:
        return street.port.ferry.PAD["b"]
    return next((street.port.ferry.PAD[key]for start,size,key in STEPS if start<=tick<start+size),None)


def worker(digest,mode,checkpoint=None):
    check(mode in MODES,"Unexpected clue route")
    origin=ENTRY if checkpoint else 0
    lib=a.library()
    run=a.CORE.run
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            if frame==1 and checkpoint:
                raw=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),"Wrong clue checkpoint")
            tick=frame+origin
            if not origin and tick==ENTRY+1:
                data=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(data,len(data)),"Clue checkpoint failed")
                Path("entry.bin").write_bytes(data.raw)
            if tick>ENTRY:
                ram=lib.retro_get_memory_data(2)
                if mode!="cold"and tick==(31050 if mode=="nohint"else 29159):
                    check(ctypes.string_at(ram+0xf483,1)==b"\0","Thomas flag already set")
                    ctypes.memmove(ram+0xf483,b"\x0c",1)
                if tick in STATES:
                    Path(f"w{tick}.bin").write_bytes(ctypes.string_at(ram,0x20000))
                if tick in range(29159,29331)or tick in range(31220,31421)or tick in range(33250,33451):
                    raw=bytearray(ctypes.string_at(ram+0xf000,0x500))
                    progress.write(f"{tick} {raw[0x4c5]:02X} {r.sha(raw)} ")
                    raw[0x4c5]=0
                    progress.write(r.sha(raw)+"\n")
            return button(tick,hero)
        with open("progress.tsv","w")as progress,patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    with patch.object(p,"keys",lambda tick,old:keys(tick,old,mode)),\
         patch.object(p,"KATARINA",{t-origin:f"t{t}"for t in shots(mode)if t>origin}),patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,mode,checkpoint=None):
    g.h._capture(folder,image,r.sha(image),mode,*([str(checkpoint.resolve())]if checkpoint else []),
                 module="tools.pidona_clue")


def pair(root,image):
    capture(root/"cold",image,"cold")
    for mode in MODES[1:]:
        capture(root/mode,image,mode,root/"cold/entry.bin")


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Wrong clue trial")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(pair,root/"base",base),pool.submit(pair,root/"edit",image),
              pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()


ROOMS_PARENT="c5be2d1b00d005d6718f14718d24189aa73179894c0e87f46d72a0d63b8f848c"
ROOMS_SHA="53ff8603fb842937f5204c650f310fa8684c5f96da4d1894779e0c0881d11252"


def rooms_pair():
    from . import pidona_rooms
    original=SOURCE.read_bytes()
    control=pidona_rooms.build(original)
    trial=street.port.ferry.third.myules.catalpa.add_scene(control,original,sys.modules[__name__])[0]
    check(r.sha(control)==ROOMS_PARENT and r.sha(trial)==ROOMS_SHA,"Changed room overlay")
    return control,trial


# The original scripts update B6/B7 upon reaching the final wait. Verify both
# the transition times and the saved state with that single byte masked.
def changes(mode):
    if mode in ("cold","nohint"):
        return []
    result=[(29206,29191,0x40),(31244,31253,0x41)]
    if mode=="clue":
        result.append((33274,33278,0x42))
    return result


def value(mode,trial,t):
    for old,new,v in reversed(changes(mode)):
        if t>=(new if trial else old):
            return v
    return 0


def read(folder,digest,mode,trial):
    origin=0 if mode=="cold"else ENTRY
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x" and
          core["route"]=="field-katarina"and core["frames"]==34700-origin and
          core["captures"]=={str(t-origin):f"t{t}"for t in shots(mode)if t>origin},"Wrong clue movie")
    rows=[line.split()for line in(folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==34700-origin and all(len(v)==15 and int(v[0])==i and
          v[14]==str(keys(i+1,a.CORE.button,mode))for i,v in enumerate(rows,origin)),"Wrong clue inputs")
    for t in STATES:
        ram=(folder/f"w{t}.bin").read_bytes()
        thomas=mode!="cold"and t>=(31050 if mode=="nohint"else 29159)
        bought=t>32856 and mode!="nosale"
        check(len(ram)==0x20000 and r.sha(ram)==rows[t-1-origin][12]and ram[0xf483]==12*thomas and
              ram[0xf4c5]==value(mode,trial,t-1)and ram[0xf000]==7 and ram[0xf080]==37 and
              ram[0xf319]==2 and int.from_bytes(ram[0xf31a:0xf31c],"little")==2100-500*bought and
              (t<32953 or ram[0xf330:0xf332]==(b"\xec\x01"if bought else b"\xec\x00"if t==32953 else b"\xff\x00")),
              "Wrong Thomas, clue, party, funds or jewel state")
    progress={}
    for line in (folder/"progress.tsv").read_text().splitlines():
        tick,code,sha,masked=line.split()
        t=int(tick)-1
        check(sha==rows[t-origin][11]and int(code,16)==value(mode,trial,t),"Wrong progress transition")
        progress[t]=masked
    check(list(progress)==[*range(29158,29330),*range(31219,31420),*range(33249,33450)],
          "Missing progress sample")
    return rows,progress


def compare(left,right,mode,info):
    check(len(left)==len(right)and all(v[:5]+v[7:11]+v[13:]==w[:5]+w[7:11]+w[13:]for v,w in zip(left,right)),
          "Changed clue route, activity, inputs or RNG")
    check([int(v[0])for v,w in zip(left,right)if v[11]!=w[11]]==
          [t for old,new,_ in changes(mode)for t in range(min(old,new),max(old,new))],"Changed flag schedule")
    if mode=="cold":
        check(left[:29160]==right[:29160],"Changed route to the servant")
    hint=mode in ("clue","nosale")
    free=mode=="clue"
    shop_end={"cold":33097,"nohint":33099,"nosale":33101,"clue":33455}[mode]
    inn={"cold":34286,"clue":34285,"nohint":34287,"nosale":34287}[mode]
    for trial,rows in enumerate((left,right)):
        def at(t):
            return rows[t-int(rows[0][0])]
        def bounds(n):
            return info["events"][n]if trial else tuple(pc+0xc00000 for pc in DATA[n][:2])
        def stop(t,pc,last):
            check(int(at(t-1)[5],16)!=pc and all(int(at(i)[5],16)==pc for i in range(t,last+1)),
                  "Wrong clue wait")
        def cursor(t,n,offset):
            lo,hi=bounds(n)
            check(at(t)[1]==f"{n:03X}"and at(t)[5:7]==[f"{lo+offset:06X}",f"{hi&65535:04X}"],
                  "Wrong clue gate")
        for t,n,x,y,end in ((29160,"2E8",296,360,29335),(31051,"005",200,160,31425),
                            (32550,"007",144,152,shop_end)):
            check(at(t-1)[7]==at(end)[7]=="0"and all(
                at(k)[2:5]==[n,str(x),str(y)]and at(k)[7:9]==["1","0"]for k in range(t,end)),
                "Wrong speaker or interaction duration")
        cursor(29160,0x52d,5)
        cursor(29161,0x52e if hint else 0x52d,0 if hint else 10)
        if hint:
            stop((29206,29191)[trial],bounds(0x52e)[1],29334)
            cursor(31051,0x52f,3)
            stop((31067,31074)[trial],info["pauses"][0x52f]if trial else 0xfb6776,31220)
            stop((31244,31253)[trial],bounds(0x52f)[1],31424)
        else:
            stop((29176,29175)[trial],bounds(0x52d)[1],29334)
            cursor(31054 if mode=="nohint"else 31051,0x530,0)
            stop((31070,31066)[trial]+3*(mode=="nohint"),bounds(0x530)[1],31424)
        cursor(32550,0x88a,2)
        cursor(33080,0x88a,7 if mode=="cold"else 5)
        if free:
            stop((33115,33122)[trial],info["pauses"][0x88a]if trial else 0xfc42ed,33250)
            stop((33274,33278)[trial],bounds(0x88a)[1],33454)
        else:
            cursor(shop_end,0x88a,{"cold":7,"nohint":14,"nosale":21}[mode])
        check(at(34271)[1:5]==["86B","006","208","168"]and at(34274)[1]=="881"and
              at(inn)[1]==at(34699)[1]==("86C"if free else"882"),"Wrong inn destination")
    active=[0x52e,0x52f]if hint else [0x52d,0x530]
    if free:
        active.append(0x88a)
    expected=[]
    for n in active:
        lo,hi=info["events"][n]
        marks=[pc for pc in info["marks"]if lo<=pc<hi]
        expected.extend(marks[:1]*2+marks)
    check([int(v[5],16)for v in right if int(v[5],16)in info["marks"]]==expected,
          "Wrong clue lettering order")
    return dict(frames=len(right),waits=[list(row)for row in changes(mode)],funds=2100 if mode=="nosale"else 1600,
                jewel=mode!="nosale",inn=right[-1][1],arrived=inn)


def ink(root,mode):
    from . import grant_check,latin
    scenes={29295:(0x52d,0,80,47),31205:(0x530,0,80,39)}
    if mode in ("clue","nosale"):
        scenes={29295:(0x52e,0,16,31),31205:(0x52f,0,16,23),31405:(0x52f,1,16,23)}
    if mode=="clue":
        scenes.update({33197:(0x88a,0,16,111),33425:(0x88a,1,16,111)})
    counts={}
    for t in shots(mode):
        if mode!="cold"and t<=ENTRY:
            continue
        before=root/f"base/{mode}/t{t}.png"
        after=root/f"edit/{mode}/t{t}.png"
        if t not in scenes:
            check(before.read_bytes()==after.read_bytes(),"Changed neighboring screen")
            continue
        event,page,x,y=scenes[t]
        lines=[s for part in DATA[event][-1][:page+1]for s in part]
        if t==31405:
            lines=lines[1:]
        wanted={(x+i,y+j+16*k)for k,line in enumerate(lines)for i,j in latin.compose(line,a.batch.FONT)[0]}
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(after))if v}
        check(actual==wanted,"Wrong clue lettering")
        counts[str(t)]=len(actual)
    return counts


def verify(root=ROOT/"paired",*,rooms=False):
    original=SOURCE.read_bytes()
    base,image=rooms_pair()if rooms else (original,build(original))
    check(r.sha(image)==(ROOMS_SHA if rooms else SHA),"Wrong clue source")
    return verify_pair(root,base,image,rooms=rooms)


def verify_pair(root,base,image,*,rooms=True):
    original=SOURCE.read_bytes()
    info=compile_event(original)
    info["bits"]=sorted(p.x.markers(base)+info["marks"])
    check(image==(root/"test.sfc").read_bytes() and
          street.port.ferry.third.myules.catalpa.add_scene(base,original,sys.modules[__name__])[0]==image,
          "Wrong clue image")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    results={}
    for mode in MODES:
        left,lp=read(root/"base"/mode,r.sha(base),mode,False)
        right,rp=read(root/"edit"/mode,r.sha(image),mode,True)
        check(lp==rp,"Party or unrelated event state changed during dialogue")
        results[mode]=compare(left,right,mode,info)
        results[mode]["ink"]=ink(root,mode)
    return dict(parent=r.sha(base),sha256=r.sha(image),rooms=rooms,lines=[entry[2]for entry in DATA.values()],
                markers=len(info["marks"]),routing=routing,results=results)


def compare_rooms(root=ROOT/"rooms",prior=ROOT/"paired"):
    """Compare each side before and after adding only the 86C/87E translation."""
    for side in ("base","edit"):
        for mode in MODES:
            a,b=[(folder/side/mode/"field.tsv").read_text().splitlines()for folder in (prior,root)]
            if mode!="clue":
                check(a==b,"Ordinary route changed after adding rooms")
                continue
            at=34285-ENTRY
            check(a[:at]==b[:at]and len(a)==len(b)==34700-ENTRY,"Earlier quest divergence")
            def gameplay(line):
                v=line.split()
                return v[:5]+[v[7],v[10],v[11],v[13],v[14]]
            check(all(gameplay(v)==gameplay(w)for v,w in zip(a[at:],b[at:])),"Changed inn gameplay")
            for rows,waits in ((a,((34303,34420,"FC3980"),(34475,34699,"FC39BB"))),
                               (b,((34310,34420,"53306A"),(34469,34699,"5330F6")))):
                for lo,hi,pc in waits:
                    times=[int(line.split()[0])for line in rows if line.split()[5]==pc]
                    check(times==list(range(lo,hi+1)),"Changed room timing")
    return dict(inn=34285,greeting=[34303,34310],choice=[34475,34469])


def gallery(root,data):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · A free night</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#12222c;color:#faf3e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,5vw,3em) Georgia;margin:.4em 0}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}hr{margin:3rem 0;border:1px solid #406473}</style>
<small>PIDONA · CONTROLLER ROUTE · SNES9X</small>
<h1>Who offers a free night?</h1><p>Katarina and Souffle follow the road south from the palace to Thomas’s relatives. Even after buying a Pidona Jewel at the shop they only receive the ordinary room offer. This first pair runs from power-on without any state edits.</p>''']
    def shot(side,mode,t,label):
        src=b64encode((root/side/mode/f"t{t}.png").read_bytes()).decode()
        page.append(f'<figure><figcaption>{label}</figcaption><img alt="{label}" src="data:image/png;base64,{src}"></figure>')
    def pair(mode,t,label):
        page.append("<section>")
        shot("base",mode,t,"Japanese · "+format(t,","))
        shot("edit",mode,t,label)
        page.append("</section>")
    pair("cold",29295,"The busy servant · 65520")
    pair("cold",31205,"The man in pink · 65561")
    page.append('''<hr><small>ASSISTED QUEST · ONE FLAG CHANGE</small>
<h2>The servant’s clue</h2>
<p>A second pair resumes in the house. A single change to Thomas’s story flag lets Katarina hear the servant’s clue. The party remains the same. The original game handles every clue, item and price from here.</p>''')
    pair("clue",29295,"The servant points to the pub · 65527")
    page.append("<h2>The man in pink</h2>")
    pair("clue",31205,"The question · 65548")
    pair("clue",31405,"The Pidona jewel · 65548")
    page.append('''<h2>At the shop</h2><p>Buying one Pidona Jewel for 500 aurums leaves 1,600. The shopkeeper gives the last clue when the party closes the shop.</p><section>''')
    shot("edit","clue",32841,"Confirming the purchase")
    shot("edit","clue",32953,"After paying")
    page.append("</section>")
    pair("clue",33197,"The shopkeeper’s question · 70242")
    pair("clue",33425,"The free night · 70242")
    page.append('''<h2>At the inn</h2>
<p>The two tests below show the ordinary offer and the extra choice after all three clues. Skipping the servant or canceling the purchase also produces the ordinary offer. The recording ends before choosing a room.</p><section>''')
    shot("edit","cold",34700,"Ordinary visit · 882")
    shot("edit","clue",34700,"Assisted quest · 86C")
    page.append("</section>")
    if data["rooms"]:
        page.append("<p>The English inn translation is active on both sides of this comparison.</p>")
    else:
        page.append("<p>The special inn offer is still Japanese in this independent trial.</p>")
    page.append('<a href="results.json">Replay measurements</a><p>Trial SHA-256</p>')
    return "".join(page)+"<code>"+data["sha256"]+"</code></html>"


def write(root=ROOT/"paired",*,rooms=False):
    data=verify(root,rooms=rooms)
    if rooms:
        data["comparison"]=compare_rooms(root)
    (root/"index.html").write_text(gallery(root,data))
    (root/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    return data


if __name__=="__main__":
    worker(*sys.argv[1:])
