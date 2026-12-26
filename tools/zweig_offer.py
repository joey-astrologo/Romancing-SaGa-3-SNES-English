"""Private live-price experiment for the animal buyer."""
import subprocess,tempfile
from pathlib import Path
from . import zweig_buyer as u,latin
from .remaster import check
h,r,f=u.h,u.r,u.f


def reader(cart):
    check(r.sha(cart[0x67a330:0x67a380])=='db01ebe48a8a3bcae0072c886de4d62aa299f027057a694c49d89a903f5e4c86'
          and cart[0x67a295:0x67a29d]==h('c9fe0090054c30a3'),'Changed variable text reader')
    check([f.batch.CODES[c]for c in '0123456789']==[44,46,45,47,48,49,50,51,52,53],'Wrong digit codes')
    start,stop=0x75f608,0x75f8f8
    check((start,stop)in u.p.free(u.parent.f.n.read())and
          cart[start:stop]==r.rom_bytes()[start-0x400000:stop-0x400000],'Used price storage')
    with tempfile.TemporaryDirectory()as name:
        path=Path(name)
        (path/'link').write_text('[objects]\nprice.o\n')
        subprocess.run(['wla-65816','-o','price.o',r.ROOT/'asm/zweig_offer.asm'],cwd=path,check=True)
        subprocess.run(['wlalink','-b','link','price.bin'],cwd=path,check=True)
        code=(path/'price.bin').read_bytes()
    check(code.count(h('bf'))==1 and len(code)<stop-start,'Unexpected digit pointer')
    where=code.index(h('bf'))+3
    # WLA links this single-bank object in bank zero. Relocate only the
    # long indexed load of the ten-byte Digit table at the end of the object.
    check(code[-10:]==bytes(f.batch.CODES[c] for c in '0123456789') and
          int.from_bytes(code[where-2:where+1],'little')==(start&65535)+len(code)-10,
          'Wrong decimal digit table')
    code=code[:where]+b'\x75'+code[where+1:]
    # FD is price, FE uses edited name and FF the original leader dispatch.
    gate=h('f04a 4a b006 a00000 4c6ca2 adfff2 c900e6 b0f2 8008')
    for offset,target in ((0,0xa37c),(3,0xa33b),(17,0xa335),(19,0xa34d)):
        check(0xa330+offset+2+int.from_bytes(gate[offset+1:offset+2],'little',signed=True)==target,
              'Variable text branch misses its entry point')
    return [(0x67a296,h('fd')),(0x67a330,gate),(0x67a37c,h('5c08f675')),(start,code)]


def build(cart):
    return u.p.q.yew.join(cart,cart,u.event(cart,dynamic=True)['edits']+reader(cart))
