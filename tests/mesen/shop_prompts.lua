-- Katarina's Select opens C5:3000. Supply the shop dispatcher arguments once.
return function(root,hook,entry,read,word,fail,tick,bulk)
    local frame = 0
    local mode = assert(os.getenv("RS_MODE"))
    local keys = {[7860]="select",[7980]="a",[8160]="a"}
    local shots = {[7950]="shop",[8100]="list"}
    local finish = 8250
    if mode=="sell" then
        keys[8160], keys[8340], keys[8520] = "down", "b", "down"
        keys[8700], keys[8880], keys[9060] = "a", "a", "a"
        shots[8640], shots[8820], shots[9000], shots[9180] = "sell", "bag", "offer", "sold"
        finish = 9180
        if bulk then
            shots[9180],shots[9000],shots[8895]=nil,nil,"qty01"
            for i=0,29 do
                shots[8919+i*12]=string.format("qty%02d",i+2)
            end
            keys[9060]=nil
            keys[9300],shots[9420],finish="a","sold",9420
        end
    elseif mode=="buy" then
        keys[8340], keys[8520] = "up", "b"
        keys[8700], keys[8880] = "a", "a"
        shots[8250], shots[8430], shots[8610], shots[8790], shots[8970] =
            "quote", "two", "cancel", "repeat", "bought"
        finish = 8970
    else
        assert(mode=="poor")
        shots[8250]="refused"
    end
    local opened = false
    hook(0xC53000,function()
        if frame<7800 then return end
        assert(not opened)
        opened = true
        entry("menu",string.format("%02X %02X",read(0x600),read(0x601)))
        emu.write(0x600,8,emu.memType.snesWorkRam)
        emu.write(0x601,2,emu.memType.snesWorkRam)
        if mode=="buy" then
            emu.write(0xF31A,0x88,emu.memType.snesWorkRam)
            emu.write(0xF31B,0x13,emu.memType.snesWorkRam)
        end
        for i,id in ipairs({86,17,106,147,167,172,194,64}) do
            local pos = 0xF32A+(i-1)*2
            emu.write(pos,id,emu.memType.snesWorkRam)
            emu.write(pos+1,bulk and i==1 and 99 or i+1,emu.memType.snesWorkRam)
        end
    end)
    hook(0xC5D748,function()
        if frame<7800 then return end
        local s = emu.getState()
        entry("item",string.format("%04X %02X %04X",word(s["cpu.sp"]+1)-2,read(s["cpu.d"]+6),word(s["cpu.d"]+10)))
    end)
    emu.addEventCallback(function()
        local key = keys[frame-frame%30]
        if bulk and frame>=8910 and frame<9300 then
            if (frame-8910)%12<3 and frame<9270 then emu.setInput({up=true},0) end
            return
        end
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
        if shots[frame] then
            local png = assert(io.open(root..shots[frame]..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
            local bag = {}
            for p=0xF32A,0xF33B do table.insert(bag,string.format("%02X",read(p))) end
            entry("screen",string.format("%s %d %s",shots[frame],word(0xF31A),table.concat(bag)))
        end
        if frame==finish+10 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
