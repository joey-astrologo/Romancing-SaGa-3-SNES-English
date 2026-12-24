-- Runs before the stock endFrame handler increments its replay counter.
return function(root,hook,read,word,frame)
    local folder = root.."popup/"
    local function dump(memory,base,size)
        local bytes = {}
        for i=0,size-1 do bytes[i+1] = string.char(emu.read(base+i,memory)) end
        return table.concat(bytes)
    end
    local config = assert(io.open(root.."ppu.tsv","w"))
    emu.addEventCallback(function()
        local tick = frame()+1
        if not ((tick>=11016 and tick<=11120) or (tick>=12704 and tick<=12800)) then return end
        local state = emu.getState()
        config:write(string.format("%d %d %d %d %s %s\n",tick,state["ppu.oamBaseAddress"],
            state["ppu.oamAddressOffset"],state["ppu.oamMode"],
            tostring(state["ppu.enableOamPriority"]),tostring(state["ppu.objInterlace"])))
        config:flush()
        local path = folder..tick
        local data = assert(io.open(path..".bin","wb"))
        data:write(dump(emu.memType.snesSpriteRam,0,544),
                   dump(emu.memType.snesCgRam,0,512),
                   dump(emu.memType.snesVideoRam,0x8000,4096))
        data:close()
        local png = assert(io.open(path..".png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
    end,emu.eventType.endFrame)
end
