"""Inspect the two native Kick turns in the throne room against a no-Kick control."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import ctypes
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch
import zlib

from . import hemlock_kick as k,laurel_palace as lp,loanne_gate as gate
from .remaster import check

r=k.r
ROOT=r.WORK/"redwood/trial/kick-boss"
BASE="3d015c7e2d4fc70e64f59f52dcf6069223342704e0dd1ebdcc6bd7d47f74684c"
SHA="dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6"
WINDOWS=((69332,69365),(70172,70205))


def worker(digest):
    """Observe the regular throne replay after each frame and during video refresh."""
    run=gate.a.CORE.run
    def record(*args,**kwargs):
        lib=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
        video=zlib.compressobj(1)
        memory=zlib.compressobj(1)
        class Observer:
            tick=0
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                @type(callback)
                def receive(ptr,w,h,pitch):
                    callback(ptr,w,h,pitch)
                    if ptr and 69328<=self.tick<=70210:
                        raw=ctypes.string_at(ptr,pitch*h)
                        pictures.write(video.compress(b"".join(raw[y*pitch:y*pitch+2*w]for y in range(h))))
                self.receive=receive
                lib.retro_set_video_refresh(receive)
            def retro_run(self):
                self.tick+=1
                lib.retro_run()
                if lp.FIGHT-1<=self.tick<lp.END:
                    buf=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                    states.write(memory.compress(buf))
        with open("screens.z","wb")as pictures,open("memory.z","wb")as states,patch.object(ctypes,"CDLL",return_value=Observer()):
            run(*args,**kwargs)
            pictures.write(video.flush())
            states.write(memory.flush())
    with patch.object(gate.a.CORE,"run",record):
        gate.f.worker(digest)


def capture(root,base,candidate):
    images=k.pair_images(base,candidate)
    check(tuple(map(r.sha,images))==(BASE,SHA),"Wrong Redwood boss pair")
    def take(args):
        side,image=args
        gate.h._capture(root/side,image,r.sha(image),module="tools.redwood_boss")
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(take,zip(("control","trial"),images)))
    return gallery(root,base,candidate)


def identities(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for kind,slot,source,size,ja,en in (("enemy_skills",110,0x3d360c,10,"ぶちかまし","Headbutt"),
                                           ("enemies",31,0x3d0b78,8,"悪鬼","Evil Ogre")):
            row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                           "WHERE category=? AND slot=?",(kind,slot)).fetchone()
            check(row==(source,image[source:source+size],ja,ja,en),"Changed boss record for "+en)


def stream(path,stride,frames):
    decoder=zlib.decompressobj()
    with path.open("rb")as f:
        for t in frames:
            sample=bytearray()
            while len(sample)<stride:
                chunk=decoder.unconsumed_tail or f.read(65536)
                check(chunk,"Missing data at "+str(t))
                sample.extend(decoder.decompress(chunk,stride-len(sample)))
            yield t,bytes(sample)
        check(not decoder.decompress(decoder.unconsumed_tail+f.read()) and decoder.eof and not decoder.unused_data,
              "Trailing data in "+path.name)


def changes(a,b):
    if a==b:
        return {}
    return {j:(a[j],b[j])for i in range(0,len(a),256)if a[i:i+256]!=b[i:i+256]
            for j in range(i,i+256)if a[j]!=b[j]}


# The standard no-Kick and trial runs were recorded before this observer.
# Pin both original logs, including the timing of every differing digest.
FIELDS=("e8a1464cf722fc58010cbe3a38c2f5dbdb84125f877ee15ffeae6eaea6dda90c",
        "98230c75f8bfce734eb5162efb61504b34e5ebdbf7505b823a280b5f76f71dc8")
BOSS=("90c0117a2c613cd71865efcf6f3cb214d39d71d8ea2f28d4ac66023522afd50e",
      "d269a80ee170e652700e2a7ceb4d24aab13c05ed55ba29474dc490f698dda387")
RAW="a2c2a8562670b8ee5fe9bb51e4d29ba5dd1df66e80631d1dc68711826d8cc1c2"
SHOTS=(69348,70188)
BAND=range(69328,70211)
OVERLAP=range(lp.FIGHT-1,lp.END)
PATCHES={67468:(0x9da1,b"\x0f",b"\xff"),70922:(0x98b8,b"\x1c\x55",b"\0\0")}
DRAW={t for start,end in WINDOWS for t in range(start-3,end)}
PICTURES={t for start,end in WINDOWS for t in range(start,end+1)}


def _fields(pair):
    logged=[(p/"field.tsv").read_bytes()for p in pair]
    rows=[[line.split()for line in data.decode().splitlines()]for data in logged]
    check(all([int(v[0])for v in side]==list(range(51629,76480))for side in rows),"Missing field tick")
    altered=[]
    for a,b in zip(*rows):
        check(len(a)==len(b)==14 and a[:12]==b[:12]and a[13]==b[13],"Field mechanics changed at "+a[0])
        if a[12]!=b[12]:
            altered.append(int(a[0]))
    check((len(altered),altered[0],altered[-1])==(2205,66060,71147)
          and tuple(map(r.sha,logged))==FIELDS,"Changed field replay")
    return rows,altered


def _effect(t,addr):
    if 0x1f2d<=addr<=0x1f6e:
        return "stack"
    if 0x9fa<=addr<=0x9fc:
        return "scratch"
    if 0xa77<=addr<=0xaa1:
        return "glyph"
    if t in (69329,70169) and 0x91d<=addr<=0x9ad:
        return "cursor"
    if t in DRAW and (0x8430<=addr<0x84a0 or 0x8630<=addr<0x86a0):
        return "title"
    if (t,addr)in ((70165,0x99be),(70472,0x93bf),(70922,0x98b8),(70922,0x98b9)):
        return "clear"
    raise ValueError(f"Unexpected work RAM difference at {t} in {addr:04X}")


def _wram(pair,rows,altered):
    from collections import Counter
    from itertools import zip_longest
    changes_by_frame={}
    selected=[]
    counts=Counter()
    for (t,a),(other,b) in zip_longest(*(stream(d/"memory.z",131072,OVERLAP)for d in pair)):
        check(t==other and all(r.sha(data)==log[t-51629][12]for data,log in zip((a,b),rows)),
              "Changed work RAM at "+str(t))
        if a[0x91b]&15==10 and a[0x99e:0x9a0]==bytes.fromhex("9715"):
            ptr=int.from_bytes(a[0x9aa:0x9ad],"little")
            if ptr in (0xfd0b78,0xfd35b2,0xfd360c):
                selected.append((t,ptr,a[0x97e:0x982].hex()))
        if a!=b:
            delta=changes(a,b)
            counts.update({_effect(t,p) for p in delta})
            changes_by_frame[t]=delta
    check(selected==sorted([(t,0xfd0b78,"07130300")for t in (66055,68651,69326,70166,70686)]
        +[(t,0xfd35b2,"05010300")for t in (69329,70169)]+[(66058,0xfd360c,"05010500")]),"Unexpected boss actions")
    check(list(changes_by_frame)==altered and r.sha(repr(changes_by_frame).encode())==RAW,
          "Unreviewed WRAM difference")
    return dict(frames=len(OVERLAP),changed=len(altered),first=altered[0],last=altered[-1],
                addresses=len({p for m in changes_by_frame.values()for p in m}),categories=dict(sorted(counts.items())))


def _combat(pair):
    from itertools import zip_longest
    check(tuple(r.sha((d/"boss.tsv").read_bytes())for d in pair)==BOSS,"Changed boss sample")
    images={}
    previous=None
    pending=None
    for (left,a),(right,b) in zip_longest(*(lp.frames(d)for d in pair)):
        t=int(left[0])
        check(left[:3]==right[:3] and left[5]==right[5] and a[0x9000:]==b[0x9000:],
              "Changed boss party or bank 7F")
        check((left[3]!=right[3])==(t in PICTURES),"Changed video interval")
        if t in BAND:
            images[t]=left[3],right[3]
        if pending:
            p,last=pending
            check(a[p:p+len(last)]==b[p:p+len(last)]==last,"Clear failed to settle")
            pending=None
        if t in PATCHES:
            addr,before,after=PATCHES[t]
            p=addr-0x2000
            check(previous[p:p+len(before)]==a[p:p+len(before)]==before
                  and a[:p]+after+a[p+len(before):]==b,"Unexpected graphics transfer")
            pending=p,after
        elif t in DRAW:
            opening=t in (69329,70169)
            oldhash=("171d409b870359b12822f8b778914e7f73532a8725d1b4b7f19b6958a5415f83"if opening else
                     "23d073d5e47f485c4a985a568f2fe842ce5022e402c49e3f64e7ebded66b5cd7")
            check(r.sha(a[0x6430:0x64a0]+a[0x6630:0x66a0])==oldhash,"Unexpected Japanese glyphs")
            title=((bytes.fromhex("fc85fc86")*4+bytes.fromhex("005500aa")*24)*2 if opening else k.strip())
            check(a[:0x6430]+title[:112]+a[0x64a0:0x6630]+title[112:]+a[0x66a0:]==b,
                  "Unrelated command, cursor or graphics change at "+str(t))
        else:
            check(a==b,"Unrelated boss state at "+str(t))
        previous=a
    return images


def _video(pair,images):
    from itertools import zip_longest
    ref=None
    shots={}
    for (t,a),(other,b) in zip_longest(*(stream(d/"screens.z",256*224*2,BAND)for d in pair)):
        check(t==other and (r.sha(a),r.sha(b))==images[t],"Video buffer mismatch at "+str(t))
        if t in PICTURES:
            changed=changes(a,b)
            check(changed and all(32<=i%512//2<70 and 7<=i//512<21 for i in changed),
                  "Change outside Kick title")
            # Compare the complete original and English panels, including
            # borders and checkerboard, for all 34 visible frames per use.
            panel=tuple(b"".join(data[512*y+48:512*y+172]for y in range(3,26))for data in (a,b))
            if ref is None:
                ref=panel
            check(ref==panel,"Kick panel changed mid-turn")
            if t in SHOTS:
                shots[t]=(a,b)
        else:
            check(a==b,"Unrelated video change")
    check(tuple(shots)==SHOTS,"Missing boss still")
    return shots


def verify(root,base,candidate,*,write=False):
    pair=root/"control",root/"trial"
    images=k.pair_images(base,candidate)
    check(tuple(map(r.sha,images))==(BASE,SHA)==tuple((d/"sha256.txt").read_text().strip()for d in pair),
          "Wrong boss images")
    identities(base)
    same=k.s.f._same
    info=json.loads(same(pair,"core.json"))
    check(info["frames"]==76480 and info["route"]=="khalid","Wrong boss route")
    for f in ("trace.tsv","battle.tsv","address.bin","entry.bin","points.tsv"):
        same(pair,f)
    for name in info["captures"].values():
        same(pair,name+".png")
    rows,altered=_fields(pair)
    ram=_wram(pair,rows,altered)
    shots=_video(pair,_combat(pair))
    for t,frames in shots.items():
        filename=f"kick{t}.png"
        if write:
            for path,raw in zip(pair,frames):
                gate.a.CORE.png(path/filename,raw,256,224,512,2)
        artwork=k.scene(pair,filename,32)
        from PIL import Image
        for path,raw in zip(pair,frames):
            with Image.open(path/filename)as picture:
                rgb=bytes(n for v in memoryview(raw).cast("H")for n in
                          (((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31))
                check(picture.convert("RGB").tobytes()==rgb,"Picture and raw boss frame disagree")
    return dict(parent=BASE,candidate=SHA,field=len(rows[0]),ram=ram,boss=lp.RESULT-lp.FIGHT+1,
                transfers=len(DRAW),singles=list(PATCHES),video=len(PICTURES),windows=list(map(list,WINDOWS)),
                stills=list(SHOTS),screens=len(BAND),matches=len(info["captures"]),kick=artwork)


def gallery(root,base,candidate):
    summary=verify(root,base,candidate,write=True)
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Redwood · Kick at the palace</title><style>
body{font:17px/1.52 system-ui,sans-serif;background:#152230;color:#f4f6f8;max-width:1060px;margin:auto;padding:22px}
h1,h2{color:#fed795;line-height:1.2;margin-top:1.4em}p{max-width:78ch}a,figcaption{color:#92dfdb}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:18px}
img{display:block;image-rendering:pixelated;max-width:100%;width:512px}figcaption{padding:.5em 0}figure{margin:0}
details{border-top:1px solid #587087;margin-top:1.5em;padding-top:1em}summary{cursor:pointer}
</style><h1>Kick at the palace</h1>
<p>The Evil Ogre uses Kick twice in Khalid’s fight. Both Snes9x recordings start from power-on
and use the same controller route. Only the upper left title changes. The lower name, 悪鬼, remains Japanese.</p>
<p>Each title stays visible for 34 frames. Steam’s four letters fill 22 pixels with 14 on each side.
Select an image for the native resolution.</p>"""
    for n,((start,end),frame)in enumerate(zip(WINDOWS,SHOTS),1):
        html+=f"<h2>Kick {n} · Frames {start:,}–{end:,}</h2><section>"
        for folder,label in (("control","Redwood control · キック"),("trial","Redwood · Kick")):
            photo=f"{folder}/kick{frame}.png"
            html+=f'<figure><figcaption>{label} · Frame {frame:,}</figcaption><a href="{photo}"><img alt="{label}" src="{photo}"></a></figure>'
        html+="</section>"
    html+="""<details><summary>How the two replays compare</summary>
<p>All 6,684 recorded combat frames agree outside these two title appearances. Every changed
video pixel stays inside a 38 × 14 area. All 54 scheduled screenshots agree, including the aftermath.</p>
<p>The state logs show real differences while the game draws. Of the 74 differing battle samples,
72 contain title data. Two catch unrelated graphics transfers one sample earlier.
Both agree on the preceding and following samples.</p>
<p>The first temporary work RAM change follows Headbutt. All 2,205 differing snapshots are accounted for
in the stack, temporary renderer values and graphics buffers. The last difference is at frame 71,147.
The party, random number cursor, action order, battle outcome and return route agree.</p>
<a href="results.json">Verified measurements</a></details>"""
    (root/"index.html").write_text(html,encoding="utf-8")
    (root/"results.json").write_text(json.dumps(summary,indent=2)+"\n")
    return summary


if __name__=="__main__":
    worker(*sys.argv[1:])
