"""Power-on Khalid played as Luna, through two army encounters."""
from . import oregano_menu_edited as e, juniper_names

v,m,r,check=e.v,e.m,e.r,e.check
ROOT=e.ROOT/'luna'
INLINE='b820cb8dc716f809bf82ed0dccbf8daeefd2463d06e760def1b4f791f434d5f5'
OFFSET=930+5+464+5+12+2573+28+1
SHOTS={1518:'keyboard',4200:'opening',10972:'forest',24200:'fight'}
SHOTS.update({t+OFFSET:k for t,k in {
    28600:'camp',30400:'intro',32699:'orders',34000:'goblins',35870:'name',36060:'learned',
    39029:'return',39664:'report',41570:'formation',43000:'guard',45335:'charge',
    47440:'attack',48940:'result',50300:'exit'}.items()})


def worker(digest):
    core=v.CORE
    with v.patch.dict(juniper_names.HEROES,khalid=(3,4,4)):
        keys,confirm=juniper_names.keys('khalid','Luna',creation_delete=True)
    check(confirm==1530,'Changed keyboard schedule')
    lib=v.bridge()
    run=core.run
    def capture(*args,**kwargs):
        press=core.button
        def inputs(t,hero):
            if t<570:
                return press(t,hero)
            if t<confirm:
                return next((key for at,key in keys.items()if at<=t<at+4),None)
            t-=confirm-600
            for at,pause in ((720,5),(7942,464),(8850,5),(9550,12),(22600,2573),(27800,28),(32530,1)):
                if t>=at:
                    if t<at+pause:
                        if at==9550:
                            return core.UP
                        if at==22600 and t%30<4:
                            return core.A
                        return
                    t-=pause
            return press(t,hero)
        def button(t,hero):
            key=inputs(t,hero)
            if t>=1700:
                ptr=lib.retro_get_memory_data(2)
                raw=v.ctypes.string_at(ptr,131072)
                out.write(f"{t-1} {key} {raw[0xd51b:0xd51d].hex()} {raw[0xd9aa:0xd9ae].hex()} "
                          f"{raw[0xf300:0xf308].hex()} {raw[0x34a]} {raw[0x361:0x363].hex()} "
                          f"{raw[0x3d6:0x3d9].hex()} {raw[0x914:0x916].hex()} {r.sha(raw[0xf000:0x10000])}\n")
                if t-OFFSET in [35805,36960,39030,41000,43000,45000]:
                    state=v.ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(state,len(state)),'Missing campaign state')
                    v.Path(str(t-OFFSET)+'.state').write_bytes(state.raw)
            return key
        with v.patch.object(core,'button',button),v.patch.dict(core.NATURAL,{'khalid':SHOTS}),\
                v.patch.object(core,'natural_shots',return_value=SHOTS),v.Path('luna.tsv').open('w') as out:
            run(*args,**kwargs)
    with v.patch.object(core,'run',capture):
        m.driver.worker(digest,'pulse')


def capture(root,role):
    image=v.rosemary.read()
    if role=='inline':
        image=e.apply(v.apply(image))
    check(r.sha(image)=={'control':v.PARENT,'inline':INLINE}[role],'Wrong name study')
    path=root/role
    path.mkdir(parents=True)
    (path/'test.sfc').write_bytes(image)
    with (path/'log').open('w')as out:
        v.subprocess.run([v.sys.executable,'-B','-m','tools.oregano_menu_luna',r.sha(image)],cwd=path,
            stdout=out,stderr=v.subprocess.STDOUT,check=True,timeout=300,
            env=dict(v.os.environ,HOME=str(path),RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))


if __name__=='__main__':
    worker(v.sys.argv[1])
