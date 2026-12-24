-- One assisted shop visit. Use ordinary inputs to switch selling pages,
-- cancel an offer, return to Buy, exit and re-open the real field menu.
return function(root,hook,entry,read,word,fail,tick)
    local frame,opened=0,false
    local keys={[7860]="select",[7980]="down",[8100]="a",[8220]="right",
        [8340]="right",[8460]="a",[8580]="b",[8700]="left",[8820]="left",
        [8940]="b",[9060]="up",[9180]="a",[9300]="b",[9420]="b",
        [9660]="down",[9780]="select",[9960]="b"}
    local bag=os.getenv("RS_CREATION")=="3"
    if bag then
        keys[9960]="down"
        keys[10020],keys[10080],keys[10140]="down","down","a"
        keys[10260],keys[10380],keys[10500]="right","right","b"
        keys[10620]="b"
    end
    hook(0xC53000,function()
        if frame<7800 then return end
        entry("visit",word(0x600))
        if opened then return end
        opened=true
        local function set(a,n) emu.write(a,n,emu.memType.snesWorkRam) end
        set(0x600,8)
        set(0x601,2)
        local ids={86,17,106,147,167,172,194,64,9,20,48,49,50,96,176,184,0,1,3}
        for i,n in ipairs(ids) do
            set(0xf328+2*i,n)
            set(0xf329+2*i,20+i)
        end
    end)
    hook(0xC5F4F7,function()
        if frame>=7904 then entry("line",emu.getState()["ppu.scanline"]) end
    end)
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
        if frame>=7860 then
            entry("state",string.format("%04X %04X %04X %04X %04X %04X %02X %02X %02X",
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),word(0xf31a),
                read(0x3d84),read(0x6db),read(0x57b7)))
        end
        if frame>=7950 and frame%120==30 then
            local f=assert(io.open(root..frame..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
            local data={}
            for pos=0xf000,0xf4ff do data[#data+1]=string.char(read(pos)) end
            f=assert(io.open(root..frame..".bin","wb"))
            f:write(table.concat(data))
            f:close()
        end
        if frame==(bag and 10800 or 10200) then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
