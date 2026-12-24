"""Private ExHiROM experiment for four verbatim English 84A messages."""
from contextlib import closing
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from . import arrival, batch, cartridge, directory_trial, event_direct, exchange, kitchen as k
from . import name_entry, regression as r, rowan_expansion, ship, tavern_end as end
from .remaster import check

ROOT=r.WORK/"pilot-steam"
DEST=0x425000
OLD=arrival.TARGET
ENTRY=directory_trial.TABLE+0x84A*event_direct.SLOT.size
FALLBACK=0x41583D
IDS=(59803,59818,59872,59891)
NAMES=(b"\x4a\x03",b"\x4a\x01",b"\x4a\x02",b"\x4a\x01",b"\x3b\x19",b"\x3b\x09")
ROUTES={"julian":0,"thomas":1,"khalid":3,"sarah":4,"ellen":5,"monika":6}
BR=b"\x24"
WAIT=b"\x2c"


def content():
    rom=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        original=arrival.compile_event(rom,arrival.english(db),batch.PILOT_FONT)
        for compiler in (exchange,k,ship,end):
            original=compiler.compile_event(rom,original,compiler.english(db),batch.PILOT_FONT)
        messages={n:[s.strip() for s in json.loads(raw) if s.strip()] for n,raw in db.execute(
            "SELECT line,en_cells FROM messages WHERE line IN (59803,59818,59872,59891)")}
    return original,messages


def pages(messages,steam):
    """Keep the recorded waits, or move them to the Steam cell boundaries."""
    check(set(messages)==set(IDS) and all(token in ("*pause","*newline") for group in messages.values()
                                          for token in group if token.startswith("*")),"Unexpected Steam command")
    question,help_line=messages[59803][0],messages[59803][3]
    pardon,permit=messages[59818][::2]
    cargo,invite,like=messages[59872][::3]
    reply,friends,because,past=[v for v in messages[59891] if not v.startswith("*")]
    def split(line,*counts):
        words=line.split()
        stops=(0,*counts,len(words))
        rows=tuple(" ".join(words[a:b]) for a,b in zip(stops,stops[1:]))
        check(all(rows) and " ".join(rows)==line,"Changed Steam spacing")
        return rows
    intro,mean,house=split(because,5,13)
    result={
        59803:(split(question,3),split(help_line,5,7)),
        59818:((pardon,*split(permit,3)),),
        59872:(split(cargo,5),)+(((invite,),(like,)) if steam else ((invite,like),)),
        59891:(((reply,friends),(intro,mean,house),(past,)) if steam else
               ((reply,),(friends,intro),(mean,house,past))),
    }
    for n,groups in result.items():
        check(" ".join(row for page in groups for row in page)==
              " ".join(v for v in messages[n] if not v.startswith("*")),"Changed Steam wording")
        check(len(groups)==(1 if n==59818 else 2 if n==59872 and not steam else messages[n].count("*pause")),
              "Unexpected pause count")
    return result


@dataclass(frozen=True)
class Plan:
    steam: bool
    data: bytes
    layout: dict
    resumes: tuple
    shots: dict
    checks: tuple
    page_info: tuple
    inserted: tuple


def plan(steam):
    scene,messages=content()
    layout=pages(messages,steam)
    old=scene.data
    check(len(old)==1341,"Changed pilot length")
    data=bytearray()
    cursor=OLD
    checks=[]
    shots={}
    metrics=[]
    inserted=[]
    def copy_until(pc):
        nonlocal cursor
        stop=scene.at(pc)
        check(stop>=cursor,"Overlapping edits")
        checks.append((cursor,DEST+len(data),stop-cursor))
        data.extend(old[cursor-OLD:stop-OLD])
        cursor=stop
    def replace(start,stop,n,first,last,lead=False):
        nonlocal cursor
        copy_until(start)
        columns=9 if n<59872 else 14
        for i in range(first,last):
            rows=layout[n][i]
            check(len(rows)<=(3 if columns==9 else 4),"Too many rows")
            blocks=0
            widths=[]
            for j,row in enumerate(rows):
                if j or lead or i>first:
                    inserted.append((DEST+len(data),BR[0]))
                    data.extend(BR)
                    blocks+=1
                packed=batch.pack(row,columns)
                check(packed["pixels"]<=16*(columns-1),"Implicit line wrap")
                encoded=bytes.fromhex(packed["encoded"])
                inserted.extend((DEST+len(data)+i,byte) for i,byte in enumerate(encoded) if byte<128)
                data.extend(encoded)
                widths.append(packed["pixels"])
                blocks+=(packed["pixels"]+15)//16
            metrics.append(dict(line=n,page=i+1,rows=rows,pixels=widths,dispatches=blocks))
            if n!=59818:
                shots[f"{n}-{i+1}"]=DEST+len(data)
                if i<last-1:
                    inserted.append((DEST+len(data),WAIT[0]))
                    data.extend(WAIT)
                else:
                    check(old[scene.at(stop)-OLD]==WAIT[0],"Lost native wait")
        cursor=scene.at(stop)
    replace(k.QUESTION,k.FIRST,59803,0,1)
    replace(k.FIRST+1,k.SECOND,59803,1,2,True)
    replace(k.MOVING,k.WALK,59818,0,1)
    shots["59818-1"]=DEST+len(data)+(k.WAIT-k.WALK)
    ship_delta=DEST+len(data)-cursor
    replace(end.START,end.CARGO,59872,0,1)
    replace(end.CARGO+1,end.INVITE,59872,1,len(layout[59872]),True)
    replace(end.REPLY,end.GO,59891,0,1)
    replace(end.GO+1,end.FRIENDS,59891,1,2,True)
    replace(end.FRIENDS+1,end.END,59891,2,3,True)
    copy_until(end.END+6)
    resumes=tuple(v+(DEST-OLD if i<3 else ship_delta) for i,v in enumerate(scene.ship_resumes))
    check(cursor==OLD+len(old) and len(data)<0x700 and data[-3:]==bytes.fromhex("32 08 4c"),
          "Invalid relocated event")
    for a,b,size in checks:
        check(old[a-OLD:a-OLD+size]==data[b-DEST:b-DEST+size],"Changed control bytes")
    for pc,raw in zip(resumes,NAMES):
        check(data[pc-DEST-2:pc-DEST]==raw,"Lost name command")
    # Two actor turns also contain the byte pair 4A 00. Only the decoded
    # script positions distinguish those operands from the Julian lookup.
    check(data.count(bytes.fromhex("33 32 cc 08 4b 33 33 cc 08 4b"))==1,"Unexpected kitchen exits")
    for pc,op in zip(scene.ending_resumes[-2:],(b"\x3b\x08",b"\x4a\x00")):
        check(old[pc-OLD-2:pc-OLD]==op and not any(a<=pc-2<a+n for a,_,n in checks)
              and old.count(op)==data.count(op)+1,"Wrong omitted lookup")
    return Plan(steam,bytes(data),layout,resumes,shots,tuple(checks),tuple(metrics),tuple(inserted))


def fragments(image,trial):
    """Duplicate the reader at the same local addresses, without patching production code."""
    scene,_=content()
    check(image[OLD:OLD+len(scene.data)]==scene.data,"Changed Rowan script")
    reader=bytearray(image[0x3a5b10:0x3a5e16])
    player=bytearray(name_entry.assemble("player_dialogue"))
    letters=bytearray(name_entry.assemble("name_entry_vwf"))
    places=bytearray(image[end.TABLE:end.TABLE+16])
    def edit(blob,pos,old,new):
        check(len(old)==len(new) and blob[pos:pos+len(old)]==old,f"Changed reader operand {pos:X}")
        blob[pos:pos+len(new)]=new
    def word(n):
        return struct.pack("<H",n&65535)
    edit(reader,6,bytes.fromhex("5c90a3c6"),bytes.fromhex("5c805742"))
    for pos in (0x5b20,0x5ba8):
        edit(reader,pos-0x5b10,b"\xfc",b"\x42")
    def replace(pos,old,new):
        edit(reader,pos-0x5b10,word(old),word(new))
    replace(0x5bbd,scene.start+1,DEST+scene.start-OLD+1)
    replace(0x5bc2,scene.at(end.END)+1,trial.shots["59891-3"]+1)
    for index,addresses in enumerate(((0x5cd8,0x5dc6),(0x5d06,0x5de5),(0x5b31,),
                                      (0x5d01,0x5d31,0x5de0),(0x5cd0,),())):
        for pos in addresses:
            delta=int(pos>0x5da3)
            replace(pos,scene.ship_resumes[index]+delta,trial.resumes[index]+delta)
    for i in range(2):
        edit(places,i*8,word(scene.ship_resumes[i+4]),word(trial.resumes[i+4]))
    replace(0x5d5d,24,8)
    for addr in (0x5d60,0x5d7c,0x5d85,0x5d8b):
        i=addr-0x5b10
        off=reader[i]-0xe0
        check(off in (0,2,4,6),"Wrong name table displacement")
        edit(reader,i,bytes((0xe0+off,0xc7,0xed)),bytes((0x20+off,0x5e,0x42)))
    edit(player,23,bytes.fromhex("00a2c6"),bytes.fromhex("005842"))
    edit(player,len(player)-1,b"\xfa",b"\x42")
    for pos in (0x10f,0x117,0x11a,0x123):
        value=int.from_bytes(letters[pos:pos+2],"little")
        check(value in (0xa35b,0xa287,0xa279),"Wrong keyboard call")
        edit(letters,pos,word(value),word(value-0xa200+0x5800))
    edit(letters,0x174,word(0xfc),word(0x42))
    edit(letters,0x17c,word(scene.ship_resumes[2]),word(trial.resumes[2]))
    return ((DEST,trial.data),(0x425700,name_entry.assemble("pilot_steam")),(0x425780,player),
            (0x425800,letters),(0x425b10,reader),(0x425e20,places))


def insert(image,trial):
    check(r.sha(image)==rowan_expansion.EXPANDED and len(image)==0x800000,"Expected expanded Rowan")
    check(trial==plan(trial.steam),"Unreviewed replacement")
    check(image[DEST:DEST+4096]==image[0x25000:0x26000] and image[0x414a00:0x414c00]==bytes(512),
          "Occupied mirror or bitmap")
    check(event_direct.SLOT.unpack_from(image,ENTRY)==(0xe400,0xfc,0xe93d) and
          image[FALLBACK:FALLBACK+4]==bytes.fromhex("5c105bfa"),"Changed Rowan control")
    for off,payload in ((cartridge.FINAL_WIDTHS,batch.WIDTHS),(cartridge.TRIAL_MASKS,batch.MASKS)):
        check(image[off:off+len(payload)]==payload,"Incorrect installed Bold data")
    out=bytearray(image)
    limit=DEST
    for a,payload in fragments(image,trial):
        check(limit<=a<a+len(payload)<=DEST+4096,"Overlapping experiment")
        limit=a+len(payload)
        out[a:limit]=payload
    out[FALLBACK:FALLBACK+4]=bytes.fromhex("5c005742")
    event_direct.SLOT.pack_into(out,ENTRY,DEST&65535,0x42,(DEST+len(trial.data))&65535)
    checksum=sum(out)&65535
    for offset in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",out,offset,checksum^65535,checksum)
    check(out[:0xffdc]==image[:0xffdc] and out[0xffe0:0x400000]==image[0xffe0:0x400000]
          and sum(out)&65535==checksum,"Changed production bytes")
    return bytes(out)


def capture(root,image,hero,trial=None,*,english=False):
    root=root.resolve()
    root.mkdir(parents=True)
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Wrong boot state")
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    (root/"sha256.txt").write_text(r.sha(image)+"\n")
    route=hero.removeprefix("custom-")
    count={"sarah":2,"ellen":3,"julian":4,"thomas":4}[route] if route!=hero else 0
    walk=trial.shots["59818-1"] if trial else 0xfce683
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path=os.path.join(tmp,"trial.sfc")
        with open(path,"wb") as f:
            f.write(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(root),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"pilot_steam.lua"),
                   RS_ROUTE=str(ROUTES[route]),RS_CUSTOM=str(count),RS_WALK=str(walk),
                   RS_LETTERS=str(len(route) if count and english else 0))
        with (root/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=90",path,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=105)
    return r.read_trace(root)


def pixels(folder,trial,hero):
    from PIL import Image
    from . import latin
    def row(text):
        return latin.compose(text,batch.FONT)[0]
    def shot(index):
        key=f"{index:02d}" if isinstance(index,int) else index
        with Image.open(folder/(key+".png")) as im:
            check(im.size==(256,224),"Wrong image dimensions")
            data=im.convert("RGB").tobytes()
        return {(i%256,i//256) for i in range(256*224) if data[i*3:i*3+3]==b"\xff"*3}
    def render(rows,x,y):
        return {(x+u,y+v+16*i) for i,text in enumerate(rows)
                for u,v in (text if isinstance(text,set) else row(text))}
    def exact(index,*parts):
        check(shot(index)==set().union(*parts),f"Changed dialogue ink at {folder}/{index}")
    name=row("AAAAAAAA,") if hero=="custom-sarah" else row("Sarah")|{(x+32,y) for x,y in row(",")}
    question,answer=trial.layout[59803]
    exact(5,render((name,*question),96,151))
    exact(6,render(answer,96,151))
    origins=[]
    for i in (7,"walk"):
        seen=shot(i)
        points=render(trial.layout[59818][0],0,0)
        x0=min(x for x,y in seen)-min(x for x,y in points)
        y0=min(y for x,y in seen)-min(y for x,y in points)
        exact(i,{(x+x0,y+y0) for x,y in points})
        origins.append((x0,y0))
    check(16<=origins[0][0]-origins[1][0]<=28 and all(145<=y<160 for x,y in origins),
          "Changed walking window")
    if hero.endswith(("sarah","thomas")):
        return 4
    scene,_=content()
    upper=render(scene.news[3:],56,31)
    lower=list(scene.news[1:3])
    index=11
    for group in trial.layout[59872]:
        lower.extend(group)
        invitation=render(lower[-4:],16,119)
        exact(index,upper,invitation)
        index+=1
    reply=[]
    for group in trial.layout[59891]:
        reply.extend(group)
        exact(index,render(reply[-4:],16,15),invitation)
        index+=1
    return index-7


def verify_pair(control,folder,trial,hero):
    """Check commands outside the edited runs and all retained native lookups."""
    scene,_=content()
    rows=[r.read_trace(p) for p in (control,folder)]
    def events(trace):
        return [(f,v) for f,k,v in trace if k=="event"]
    kitchen=hero.endswith(("sarah","thomas"))
    exit_event="84B" if kitchen else "84C"
    before,after=map(events,rows)
    at=next(i for i,(_,line) in enumerate(before) if line.startswith("84A "))
    check(before[:at+1]==after[:at+1] and after[at+1][1]==before[at+1][1] and
          after[at+1][1].startswith(exit_event+" "),"Wrong event transition")
    if hero.startswith("custom-"):
        check(after[at][1].endswith("E6"*8),"Custom name absent")
    def steps(trace,relocated):
        for tick,kind,value in trace:
            if kind!="step":
                continue
            addr,op=(int(s,16) for s in value.split())
            if addr>>16==0x7e:
                continue
            for src,dest,size in trial.checks:
                delta=addr-(dest if relocated else src+0xc00000)
                if 0<=delta<size:
                    yield src+delta,op
                    break
    # Every dispatch in the replacement spans is known, including extra
    # newlines and the optional third stop in the invitation.
    expected=[(pc,op) for pc,op in trial.inserted if not kitchen or pc<trial.shots["59818-1"]]
    inserted=[]
    for f,kind,value in rows[1]:
        if kind=="step":
            pc,op=(int(s,16) for s in value.split())
            if pc>>16!=0x7e and not any(a<=pc<a+size for _,a,size in trial.checks):
                inserted.append((pc,op))
    check(inserted==expected,"Changed replacement dispatches")
    original=list(steps(rows[0],False))
    moved=list(steps(rows[1],True))
    check(original==moved and len(original)>=100 and moved[-1][1]==(0x33 if kitchen else 0x32),
          "Changed SFC controls")
    def names(trace,pointers,limit):
        for _,kind,value in trace:
            if kind!="name":
                continue
            pc,saved,end_pc,contents=value.split()
            index=pointers.index(int(pc,16))
            check(int(saved,16)==limit,"Incorrect saved end cursor")
            yield index,end_pc,contents
    old=list(names(rows[0],[p+0xc00000 for p in scene.ending_resumes],0xe93d))
    new=list(names(rows[1],trial.resumes,(trial.checks[0][1]+len(trial.data))&65535))
    expected=([0] if hero.endswith("thomas") else [])+[1,2]+([] if kitchen else [3,4,5])
    check([i for i,_,_ in new]==expected and old[:len(new)]==new and
          [i for i,_,_ in old[len(new):]]==([] if kitchen else [6,7]),"Unexpected live substitutions")
    seen=[(f,v.split()[0],int(v.split()[1],16)) for f,k,v in rows[1] if k=="capture"]
    check([pc for f,key,pc in seen if key not in ("walk","08","09","10")][4:]==list(trial.shots.values())[:3 if kitchen else None]
          and rows[1][-1]==(7300,"done",str(len(seen)-1)),"Missing or extra text page")
    return dict(commands=len(moved),new_commands=len(inserted),names=expected,exit=exit_event,reference=before[at+1][0],
                frame=after[at+1][0],difference=after[at+1][0]-before[at+1][0],
                exact_screens=pixels(folder,trial,hero))


CASES={"julian":("steam","sfc"),"custom-sarah":("steam","sfc"),
       "custom-julian":("steam",),"thomas":("steam",)}
HASHES={"control":rowan_expansion.EXPANDED,
        "sfc":"af373fe8059f3a126dc68ff26495c0174c23e098c9bc70e579b7e85e72bfe664",
        "steam":"1d6fc13702fb0976dcfe5d12df4204769a8baf4ba9768c624557b7edbe1e526e"}


def replay(root,expanded):
    check(r.sha(expanded)==HASHES["control"],"Wrong Rowan control")
    for hero,modes in CASES.items():
        for case in ("control",*modes):
            trial=plan(case=="steam") if case!="control" else None
            cart=insert(expanded,trial) if trial else expanded
            check(r.sha(cart)==HASHES[case],"Wrong trial bytes")
            capture(root/hero/case,cart,hero,trial)


TIMES={ "julian":(6008,5948),"custom-sarah":(5859,5863),
        "custom-julian":(6368,6308),"thomas":(5530,5534)}


def verify(root=ROOT):
    from PIL import Image
    def mask(path):
        with Image.open(path) as im:
            check(im.size==(256,224),"Missing native window")
            return bytes(pixel==(255,255,255) for pixel in im.convert("RGB").getdata())
    result=dict(images=HASHES,omitted=[dict(line=59872,lookup="3B 08",label="Loanne"),
                dict(line=59891,lookup="4A 00",label="Julian or custom name")],layouts={},traces={})
    for case in ("sfc","steam"):
        trial=plan(case=="steam")
        result["layouts"][case]=dict(start=f"{DEST:06X}",size=len(trial.data),pages=trial.page_info)
    for hero,modes in CASES.items():
        control=root/hero/"control"
        for case in ("control",*modes):
            path=root/hero/case
            check((path/"sha256.txt").read_text().strip()==HASHES[case] and
                  (path/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong replay source")
            if case=="control":
                continue
            info=verify_pair(control,path,plan(case=="steam"),hero)
            check((info["reference"],info["frame"])==TIMES[hero],"Changed 84A timing")
            same=(1,2,3,4) if info["exit"]=="84B" else (1,2,3,4,8,9,10)
            for i in same:
                name=f"{i:02d}.png"
                check(mask(control/name)==mask(path/name),"Changed earlier window "+name)
            info["unchanged_screens"]=len(same)
            result["traces"][hero+"/"+case]=info
    return result


def gallery(root=ROOT):
    from .comparison import comparison
    result=verify(root)
    page,compare=comparison(root,"Sinon tavern","Rowan",
        [("kitchen","Kitchen"),("invite","Invitation"),("waits","Pause placement"),("names","Player names")],
        switchable=True)
    page.append("<p>Two private experiments use the original Steam wording. Both keep the approved Bold "
                "font and native window sizes. One retains the SFC pauses. The other follows Steam’s "
                "pauses, including an extra stop in Julian’s invitation. Both change timing.</p>")
    def rows(hero,left,right,items):
        return [(name,hero+"/"+left+"/"+a,hero+"/"+right+"/"+b) for name,a,b in items]
    captions=("Rowan","Steam wording and pauses")
    compare("kitchen","Thomas asks for help",
            "IDs 59803 and 59818. Thomas’s automatic request uses all three lines as he walks. "
            "Steam’s wording, including “Permit us run of your kitchen!”, is intact.",
            "Window",rows("julian","control","steam",[(name,key,key) for name,key in
                (("Question","05"),("Follow-up","06"),("Request","07"),("Walking","walk"))]),captions=captions)
    compare("invite","The cargo and Ellen’s reply",
            "IDs 59872 and 59891. Steam English omits Loanne and Julian’s name. Both native windows "
            "stay visible during the exchange.",
            "Moment",rows("julian","control","steam",[("Cargo","11","11"),("Invitation","12","13"),
            ("First reply","13","14"),("Memories","14","15"),("Last line","15","16")]),captions=captions)
    compare("waits","Same words, different pauses",
            "Steam adds a stop before Julian’s last sentence and groups Ellen’s first two lines together. "
            "The two trials exit at the same frame with this input pattern, 60 frames earlier than Rowan.",
            "Pause",rows("julian","sfc","steam",[("Invitation","12","12"),("Final invitation","12","13"),
            ("Reply","13","14"),("Memories","14","15"),("Last line","15","16")]),
            captions=("SFC pauses","Steam pauses"))
    compare("names","Where does a custom name appear?",
            "The keyboard entered eight capital As. Sarah’s comma still follows her name. "
            "The Steam line addressing Julian has no name slot. The player’s stored name stays intact.",
            "Character",[("Sarah","custom-sarah/control/05","custom-sarah/steam/05"),
            ("Julian","custom-julian/control/14","custom-julian/steam/14"),
            ("Thomas · default","thomas/control/03","thomas/steam/03")],captions=captions)
    page.append("<footer>Captured with Mesen on expanded Rowan and two temporary copies. "
                "Private test only. <a href='results.json'>Measurements</a></footer></body></html>")
    (root/"index.html").write_text("\n".join(page),encoding="utf-8")
    (root/"results.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return result


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture",action="store_true")
    parser.add_argument("--root",type=Path,default=ROOT,help="Local review directory")
    args=parser.parse_args()
    if args.capture:
        from . import rowan_build
        replay(args.root,rowan_expansion.relocate(rowan_build.build())[0])
    print(gallery(args.root)["traces"])
