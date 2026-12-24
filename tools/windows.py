"""Read Rev 1 event commands and model the two dialogue windows."""
from dataclasses import dataclass, replace
import struct

from . import sinon, room
from .remaster import check

TABLE = 0x3DEB00
PRESETS = {0x4D:1,0x4F1A:2,0x4F1B:3,0x4F1D:0}
# Command widths from the pilot readers and the two interpreter tables
# at C0:3AD6 and C0:3B36. Variable-length fills and menus are decoded below.
FORMS = {code:fmt for code,fmt in (*sinon.FORMS.values(),*room.FORMS.values())}
FORMS.update({
    **dict.fromkeys(range(0x10,0x20),"B"),**dict.fromkeys(PRESETS,""),
    0x24:"",0x2C:"",0x2E:"",0x31:"",0x33:"BB",0x34:"BB",0x35:"BB",0x36:"BB",
    0x37:"B",0x38:"B",0x39:"B",0x3A:"B",0x3B:"B",0x3E:">H",0x42:"B",0x43:"",
    0x45:"BB",0x4A:"B",0x4C:"",
    0x4F06:"",0x4F07:"",0x4F08:"B",0x4F09:"BB",0x4F0A:"BBB",0x4F0B:"",0x4F0E:"B",0x4F0F:"B",
    0x4F19:"",0x4F1E:"BB",0x4F1F:"BB",0x4F21:"BB",0x4F22:"BBB",0x4F23:"BBB",
    0x4F25:"",0x4F26:"",0x4F27:"",0x4F28:"BBB",0x4F2A:"<H",0x4F2B:"BB",0x4F2C:"BB",0x4F2E:"BB",0x4F2F:"B",
    0x4F32:"",0x4F34:"B",0x4F35:"B",0x4F38:"",0x4F3A:"",0x4F3B:"BB",0x4F3C:"",0x4F3D:"",
    0x4F3E:"",0x4F3F:"B",0x4F40:"",0x4F44:"B",0x4F4B:"",0x4F4F:"",0x4F50:"",0x4F51:"B",0x4F52:"",
    0x4F55:"B",0x4F56:"BB",
})
# Low pairs dispatched through C0:B847 push a return. The same two
# bytes in a flag or option destination instead replace the current script.
DEST,CALL = -1,-2
# These menus start in another event. 95F returns the choice to its caller.
MENU_PARENTS = {0x033:0x032,0x95F:0xAAC,0xAAE:0xAAC}
QUEUE_NOP = 0x4D4D
# 4F0F selects a two-byte slot based on a carried or equipped item.
# 4F51 transfers equipment and resumes immediately after the member ID.
GATES = (0x33,0x34,0x45,0x4C,0x4F0F,0x4F21,0x4F32,0x4F56)
SUBSTITUTIONS = (0x4A,0x3B,0x3A,0x39,0x3E,0x4F2A,0x4F2F,0x4F3D,0x4F3E)


@dataclass(frozen=True)
class Op:
    pc: int
    code: int
    args: tuple = ()
    options: int = 0
    grant_jumps: tuple = ()
    # Supplemental encodings are for lossless storage only. They do not
    # give the window simulator a model of the instruction's side effects.
    extra_format: str = None
    extra_gate: bool = False

    def encode(self):
        if self.code in (DEST,CALL):
            return struct.pack(">H",*self.args)
        if self.code==0x30:
            return b"\x30"+struct.pack(">"+"H"*self.options,*self.args)
        if self.code==0x48:
            return bytes([0x48,self.args[0],len(self.args)-1,*self.args[1:]])
        if self.glyph:
            return self.code.to_bytes(2 if self.code>255 else 1,"big")
        code = self.code.to_bytes(2 if self.code>255 else 1,"big")
        fmt = FORMS[self.code] if self.extra_format is None else self.extra_format
        return code+struct.pack(fmt,*self.args)

    @property
    def glyph(self):
        return 0x50<=self.code<=0xFF or 0x2000<=self.code<=0x23FF

    @property
    def speech(self):
        return self.glyph or self.code in (0x24,0x2C,*SUBSTITUTIONS)

    @property
    def end(self):
        return self.pc+len(self.encode())

    def successors(self):
        if self.code in (DEST,0x2E,0x2E2E,0x32,0x43):
            return ()
        if self.code==0x42:
            # C0:2E1F selects the next pair, +2 for a full bag or +4 at 99.
            return self.end,self.end+2,self.end+4
        if self.code in GATES or self.extra_gate:
            return self.end,self.end+2
        if self.code==0x4E:
            return (self.end+self.args[0],)
        if self.code==0x2F:
            return tuple(self.end+2*i for i in range(self.options))
        return (self.end,)


def decode(rom,start,stop,*,inherited=False,returns_menu=False,shared_rows=None,
           extra_forms=None,extra_gates=(),initial_rows=0,initial_confirmed=None,returns_rows=False):
    """Decode from the pointer boundary only. Reject unsupported forms and split targets."""
    check(0<=start<stop<=len(rom),"Invalid event bounds")
    ops = {}
    extra_forms = extra_forms or {}
    check(not FORMS.keys() & extra_forms.keys() and set(extra_gates)<=extra_forms.keys(),
          "Conflicting supplemental opcode")
    check(0<=initial_rows<=255 and (inherited or not initial_rows) and
          (initial_confirmed is None or (inherited and initial_rows and initial_confirmed==0x27)),
          "Invalid inherited menu context")
    gates=(*GATES,*extra_gates)
    pos,targets,options = start,set(),initial_rows if inherited else None
    confirmed = initial_confirmed
    def take(n):
        nonlocal pos
        check(pos+n<=stop,f"Truncated instruction at {pc:06X}")
        pos += n
        return rom[pos-n:pos]
    while pos<stop:
        pc = pos
        code = take(1)[0]
        args = ()
        slot = pc in targets
        targets.discard(pc)
        if code<0x0C:
            args = ((code<<8)+take(1)[0],)
            code = DEST if slot else CALL
        elif slot and code==0x2E and pos<stop and rom[pos]==0x2E:
            take(1)
            code = 0x2E2E
        if 0x20<=code<=0x23 or code==0x4F:
            code = code*256+take(1)[0]
        if code==0x30:
            # C0:2EA3 queues exactly one pair and resumes past the whole table.
            check(options and confirmed,"Missing confirmed action menu")
            args = struct.unpack(">"+"H"*options,take(2*options))
            check(all(n<0xC00 or n==QUEUE_NOP for n in args),"Unsupported queued action")
        elif code==0x48:
            index,n = take(2)
            check(n>0,"Empty fill")
            args = (index,*take(n))
        elif code not in (DEST,CALL) and not Op(pc,code).glyph:
            check(code in FORMS or code in extra_forms,f"Unknown command {code:02X} at {pc:06X}")
            fmt = extra_forms[code] if code in extra_forms else FORMS[code]
            args = struct.unpack(fmt,take(struct.calcsize(fmt)))
        if code==0x3C:
            check(args[0]!=0xFF,"Dynamic window position")
        # C0:2B6C, C0:2E73 and C0:2F5F index by twos, then inspect the first byte.
        # An inline path may contain several commands, or start a longer
        # instruction in the final slot. Validate each entry point separately.
        if code==CALL and shared_rows and args[0] in shared_rows:
            check(options==0 and not confirmed,"Missing shared menu opener")
            options = shared_rows[args[0]]
            confirmed = 0x27
        elif code in gates:
            targets.add(pos)
        elif code==0x25:
            check(options is None,"Nested choices")
            options = 0
        elif code==0x26:
            check(options is not None and not confirmed,"Option outside choice")
            options += 1
        elif code in (0x27,0x31):
            check(options and not confirmed,"Missing options")
            confirmed = code
            close = pos
        elif code==0x2F:
            check(options,"Missing choice table")
            targets.update(pos+2*i for i in range(options))
        elif code==0x4E:
            check(args[0]>0,"Zero skip")
        ops[pc] = Op(pc,code,args,options if code in (0x2F,0x30) else 0,
                     extra_format=extra_forms.get(code),extra_gate=code in extra_gates)
        if code in (0x2F,0x30):
            options = confirmed = None
    # 31 can feed a common reply without a destination table (447).
    if confirmed==0x31:
        check(rom[close:close+2]==b"\x2a\x2a" and close+2 in ops and ops[close+2].glyph,
              "Missing shared reply")
        options = None
    if returns_menu and confirmed==0x27:
        options = None
    if returns_rows:
        check(options and confirmed is None,"Expected unconfirmed choice rows")
        options=None
    check(not targets and options is None,"Incomplete choice or destination")
    check(b"".join(i.encode() for i in ops.values())==rom[start:stop],"Changed event bytes")
    for pc,op in ops.items():
        jumps = []
        for dest in op.successors():
            # C0:2E90 reads the high byte before dispatching a grant result.
            # In 853 the pair 03 23 is also part of the preceding 3C operands.
            if op.code==0x42 and dest+2<=stop and rom[dest]<0x0C:
                if dest not in ops:
                    check(any(i.code in (0x3C,0x48) and i.pc<dest and dest+2<=i.end
                              for i in ops.values()),"Unsupported embedded grant target")
                jumps.append((dest,int.from_bytes(rom[dest:dest+2],"big")))
                continue
            check(dest in ops or (dest==stop and op.code not in (*gates,0x42)),
                  f"Split or external skip at {op.pc:06X}")
        if jumps:
            ops[pc] = replace(op,grant_jumps=tuple(jumps))
    # A pair reached by ordinary execution is a call, even when a menu
    # can also select it directly as a jump.
    for pc in ops:
        op = ops[pc]
        if op.code not in (*gates,0x2F,0x42):
            for dest in op.successors():
                if dest in ops and ops[dest].code==DEST:
                    ops[dest] = replace(ops[dest],code=CALL)
    return ops


def dimensions(rom,index):
    """The 16-byte records store the inner size at bytes nine and ten."""
    check(0<=index<=0x28,"Unsupported window template")
    pos = TABLE+16*index
    width,height = rom[pos+9:pos+11]
    if index==0x28:
        check((width,height)==(15,12),"Changed ending window")
    else:
        check(0<width<=14 and 0<height<=11,"Invalid window dimensions")
    return width,height


@dataclass(frozen=True)
class Window:
    width: int
    height: int
    col: int = 0
    row: int = 0
    phase: int = 0
    scrolls: int = 0
    auto: bool = False
    variable: bool = False

    def newline(self):
        return replace(self,col=0,row=min(self.height-1,self.row+1),phase=0,
                       scrolls=self.scrolls+(self.row+1==self.height))

    def draw(self):
        # The eighth Japanese glyph completes the seventh 16-pixel block.
        phase = (self.phase+14)%16
        col = self.col+int(phase!=0)
        return self.newline() if col==self.width else replace(self,col=col,phase=phase)


@dataclass(frozen=True)
class State:
    preset: int = 0
    active: int = 0
    windows: tuple = (None,None)

    @property
    def current(self):
        return self.windows[self.active]

    def write(self,window):
        slots = list(self.windows)
        slots[self.active] = window
        return replace(self,windows=tuple(slots))

    def select(self,rom,slot,auto=False):
        state = replace(self,active=slot)
        win = state.current
        if win is None:
            sizes = {dimensions(rom,self.preset*8+slot*4+i) for i in range(4)}
            check(len(sizes)==1,"Direction-dependent window")
            return state.write(Window(*sizes.pop(),auto=auto))
        return state.write(win.newline()) if win.col else state

    def outcomes(self,rom,op):
        """Opening a second window can close the first depending on placement."""
        after = self.step(rom,op)
        yield after
        if (op.code in (0x28,0x29,0x3C) and after.current and
                not self.windows[after.active] and after.windows[1-after.active]):
            yield replace(after,windows=(after.current,None) if not after.active else (None,after.current))

    def step(self,rom,op):
        c = op.code
        if c in PRESETS:
            return replace(self,preset=PRESETS[c])
        if c==0x3C:
            template = op.args[2]
            index = template&127
            if index<8:
                index += 8*self.preset
            return replace(self,active=template>>7).write(Window(*dimensions(rom,index)))
        if c in (0x28,0x29):
            return self.select(rom,c-0x28)
        if c==0x2A and self.current:
            return replace(self.write(None),active=1-self.active if self.windows[1-self.active] else 0)
        if op.glyph:
            if not self.current:
                return self.select(rom,1,True)
            return self.write(self.current.draw())
        # C0:1EF5 resets the selected cursor and phase even in a closed
        # slot. It leaves the open flag and dimensions untouched.
        if c==0x4F40 and self.current:
            return self.write(Window(self.current.width,self.current.height))
        # C0:1EA7 advances the stored row without opening a closed slot.
        if c==0x24 and self.current:
            return self.write(self.current.newline())
        return self


def flow(rom,ops,*,initial=None,call=None,transfer=None):
    """Propagate possible window states through one forward-only event.

    If the caller needs return states, the callbacks model the event stack.
    A substitution makes the cursor uncertain until its window is replaced.
    """
    if initial is None:
        initial = {State(mode) for mode in range(4)}
    incoming = {min(ops):initial}
    starts = {}
    for pc,op in ops.items():
        states = incoming.pop(pc,set())
        check(len(states)<=128,"Too many window paths")
        starts[pc] = set()
        out = set()
        for state in states:
            # A leading 00 or 50 can leave both windows closed for the
            # indirect glyph (C0:327F) or indexed name (C0:31A6).
            if op.code in (0x4F2A,0x4F2F) and not state.current:
                starts[pc].add((state.active,None))
                out.add(state)
            if (op.glyph or op.code in SUBSTITUTIONS) and not state.current:
                state = state.select(rom,1,auto=True)
            starts[pc].add((state.active,state.current))
            if op.code in SUBSTITUTIONS:
                state = state.write(replace(state.current,variable=True))
            out.update(state.outcomes(rom,op))
        if not out:
            continue
        if op.code==0x30:
            check(call is not None,"Unresolved menu action")
            result = set()
            for target in set(op.args):
                result.update(out if target==QUEUE_NOP else call(op,target,out))
            out = result
        if op.code==CALL:
            check(call is not None,"Unresolved event call")
            out = call(op,op.args[0],out)
        if transfer and op.code in (DEST,0x32,0x2E,0x2E2E):
            transfer(op,op.args[0] if op.args else None,out)
        jumps = dict(op.grant_jumps) if op.grant_jumps else ()
        for dest in op.successors():
            if dest in jumps:
                if transfer:
                    transfer(op,jumps[dest],out)
                continue
            # A failed flag test also checks the pair after its first slot.
            # If that pair is an ID the selector runs without another push.
            if op.code in (*GATES,0x2F) and dest in ops and ops[dest].code==CALL:
                if transfer:
                    transfer(op,ops[dest].args[0],out)
            else:
                incoming.setdefault(dest,set()).update(out)
    if transfer and incoming:
        transfer(None,None,incoming[ops[max(ops)].end])
    return starts


class Program:
    """Decode on demand. A call saves the cursor and limit, never the window."""
    def __init__(self,rom,bounds,*,extra_forms=None,extra_gates=()):
        self.extra_forms = extra_forms
        self.extra_gates = extra_gates
        self.rom = rom
        self.bounds = bounds
        self.cache = {}

    def event(self,number):
        check(number in self.bounds,f"Missing event {number:03X}")
        if number not in self.cache:
            shared = None
            if number==0xAAC:
                rows = tuple(self.event(0x95F).values())
                check(len(rows)>=3 and rows[-3].code==0x27 and rows[-2].code==rows[-1].code==0x2A,
                      "Changed battle menu return")
                shared = {0x95F:sum(op.code==0x26 for op in rows)}
            self.cache[number] = decode(self.rom,*self.bounds[number],inherited=number in MENU_PARENTS,
                                        returns_menu=number==0x95F,shared_rows=shared,
                                        extra_forms=self.extra_forms,extra_gates=self.extra_gates)
        return self.cache[number]

    def analyze(self,number,*,initial=None,follow_exits=False):
        """Follow callee transfers to a return. Stop at outer exits by default."""
        check(not self.extra_forms,"Archive-only opcodes have no window model")
        self.starts = {}
        self.entries = {}
        self.edges = set()
        self.exits = {}
        self.after_call = set()

        def visit(event,states,path,nested):
            check(event not in path and len(path)<64,f"Cyclic or deep event path at {event:03X}")
            ops = self.event(event)
            self.entries.setdefault(event,set()).update(states)
            returned = set()
            def call(op,target,out):
                self.edges.add((event,op.pc,"call",target))
                result = visit(target,out,path+(event,),True)
                if result:
                    # C0:3756 restores script bounds but leaves D51B at the
                    # most recently selected event. Use script ranges here.
                    self.after_call.update(pc for pc in ops if pc>=op.end)
                return result
            def transfer(op,target,out):
                if target is None:
                    returned.update(out)
                else:
                    self.edges.add((event,op.pc,"jump",target))
                    if not nested and not follow_exits:
                        self.exits.setdefault(target,set()).update(out)
                    else:
                        returned.update(visit(target,out,path+(event,),nested))
            local = flow(self.rom,ops,initial=states,call=call,transfer=transfer)
            for pc,seen in local.items():
                self.starts.setdefault(pc,set()).update(seen)
            return returned

        if initial is None:
            initial = {State(mode) for mode in range(4)}
        self.returns = visit(number,initial,(),False)
        return self.starts
