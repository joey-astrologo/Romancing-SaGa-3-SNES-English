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
        if mirror==0x400000 or mirror==0xC00000 then
            watch(mirror+0x2F3880,mirror+0x2F3B3F)
            watch(mirror+0x2D641A,mirror+0x2D649F)
        end
    end
end
