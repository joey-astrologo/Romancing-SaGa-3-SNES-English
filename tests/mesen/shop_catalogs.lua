-- Each cartridge takes its own private pre-menu state on a cold opening.
return function(root,hook,entry,read,word,fail,tick)
    local frame,shop,state=0,0,nil
    hook(0xff07,function()
        if frame==7800 and not state then
            state=emu.createSavestate()
            assert(#state>0)
        end
    end)
    hook(0xC53000,function()
        if frame<7800 then return end
        local function set(pos,n) emu.write(pos,n,emu.memType.snesWorkRam) end
        set(0x600,8)
        set(0x601,shop)
        if shop>=32 then
            for pos=0xf4dc,0xf4eb do set(pos,255) end
        end
        entry("shop",shop)
    end)
    hook(0xC5F4F7,function()
        if frame>=7904 then
            entry("line",emu.getState()["ppu.scanline"])
            if frame==8100 then
                if shop==39 then entry("done",40) emu.stop(0) return end
                shop=shop+1
                frame=7800
                emu.loadSavestate(state)
            end
        end
    end)
    emu.addEventCallback(function()
        local key
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame>=7860 and frame<7864 then key="select"
        elseif frame>=7980 and frame<7984 then key="a" end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=frame+1
        if frame==8095 then
            local ids={}
            for i=0,9 do ids[#ids+1]=string.format("%02x",read(0x4f75+i)) end
            entry("list",table.concat(ids))
            local f=assert(io.open(root..shop..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
        end
    end,emu.eventType.endFrame)
end
