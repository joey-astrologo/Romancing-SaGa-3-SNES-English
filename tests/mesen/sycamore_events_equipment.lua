-- Follow the same unassisted Katarina equipment route as gear_labels.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    for _,pc in ipairs({0xc5cba8,0xc5d818,0xc5dd03,0xc5de03,0xc5d6ab}) do
        hook(pc,function()
            if frame<8020 then return end
            local s=emu.getState()
            entry("call",string.format("%06X %04X %04X %04X %04X %04X %04X %04X %04X:%04X",pc,word(s['cpu.sp']+1),word(0x606),word(0x608),word(0x60a),word(0x60c),word(0x60e),word(0x610),word(0x677),word(0x675)))
        end)
    end
    local function observe()
        frame=tick()
        return frame
    end
    local path=os.getenv('RS_BUSINESS'):gsub('sycamore_events_equipment.lua','gear_labels.lua')
    dofile(path)(root,hook,entry,read,word,fail,observe)
end
