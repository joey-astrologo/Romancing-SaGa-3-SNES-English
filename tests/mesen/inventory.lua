-- Reuse opening.lua's cold-start fixture. Enter Katarina's menus by controller.
return function(root,hook,entry,read,word,fail,tick)
    local frame = 0
    local keys = {[7860]="select",[7980]="a",[8070]="a",[8160]="a",[8280]="b",[8370]="b",
                  [8460]="b",[8550]="down",[8610]="down",[8670]="down",[8730]="a"}
    local shots = {[8160]="equipped",[8250]="replacement",[8820]="inventory"}
    local sweep = os.getenv("RS_INVENTORY_SWEEP")=="1"
    local finish = 8830
    if sweep then
        -- Close and reopen the inventory with 32 different sets of test stacks.
        for page=0,31 do
            local close = 8850+210*page
            keys[close] = "b"
            keys[close+90] = "a"
            shots[close+180] = string.format("page%02d",page)
            finish = close+190
        end
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    -- Both halves of each shared 8 x 16 strip pass through the original copier.
    hook(0xC5DF0E,function()
        if frame<7800 then return end
        local cpu = emu.getState()
        local dp = cpu["cpu.d"]
        local bank = read(dp+0x7A)
        if bank~=0xC4 and bank~=0xC5 then return end
        local src = read(dp+0x77)*65536+word(dp+0x75)
        local tile = bank*65536+word(dp+0x78)+cpu["cpu.y"]
        entry("bold",string.format("%06X %06X %04X",src,tile,cpu["cpu.x"]))
    end)
    for _,address in ipairs({0xC5D768,0xC5DE62}) do
        hook(address,function()
            if frame<7800 then return end
            local cpu = emu.getState()
            local dp = cpu["cpu.d"]
            local src = read(dp+0x77)*65536+word(dp+0x75)
            if src<0xFD0280 or src>=0xFD0A80 then return end
            if address==0xC5D768 then
                entry("name",string.format("%06X %02X %04X",src,read(dp+6),word(dp+10)))
            else
                entry("cell",string.format("%06X %04X %04X %04X",src,cpu["cpu.y"],cpu["cpu.a"],word(dp+6)))
            end
        end)
    end
    emu.addEventCallback(function()
        local key = keys[frame-frame%30]
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame%30>=4 then key=nil end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame = tick()
        if frame==7800 then
            -- Eight test stacks. No changes to the equipped items or name data.
            for i,id in ipairs({13,86,17,106,0,21,14,123}) do
                local pos = 0xF32A+(i-1)*2
                emu.write(pos,id,emu.memType.snesWorkRam)
                emu.write(pos+1,i==1 and 99 or i,emu.memType.snesWorkRam)
                entry("stack",string.format("%02X %d",read(pos),read(pos+1)))
            end
        end
        if sweep and frame>=8910 and (frame-8910)%210==0 then
            local page = (frame-8910)//210
            for row=0,7 do
                local pos = 0xF32A+row*2
                local id = (page*8+row)%255  -- FF signals an empty item slot
                emu.write(pos,id,emu.memType.snesWorkRam)
                emu.write(pos+1,row==0 and 99 or row+1,emu.memType.snesWorkRam)
                entry("stack",string.format("%02X %d",read(pos),read(pos+1)))
            end
        end
        if shots[frame] then
            local png = assert(io.open(root..shots[frame]..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
            entry("screen",shots[frame])
        end
        if frame==finish then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
