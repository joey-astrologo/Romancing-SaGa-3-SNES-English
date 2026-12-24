-- Boot normally to Katarina's room, then open the party and equipment menus.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local saved=false
    local function bytes(addr,n)
        local value=""
        for i=0,n-1 do value=value..string.format("%02X",read(addr+i)) end
        return value
    end
    if not os.getenv("RS_PARTY_STATE") then
        hook(0x00FF07,function()
            if frame==7800 and not saved then
                saved=true
                local out=assert(io.open(root.."field.mss","wb"))
                out:write(emu.createSavestate())
                out:close()
            end
        end)
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    for _,pc in ipairs({0xC5DA27,0xC5DABA,0xC5DA2A,0xC5DABD}) do
        hook(pc,function()
            local cpu=emu.getState()
            local dp=cpu["cpu.d"]
            local x=cpu["cpu.x"]
            local ptr=read(dp+0x77)*65536+word(dp+0x75)
            entry("header",string.format("%06X %04X %02X %06X %04X %04X %04X %02X",pc,x,read(0xF000+x),ptr,
                  word(dp+0x06),word(dp+0x0A),cpu["cpu.y"],cpu["cpu.ps"]))
            if pc==0xC5DA2A or pc==0xC5DABD then
                entry("tiles",bytes(0x2b28+word(dp+0x0a),512))
            end
        end)
    end
    local keys={[7860]="select",[7980]="a",[8070]="a",[8160]="a",[8280]="b",[8370]="b",[8460]="b"}
    if os.getenv("RS_PARTY_MEMBER") then keys[8010]="down" end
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
    local shots={[7800]="field",[7960]="party",[8050]="selected",[8150]="equipment",[8250]="replacement",[8550]="back"}
    emu.addEventCallback(function()
        frame=tick()
        local shot=shots[frame]
        if shot then
            entry("screen",string.format("%s %02X %02X %s",shot,read(0xF000),read(0xF319),bytes(0xF300,8)))
            local png=assert(io.open(root..shot..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
        end
        if frame==8560 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
