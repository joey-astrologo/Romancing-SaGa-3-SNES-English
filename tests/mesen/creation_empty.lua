-- Try both submission paths on an empty name, then return and re-enter.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local route=tonumber(os.getenv("RS_CREATION"))
    local keys={[330]="a",[540]="a",[570]="down",
        [840]="start",[870]="up",[900]="up",[930]="a",[960]="down",[990]="b",
        [1170]="a",[1260]="start",[1320]="b",[1380]="down",[1410]="b",[1440]="start",
        [1500]="b",[1560]="b",[1740]="a",[1800]="down",
        [2100]="up",[2130]="right",[2160]="down",[2190]="a",[2220]="a",
        [2250]="up",[2280]="up",[2310]="a",[2370]="b"}
    for i=0,route%4-1 do
        keys[1050+i*30]="down"
        keys[1620+i*30]="down"
    end
    for f=600,810,30 do keys[f]="b" end
    for f=1830,2040,30 do keys[f]="b" end
    for _,pc in ipairs({0xC58F24,0xC587FE,0xC59011,0xC5905A,0xC58B39,0xC58D2F,0xC59003}) do
        hook(pc,function()
            if pc~=0xC59003 and pc~=0xC58D2F or frame%30==0 then
                entry("call",string.format("%06X %02X %02X",pc,read(0x3D88),read(0x3D89)))
            end
        end)
    end
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 then key="start" end
        if route>=4 and frame>=300 and frame<304 then key="down" end
        if frame>=375 and frame<375+30*(route%4) and (frame-375)%30<4 then
            emu.setInput({down=true},0)
        elseif key and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame==560 or frame>=830 and frame%30==20 then
            local out=assert(io.open(root..frame..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
            local name=""
            for i=0,7 do name=name..string.format("%02X",read(0xF300+i)) end
            entry("state",string.format("%02X %02X %02X %s",read(0x3D84),read(0x3D88),read(0x3D89),name))
        end
        if frame==2420 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
