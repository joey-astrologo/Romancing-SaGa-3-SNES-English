-- Select an equipped Faerie Stone, then close inventory separately on
-- each of the four extended item records. Leave for the field.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local keys={[7860]="select",[7980]="a",[8070]="a",[8190]="down",[8250]="down",[8310]="down",
                [8370]="b",[8460]="b",[8550]="down",[8610]="down",[8670]="down"}
    local ids={3,4,5,240}
    local seeds={}
    for n,id in ipairs(ids) do
        local opening=8730+(n-1)*300
        seeds[opening-30]=id
        keys[opening]="a"
        keys[opening+180]="b"
    end
    keys[9930]="b"
    hook(0xC569E5,function()
        local dp=emu.getState()["cpu.d"]
        local page,row=read(0x3d84),read(dp+0xdb)
        entry("hide",string.format("%02X%04X %02X %02X %02X %02X",read(dp+0x77),word(dp+0x75),
              read(0x57b7),page,row,read(0x4f05+2*((8*page+row)%128))))
    end)
    hook(0xC569EB,function() entry("hidden",string.format("%02X",read(0x57b7))) end)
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
    emu.addEventCallback(function()
        frame=tick()
        local id=seeds[frame]
        if id then
            emu.write(0xf32a,id,emu.memType.snesWorkRam)
            emu.write(0xf32b,1,emu.memType.snesWorkRam)
            entry("item",id)
        end
        if frame>=8200 then
            entry("state",string.format("%04X %04X %04X %04X %04X %02X %02X %02X",
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),read(0x6ab),read(0x57ab),read(0x57b7)))
        end
        if frame==10200 then
            local file=assert(io.open(root.."return.png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
            entry("done",frame)
            emu.stop(0)
        end
    end,emu.eventType.endFrame)
end
