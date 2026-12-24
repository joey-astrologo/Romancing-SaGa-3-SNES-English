"""Additional help idle loops. A reversible trial after the guarded merge."""
from . import help_merge as merged,name_entry,regression as r
from .remaster import check

HOOKS=((0x53ec9,"c901d03c"),(0x53ffc,"c901f003825cff"),
       (0x541c0,"c901f003827aff"),(0x55746,"c901f0038266ff"))
CODE=0x456500
FINAL={merged.PARENT:"65bfc5ae2fc98cc931f54a930249d1ab76456c5e8b1786fca1e6c80858865cf7",
       merged.ELM:"05774d11bb358ae16cfaf9e4e4ba8cb6a37f5ffd506234bcc150b148dc418208"}


def apply(image,rowan):
    outputs={v:FINAL[k] for k,v in merged.INTERMEDIATE.items()}
    check(r.sha(image) in outputs,"Expected merged native help trial")
    code=name_entry.assemble("help_modes")
    check(len(code)<=0x180 and code[:67]==image[0x456100:0x456143],"Idle code mismatch")
    check(r.sha(rowan)==merged.rx.PARENT,"Unexpected Rowan")
    table=bytearray(256)
    for k,fields in merged.atlas.demo.helptext.fields(rowan).items():
        if len(fields)>1:
            check(len(fields) in (2,3),"Unsupported help height")
            table[k]=8 if len(fields)==2 else 24
    check(sum(x==8 for x in table)==38 and sum(x==24 for x in table)==107,"Incorrect heights")
    code=code.ljust(0x180,b"\0")+table
    check(image[CODE:CODE+len(code)]==image[CODE-0x400000:CODE-0x400000+len(code)],"Occupied mirror")
    out=bytearray(image)
    out[CODE:CODE+len(code)]=code
    for p,old in HOOKS:
        n=len(old)//2
        check(image[p:p+n]==bytes.fromhex(old),"Changed modal loop")
        out[p:p+n]=bytes.fromhex("22006545")+bytes([0xea])*(n-4)
    check(out[0x54295:0x54299]==bytes.fromhex("c9fff05d"),"Changed hide call")
    out[0x54295:0x54299]=bytes.fromhex("22006645")
    total=sum(out)&65535
    for p in (0xffdc,0x40ffdc):
        out[p:p+4]=(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little")
    check(r.sha(out)==outputs[r.sha(image)] and sum(out)&65535==total,"Unexpected final trial")
    return bytes(out)
