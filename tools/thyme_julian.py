"""Cold Julian video and memory check around the post-battle field redraw."""
import ctypes
from pathlib import Path
from unittest.mock import patch
import zlib
from . import thyme as t, thyme_actions as q, yew_rumors as forest, juniper_forest as f
from .remaster import check

r=t.r
ROOT=t.FINAL/"combat/julian"
CTRL="0e05112815a7ca8fb595c1e20b7703997eff279f9aeaeecd75b0ee0bedb6c9db"
FRAME=25364
STEPS=(*range(21080,21124),*range(23162,23205),*range(23850,23863),*range(FRAME-12,FRAME+16))
SIDES=("no_battle","trial")


def worker(digest):
    core=f.field.core
    check(r.sha(Path("test.sfc").read_bytes())==digest,"Bad Julian cartridge")
    lib=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
    class Observer:
        tick=0
        def __getattr__(self,name):
            return getattr(lib,name)
        def retro_set_video_refresh(self,callback):
            @type(callback)
            def collect(ptr,w,h,pitch):
                callback(ptr,w,h,pitch)
                if ptr and self.tick>=3300:
                    pixels=ctypes.string_at(ptr,pitch*h)
                    raw=pixels if pitch==2*w else b"".join(pixels[y*pitch:y*pitch+2*w]for y in range(h))
                    print(self.tick,w,h,r.sha(raw),file=video)
                    if self.tick in STEPS:
                        Path(f"pic{self.tick}.bin").write_bytes(raw)
            self.collect=collect
            lib.retro_set_video_refresh(collect)
        def retro_run(self):
            self.tick+=1
            lib.retro_run()
            if self.tick>=3300:
                ram=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                def field(addr,n=2):
                    return ram[addr:addr+n][::-1].hex()
                print(self.tick,field(0x9aa,3),field(0x99e),field(0x97e),field(0x980),
                      field(0x914),field(0x91b,1),r.sha(ram),file=trace)
                if self.tick in STEPS:
                    Path(f"mem{self.tick}.bin").write_bytes(ram)
                    p=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(p,len(p)),"CPU capture failed")
                    Path(f"cpu{self.tick}.bin").write_bytes(p.raw[:300])
    with open("visual.tsv","w")as video,open("ram.tsv","w")as trace,patch.object(ctypes,"CDLL",return_value=Observer()):
        forest.worker("julian","Luna",digest)


if __name__=="__main__":
    import sys
    worker(sys.argv[1])


def replay(root=ROOT/"full"):
    from concurrent.futures import ThreadPoolExecutor
    images=q.pair_images((t.FINAL/"no_battle.sfc").read_bytes(),t.read())
    def one(job):
        label,image=job
        q.n.th.loanne_gate.h._capture(root/label,image,r.sha(image),module="tools.thyme_julian")
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(one,zip(SIDES,images)))


SHA="403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586"
SAMPLER=((0xf000,0xf500),(0xd51b,0xd522),(0xd0a7,0xd0a9),(0xd9aa,0xd9ae),
         (0x76,0x7d),(0x914,0x916),(0x2000,0x2580))
TITLE=23855
LIGHT=(24,26,29,39,42,44,46,162,164,167,176,179,181,183,234,236,239,248,251,253,255)
PINS=(
    ("b64b96f110923e3290ed0fc56dd75ba13beeed30108c5cfb2213855487c7e3c4",
     "8b53840a7d7d78f7f841b906a88983892539252fe010a67f9e8670b58ad633c2",
     "c9dfbca2079b2476dde66d0db3e790e2b9223ddbc915335df2f513c9fe3eaff7"),
    ("4d73103c7b2591084d875b89e210f90b26d0773f3ca7638825717cd571e0a634",
     "fd5b5ec64812852c37c033902ea7c34c32154b784be3e0c9d95eec64d4d2ce69",
     "300a49762e4ca22e3bb916d7aca13e074a3d9e0cb2a9f10bfdee9078341c3b0f"))


def clear(old,new):
    check(f.SLICES==SAMPLER and f.SIZE==2710 and f.FIRST==3300 and len(old)==len(new)==25300*2710,
          "Unexpected Julian RAM format")
    offset=(FRAME-f.FIRST)*f.SIZE+1302+0x496
    check(offset==59795916 and old[offset:offset+4]==bytes.fromhex("454a0455")and
          new[offset:offset+4]==b"\xff"*4 and old[:offset]==new[:offset]and old[offset+4:]==new[offset+4:],
          "Unexpected Julian field or timing change")


def light(x,y):
    check(len(x)==len(y)==256*224*2 and
          [i//2 for i in range(0,len(x),2)if x[i:i+2]!=y[i:i+2]]==[5*256+p for p in LIGHT],
          "Unexpected forest scanline")


def compare(before,after,filename,*,root=None):
    if (after/"sha256.txt").read_text().strip()==t.TUNED:
        return aligned(before,after,filename,root=root or t.ALIGNED/"combat/lighting")
    root=root or ROOT/"full"
    check(filename=="states.z" and after.name=="julian"and (after/"sha256.txt").read_text().strip()==SHA,
          "Expected Julian on Thyme")
    pair=[root/d for d in SIDES]
    control=(t.FINAL/"no_battle.sfc").read_bytes()
    image=t.read()
    check(r.sha(control)==CTRL and r.sha(image)==SHA,"Unexpected Julian controls")
    q.pair_images(control,image)
    routine=bytes.fromhex("a20024a002248d0024a9fd678b547e7eab")
    check(all(cart[0x3f104f:0x3f1060]==routine for cart in (control,image)),"Unexpected FF:105C fill")
    old,new=[zlib.decompress((d/filename).read_bytes())for d in (before,after)]
    clear(old,new)
    videos=[]
    logs=[]
    for i,(d,cart,state)in enumerate(zip(pair,(control,image),(old,new))):
        check((d/"sha256.txt").read_text().strip()==r.sha(cart)and
              zlib.decompress((d/filename).read_bytes())==state,"Unreproduced cold Julian state")
        for name in ("dialogue.tsv","core.json"):
            check((d/name).read_bytes()==(before/name).read_bytes()==(after/name).read_bytes(),
                  "Changed Julian dialogue or screenshots")
        v,m=[(d/name).read_bytes()for name in ("visual.tsv","ram.tsv")]
        cpus={k:(d/f"cpu{k}.bin").read_bytes()for k in STEPS}
        check((r.sha(v),r.sha(m),r.sha(b"".join(cpus.values())))==PINS[i],"Unexpected cold Julian trace")
        videos.append(v.splitlines())
        logs.append(m.splitlines())
        check(len(videos[i])==len(logs[i])==25301,"Missing video or memory callback")
        for k in STEPS:
            pixels=(d/f"pic{k}.bin").read_bytes()
            mem=(d/f"mem{k}.bin").read_bytes()
            check(videos[i][k-3300].split()==[str(k).encode(),b"256",b"224",r.sha(pixels).encode()]and
                  logs[i][k-3300].split()[-1]==r.sha(mem).encode(),"Stale transition sample")
            offset=(k-f.FIRST)*f.SIZE
            check(b"".join(mem[lo:hi]for lo,hi in SAMPLER)==state[offset:offset+f.SIZE],
                  "Field sample out of sync")
            if k>=FRAME-12:
                check(pixels==bytes(114688),"Expected a fully blank transition")
        for k,address in ((FRAME,0x2496),(FRAME+1,0x420b),(FRAME+2,0x5f80)):
            pos=address+i*4
            # Snes9x serializes 65816 register words in big-endian order.
            check(cpus[k][103:119]==bytes.fromhex("ff7e0005")+(0x8bff-pos).to_bytes(2,"big")+
                  bytes.fromhex("00001f6c")+(pos-2).to_bytes(2,"big")+pos.to_bytes(2,"big")+b"\x10\x5c",
                  "Unexpected MVN registers")
    check([i for i,(x,y)in enumerate(zip(*videos),3300)if x!=y]==[TITLE],"Unexpected visible Julian change")
    light(*[(d/f"pic{TITLE}.bin").read_bytes()for d in pair])
    def changes(k):
        return q.n.z.changes(*[(d/f"mem{k}.bin").read_bytes()for d in pair])
    check(changes(TITLE)=={0x9fa:(108,112)}and not changes(FRAME-1)and not changes(FRAME+2),
          "Unexpected light or redraw state")
    for k,lo,old_bytes in ((FRAME,0x2496,"454a0455"),(FRAME+1,0x420b,"222d4524")):
        check(changes(k)=={lo+i:(v,255)for i,v in enumerate(bytes.fromhex(old_bytes))},
              "Not the expected four-byte clear")
    for k,(x,y)in enumerate(zip(*logs),3300):
        a,b=x.split(),y.split()
        check(a[:1]==b[:1]and a[2:7]==b[2:7]and
              (a[1]==b[1] or (k,a[1],b[1])==(23743,b"fe9d8e",b"fe9d8a")),"Changed Julian combat")
    return dict(frame=FRAME,address=0x2496,bytes=4,cleared=FRAME+2,video=25301,light=TITLE,pixels=len(LIGHT))


def gallery(root=ROOT/"full"):
    from base64 import b64encode
    import json
    info=compare(t.b.FINAL/"routes/julian",t.FINAL/"routes/julian","states.z",root=root)
    html="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Julian · forest comparison</title>
<style>body{background:#122336;color:#dceaea;font:16px/1.5 system-ui;max-width:1080px;margin:4vw auto;padding:1rem}
h1,h2{color:#ffd490}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
img{display:block;width:100%;image-rendering:pixelated;margin-top:.5rem}
@media(max-width:650px){section{grid-template-columns:1fr}}</style>
<h1>Julian and the Caldawing</h1><p>Paired controller replays from reset. Of 25,301 pictures,
one differs on a single scanline of the forest. The other 25,300 match exactly.</p>"""
    for stamp,title in ((21098,"Brusque Slice · Japanese at position 153D"),
                        (23180,"Headsplitter · Japanese at position 155B"),
                        (23855,"Forest light · 21 background pixels on row 5"),
                        (25364,"Field memory clear · both displays fully black")):
        html+=f"<h2>{stamp:,} · {title}</h2><section>"
        for label,caption in zip(SIDES,("Thyme without the five actions","Thyme with the five actions")):
            folder=root/label
            shot=folder/f"pic{stamp}.png"
            q.n.z.gate.a.CORE.png(shot,(folder/f"pic{stamp}.bin").read_bytes(),256,224,512,2)
            src=b64encode(shot.read_bytes()).decode()
            html+=f'<div>{caption}<img alt="{caption}" src="data:image/png;base64,{src}"></div>'
        html+="</section>"
    (root/"index.html").write_text(html+"</html>",encoding="utf-8")
    (root/"results.json").write_text(json.dumps(info,indent=2)+"\n")


def aligned(before,after,filename,*,root):
    from . import thyme_aligned as v
    check(filename=="states.z" and after.name=="julian" and
          (after/"sha256.txt").read_text().strip()==v.SHA,"Expected aligned Julian")
    v.pair_images((t.ALIGNED/"no_battle.sfc").read_bytes(),t.read(t.ALIGNED))
    pair=[root/d for d in v.q.SIDES]
    for name in ("states.z","core.json","dialogue.tsv"):
        data=(before/name).read_bytes()
        check(data==(after/name).read_bytes() and all((d/name).read_bytes()==data for d in pair),
              "Changed aligned Julian "+name)
    check(r.sha((before/"states.z").read_bytes())=="3e123e626cf396e8bc7bc5c8470964f769da156454847518a230516ca0fec89c",
          "Changed Basil state samples")
    pins=((PINS[0][0],PINS[0][1],"0986c345e0114951e1b06a0266a4e2eee7dcdd177cf50c50bd0bedadd05bc177"),
          ("35d456c0bbf59a17ad650e24e2f29a7dd922a78116af58422a4a2656ad350568",
           "436c4c1fba12648235914823502b3f8a4499358a392fd5b7c0847dfb83adcf75",
           "a481b3730ce480d880f5512a66dfbaca44568ef25f769e437d14374db6986dad"))
    logs=[]
    videos=[]
    steps=[tick+j for tick in v.LIGHTS for j in (-1,0,1)]
    for d,sha,pin in zip(pair,(CTRL,v.SHA),pins):
        data=[(d/f).read_bytes()for f in ("visual.tsv","ram.tsv")]
        cpus=b"".join((d/f"cpu{k}.bin").read_bytes()for k in steps)
        check((d/"sha256.txt").read_text().strip()==sha and tuple(map(r.sha,(*data,cpus)))==pin,
              "Unexpected aligned trace")
        visual,ram=[blob.splitlines()for blob in data]
        check(len(visual)==len(ram)==25301,"Missing aligned callback")
        for k in steps:
            pixels=(d/f"pic{k}.bin").read_bytes()
            mem=(d/f"mem{k}.bin").read_bytes()
            check(visual[k-3300].split()==[str(k).encode(),b"256",b"224",r.sha(pixels).encode()]and
                  ram[k-3300].split()[-1]==r.sha(mem).encode(),"Stale Julian lighting shot")
        logs.append(ram)
        videos.append(visual)
    check(all(x.split()[:7]==y.split()[:7]for x,y in zip(*logs)),"Changed aligned combat")
    check([k for k,(x,y)in enumerate(zip(*videos),3300)if x!=y]==list(v.LIGHTS),"Unexpected forest image")
    counts=[]
    for k,pixels,changes in zip(v.LIGHTS,(42,42,21),({},{0x9c4:(11,176),0x9fa:(110,108)},{0x9fa:(110,108)})):
        x,y=[(d/f"pic{k}.bin").read_bytes()for d in pair]
        observed=[i//2 for i in range(0,len(x),2)if x[i:i+2]!=y[i:i+2]]
        check(len(x)==len(y)==114688 and len(observed)==pixels and {i//256 for i in observed}=={5}
              and q.n.z.changes(*[(d/f"mem{k}.bin").read_bytes()for d in pair])==changes,
              "Unexpected Julian lighting or scratch")
        counts.append(len(observed))
    return dict(frames=25300,bytes=0,video=25301,light=list(v.LIGHTS),pixels=counts)
