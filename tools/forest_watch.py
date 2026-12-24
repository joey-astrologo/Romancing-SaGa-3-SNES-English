"""Guard graphics space through Julian’s forest battle, including compressed sprites."""
from . import brook_storage, regression as r, spell_menu
from .remaster import check


def capture(root,parent):
    spell_menu.capture(root,parent[1],script="forest_watch.lua",last=13200,
                       watch_ranges=brook_storage.ranges(parent,brook_storage.HAZEL))


def expected():
    def reads(frame,start,end):
        return [(frame,p) for p in range(start,end)]
    def sprite(frame):
        return reads(frame,0xe365da,0xe3660a)+reads(frame,0xe366ad,0xe366de)
    records=reads(30,0xc666c0,0xc666fd)+reads(31,0xc666fd,0xc668ef)
    records+=[(726,0xe3ffc0)]+reads(771,0xfdf060,0xfdf080)
    for frame,count in ((10424,0),(11318,2),(11466,1),(11669,1),(11670,5),(11800,2),
                        (12112,0),(12649,3),(12650,3)):
        records+=sprite(frame) if not count else [(frame,0xfe39ad)]*count
    return records+reads(13063,0xc666c0,0xc666d6)+reads(13064,0xc666d6,0xc6683e)+reads(13065,0xc6683e,0xc668ef)


def verify(root,parent,trial):
    ranges=brook_storage.ranges(parent,brook_storage.HAZEL)
    check((root/"ranges.tsv").read_text()=="".join(f"{a:06X} {b:06X}\n" for a,b in ranges)
          and (root/"sha256.txt").read_text().strip()==r.sha(parent[1])
          and (root/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong forest storage control")
    rows=[(int(frame),int(addr,16)) for frame,addr in
          (line.split() for line in (root/"access.tsv").read_text().splitlines())]
    check(rows==expected(),"Changed forest read order or additional storage reads")
    for _,addr in rows:
        pos=addr-0xc00000
        check(trial[1][pos]==parent[1][pos]==parent[0][pos],"Overwrote live forest asset")
    trace=r.read_trace(root)
    check((12360,"combat","01 38 FF 1E 9 0 11") in trace and
          (13108,"event","B45 FC C890 C8A2") in trace and
          trace[-1]==(13200,"done","0"),"Did not leave the forest battle")
    return dict(samples=len(rows),sprite_reads=194,frames=[10424,12112],exit=13108)
