"""Install the complete Steam text without adding a branch to unrelated glyphs."""
from dataclasses import replace
import struct

from . import event_direct, juniper_build, juniper_merge, multibank, pilot_steam as pilot
from . import regression as r, roster, selector
from .remaster import check

CAMP="3dedbefdccf9eb6a30bafe6fd044ff13c6006fd7b63f606da57d194436855bd1"
EXPANDED="cb569a305a4e57d5fe2a56dfca6caec77718701e57be2adb4a0475e7ba81837b"
START=pilot.OLD+0xc00000
DIALOGUE=0x3a5b10


def plan():
    trial=pilot.plan(True)
    shift=START-pilot.DEST
    return replace(trial,resumes=tuple(a+shift for a in trial.resumes),
                   shots={key:v+shift for key,v in trial.shots.items()},
                   checks=tuple((a,b+shift,n) for a,b,n in trial.checks),
                   inserted=tuple((a+shift,op) for a,op in trial.inserted))


def install(base):
    scene,_=pilot.content()
    trial=plan()
    check(base[pilot.OLD:pilot.OLD+len(scene.data)]==scene.data and
          len(trial.data)==1335 and len(scene.data)==1341,"Wrong tavern footprint")
    cart=bytearray(base)
    cart[pilot.OLD:pilot.OLD+len(trial.data)]=trial.data
    end=(START+len(trial.data))&65535

    def operand(pos,old,new):
        check(struct.unpack_from("<H",cart,pos)[0]==old&65535,f"Changed operand at {pos:06X}")
        struct.pack_into("<H",cart,pos,new&65535)

    if len(base)==0x800000:
        check(r.sha(base)==CAMP and event_direct.SLOT.unpack_from(base,pilot.ENTRY)==
              (0xe400,0xfc,0xe93d),"Wrong expanded directory")
        operand(pilot.ENTRY+3,0xe93d,end)
    else:
        check(len(base)==0x400000,"Unexpected cartridge size")
        entry=selector.encode([(0x84a,pilot.OLD,pilot.OLD+len(scene.data))])
        pos=base.index(entry,multibank.TABLE,multibank.CODE)
        check((pos-multibank.TABLE)%selector.ROW.size==0,"Wrong indexed entry")
        operand(pos+5,0xe93d,end)
    # Only the exclusive end, lookup returns and number of places change.
    # Keep the original dispatch path and FC bank comparisons.
    operand(0x3a5bc2,scene.at(pilot.end.END)+1,trial.shots["59891-3"]+1)
    for i,sites in enumerate(((0x5cd8,0x5dc6),(0x5d06,0x5de5),(0x5b31,),
                              (0x5d01,0x5d31,0x5de0),(0x5cd0,),())):
        for site in sites:
            delta=int(site>0x5da3)
            operand(0x3a0000+site,scene.ship_resumes[i]+delta,trial.resumes[i]+delta)
    for i in range(2):
        operand(pilot.end.TABLE+i*8,scene.ship_resumes[i+4],trial.resumes[i+4])
    operand(0x3a5d5d,24,8)
    operand(0x6a37c,scene.ship_resumes[2],trial.resumes[2])
    checksum=sum(cart)&65535
    for pos in range(0xffdc,len(cart),0x400000):
        struct.pack_into("<HH",cart,pos,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Tavern checksum")
    return bytes(cart)


def expanded(parent):
    image=install(juniper_merge.build(parent,align=True))
    check(r.sha(image)==EXPANDED,"Unexpected combined cartridge")
    return image


def standard(parent):
    """Record edits only within pre-existing script, font and selector spans."""
    trial=juniper_build.build(parent)
    image=trial[1]
    candidate=install(image)
    replacements={}
    changes=[]
    for span in trial[2]["spans"]:
        a=int(span["offset"],16)
        b=a+span["size"]
        if a!=0xffdc and candidate[a:b]!=image[a:b]:
            changes.append((a,candidate[a:b]))
            replacements[a]=r.sha(image[a:b])
    check(set(replacements)=={pilot.OLD,DIALOGUE,multibank.TABLE,pilot.end.TABLE},
          "Changed unrelated data")
    rom,cart,report,events,rows,markers=roster.combine(
        trial,changes,lineage="tavern_parent",replacements=replacements)
    check(cart==candidate,"Changes outside guarded ranges")
    stop=pilot.OLD+len(plan().data)
    rows=[(n,a,stop if n==0x84a else b) for n,a,b in rows]
    report["events"]={**report["events"],"84A":dict(start="FCE400",end="FCE937",size=1335)}
    report["tavern_steam"]=list(pilot.IDS)
    selector.verify(rom,cart,rows,table=multibank.TABLE)
    return rom,cart,report,events,rows,markers
