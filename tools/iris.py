"""Route the five nested B59 names to their existing Bold masks."""
from pathlib import Path
import subprocess
import tempfile
from . import poppy_check as prior
from .remaster import check

p,r,t=prior.p,prior.p.r,prior.t
ROOT=r.WORK/'iris-rescue'
PARENT=prior.SHA


def parent():
    base=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Poppy')
    return base


def assemble():
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp)
        (d/'link').write_text('[objects]\ncode.o\n')
        subprocess.run(['wla-65816','-o','code.o',r.ROOT/'asm/iris.asm'],cwd=d,check=True)
        subprocess.run(['wlalink','-b','link','code.bin'],cwd=d,check=True)
        code=(d/'code.bin').read_bytes()
    check(0x260<len(code)<=0x290 and not any(code[0x50:0x260]),'Iris overflow')
    return code[:0x50],code[0x260:]


def build(base):
    check(r.sha(base)==PARENT,'Wrong Poppy')
    one,two=assemble()
    check(base[0x555f40:0x555f45]==p.h('c9630bd05a')and base[0x55603f:0x556043]==p.h('38e96ed5')
          and base[0x555ef0:0x555f40]==base[0x155ef0:0x155f40] and not any(base[0x556150:0x556180]),'Occupied Iris area')
    return p.yew.join(base,base,[(0x555f44,p.h('ab')),(0x555ef0,one),(0x556150,two)])

SHA='645a748caea76701d1f5ad19285e3f345ccd84b0bf6ea0142934b6c69989ff6f'
FINAL=ROOT/'final'


def record(root=FINAL):
    image=build(parent())
    check(r.sha(image)==SHA,'Wrong Iris')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as f:
        f.write(image)
    with t.ThreadPoolExecutor(3)as pool:
        jobs=[]
        for path in ('left','right'):
            tape,shots,samples,_=t.carry(path)
            jobs.append(pool.submit(t.t.walk.capture,root/path,image,tape,shots,checkpoints=[7700],ram=samples))
        for job in jobs:
            job.result()


def ordinary():
    from . import oregano_escape_town as town
    return bytes(255 if k is None else k for k in town.tape(True))


def town(root=FINAL):
    with t.ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(t.t.walk.capture,root/tag/'ordinary',cart,ordinary(),t.LONG_SHOTS,
                          checkpoints=[11824],ram=t.LONG_SAMPLES)
              for tag,cart in [('control',parent()),('trial',build(parent()))]]
        for job in jobs:
            job.result()


DIRECT=r.WORK/'cumin/paired/palace/trial/address.bin'
STATE='844cc20ec936dc042b13acc11564ed6c2e3599f58b4d534276cda797663ac18c'


def direct(root=FINAL):
    from . import throne_return as ret,throne_farewell as f
    check(r.sha(DIRECT.read_bytes())==STATE,'Changed Khalid state')
    root.mkdir(parents=True,exist_ok=True)
    state=root/'s71902.bin'
    with state.open('xb')as stream:
        stream.write(DIRECT.read_bytes())
    tape=bytes([255])*(f.a.FIRST-1)+bytes(255 if v is None else v for v in f.actions()[0])
    with t.ThreadPoolExecutor(4)as pool:
        jobs=[]
        for tag,cart in [('control',parent()),('trial',build(parent()))]:
            jobs.append(pool.submit(t.t.walk.capture,root/tag/'khalid',cart,tape,ret.STAMPS+f.STAMPS[:-1],state=state))
            for slot,name in ret.EDITS:
                jobs.append(pool.submit(ret.capture,root/tag/f'edit{slot}-{name}',cart,candidate=r.sha(cart),
                                        checkpoint=DIRECT,slot=slot,name=name))
        for job in jobs:
            job.result()
