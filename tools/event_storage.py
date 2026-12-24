"""Measure independent event compression and exercise a test-only native decoder."""
from collections import defaultdict
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from . import batch, name_entry, regression as r
from .remaster import check


def pack(data):
    """Shortest stream of literal runs and absolute, overlapping back-references."""
    n = len(data)
    check(0<n<=65535,"Invalid event size")
    starts = defaultdict(list)
    for i in range(n-2):
        starts[data[i:i+3]].append(i)
    cost = [1]*(n+1)  # terminal byte
    choices = {}
    for i in reversed(range(n)):
        price,end = min((1+j-i+cost[j],j) for j in range(i+1,min(i+127,n)+1))
        offset = None
        best = 2
        limit = min(n-i,130)
        for start in starts[data[i:i+3]]:
            if start>=i or best==limit:
                break
            length = 3
            while length<limit and data[start+length]==data[i+length]:
                length += 1
            for count in range(best+1,length+1):
                if 3+cost[i+count]<price:
                    price,end,offset = 3+cost[i+count],i+count,start
            best = max(best,length)
        cost[i] = price
        choices[i] = end,offset
    out = bytearray()
    i = 0
    while i<n:
        end,offset = choices[i]
        if offset is None:
            out.append(end-i)
            out.extend(data[i:end])
        else:
            out.extend(struct.pack("<BH",128+end-i-3,offset))
        i = end
    out.append(0)
    return bytes(out)


def unpack(data,size):
    out = bytearray()
    pos = 0
    while pos<len(data):
        code = data[pos]
        pos += 1
        if not code:
            check(len(out)==size and pos==len(data),"Wrong event boundary")
            return bytes(out)
        if code<128:
            check(pos+code<=len(data),"Truncated literal")
            out.extend(data[pos:pos+code])
            pos += code
        else:
            check(pos+2<=len(data),"Truncated reference")
            start = int.from_bytes(data[pos:pos+2],"little")
            check(start<len(out),"Forward reference")
            pos += 2
            for k in range(code-125):
                out.append(out[start+k])
        check(len(out)<=size,"Event overflow")
    raise ValueError("Unterminated event")


def samples(trial):
    for number,a,b in trial[4]:
        if number in batch.PILOT:
            continue
        raw = trial[1][a:b]
        encoded = pack(raw)
        check(unpack(encoded,len(raw))==raw,"Incorrect expansion")
        yield number,raw,encoded


def fixture(trial):
    rows = list(samples(trial))
    code = name_entry.assemble("event_storage")
    stream = b"".join(z for _,_,z in rows)
    check(len(code)<256 and len(stream)<65536 and max(len(d) for _,d,_ in rows)<4096,
          "Storage fixture too large")
    check(code[32:35]==bytes.fromhex("e0 ff ff"),"Missing end of stream guard")
    code = code[:33]+struct.pack("<H",len(stream))+code[35:]
    # Disposable reset fixture. No game routines run or use this scratch RAM.
    image = bytearray(trial[1])
    image[0xff00:0xff04] = bytes.fromhex("5c 00 1c c0")
    image[0x1c00:0x1c00+len(code)] = code
    image[0x30000:0x30000+len(stream)] = stream
    return rows,bytes(image),len(code)


def replay(root,trial):
    root = root.resolve()
    root.mkdir()
    rows,image,_ = fixture(trial)
    (root/"sha256.txt").write_text(r.sha(image))
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        cart = Path(tmp)/"probe.sfc"
        cart.write_bytes(image)
        with (root/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=60",cart,r.TEST/"event_storage.lua"],
                env=dict(os.environ,HOME=tmp,RS_OUT=str(root),RS_LENGTHS=",".join(str(len(d)) for _,d,_ in rows)),
                cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=75)


def verify(root,trial):
    rows,image,code = fixture(trial)
    check((root/"sha256.txt").read_text()==r.sha(image),"Wrong decoder fixture")
    expected = bytearray()
    pos = 0
    sizes = {}
    for number,raw,encoded in rows:
        pos += len(encoded)
        sizes[f"{number:03X}"] = [len(raw),len(encoded)]
        expected.extend(struct.pack("<HH",pos,len(raw))+raw)
    check((root/"decoded.bin").read_bytes()==expected,"Wrong native event expansion")
    total = sum(n for n,_ in sizes.values())
    return dict(events=len(rows),original=total,compressed=pos,fixture_bytes=code,
                max_output=max(n for n,_ in sizes.values()),net=total-pos-code,sizes=sizes)
