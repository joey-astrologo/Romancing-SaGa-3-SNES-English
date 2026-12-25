-- Original one-/eighteen-entry journal routes with row transfer timing.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function state(pc)
        local s=emu.getState()
        entry("row",string.format("%06X %04X %04X %04X %04X %04X %d %d",pc,word(0x675),word(0x60e),word(0x2b24),word(0x2b26),word(0x667),s['ppu.scanline'],s['memoryManager.hClock']))
    end
    for _,pc in ipairs({0xc57c6e,0xc57c75,0xc57c78}) do
        hook(pc,function() state(pc) end)
    end
    emu.addMemoryCallback(function(_,v)
        if frame>=8350 and frame<9500 then
            local s=emu.getState()
            entry("beam",string.format("%d %d %d",s["ppu.scanline"],s["memoryManager.hClock"],v))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    -- Separate route with 81 at its inclusive upper bound. Save and
    -- restore the same byte around the selector. No flags change in play.
    if root:find('/blue/',1,true) then
        local original
        hook(0xc57b41,function()
            original=read(0xf4aa)
            emu.write(0xf4aa,(original&0xf0)|3,emu.memType.snesWorkRam)
        end)
        hook(0xc57bb7,function()
            if original then
                emu.write(0xf4aa,original,emu.memType.snesWorkRam)
                original=nil
            end
        end)
    end
    local function step()
        frame=tick()
        return frame
    end
    local path=os.getenv('RS_BUSINESS'):gsub('dogwood_journal.lua','sycamore_events.lua')
    dofile(path)(root,hook,entry,read,word,fail,step)
end
