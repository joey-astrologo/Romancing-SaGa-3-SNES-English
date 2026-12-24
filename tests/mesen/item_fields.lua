-- Observe battle names during Ellen's existing Tomahawk route.
return function(root,hook,read,word,tick)
    local log = assert(io.open(root.."items.tsv","w"))
    local function observe(addr,value)
        if tick()<9000 then return end
        local s = emu.getState()
        log:write(string.format("%d\t%02X%04X\t%06X\t%02X\t%04X\t%04X\t%04X\n",
                  tick(),s["cpu.k"],s["cpu.pc"],addr,value,s["cpu.x"],s["cpu.y"],s["cpu.d"]))
        log:flush()
    end
    emu.addMemoryCallback(observe,emu.callbackType.read,0xFD0280,0xFD0A7F,emu.cpuType.snes,emu.memType.snesMemory)
    hook(0xC5D768,observe)
    emu.addEventCallback(function()
        local name=({[10502]="khamsin",[10580]="longsword"})[tick()]
        if name then
            local png=assert(io.open(root..name..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
        end
    end,emu.eventType.endFrame)
end
