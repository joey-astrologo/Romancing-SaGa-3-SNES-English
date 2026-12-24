-- The game stages sprite indices in WRAM one frame before hardware OAM.
return function(root,hook,read,word,frame)
    dofile(assert(os.getenv("RS_OAM")))(root,hook,read,word,frame)
    local checkpoint = os.getenv("RS_CHECKPOINT")
    if checkpoint then dofile(checkpoint)(root,hook,read,word,frame) end
    local log = assert(io.open(root.."assignment.tsv","w"))
    local function watch(kind,first,last,pc)
        emu.addMemoryCallback(function(addr,val)
            local tick = frame()+1
            if not ((tick>=11016 and tick<=11120) or (tick>=12704 and tick<=12800)) then return end
            local state = emu.getState()
            if state["cpu.k"]~=0xC1 or state["cpu.pc"]~=pc then return end
            log:write(string.format("%d C1%04X %06X %02X %04X %04X\n",
                tick,pc,addr,val,state["cpu.x"],state["cpu.y"]))
            log:flush()
        end,kind,first,last,emu.cpuType.snes,emu.memType.snesMemory)
    end
    watch(emu.callbackType.read,0xE8CA2A,0xE8CA37,0xC27B)
    watch(emu.callbackType.read,0xC1C305,0xC1C308,0xC292)
    watch(emu.callbackType.write,0x7ECC46,0x7ECC4E,0xC295)
end
