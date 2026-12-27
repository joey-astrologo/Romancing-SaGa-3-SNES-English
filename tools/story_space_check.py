"""Exercise the additional field bank reader in isolation and on real story pages."""
from . import story_space as s, checkpoint, cartridge_audit, quince_run, larkspur_pool_check as old
from .remaster import check
from concurrent.futures import ThreadPoolExecutor
import struct

SPANS=' '.join(f'{n}:{(p.FIRST&65535):X}:{p.STOP-(p.FIRST&0xff0000):X}' for n,p in s.REGIONS.items())
COUNT=old.COUNT+sum(p.STOP-p.FIRST for p in s.REGIONS.values())


def install():
    before=s.base.read()
    return checkpoint.compose(before,s.base.SHA,s.install(before))


def synthetic():
    cart=bytearray(install())
    for k,p in s.REGIONS.items():
        # Different marker pattern in every byte catches map aliasing.
        cart[p.TABLE:p.TABLE+p.SIZE]=bytes((i*29+(i>>8)+int(k,16))&255 for i in range(p.SIZE))
    return bytes(cart)


def record(cart):
    folder=s.ROOT/s.r.sha(cart)[:8]/'cpu'
    if not (folder/'sha256.txt').exists():
        quince_run.probe(folder,cart,fixture='larkspur_bank.lua',story_banks=SPANS)


def trace(cart):
    folder=s.ROOT/s.r.sha(cart)[:8]/'cpu'
    data=(folder/'routes.bin').read_bytes()
    check((folder/'sha256.txt').read_text()==s.r.sha(cart) and len(data)==COUNT and
          set(data)=={48,49},'Incomplete story CPU trace')
    return data,struct.unpack(f'<{COUNT}H',(folder/'clocks.bin').read_bytes())


def verify(cart):
    before=s.base.read()
    s.check_reader(cart)
    check(s.active(cart),'Missing field reader')
    ref,clocks=trace(before)
    data,times=trace(cart)
    def expected(bank,addr,mode):
        if bank not in s.BANKS or mode>=16:
            return 48
        p=s.REGIONS[f'{bank:02X}']
        pc=(bank<<16)+addr
        if not p.FIRST<=pc<p.STOP:
            return 48
        j,bit=divmod(pc-p.FIRST,8)
        return 48+((cart[p.TABLE+j]>>bit)&1)
    for i,(bank,addr,mode) in enumerate(old.CASES):
        result=expected(bank,addr,mode) if bank in s.BANKS else ref[i]
        check(data[i]==result,f'Bad dispatch {bank:02X}:{addr:04X} {mode}')
        if bank in (0x4d,0x4f,0x53,0x55,0x73,0x75,0xef) or ref[i]==49:
            check(times[i]-clocks[i] in (0,-40,40),f'Legacy timing at {bank:02X}:{addr:04X}')
    start=len(old.CASES)
    check(data[start:old.COUNT]==ref[start:old.COUNT] and all(times[i]-clocks[i] in (0,-40,40)
          for i in range(start,old.COUNT)),'Legacy timing or marker change')
    start=old.COUNT
    hits={}
    for k,p in s.REGIONS.items():
        marks=cartridge_audit.marker_set(p.FIRST,cart[p.TABLE:p.TABLE+p.SIZE])
        stop=start+p.STOP-p.FIRST
        check(ref[start:stop]==b'0'*(stop-start) and
              data[start:stop]==bytes(48+int(pc in marks) for pc in range(p.FIRST,p.STOP)),f'Marker sweep {k}')
        hits[k]=len(marks)
        start=stop
    return dict(probes=COUNT,hits=hits)


if __name__=='__main__':
    trial=synthetic()
    print(SPANS,s.r.sha(trial),flush=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(record,(s.base.read(),trial)))
    print(verify(trial))


EVEN_ROOT=s.r.WORK/'field-extra'
EVEN_SPANS=SPANS+' '+' '.join(f'{n}:{p.FIRST&65535:X}:{p.STOP-(p.FIRST&0xff0000):X}'for n,p in s.EXTRA.items())
EVEN_COUNT=COUNT+sum(p.STOP-p.FIRST for p in s.EXTRA.values())


def even_synthetic():
    before=s.PAPAYA.read()
    cart=bytearray(checkpoint.compose(before,s.PAPAYA.SHA,s.expand(before)))
    for k,p in s.EXTRA.items():
        cart[p.TABLE:p.TABLE+p.SIZE]=bytes((i*29+(i>>8)+int(k,16))&255 for i in range(p.SIZE))
    return bytes(cart)


def even_record(cart):
    folder=EVEN_ROOT/s.r.sha(cart)[:8]/'even-full'
    if not (folder/'sha256.txt').exists():
        quince_run.probe(folder,cart,fixture='larkspur_bank.lua',story_banks=EVEN_SPANS,timeout=170)


def even_trace(cart):
    folder=EVEN_ROOT/s.r.sha(cart)[:8]/'even-full'
    data=(folder/'routes.bin').read_bytes()
    check((folder/'sha256.txt').read_text()==s.r.sha(cart) and len(data)==EVEN_COUNT and
          set(data)=={48,49},'Incomplete even bank trace')
    return data,struct.unpack(f'<{EVEN_COUNT}H',(folder/'clocks.bin').read_bytes())


def even_verify(cart):
    before=s.PAPAYA.read()
    s.check_reader(cart)
    check(s.expanded(cart),'Missing even reader')
    ref,clocks=even_trace(before)
    data,times=even_trace(cart)
    for i,(bank,addr,mode) in enumerate(old.CASES):
        expected=ref[i]
        if bank in s.EXTRA_BANKS:
            p=s.EXTRA[f'{bank:02X}']
            pc=(bank<<16)+addr
            check(expected==48,'Existing even reader')
            if mode<16 and p.FIRST<=pc<p.STOP:
                j,bit=divmod(pc-p.FIRST,8)
                expected=48+((cart[p.TABLE+j]>>bit)&1)
        check(data[i]==expected,f'Even dispatch {bank:02X}:{addr:04X} {mode}')
        if bank&1 or bank==0x42 or ref[i]==49:
            check(times[i]-clocks[i] in (0,-40,40),f'Earlier timing at {bank:02X}:{addr:04X}')
    a=len(old.CASES)
    check(data[a:COUNT]==ref[a:COUNT] and all(times[i]-clocks[i] in (0,-40,40)
          for i in range(a,COUNT)),'Existing field paths changed')
    start=COUNT
    hits={}
    for k,p in s.EXTRA.items():
        marks=cartridge_audit.marker_set(p.FIRST,cart[p.TABLE:p.TABLE+p.SIZE])
        stop=start+p.STOP-p.FIRST
        check(ref[start:stop]==b'0'*(stop-start) and
              data[start:stop]==bytes(48+int(pc in marks) for pc in range(p.FIRST,p.STOP)),f'Even marker sweep {k}')
        hits[k]=len(marks)
        start=stop
    return dict(probes=EVEN_COUNT,hits=hits)
