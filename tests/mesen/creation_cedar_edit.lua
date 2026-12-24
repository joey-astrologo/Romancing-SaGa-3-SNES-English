-- Julian, reject insertion into an intact or partial name. Clear the
-- four kana and type M twice, delete one, accept and check the profile.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local keys={[330]="a",[540]="a",[570]="down",[600]="a",[630]="b",[660]="a",
        [690]="b",[720]="b",[750]="b",[780]="right",[810]="right",[840]="down",
        [870]="down",[900]="a",[930]="a",[960]="b",[990]="start",[1020]="start",
        [1050]="a",[1080]="a"}
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 then key="start" end
        if key and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=560 and frame%30==20 then
            local out=assert(io.open(root..frame..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
            local name=""
            for i=0,7 do name=name..string.format("%02X",read(0xF300+i)) end
            entry("edit",string.format("%02X %02X %02X %02X %s",read(0x3D85),read(0x3D87),
                read(0x3D88),read(0x3D89),name))
        end
        if frame==1100 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
