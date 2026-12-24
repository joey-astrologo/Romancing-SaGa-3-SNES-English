-- Exercise every prefix, an extra B on empty, retyping, and the accepted profile.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local route=tonumber(os.getenv("RS_CREATION"))
    local keys={[330]="a",[540]="a",[570]="down",[870]="a",[900]="a",
        [930]="b",[960]="b",[990]="right",[1020]="a",[1050]="start",[1080]="start"}
    for f=600,840,30 do keys[f]="b" end
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 then key="start" end
        if route>=4 and frame==300 then key="down" end
        if frame>=375 and frame<375+30*(route%4) and (frame-375)%30<4 then
            emu.setInput({down=true},0)
        elseif key and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=560 and frame%30==20 then
            local out=assert(io.open(root..frame..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
            local name=""
            for i=0,7 do name=name..string.format("%02X",read(0xF300+i)) end
            entry("edit",string.format("%02X %02X %s",read(0x3D84),read(0x3D89),name))
        end
        if frame==1100 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
