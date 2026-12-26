"""Test a native SRAM save and cold load after the assisted Stanley recruitment."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
from . import foxglove_smiths_run as u,core_boot as core
from .remaster import check

r=u.r
N=0x2e
RESUME=len(u.WALKS[N])+475


def worker(route):
    button,sample=core.button,core.save_state
    tape=u.inputs(N,6)[0][RESUME:]
    lib=u.c.road.a.library()
    def key(frame,mode):
        if route=='save':
            if frame==1:
                raw=Path('resume.bin').read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),'Wrong state')
            if frame<=len(tape):
                return None if tape[frame-1]==255 else tape[frame-1]
            return button(frame,mode)if frame>=9300 else None
        if frame<400:
            return button(frame,mode)
        return core.SELECT if 810<=frame<814 else None

    def state(ram):
        w=ctypes.string_at(ram,131072)
        return dict(sample(ram),map=int.from_bytes(w[0xd0a7:0xd0a9],'little'),
                    progress=w[0xf4ca],stanley=w[0xf4e3],funds=int.from_bytes(w[0xf31a:0xf31c],'little'))

    with patch.object(core,'button',key),patch.object(core,'save_state',state), \
         patch.object(core,'LOAD_SHOTS',{295:'load',680:'restored',970:'reopened'}):
        core.run(r.CORES/'snes9x_libretro.dylib',Path('test.sfc').resolve(),Path('initial.srm').read_bytes(),route)


def record(root,cart,trial):
    start=root/('trial'if trial else'base')/'02E'
    state=start/'hire6'/f's{RESUME}.bin'
    for route in ('save','load'):
        out=start/route
        out.mkdir()
        seed=r.fills()['FF']if route=='save'else(start/'save/final.srm').read_bytes()
        (out/'initial.srm').write_bytes(seed)
        (out/'sha256.txt').write_text(r.sha(cart))
        (out/'state.txt').write_text(r.sha(state.read_bytes()))
        with tempfile.TemporaryDirectory(dir=out)as tmp:
            path=Path(tmp)
            (path/'initial.srm').write_bytes(seed)
            (path/'test.sfc').write_bytes(cart)
            if route=='save':
                (path/'resume.bin').write_bytes(state.read_bytes())
            with (out/'log').open('w')as f:
                subprocess.run([sys.executable,'-B','-m','tools.foxglove_smiths_save',route],
                               cwd=path,env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),
                               stdout=f,stderr=f,check=True,timeout=150)
            for item in (path/'core.json',path/'final.srm',*path.glob('*.png')):
                item.replace(out/item.name)

SAVE='7b8952b01b65c2ae69a4bc400c3e0d2f8889118231dfdef5155fd92259c3e937'


def verify(root=u.ROOT,control=u.t.parent.SHA,trial=u.SHA):
    base=root/'base/02E'
    seed=r.fills()['FF']
    data=(base/'save/final.srm').read_bytes()
    check(len(data)==8192 and r.sha(data)==SAVE,'Missing Stanley assignment')
    for f,digest in ((base,control),(root/'trial/02E',trial)):
        for mode,frames,states in (('save',9980,(9415,9850)),('load',1755,(680,1450,1670,1755))):
            folder=f/mode
            check((folder/'sha256.txt').read_text()==digest and
                  (folder/'state.txt').read_text()==r.sha((f/'hire6'/f's{RESUME}.bin').read_bytes()),
                  'Changed state or ROM')
            check((folder/'initial.srm').read_bytes()==(seed if mode=='save' else data)
                  and (folder/'final.srm').read_bytes()==data,'SRAM mismatch')
            report=json.loads((folder/'core.json').read_text())
            check(report==json.loads((base/mode/'core.json').read_text())and report['core']=='Snes9x'
                  and report['route']==mode and report['frames']==frames,'Changed save or load trace')
            for tick in states:
                w=report['state'][str(tick)]
                check((w['map'],w['progress'],w['stanley'],w['funds'],w['hero'],w['hp'])==
                      (0x307,0x22,8,1800,7,145),'Changed workshop progress')
            if mode=='save':
                check(report['sram']=={'9740':r.sha(seed),'9850':SAVE},'Unexpected SRAM write')
            pictures={'before','menu','slots','saved'}if mode=='save'else{'load','restored','reopened'}
            check(set(report['captures'].values())==pictures,'Missing image')
            for name in pictures:
                check((base/mode/f'{name}.png').read_bytes()==(folder/f'{name}.png').read_bytes(),
                      'Save screen differs')
    return dict(sram=SAVE,screens=7,frames=11735)


if __name__=='__main__':
    worker(sys.argv[1])
