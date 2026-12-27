"""Short controller runs from the camp's Battle Prep choice on Heliotrope."""
from . import tactics as t
from .remaster import check
v=t.forms.v
r=t.r
SEED='f4cafeb98434b9aa6768f9b6cdbba5ff0592b8fc34ee7b71f5a485a3fb2e579f'
PLANS={'ordinary':'DA..ADBRADDDDDBB..','swap':'DA..AARALABBRADARABBB..',
       'matrix':'DA..ADBRADDDDD','preset':'DA..B..'}
CAPTURE={'ordinary':(3,4,5,7,8,13,15,17),'swap':(5,6,8,15,16,18,22),
         'matrix':(3,4,5,8,9,10,11,12,13),'preset':(3,6)}
STEP=45
CUSTOM={1:'Luna',5:'WWWWWWWW',6:'I',7:'Khalid'}


def setup(ptr,key,i):
    def put(off,b):
        v.ctypes.memmove(ptr+off,b,len(b))
    if key=='matrix':
        form=(i*2)%12
        put(0xfaee,bytes([form,form+1]))
        put(0xfaf0,bytes(k if k<=44 else 1 for k in range(6*i,6*i+6)))
        put(0xfaf8,bytes(int(i==j) for j in range(1,8)))
        if i in CUSTOM:
            put(0xf300,t.name_entry.encode(CUSTOM[i]).ljust(8,b'P'))
    if key=='swap':
        put(0xfaea,b'\xff\xff')
        put(0xfade,b'\xff'*6)
    if key=='preset':
        # Mikhail is the player, the soldier calls Khalid's preset.
        put(0xf000,b'\x05')
        put(0xf300,t.base.read()[0x3d14a8:0x3d14b0])


def play(key):
    seed=(t.ROOT/'28500.state').read_bytes()
    check(r.sha(seed)==SEED,'Camp state')
    c,lib=v.CORE,v.bridge()
    seq=PLANS[key]
    groups=8 if key=='matrix' else 1
    length=len(seq)*STEP
    shots={1+i*length+STEP*(j+1):f'{i}-{j}.png'for i in range(groups)for j in CAPTURE[key]}
    def button(tick,hero):
        if tick==1:
            return
        i,j=divmod(tick-2,length)
        if not j:
            check(lib.retro_unserialize(seed,len(seed)),'Load camp checkpoint')
            setup(lib.retro_get_memory_data(2),key,i)
        ptr=lib.retro_get_memory_data(2)
        def block(pos,n):
            return v.ctypes.string_at(ptr+pos,n)
        if key=='preset' and 89<=j<=91:
            v.Path(f'copy-{j}.bin').write_bytes(block(0xf000,4096))
        fields=[block(p,n).hex()for p,n in ((0xd51b,2),(0xfaee,8),(0x3d84,3),(0x914,2))]
        log.write(' '.join([str(i),str(j),*fields,r.sha(block(0xf000,4096))])+'\n')
        idx,k=divmod(j,STEP)
        if k<5:
            return {'A':8,'B':0,'D':5,'R':7,'L':6}.get(seq[idx])
    last={groups*length+1:'end'}
    with v.patch.dict(c.NATURAL,{'khalid':last}),v.patch.object(c,'button',button),\
            v.patch.object(c,'natural_shots',return_value=last),v.Path('trace.tsv').open('w') as log:
        c.run(r.CORES/'snes9x_libretro.dylib',v.Path(v.os.environ['RS_ARMY_CART']),
              r.fills()['FF'],'khalid',extra_frames=shots)


def capture(cart,key):
    t.forms.capture(cart,key,root=t.ROOT,module='tools.tactics_run')


if __name__=='__main__':
    play(v.sys.argv[1])
