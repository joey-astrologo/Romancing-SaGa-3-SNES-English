-- Inventory targeting with the original inputs and startup fixtures.
-- Observe scanlines and both attribute rows throughout the active menu.
return function(root,hook,entry,read,word,fail,tick)
    local std=os.getenv
    local path=std("RS_BUSINESS"):gsub("ash_digits.lua$","item_target.lua")
    os.getenv=function(key)
        if key=="RS_BUSINESS" then return path end
        return std(key)
    end
    local frame=0
    local monitor=assert(io.open(root.."beam.tsv","w"))
    local stats=assert(io.open(root.."values.bin","wb"))
    emu.addMemoryCallback(function(_,v)
        if frame>=9087 and frame<9690 then
            local s=emu.getState()
            monitor:write(string.format("%d %d %d %d\n",frame,s["ppu.scanline"],
                s["memoryManager.hClock"],v))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    local function sample()
        frame=tick()
        if frame>=9087 and frame<9690 then
            local data={}
            for j=0,13 do
                for k=0,3 do
                    data[#data+1]=string.char(emu.read(0x932a+64*j+k,emu.memType.snesVideoRam))
                end
            end
            stats:write(table.concat(data))
        end
        if frame==9690 then stats:close() monitor:close() end
        return frame
    end
    dofile(path)(root,hook,entry,read,word,fail,sample)
end
