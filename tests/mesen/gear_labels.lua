-- Start Katarina's opening with untouched RAM. Open equipment and remove
-- the Silk Shirt through the original inventory picker.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function bytes(addr,n)
        local data={}
        for i=0,n-1 do data[#data+1]=string.char(read(addr+i)) end
        return table.concat(data)
    end
    local function save(file,data)
        local out=assert(io.open(root..file,"wb"))
        out:write(data)
        out:close()
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    hook(0xC5DC62,function()
        local s=emu.getState()
        local dp=s["cpu.d"]
        entry("record",string.format("%04X %04X %04X %04X",s["cpu.a"],word(dp+0x44),word(dp+0x3C),word(dp+0x75)))
    end)
    for _,pc in ipairs({0xC53411,0xC53421,0xC55939,0xC5593C}) do
        hook(pc,function()
            local s=emu.getState()
            local dp=s["cpu.d"]
            entry("draw",string.format("%06X %02X%04X %04X %04X",pc,read(dp+0x77),word(dp+0x75),word(dp+6),word(dp+10)))
            if pc==0xC53421 then save("groups.bin",bytes(0x2B28,38*64)) end
            if pc==0xC5593C then save("stats.bin",bytes(0x2B28,24*64)) end
        end)
    end
    local keys={[7860]="select",[7980]="a",[8070]="a",[8190]="down",[8250]="down",
                [8310]="down",[8370]="down",[8490]="a",[8580]="up",[8670]="a"}
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame%30>=4 then key=nil end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    local shots={[7960]="party",[8050]="profile",[8160]="equipped",[8220]="second",[8400]="armor",
                 [8550]="picker",[8640]="remove",[8760]="after"}
    emu.addEventCallback(function()
        frame=tick()
        local shot=shots[frame]
        if shot then
            entry("screen",shot)
            save(shot..".png",emu.takeScreenshot())
            save(shot..".bin",bytes(0xF000,128)..bytes(0xF300,128))
        end
        if frame==8770 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
