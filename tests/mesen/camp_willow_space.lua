-- Passive read and execution watch on the previous cartridge. Cover HiROM
-- mirrors including the low-bank aliases of the upper halves.
return function(root,hook,read,word,frame)
    dofile(os.getenv("RS_WATCH_WINDOWS"))(root,hook,read,word,frame)
    local file = assert(io.open(root.."candidate.tsv","w"))
    local function watch(first,last)
        local function log(addr)
            file:write(string.format("%d %06X\n",frame(),addr))
            file:flush()
        end
        emu.addMemoryCallback(log,emu.callbackType.read,first,last,emu.cpuType.snes,emu.memType.snesMemory)
        emu.addMemoryCallback(log,emu.callbackType.exec,first,last,emu.cpuType.snes,emu.memType.snesMemory)
    end
    for _,mirror in ipairs({0,0x400000,0x800000,0xC00000}) do
        watch(mirror+0x2DC700,mirror+0x2DC7DF)
        watch(mirror+0x2FD251,mirror+0x2FD3D0)
        watch(mirror+0x2F822F,mirror+0x2F826E)
        if mirror==0x400000 or mirror==0xC00000 then
            watch(mirror+0x2D6043,mirror+0x2D609A)
        end
    end
end
