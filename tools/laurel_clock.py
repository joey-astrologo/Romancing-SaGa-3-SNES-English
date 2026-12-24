"""Compare natural versus zero-padded minutes without altering stored counters."""
from concurrent.futures import ThreadPoolExecutor
from . import laurel_time as time
from .remaster import check

r=time.r
ROOT=r.WORK/'laurel-clock'


def edits(image):
    check(r.sha(image)==time.SHA,'Expected the Laurel time trial')
    start=0x5df13c
    stop=0x5df1a0
    check(image[start:stop]==image[start-0x400000:stop-0x400000],'Occupied clock storage')
    # The units cell is already correct. Replace a blank tens cell with 0.
    # Keep the existing branch to Full at 5D:F085 when minutes >=10.
    old=bytes.fromhex('b9da3f99d63fb9dc3f99d83fa9002099da3f99dc3f')
    check(image[0x5df070:0x5df085]==old,'Unexpected natural minute map')
    tens=bytes.fromhex('a95022 99d63f a95222 99d83f 286b')
    # Stage a zero at VRAM tile 250 before the same nineteen clock cells.
    atlas=bytes.fromhex('8b a260f1 a02c37 a93f00 547e5d a2c0b6 a9bf04 547e5d ab '
                        'a90005 8d2a37 a98012 8d2837 60')
    return [(0x5df070,tens),(0x5df121,atlas),(0x5df160,time.levels.digits.tiles(image,0,8))]


def apply(image):
    out=bytearray(image)
    for pc,buf in edits(image):
        out[pc:pc+len(buf)]=buf
    return time.levels.digits.target.pine.join.banner.checksum(out)


def images():
    original=time.CART.read_bytes()
    a=time.apply(original)
    return original,a,apply(a)
