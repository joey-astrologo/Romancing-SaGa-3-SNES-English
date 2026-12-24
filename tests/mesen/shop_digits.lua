-- Sample the existing shop NMI just after both tilemap queues have drained.
return function(root,hook,entry,read,word,fail,tick)
    local bulk=os.getenv("RS_BULK")=="1"
    local t=0
    local function step()
        t=tick()
        return t
    end
    hook(0xC5F4F7,function()
        if t>=7904 then
            local state=emu.getState()
            entry("blank",string.format("%d %d %d %d %d",state["ppu.scanline"],
                word(0xf31a),word(0xf31c),word(0xf31e),read(0xf32b)))
        end
    end)
    dofile(assert(os.getenv("RS_DRIVER")))(root,hook,entry,read,word,fail,step,bulk)
end
