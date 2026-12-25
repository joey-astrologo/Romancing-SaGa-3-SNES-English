-- Reuse the journal selection and input cases with an extra pass back to 1.
return function(root,hook,entry,read,word,fail,tick)
    local original=os.getenv
    local path=original("RS_BUSINESS"):gsub("basil_menu.lua","dogwood_journal.lua")
    os.getenv=function(key)
        if key=="RS_BUSINESS" then return path end
        return original(key)
    end
    local frame=0
    local back=root:find('/back/',1,true)
    local function dump(region,n)
        local data={}
        for i=1,n do data[i]=string.char(emu.read(i-1,region)) end
        return table.concat(data)
    end
    local function observe()
        frame=tick()
        if frame>=8340 and frame<=9840 then
            if frame%60==0 or frame>=8374 and frame<=8386 or
                frame>=8820 and frame<8842 or frame>=9480 and frame<9502 then
                local out=assert(io.open(root..frame..'.ppu','wb'))
                out:write(dump(emu.memType.snesVideoRam,65536),dump(emu.memType.snesSpriteRam,544),
                    dump(emu.memType.snesCgRam,512))
                out:close()
            end
        end
        return frame
    end
    local function sample(pc)
        local s=emu.getState()
        entry('map',string.format('%06X %04X %04X %04X %04X %04X %04X %04X %04X %d %d',
             pc,s['cpu.y'],word(0x610),word(0x668),word(0x2b24),word(0x2b26),word(0x3728),word(0x372a),word(0x3d83),
             s['ppu.scanline'],s['memoryManager.hClock']))
    end
    for _,addr in ipairs({0xc57ac5,0xc57ac8,0xc57c40,0xc57c45,0xc57b15,0xc57b2b,0xc57b2e}) do
        hook(addr,function()sample(addr)end)
    end
    local first,count=nil,0
    emu.addMemoryCallback(function(addr)
        local s=emu.getState()
        if count==0 then first=addr entry('readStart',string.format('%06X %02X%04X',addr,s['cpu.k'],s['cpu.pc']))end
        if addr~=first+count then entry('unexpectedRead',addr) end
        count=count+1
        if count==896 then
            entry('readEnd',string.format('%06X',addr))
            count=0
        end
    end,emu.callbackType.read,0x65e000,0x65efff,emu.cpuType.snes,emu.memType.snesMemory)
    dofile(path)(root,hook,entry,read,word,fail,observe)
    if back then
        emu.addEventCallback(function()
            if frame>=9120 and frame<9479 then
                emu.setInput({down=false,up=frame%18<4},0)
            end
        end,emu.eventType.inputPolled)
    end
    os.getenv=original
end
