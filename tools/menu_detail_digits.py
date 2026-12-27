"""Compact field and warehouse equipment previews and warehouse bag counts."""
from concurrent.futures import ThreadPoolExecutor
import re
from . import checkpoint, menu_leonid as leonid, name_entry, hemlock_aliases, redwood_formations
from .remaster import check

base=leonid.base
r=base.r
ROOT=r.WORK/'menu-leonid/capacity'


def changes(cart):
    stock=r.rom_bytes()
    pc=0x5e0120
    code=name_entry.assemble('menu_detail_digits')
    check(len(code)<=112 and cart[pc:pc+112]==stock[0x1e0120:0x1e0190] and
          not any(0x118<=int.from_bytes(m[1],'little')<0x198 for m in
                  re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..)\x5e)',cart,re.S)),
          'Occupied detail digit mirror')
    return [(pc,cart[pc:pc+len(code)],code)]+[
        (a,bytes.fromhex(old),bytes.fromhex(new)) for a,old,new in (
        (0x5ae057,'a50029ff00c90800d04a','5c20015eeaeaeaeaeaea'),
        (0x5ae0a5,'a980388d2837','2250015eeaea'),
        (0x5e00a8,'8d2837','206001'),
        (0x5e000f,'a500d016a50b','5c70015eeaea'))]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,leonid.changes(cart)+changes(cart))


def capture(cart):
    seed=redwood_formations.seeds()['six']
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(hemlock_aliases.capture,ROOT/r.sha(cart)[:8]/f'list{n}',cart,seed,
                          driver='menu_capacity.lua') for n in (0,7,8)]
        for job in jobs:
            job.result()


def warehouse(carts):
    from . import sage_menu
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(sage_menu.capture,ROOT/'warehouse'/key/r.sha(c)[:8],c)
              for key in ('many','shields','store','withdraw') for c in carts]
        for job in jobs:
            job.result()
