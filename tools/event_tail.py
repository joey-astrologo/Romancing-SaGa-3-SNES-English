"""Rev 1 archive only. Carried selection indices and cross-event row limits."""
from dataclasses import replace
import struct

from . import event_menu_context as menus, event_rows, regression as r, sfc, windows as w
from .remaster import check

VARIABLE_ROWS={0x916:(7,),0x93B:(6,),0x93C:(6,)}
METADATA={
    0x4F6:dict(confirmed_rows=9,queue_slots=9,unused_slot=8,unused_pair="2E2E",resume="FB54DB"),
    0x684:dict(confirmed_rows=3,second_selection_indices=[0,1],early_return_index=2),
}
EVENT_IDS=frozenset((*VARIABLE_ROWS,*METADATA))
ACTIONS=(0x4F8,0x738,0x4FA,0x4FB,0x4FC,0x737,0x73B,0x4FF)


def decode(rom,number,bounds,*,extra_forms,extra_gates):
    """Use only the exact Japanese scripts and their original directory."""
    check(number in EVENT_IDS and r.sha(rom)==sfc.SHA256,"Expected reviewed Rev 1 menu")
    bank=sfc.BANKS[number//1024]
    p=bank+2*(number%1024)
    first,last=struct.unpack_from("<HH",rom,p-2)
    a,b=bank+2048+first,bank+2048+last
    check(bounds.get(number)==(a,b),"Changed menu bounds")
    forms=dict(extra_forms=extra_forms,extra_gates=extra_gates)

    def read(start,end,**kw):
        return menus.classify_gated(w.decode(rom,start,end,**forms,**kw))

    if number in VARIABLE_ROWS:
        result=read(a,b)
        helpers=range(0x917,0x91C) if number==0x916 else (0x93D,)
        contributed={0}
        for n in helpers:
            ops=menus.decode(rom,n,bounds,**forms)
            counts=event_rows.row_counts(ops)
            contributed={x+y for x in contributed for y in counts}
        table,=[o for o in result.values() if o.code==0x2F]
        local=table.options
        check(contributed==set(range(6)) and local==(2 if number==0x916 else 1),"Changed optional rows")
        limit=VARIABLE_ROWS[number][0]
        variants=((k+local,read(table.pc,b,inherited=True,initial_rows=k+local,initial_confirmed=0x27))
                  for k in contributed)
        tail=event_rows._same_layout(variants,limit)
        result[table.pc]=replace(table,options=limit)
        check({pc:o for pc,o in result.items() if pc>=table.pc}==tail,"Changed optional table roles")
    else:
        # The original 2F has one final 2E2E exit. Each earlier index
        # converges on a common path, observed independently in Mesen.
        queue=number==0x4F6
        cut=0x3B54C8 if queue else 0x3BD1F9
        result=read(a,cut)
        table,=[o for o in result.values() if o.code==0x2F]
        slots=[result[pc] for pc in table.successors()]
        expected=[0x37]*7+[0x4E,0x2E2E] if queue else [0x4E,0x4E,0x2E2E]
        check([op.code for op in slots]==expected,"Changed initial selection paths")
        check(all(op.successors()==(slots[-1].end,) for op in slots if op.code==0x4E),
              "Selection no longer skips final return")
        if queue:
            # C0:2EA3 advances by all nine pairs even though the last
            # position is never queued. Preserve the unused word exactly.
            check(rom[cut]==0x30 and struct.unpack_from(">9H",rom,cut+1)==(*ACTIONS,0x2E2E),
                  "Changed action queue")
            packet=w.Op(cut,0x30,(*ACTIONS,0x2E2E),table.options)
            result[cut]=packet
            check(packet.end==0x3B54DB,"Changed queue resume address")
            result.update(read(packet.end,b))
        else:
            # D3C1 stays at three, but only indices zero and one reach
            # this second 2F. Its options count denotes usable entries.
            result.update(read(cut,b,inherited=True,initial_rows=2,initial_confirmed=0x27))
            check(result[cut].code==0x2F and result[cut+1].code==w.DEST and
                  result[cut+1].args==(0x73C,) and result[cut+3].code==0x36 and
                  result[cut+3].args==(0xAD,0),"Changed carried selection")
    check(b"".join(op.encode()for op in result.values())==rom[a:b],"Changed event tail bytes")
    return result


CASES=tuple([f"4F6-{i}" for i in range(9)]+[f"684-{i}" for i in range(3)]+
            [f"{event}-0-{seed}" for event in ("A75","A8D") for seed in (5,6)])
TRACE_SHA="556dfda87261bc2d8aa045de23a6ddac29e3049c14fd4483684d37e15540937c"


def capture(root):
    """Create a fresh checkpoint and replay the 16 Japanese menu fixtures serially."""
    import os
    from pathlib import Path
    import subprocess
    import tempfile

    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    rom=r.rom_bytes()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Mesen power-on fixture changed")
    for tag in ("base",*CASES):
        folder=root/tag
        folder.mkdir()
        (folder/"initial.srm").write_bytes(r.fills()["FF"])
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            target=Path(tmp)/"test.sfc"
            target.write_bytes(rom)
            env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
            env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                       RS_ROUTE="7",RS_LAST="7900",RS_LINKED=str(r.TEST/"event_tail_checkpoint.lua"),
                       RS_LINKED_CASE="probe",RS_STATE=str(root/"base/start.mss"),RS_CASE=tag)
            script=r.TEST/("opening.lua" if tag=="base" else "event_tail.lua")
            with (folder/"run.log").open("w") as out:
                subprocess.run([r.MESEN,"--testrunner","--timeout=100",target,script],
                               cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=110,check=True)
            check(target.read_bytes()==rom,"Japanese ROM changed")


def verify(root):
    """Check each live selection and its exact outcome before comparing the full traces."""
    check("7861\tfixture\t406" in (root/"base/trace.tsv").read_text().splitlines(),"Wrong checkpoint")
    traces=bytearray()
    stops={}
    for tag in CASES:
        data=(root/tag/"tail.tsv").read_bytes()
        traces.extend(data)
        lines=[line.split() for line in data.decode().splitlines()]
        check(lines and all(len(line)==10 for line in lines),"Malformed trace "+tag)
        menu,=[line for line in lines if line[1]=="menu"]
        selects=[line for line in lines if line[1]=="select"]
        last=lines[-1]
        stops[tag]=int(last[0])
        dest=tag[:3]
        if dest in ("A75","A8D"):
            target,pc=("A77","FC9D47") if dest=="A75" else ("A8F","FCA18B")
            check(not selects and last[1]=="excess" and last[2:]==menu[2:] and
                  menu[2:7]==[target,pc,"272A","00",f"{int(tag[-1])+1:02X}"],"Wrong loop count "+tag)
            continue
        i=int(tag[-1])
        queue=dest=="4F6"
        start,count=(0xFB54A9,"09") if queue else (0xFBD183,"03")
        check(menu[3:7]==["FB54A6" if queue else "FBD17F","272A","00",count] and
              len(selects)==(2 if not queue and i<2 else 1) and
              selects[0][3]==f"{start+2*i:06X}" and
              all(line[5:7]==[f"{i:02X}",count] for line in [*selects,last]),"Wrong selection "+tag)
        if i==int(count)-1:
            check(last[1]=="end" and last[3:5]==[selects[0][3],"2E2E"],"Missed exit "+tag)
        elif queue:
            check(last[1]==f"queue-{ACTIONS[i]:04X}" and last[3:5]==["FB54DB","073F"],"Wrong queue "+tag)
        else:
            position=["FBD1FA","073C"] if i==0 else ["FBD1FC","36AD"]
            check(last[1]=="second" and last[3:5]==selects[1][3:5]==position,"Wrong carried row "+tag)
    check(r.sha(traces)==TRACE_SHA,"Menu execution or timing changed")
    return dict(traces=len(stops),trace_sha256=TRACE_SHA,stop_frames=stops)
