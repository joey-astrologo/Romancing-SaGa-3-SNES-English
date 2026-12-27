-- Keep the existing Zweig controller run and instrument the original tile readers.
return function(root,hook,entry,read,word,fail,tick)
local seen={}
local function watch(a,b)
    emu.addMemoryCallback(function(addr)
        local key=addr&0xfffff0
        if not seen[key] then
            local s=emu.getState()
            entry('tile',string.format('%06X %02X%04X',key,s['cpu.k'],s['cpu.pc']))
            seen[key]=true
        end
    end,emu.callbackType.read,a,b,emu.cpuType.snes,emu.memType.snesMemory)
end
watch(0xfef800,0xfefbff)
watch(0xedb600,0xedc3ff)
watch(0xfdf800,0xfdfd45)
watch(0xec0000,0xec7fff)
return dofile(assert(os.getenv('RS_TILE_FIXTURE')))(root,hook,entry,read,word,fail,tick)
end
