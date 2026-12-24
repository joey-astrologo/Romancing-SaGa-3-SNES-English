-- The shared fixture temporarily substitutes the selected name at 853's
-- lookup. Record execution and every read in the expanded graphics strip.
return function(root,dest,variant,hook,read,word,frame,entry)
    local out=assert(io.open(root.."asset.tsv","w"))
    local function record(op,addr)
        out:write(string.format("%d %s %06X\n",frame(),op,addr))
        out:flush()
    end
    hook(0x450000,function(pc) record("call",pc) end)
    emu.addMemoryCallback(function(addr) record("mask",addr) end,emu.callbackType.read,
        0x450100,0x4501bf,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function(addr) record("stale",addr) end,emu.callbackType.read,
        0xedcf40,0xedcfff,emu.cpuType.snes,emu.memType.snesMemory)
    hook(0xedce80,function(pc) record("stale",pc) end)
    return dofile(assert(os.getenv("RS_CAPTURE")))(root,dest,variant,hook,read,word,frame,entry)
end
