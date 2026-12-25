"""Natural skill mastery announcements on the two recorded opening routes."""
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

from . import dill as d, dill_actions as spoken, reward_willow as rewards
from .remaster import check

q,r=spoken.q,spoken.r
ROOT=r.WORK/"fennel-mastery"
STUDY=ROOT/"cold"
SIDES=("control","trial")
START={"thomas":(25548,), "khalid":(71697,71732)}
FRAMES={"thomas":tuple(range(25532,26100)), "khalid":tuple(range(71681,71861))}
END={"thomas":137415,"khalid":76480}
LAST={"thomas":38945,"khalid":76480}
TITLE=tuple((0x8a30+512*i,224)for i in range(4))
REMAINS={"thomas":((0x1f3c,10),*TITLE),"khalid":((0x1f40,6),*TITLE)}
h=bytes.fromhex


def worker(digest,route):
    turns={name:times+tuple(k+20 for k in times)for name,times in START.items()}
    import ctypes
    from hashlib import sha256
    # Observe the same power-on controller run, including stack bytes after
    # the final detailed sample. No emulator data is changed.
    core=q.n.th.core
    run=core.run
    lib=q.n.th.loanne_gate.a.library()
    def observe(*args,**kwargs):
        button=core.button
        def press(frame,hero):
            t=frame-1
            if FRAMES[route][-1]<t<LAST[route]:
                raw=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                masked=bytearray(raw)
                out.write(sha256(raw).digest())
                for start,n in REMAINS[route]:
                    out.write(raw[start:start+n])
                    masked[start:start+n]=bytes(n)
                out.write(sha256(masked).digest())
            return button(frame,hero)
        with patch.object(core,"button",press):
            run(*args,**kwargs)
    with open("remains.bin","wb")as out,patch.object(core,"run",observe), \
            patch.object(q,"TURNS",turns),patch.object(q,"FRAMES",FRAMES):
        q.worker(digest,route)


if __name__=="__main__":
    import sys
    worker(*sys.argv[1:])


def capture(root,image,route):
    q.n.th.loanne_gate.h._capture(root/route,image,r.sha(image),route,module="tools.fennel_mastery")


@lru_cache(None)
def assembly():
    return rewards.name_entry.assemble("fennel_mastery")


# ID, original address, Japanese, Steam, width, second line graphics.
META=((130,0x2cd4,"影ぬい","Shadow Weave",7,0xf250),
      (94,0x2b6c,"アクセルスナイパー","Lightspeed",10,0xf410),
      (40,0x2950,"みね打ち","Blunt Strike",7,0xf620))


def recipe(params):
    first=rewards.battle_brook.tiles("You acquire",10,False)
    check(len(params)==len(META)and not any(assembly()[128:0x9e0]) and len(assembly())<=0xb00,
          "Mastery guard or tile code exceeds space")
    code=assembly()[:128].rstrip(b"\0")
    edits=[(0x2d146,h("2200ee5e")),(0x5eee00,code),(0x5ef7e0,assembly()[0x9e0:]),(0x5eeff0,first[:304]+first[336:640])]
    for i,(_,_,_,title,width,addr)in enumerate(META):
        strip=rewards.battle_brook.tiles(title+"!",7,False)
        edits.append((0x5e0000+addr,strip[:224]+strip[240:464]))
        block=h("c2205a8b")
        for j in range(2):
            block+=q.transfer(0xeff0+j*304,0x8a30+j*512,(2*width-1)*16,0x5e)
            block+=q.transfer(addr+j*224,0x8e30+j*512,224,0x5e)
        block+=q.s.c.q.wait(params[i])+h("cad0fd ab7a4c40f8")
        check(len(block)<=(112 if i==2 else 128),"Mastery delay overflow")
        edits.append((0x5eee80+128*i,block))
    return sorted(edits)


PARAMS=(109708,99756,109680)
BASE=d.SHA
MARKS=((0x5eee00,0x5ef900,"5357d4328d8a867a3761cb198e155b4192e8f6e9828591242ce190ce804e3bf7"),
       (0x2d0d4,0x2d16b,"fa2469169afa75006162a2acc13aa35817b39eef04944a5bbdb3728dfd406e51"),
       (0x3d9add,0x3d9ae8,"126273b58cb1c3bdac57d46b46f15b1a1cf47fd0f9b0e98373681e1e4493e2be"),
       (0x3d9b28,0x3d9b29,"de7d1b721a1e0632b7cf04edf5032c8ecffa9f9a08492152b926f1a5a7e765d7"),
       (0x20707,0x20726,"305485357924b95ac160caa8806e048da9ad45f002ef98abfb960ece9a6d50d4"))


def guard(image):
    import sqlite3,re
    from contextlib import closing
    for lo,end,digest in MARKS:
        check(r.sha(image[lo:end])==digest,"Changed mastery reader or storage at "+hex(lo))
    check(image[0x5eee00:0x5ef900]==image[0x1eee00:0x1ef900]==r.rom_bytes()[0x1eee00:0x1ef900],
          "Occupied mastery mirror")
    source=d.read()
    for m in re.finditer(rb"[\xee-\xf8]\x5e",image):
        i=m.start()-2
        dest=int.from_bytes(image[i+1:i+3],"little")
        check(image[i:i+4]==source[i:i+4]and (image[i]not in (0x22,0x5c)or 0xf5d0<=dest<0xf620),
              "Unexpected mastery reference at "+hex(i))
    for dst in (0xee00,0xee80,0xef00,0xef80,0xeff0,0xf120,0xf250,0xf330,0xf410,0xf4f0,0xf620,0xf700,0xf7e0,0xf840):
        check((0x5e0000+dst).to_bytes(3,"little")not in image,"Existing mastery reference")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT ja,en FROM strings WHERE category='system' AND id=342").fetchone()
        check(row==("{ACTION}の\n極意を取得した","You acquire {ACTION}!"),"Changed mastery wording")
        for slot,addr,jp,title,*_ in META:
            pc=0x3d0000+addr
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                           "WHERE category='skills' AND slot=?",(slot,)).fetchone()
            check(row==(pc,jp,jp,title,image[pc:pc+10]),"Changed Steam skill "+title)


def apply(image):
    guard(image)
    trial=q.s.anise.join(image,d.read(),recipe(PARAMS))
    if r.sha(image)==BASE:
        check(r.sha(trial)==SHA,"Unexpected standalone mastery cartridge")
    return trial


def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(control)==trial,"Unexpected mastery comparison")
    def side(folder,image):
        for route in START:
            capture(folder,image,route)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,[root/key for key in SIDES],(control,trial)))


SHA="cdbadf9fbb51eaef07bee6eb1aa474827d9e7c7affccf417deb272c2c3ee2d0f"
TRACE="e5c33693b97e2ac013ccc9717a8003d242bab6bdbd842261563d4cd9a1bec6e4"
SHOTS=(25565,71712,71752)
VISIBLE=((25552,25593),(71703,71727),(71737,71796))
INTERRUPTS={"thomas":[25550],"khalid":[71701,71734,71735]}
DELTA={"thomas":"5be0fe82f02f3a7a88187d3a84716fcf86491f5cf6bfaac946d0a612fe09f2ab",
       "khalid":"1e19819fb20c094f0e633a65f5ec9cb941e46191f1befc41c0c911d65e558108"}
VIDEO={"thomas":"d9ed1eccd1b4249a3e02158cf1845feb405a7591054d0410e09dda6244fe90e9",
       "khalid":"0f64854b3ed2dad105c2ba7be402959c7c45a0b235ab5b684a83e79b00443c53"}
PHASE="0bdcb8c8a66f07feb7bcd93810f8178e78205bd864f57e2d0fa774407b7d3f20"
STALE={"thomas":range(25550,38944),"khalid":(*range(71701,71728),*range(71734,76480))}


def field(pair,route,inputs):
    import json
    from itertools import zip_longest
    th=q.n.th
    info=json.loads(q.a.SAME(pair,"core.json"))
    check(info["frames"]==END[route]and info["route"]==("field-thomas"if route=="thomas"else route),
          "Changed controller route")
    for label in info["captures"].values():
        q.a.SAME(pair,label+".png")
    if route=="khalid":
        for name in ("trace.tsv","battle.tsv","points.tsv","entry.bin"):
            q.a.SAME(pair,name)
        check(len(info["captures"])==54,"Incomplete Loanne route")
    else:
        check(info["captures"]=={str(t):f"t{t}"for t in th.SHOTS},"Different Thomas route")
    rows={}
    wins=[]
    money=[]
    start,col=(0,14)if route=="thomas"else(51629,12)
    with (pair[0]/"field.tsv").open()as old,(pair[1]/"field.tsv").open()as new:
        for t,(v,w)in enumerate(zip_longest(old,new),start):
            x,y=v.split(),w.split()
            check(len(x)==len(y)==col+2 and int(x[0])==t and x[:col]==y[:col]and x[-1]==y[-1],
                  f"Changed field, party or controls at {t}")
            rows[t]=x[col],y[col]
            if route=="thomas":
                check(int(x[-1])==inputs[t],"Changed Thomas inputs")
                if t>=36999:
                    if x[1]=="B45":
                        wins.append(t)
                    if not money or money[-1][1]!=int(x[11]):
                        money.append((t,int(x[11])))
    check(t+1==END[route]and {j for j,(a,b)in rows.items()if a!=b}==set(STALE[route]),
          "Unexpected WRAM lifetime")
    if route=="thomas":
        check(tuple(wins)==th.RESULTS and tuple(money)==th.PURSE and x[1:5]==["531","000","216","168"],
              "Changed fights, money or endpoint")
        for t in th.RAM:
            for folder,digest in zip(pair,rows[t]):
                raw=(folder/f"w{t}.bin").read_bytes()
                th.check_ram(t,raw)
                check(r.sha(raw)==digest,"Stale Thomas checkpoint")
    return rows


def phase(pair,route,rows):
    check(q.n._events(pair,route)==INTERRUPTS[route],"Changed battle state or timing")
    for tick in START[route]:
        for j in (tick-6,tick+14):
            left,right=[(p/f"cpu{j}.bin").read_bytes()for p in pair]
            check(len(left)==len(right)==823407,"Incomplete processor evidence")
            for tag,n in ((b"VRA:065536:",65536),(b"RAM:131072:",131072)):
                pos=left.index(tag)+len(tag)
                check(pos==right.index(tag)+len(tag),"Changed processor record")
                old,new=left[pos:pos+n],right[pos:pos+n]
                if n==65536:
                    changed=q.n.z.changes(old,new)
                else:
                    check((r.sha(old),r.sha(new))==rows[j],"Changed snapshot work RAM")
                    actual=q.n.z.changes(old,new)
                    tiles={k-0x4200:v for k,v in actual.items()if 0x8a00<=k<0x9200}
                    check(tiles==changed,"VRAM is inconsistent with the title transfer")
                left=left[:pos]+left[pos+n:]
                right=right[:pos]+right[pos+n:]
            check(left==right and b"SND:066560:"in left,"Changed CPU or sound state")
    return END[route]-7999


def remaining(pair,route,rows,last):
    """Every mismatch after the sampled panels must be an unchanged leftover."""
    from hashlib import sha256
    data=[(p/"remains.bin").read_bytes()for p in pair]
    ranges=REMAINS[route]
    width=64+sum(n for _,n in ranges)
    ticks=range(FRAMES[route][-1]+1,LAST[route])
    check(len(data[0])==len(data[1])==len(ticks)*width,"Incomplete late memory check")
    previous=[b"".join(block[p:p+n]for p,n in ranges)for block in last]
    stale=q.n.z.changes(*(x.ljust(1024,b"\0")for x in previous))
    lifetime=sha256()
    for i,t in enumerate(ticks):
        a,b=[buf[width*i:width*(i+1)]for buf in data]
        check((a[:32].hex(),b[:32].hex())==rows[t] and a[-32:]==b[-32:],
              f"Unrelated late WRAM change at {t}")
        now=q.n.z.changes(a[32:-32].ljust(1024,b"\0"),b[32:-32].ljust(1024,b"\0"))
        check(now.items()<=stale.items(),f"New data in residual graphics or stack at {t}")
        if len(stale)!=len(now):
            lifetime.update(t.to_bytes(4,"little")+len(now).to_bytes(2,"little"))
        stale=now
    if route=="khalid":
        entry=q.n.z.gate.f.t.ENTRY
        snapshots=[]
        for folder,digest in zip(pair,rows[entry]):
            state=(folder/"address.bin").read_bytes()
            start=state.index(b"RAM:131072:")+11
            check(len(state)==823407 and r.sha(state[start:start+131072])==digest,"Stale address snapshot")
            snapshots.append(state[:start]+state[start+131072:])
        check(snapshots[0]==snapshots[1] and len(stale)==424,"Unrelated address changes")
    return lifetime.hexdigest()


COMMAND_PHASE="a40c1c6fc14da9de1868679aeab3bf8e8f9ad6f64bd5b5d3c35991c283328e3c"


def expected_delta(image):
    if image[0x5d4177:0x5d417b]==h("5c008668"):
        return dict(DELTA,khalid="da7f3072e2f5e8217f5dcdf71487307b238f33336ffc17ed78924b2d32ef5ea5")
    return DELTA


def memory(pair,route,rows,expected_phase,pin):
    from itertools import zip_longest
    from hashlib import sha256
    from struct import pack
    sparse=sha256()
    phases=[sha256(),sha256()]
    if route=="khalid":
        combat=iter(zip_longest(*(q.n.z.lp.frames(folder)for folder in pair)))
        for t in range(q.n.z.lp.FIGHT,FRAMES[route][0]):
            u,v=next(combat)
            check(int(u[0][0])==t and u==v,"Earlier palace fight changed")
        frames=[dict((int(x[0]),x[3])for x in (line.split()for line in (p/"frames.tsv").read_text().splitlines()))
                for p in pair]
    common=set(range(0x1f3c,0x1f6f))
    scratch={0x91d,0x91e,0x94b,0x962,0x963,0x964,0x966,0x967,0x96a,0x96b,0x96c,0x972,
             0x974,0x975,0x97e,0x9a8,0x9a9,0x9aa,0x9ad,*range(0x9fa,0x9fd),*range(0xa77,0xa97)}
    blocks=dict(recipe(PARAMS))
    for (t,x),(u,y)in zip_longest(*(q.n.z.stream(p/"memory.z",131072,FRAMES[route])for p in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Stale controller WRAM")
        if route=="khalid":
            for (record,raw),buf,logs,digest in zip(next(combat),(x,y),frames,phases):
                check(int(record[0])==t and record[3]==logs[t]and record[5]==r.sha(buf[0x10000:]),
                      "Stale palace record")
                # Snes9x's video callback occurs just before the end of a CPU step.
                for pos,(a,b)in sorted(q.n.z.changes(raw,buf[0x2000:0xb000]+buf[0xf000:0xf500]).items()):
                    digest.update(pack("<IIBB",t,pos,a,b))
        if x==y:
            continue
        idx=0 if route=="thomas"else 1 if t<71734 else 2
        slot,_,_,_,cells,addr=META[idx]
        allowed=common.copy()
        if t in INTERRUPTS[route]:
            allowed.update(scratch)
        elif t-1 in INTERRUPTS[route]:
            allowed.update(range(0x9fa,0x9fd))
        for j in range(4):
            start=0x8a30+j*512
            n=16*(cells*2-1)if j<2 else 224
            allowed.update(range(start,start+n))
            if t==SHOTS[idx]:
                buf=blocks[0x5eeff0 if j<2 else 0x5e0000+addr]
                p=(j%2)*len(buf)//2
                check(y[start:start+n]==buf[p:p+n] and x[0x942]==y[0x942]==slot,
                      "Wrong mastery ID or transferred tiles")
        diff=q.n.z.changes(x,y)
        check(set(diff)<=allowed,f"Unrelated mastery RAM change at {t}: {sorted(set(diff)-allowed)[:3]}")
        for pos,(a,b)in sorted(diff.items()):
            sparse.update(pack("<IIBB",t,pos,a,b))
    if route=="khalid":
        check(next(combat,None)is None and all(h.hexdigest()==expected_phase for h in phases),"Different palace phase")
    check(sparse.hexdigest()==pin,"Unexpected mastery scratch changes")
    return remaining(pair,route,rows,(x,y))


def pictures(pair,route,write):
    from tempfile import TemporaryDirectory
    from hashlib import sha256
    from itertools import zip_longest
    frames=FRAMES[route]
    logs=[(p/"frames.tsv").read_text().splitlines()for p in pair]
    check(all(len(lines)==len(frames)for lines in logs),"Incomplete mastery pictures")
    digest=sha256()
    count=0
    for i,((t,x),(u,y))in enumerate(zip_longest(*(q.n.z.stream(p/"screens.z",114688,frames)for p in pair))):
        check(t==u==frames[i]and all(line[i].split()==[str(t),"256","224",r.sha(raw)]
                  for line,raw in zip(logs,(x,y))),"Stale video sample")
        idx=next((k for k,(lo,hi)in enumerate(VISIBLE)if lo<=t<=hi),None)
        check((x==y)==(idx is None),"Unexpected mastery animation at "+str(t))
        if idx is None:
            continue
        digest.update(t.to_bytes(4,"little")+x+y)
        count+=1
        width=16*META[idx][4]-8
        # The final eight pixels of the second row are transferred a
        # frame later on both sides. Leave every other pixel unchanged.
        end=55 if t==VISIBLE[idx][0]else 63
        masked=bytearray(y)
        for k in range(31,end):
            j=k*512+60
            masked[j:j+2*(width+2)]=x[j:j+2*(width+2)]
        check(masked==x,"Unexpected change beyond mastery panel")
        for top,text in ((31,"You acquire"),(47,META[idx][3]+"!")):
            ink,_=rewards.latin.compose(text,rewards.batch.FONT)
            outline={(a+dx,b+dy)for a,b in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
            # Take both colors from the native Japanese character on
            # the same frame, including the closing brightness fade.
            row=(33,35,40)[idx]*512+64
            for shade,want in ((x[row:row+2],ink),(x[row-512:row-510],outline)):
                check(all(y[(top+b)*512+64+2*a:(top+b)*512+66+2*a]==shade
                        for a,b in want if top+b<end),"Changed mastery ink or outline")
        if t==SHOTS[idx]:
            with TemporaryDirectory()as tmp:
                for p,raw in zip(pair,(x,y)):
                    target=Path(tmp)/f"{t}.png"
                    q.n.z.gate.a.CORE.png(target,raw,256,224,512,2)
                    dst=p/target.name
                    if write:
                        dst.write_bytes(target.read_bytes())
                    check(dst.read_bytes()==target.read_bytes(),"Different gallery picture")
    check(digest.hexdigest()==VIDEO[route],"Different native or trial title pictures")
    return count


def verify(root,control,trial,*,write=False):
    import json
    check(apply(control)==trial,"Unexpected mastery comparison")
    result=dict(control=r.sha(control),trial=r.sha(trial))
    for route in START:
        pair=[root/side/route for side in SIDES]
        for folder,sha in zip(pair,(result["control"],result["trial"])):
            check((folder/"sha256.txt").read_text().strip()==sha,"Wrong mastery recording")
        rows=field(pair,route,q.tape(control))
        turns=phase(pair,route,rows)
        pins=expected_delta(control)
        residue=memory(pair,route,rows,PHASE if pins==DELTA else COMMAND_PHASE,pins[route])
        check(residue==("00e7c0bdf96555595497066158ed7062c9024adb20a4b33137889b375b4e62de"if route=="thomas"
                        else r.sha(b"")),"Changed scratch lifetime")
        count=pictures(pair,route,write)
        result[route]=dict(field=len(rows),turns=turns,samples=len(FRAMES[route]),visible=count,
                           video=VIDEO[route],delta=pins[route],residue=residue,temporary=len(STALE[route]))
    if write:
        gallery(root)
        (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    from base64 import b64encode
    html="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Fennel · Skill mastery</title>
<style>
body{max-width:1040px;margin:4% auto;background:#11202a;color:#e9f2ed;font:17px/1.5 system-ui;padding:1rem}
h1,h2{color:#ffd187}h2{margin-top:2rem}p,figcaption{color:#bfd1d6}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}
img{image-rendering:pixelated;display:block;width:100%;margin-top:.6rem}
@media(max-width:650px){section{grid-template-columns:1fr}}
</style><h1>Skill mastery after a victory</h1>
<p>Controller input from reset on Snes9x. The Steam message uses two lines in each existing window.
The Bold letters start at the same left edge as other victory notices.
One clear pixel separates the final letter and exclamation mark.</p>"""
    for i,(slot,_,jp,name,_,_)in enumerate(META):
        route="thomas"if i==0 else "khalid"
        lo,hi=VISIBLE[i]
        html+=f"<h2>{route.title()}’s route · {name}</h2><p>Steam skill {slot} · Frame {SHOTS[i]:,} · {hi-lo+1} visible frames</p><section>"
        for key,label in zip(SIDES,(jp+"の極意を取得した","You acquire "+name+"!")):
            raw=b64encode((root/key/route/f"{SHOTS[i]}.png").read_bytes()).decode()
            html+=f'<figure><figcaption>{label}</figcaption><img src="data:image/png;base64,{raw}" alt="{label}"></figure>'
        html+="</section>"
    (root/"index.html").write_text(html+"</html>",encoding="utf-8")


def campaign(folder,root,control,trial,proof=None):
    """Bind both independent campaigns to the shorter combat evidence."""
    import json
    if proof is None:
        proof=verify(root,control,trial)
    check(proof==json.loads((root/"results.json").read_text())and
          (proof["control"],proof["trial"])==(r.sha(control),r.sha(trial))and
          all(proof[name]["delta"]==expected_delta(control)[name] and proof[name]["video"]==VIDEO[name]for name in START),
          "Wrong mastery proof")
    changed=set()
    for side,session in zip(SIDES,(folder/"rows/trial",folder/"palace/trial")):
        ref=root/side/"khalid"
        check((session/"sha256.txt").read_text().strip()==proof[side]==(ref/"sha256.txt").read_text().strip(),
              "Changed campaign image")
        shots=json.loads(q.a.SAME((ref,session),"core.json"))["captures"]
        files={"core.json","battle.tsv","field.tsv","points.tsv","entry.bin","address.bin","boss.tsv","boss.z",
               "trace.tsv",*(label+".png"for label in shots.values())}
        check(len(files)==63,"Incomplete Loanne evidence")
        for name in files:
            if q.a.SAME((ref,session),name)!=(root/"control/khalid"/name).read_bytes():
                changed.add(name)
    check(changed=={"address.bin","boss.tsv","boss.z","field.tsv"},"Unrelated palace changes")
    # The long campaign tracks party and RNG fields differently, but its
    # complete memory and controls must match the focused run at each tick.
    for side,session,sha,pin in (("control",d.FINAL/"route",BASE,d.t.TUNED_TRACE),
                                 ("trial",folder/"route",r.sha(trial),TRACE)):
        ref=root/side/"thomas"
        check((session/"sha256.txt").read_text().strip()==sha and
              r.sha((session/"field.tsv").read_bytes())==pin,"Different Thomas campaign recording")
        with (ref/"field.tsv").open()as a,(session/"field.tsv").open()as b:
            for t,(left,right)in enumerate(zip(a,b)):
                x,y=left.split(),right.split()
                check(x[:9]==y[:9]and x[11]==y[11]and x[-2:]==y[-2:] and int(x[0])==t,
                      f"Different Thomas campaign state at {t}")
            check(t==END["thomas"]-1 and not a.read()and not b.read(),"Incomplete Thomas campaign")
        for k in q.n.th.RAM:
            if (session/f"w{k}.bin").exists():
                q.a.SAME((ref,session),f"w{k}.bin")
    return dict(palace=sorted(changed),thomas=TRACE)
