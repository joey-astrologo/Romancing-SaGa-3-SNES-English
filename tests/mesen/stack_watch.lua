-- Observe the beam and display state without changing the stock test driver.
return function(root,hook,entry,read,word,fail,tick)
    local name=os.getenv("RS_CREATION")=="2" and "stack_digits.lua" or "item_help_menu.lua"
    local log=assert(io.open(root.."beam.tsv","w"))
    local frame=0
    local function sample(address)
        if frame<7860 then return end
        local s=emu.getState()
        log:write(string.format("%d %06X %d %d %d\n",frame,address,s["ppu.scanline"],
            s["memoryManager.hClock"],s["ppu.forcedBlank"] and 1 or 0))
        log:flush()
    end
    for _,pc in ipairs({0xc5f4f1,0xc5f4f7}) do hook(pc,function() sample(pc) end) end
    dofile(os.getenv("RS_BUSINESS"):gsub("stack_watch.lua$",name))(root,hook,entry,read,word,fail,function()
        frame=tick()
        return frame
    end)
end
