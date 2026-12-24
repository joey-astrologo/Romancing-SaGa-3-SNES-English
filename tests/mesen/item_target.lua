-- Reuse the assisted inventory route. This observer records the actual
-- target panel callers and WRAM before the game's DMA.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local switch=root:find("/switch/",1,true)
    local group=root:find("/group/",1,true)
    local function put(addr,value) emu.write(addr,value,emu.memType.snesWorkRam) end
    if switch then
        emu.addEventCallback(function()
            if frame>=9430 and frame<9434 then emu.setInput({down=true},0) end
        end,emu.eventType.inputPolled)
    end
    local function save(name,addr,n,space)
        local data={}
        for j=0,n-1 do data[j+1]=string.char(emu.read(addr+j,space)) end
        local f=assert(io.open(root..name,"wb"))
        f:write(table.concat(data)) f:close()
    end
    for _,pc in ipairs({0xC57691,0xC5777C,0xC57844,0xC5788E,0xC52E45,0xC52E70,0xC5D209,
                         0xC57694,0xC5777F,0xC57847,0xC57891,0xC52E6C,0xC5D669}) do
        hook(pc,function()
            local state=emu.getState()
            entry("panel",string.format("%06X %02X %02X %02X %04X %04X %04X %04X %04X",
                pc,read(0x606),read(0x6d7),read(0x6a4),word(0x610),word(0x62c),word(0x2b24),
                word(0x2b26),state["ppu.scanline"]))
            if frame>7800 and pc==0xC52E6C then
                save("english"..frame..".buf",0x2b28,3072,emu.memType.snesWorkRam)
            end
        end)
    end
    local function sample()
        frame=tick()
        if root:find("/restore/",1,true) and frame==7801 then
            emu.write(0xf32e,0xe8,emu.memType.snesWorkRam)
            emu.write(0xf018,1,emu.memType.snesWorkRam)
        end
        if (switch or group) and frame==7801 then
            for j=0,127 do put(0xf080+j,read(0xf000+j)) end
            put(0xf080,0)
            put(0xf082,0)
            put(0xf083,0x96)
            put(0xf096,231)
            put(0xf097,3)
            put(0xf098,7)
            put(0xf09c,10)
            put(0xf09d,100)
            put(0xf319,2)
            if group then put(0xf32e,0xe9) end
        end
        if (switch or group) and ((frame>=9088 and frame<=9100) or (frame>=9428 and frame<=9440)
           or (frame>=9120 and frame<=9900 and frame%30==0)) then
            save(frame..".stage",0x2000,3072,emu.memType.snesVideoRam)
        end
        if group and frame>=9485 and frame<=9676 then
            save(frame..".map",0x9080,640,emu.memType.snesVideoRam)
            save(frame..".live",0x2000,3072,emu.memType.snesVideoRam)
        end
        if frame==8100 or frame==9600 or frame==10110 then
            save(frame..".vram",0,65536,emu.memType.snesVideoRam)
        end
        return frame
    end
    local script=os.getenv("RS_BUSINESS"):gsub("item_target.lua$","item_help_use.lua")
    dofile(script)(root,hook,entry,read,word,fail,sample)
end
