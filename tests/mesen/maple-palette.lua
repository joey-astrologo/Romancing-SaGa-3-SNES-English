-- Observe the save menu interrupt while a narrow custom name is loading.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    hook(0xc5ccba,function()
        if frame>=257 and frame<=260 then
            local queue={}
            for i=0,34 do queue[#queue+1]=string.format("%02X",read(0x3dde+i)) end
            entry("queue",table.concat(queue))
        end
    end)
    emu.addEventCallback(function()
        if frame>=120 and frame<300 and frame%30<4 then emu.setInput({start=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame==265 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
