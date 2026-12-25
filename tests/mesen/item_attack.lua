-- Reuse the tested inputs and fixtures. Observe the text call sites separately.
return function(root,hook,entry,read,word,fail,tick)
    local path=os.getenv("RS_BUSINESS"):gsub("item_attack.lua$","item_help_use.lua")
    local frame=0
    local item=tonumber(os.getenv("RS_CREATION"))
    local actionAt,commandAt=-500,-500
    local function record(key,value)
        -- Exercise one attack item using the same battle start.
        if key=="battle" then
            for _,addr in ipairs({0xf047,0xf048}) do
                emu.write(addr,item,emu.memType.snesWorkRam)
                entry("extra",string.format("%04X %02X",addr,read(addr)))
            end
        end
        entry(key,value)
    end
    dofile(path)(root,hook,record,read,word,fail,function()
        frame=tick()
        if frame>=8099 and frame<=10147 then
            entry("target",string.format("%02X %02X %02X %04X %04X %04X %04X %04X",
                read(0x1545),read(0x1542),read(0x1543),word(0x2014),word(0x2094),
                word(0x2114),word(0x2194),word(0x2214)))
        end
        local t=frame-actionAt
        if t==15 or t==20 then
            local out=assert(io.open(root.."action"..frame..".png","wb"))
            out:write(emu.takeScreenshot()) out:close()
        end
        if frame-commandAt<=12 or t<=12 then
            local v=assert(io.open(root..frame..".vram","wb"))
            local block={}
            for i=0,65535 do block[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
            v:write(table.concat(block)) v:close()
        end
        return frame
    end)
    local f=assert(io.open(root.."draw.tsv","w"))
    local g=assert(io.open(root.."clocks.tsv","w"))
    local function observe(addr)
        if frame<8098 then return end
        local state=emu.getState()
        g:write(string.format("%d %06X %d\n",frame,addr,state.masterClock))
        g:flush()
        local src=read(0x9ac)*65536+word(0x9aa)
        if src==0xfd0280+item*8 then
            if addr==0xc2cc78 then actionAt=frame end
            if addr==0xc2384b then commandAt=frame end
        end
        f:write(string.format("%d %06X %06X %04X %04X %02X %02X %04X %04X %04X\n",
              frame,addr,src,word(0x97e),word(0x980),read(0x92a),read(0x94b),word(0x99e),
              state["cpu.a"]%65536,state["cpu.x"]%65536))
        f:flush()
        if addr==0xc23817 or addr==0xc2380f or addr==0xc2cc78 or addr==0xc2cc7c then
            local bytes={}
            local first=addr>=0xc2cc78 and 0x8400 or 0x8a00
            for a=first,first+1023 do bytes[#bytes+1]=string.char(read(a)) end
            local out=assert(io.open(root..string.format("%d-%06x-%06x.bin",frame,src,addr),"wb"))
            out:write(table.concat(bytes)) out:close()
        end
    end
    for _,pc in ipairs({0xc2cc41,0xc2cc45,0xc2380f,0xc23813,0xc23817,0xc2384b,0xc2384f,0xc2cbff,0xc2cc1a,0xc2cc78,
      0xc2cc7c,0xfeaada,0xfeb585}) do hook(pc,observe) end
    -- The upper target reader moved this entry to ED:6070. Compare the
    -- same incoming registers and retain the actual address independently.
    local mem=emu.memType.snesMemory
    if emu.read(0xea4b50,mem)==0x22 and emu.read(0xea4b51,mem)==0x70
      and emu.read(0xea4b52,mem)==0x60 and emu.read(0xea4b53,mem)==0xed then
        local raw=assert(io.open(root.."target-entry.log","w"))
        hook(0xed6070,function(pc)
            if frame>=8098 then
                raw:write(string.format("%d %06X %d\n",frame,pc,emu.getState().masterClock))
                raw:flush()
            end
            observe(0xfeaada)
        end)
    end
    -- Cypress duplicates the action prefix only on the item-use branch.
    -- Log the equivalent original PC to allow byte-for-byte draw comparisons.
    if emu.read(0xc2cbc7,emu.memType.snesMemory)==0x5c then
        for _,site in ipairs({0xc2cc41,0xc2cc45,0xc2cc78}) do
            local original=site
            hook(0x5e6003+site-0xc2cc41,function() observe(original) end)
        end
    end
end
