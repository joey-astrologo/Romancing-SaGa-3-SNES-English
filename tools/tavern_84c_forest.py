"""Late-pause regression from the 84C arrival through consecutive forest fights."""
from concurrent.futures import ThreadPoolExecutor

from . import elm_build, juniper_forest as f, regression as r, tavern_84c as tavern
from .remaster import check

SLOW="8a2069ecc8ef180b65e7e847a2407c1621dab4134925faee2b9c2e39814810be"
CURRENT="4b72b4b6ee3e0453a2b4b0bf29563175b502abb1ff0a6ba991b97268e4cc1ce1"
PAGER_CURRENT=tavern.PAGER_TRIAL
CAMP_BUILDS={elm_build.SHA:CURRENT,tavern.PAGER:PAGER_CURRENT}
START={"julian":9215,"khalid":7685}
NEXT={"julian":14233,"khalid":10602}


def capture(root,elm):
    check(r.sha(elm)==elm_build.SHA,"Expected Elm")
    def one(job):
        version,hero,image=job
        f.capture(root/version/hero,image,hero,"normal" if version=="elm" else "arrival")
    variants=(("elm",elm),("early",tavern.build(elm,forest=False)),("current",tavern.build(elm)))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(one,((version,hero,image) for version,image in variants for hero in START)))


def compare(a,b,hero,*,camp=False):
    """Check each byte, translating only the saved and resumed 84C cursors."""
    check(f.SLICES==((0xf000,0xf500),(0xd51b,0xd522),(0xd0a7,0xd0a9),(0xd9aa,0xd9ae),
                    (0x76,0x7d),(0x914,0x916),(0x2000,0x2580)) and
          len(a)==len(b)==(28600-3300)*f.SIZE,"Wrong forest samples")
    first,last=START[hero],NEXT[hero]
    saved=last
    if camp:
        first+=60
        last=10953 if hero=="julian" else 9559
        saved=24944 if hero=="julian" else 22693
    for t in range(first,f.LAST):
        p=(t-f.FIRST)*f.SIZE
        old=bytes(a[p:p+f.SIZE])
        new=bytearray(b[p:p+f.SIZE])
        if t<saved:
            check(old[1282:1287]==bytes.fromhex("a06942a269") and
                  new[1282:1287]==bytes.fromhex("1d16531f16"),"Wrong saved cursor")
            new[1282:1287]=old[1282:1287]
            if first+17<=t<last:
                delta=min(2,t-first-17)
                check(old[1295:1300]==bytes((0xa0+delta,0x69,0x42,0xa2,0x69)) and
                      new[1295:1300]==bytes((0x1d+delta,0x16,0x53,0x1f,0x16)),"Wrong resumed cursor")
                new[1295:1300]=old[1295:1300]
        if not camp and hero=="julian" and t==14206:
            slot=1302+0x2f0
            check(old[slot:slot+2]==bytes.fromhex("1923") and new[slot:slot+2]==bytes.fromhex("ff00"),
                  "Unexpected Julian transition bytes")
            new[slot:slot+2]=old[slot:slot+2]
        check(new==old,f"Forest drift for {hero} on {t}")


def pictures(before,after,hero):
    from PIL import Image
    for name in f.shots(hero,"normal").values():
        a,b=[folder/(name+".png") for folder in (before,after)]
        if name=="walk" and hero=="julian":
            with Image.open(a) as src,Image.open(b) as dst:
                check(src.size==dst.size==(256,224),"Wrong forest dimensions")
                delta=[(i%256,i//256,x,y) for i,(x,y) in
                       enumerate(zip(src.convert("RGB").getdata(),dst.convert("RGB").getdata())) if x!=y]
            check(delta==[(16,6,(49,56,41),(32,40,24)),(18,6,(74,89,32),(65,80,24)),
                          (21,6,(82,97,41),(74,89,32))],"Unexpected forest pixel differences")
        else:
            check(a.read_bytes()==b.read_bytes(),"Changed forest screenshot "+name)


def verify(elm,early,current):
    result={}
    for hero in START:
        a=f.read(elm/hero,elm_build.SHA,hero,"normal")
        b=f.read(early/hero,SLOW,hero,"arrival")
        c=f.read(current/hero,CURRENT,hero,"arrival")
        start=(START[hero]-f.FIRST)*f.SIZE
        check(all(int.from_bytes(x[start+1280:start+1282],"little")==0xb49 and
                  int.from_bytes(x[-f.SIZE+1280:-f.SIZE+1282],"little")==0xb44 for x in (a,c)),
              "Missing B49 or final B44")
        compare(a,c,hero)
        pictures(elm/hero,current/hero,hero)
        result[hero]=dict(start=START[hero],last=f.LAST-1,samples=f.LAST-START[hero],
                          frame_bytes=f.SIZE,scratch_words=int(hero=="julian"),
                          scanline_pixels=3 if hero=="julian" else 0)
        if hero=="khalid":
            # Verify that the earlier hook still reproduces the original
            # failure under precisely the same input schedule.
            for offset,length,tick,x,y in ((0x30d,1,14401,51,52),(1300,2,14549,0x317,0x1c0)):
                i=next(i for i in range(start+offset,len(a),f.SIZE) if a[i:i+length]!=b[i:i+length])
                check(i//f.SIZE+f.FIRST==tick and int.from_bytes(a[i:i+length],"little")==x and
                      int.from_bytes(b[i:i+length],"little")==y,"Unreproduced clock regression")
        else:
            compare(a,b,hero)
    return result


CAMP_HOLD={"julian":8550,"khalid":7020}


def camp_worker(hero):
    from unittest.mock import patch
    normal=f.inputs
    def buttons(frame,actor,mode):
        if CAMP_HOLD[hero]<=frame<CAMP_HOLD[hero]+300:
            return None
        return normal(frame,actor,"wait")
    with patch.object(f,"inputs",buttons):
        f.worker(hero,"wait")


def capture_camp(root,elm):
    trial=tavern.build(elm)
    check(CAMP_BUILDS.get(r.sha(elm))==r.sha(trial),"Wrong camp images")
    capture_pair(root,elm,trial)


def capture_pair(root,elm,trial):
    import os
    import subprocess
    import sys
    import tempfile
    from pathlib import Path
    def one(hero):
        f.capture(root/"elm"/hero,elm,hero,"wait")
        folder=(root/f"{CAMP_HOLD[hero]}-300"/hero).resolve()
        folder.mkdir(parents=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            path=Path(tmp)
            rom=path/"test.sfc"
            rom.write_bytes(trial)
            env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),
                     RS3_CORES=str(r.CORES))
            with (folder/"run.log").open("w") as log:
                subprocess.run([sys.executable,"-B","-m","tools.tavern_84c_forest",hero],
                               cwd=path,stdout=log,stderr=subprocess.STDOUT,check=True,env=env,timeout=180)
            check(rom.read_bytes()==trial,"Modified test cartridge")
            for file in path.iterdir():
                if file.suffix in (".z",".json",".png"):
                    file.rename(folder/file.name)
        (folder/"sha256.txt").write_text(r.sha(trial)+"\n")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(one,START))


def verify_camp(root,*,parent=elm_build.SHA):
    check(parent in CAMP_BUILDS,"Wrong camp control")
    return verify_pair(root,parent,CAMP_BUILDS[parent])


def verify_pair(root,parent,candidate):
    result={}
    for hero in START:
        control=root/"elm"/hero
        trial=root/f"{CAMP_HOLD[hero]}-300"/hero
        a=f.read(control,parent,hero,"wait")
        b=f.read(trial,candidate,hero,"wait")
        first=START[hero]+60
        final=0xb3e if hero=="julian" else 0x85a
        for frame,event in ((first,0xb49),(f.LAST-1,final)):
            p=(frame-f.FIRST)*f.SIZE+1280
            check(all(int.from_bytes(s[p:p+2],"little")==event for s in (a,b)),"Wrong route endpoint")
        compare(a,b,hero,camp=True)
        for tag in f.shots(hero,"wait").values():
            check((control/(tag+".png")).read_bytes()==(trial/(tag+".png")).read_bytes(),"Changed "+tag)
        grants=f.supplies(b,hero)
        check(grants==f.supplies(a,hero) and grants["start"]==(27100 if hero=="julian" else 26077),
              "Changed grant timing")
        result[hero]=dict(first=first,last=f.LAST-1,samples=f.LAST-first,inventory=grants,end=f"{final:03X}")
    return result


if __name__=="__main__":
    import sys
    camp_worker(sys.argv[1])
