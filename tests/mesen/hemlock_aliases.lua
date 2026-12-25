return function(root,hook,entry,read,word,fail,tick,override)
    local frame=0
    local function bytes(n,size,space)
        local out={}
        for j=0,size-1 do out[#out+1]=string.char(emu.read(n+j,space or emu.memType.snesWorkRam)) end
        return table.concat(out)
    end
    local function save(name,data)
        local f=assert(io.open(root..name,'wb'))
        f:write(data) f:close()
    end
    local function note(pc)
        local state=emu.getState()
        local id=word(0x675)+65536*read(0x677)
        if pc==0xc5de2d and (id<0xfd1480 or id>0xfd15ff) then return end
        entry("draw",string.format("%06X %04X %06X %04X %04X %04X %04X %04X %02X %02X %d %d",
            pc,word(state['cpu.sp']+1),id,word(0x606),word(0x60a),word(0x622),state['cpu.x'],state['cpu.y'],
            read(0x6d6),read(0x6d7),state['ppu.scanline'],state['memoryManager.hClock']))
        if pc==0xc5da2a or pc==0xc5dabd then
            save(string.format('%d-%06x-%06x.bin',frame,pc,id),bytes(0x2b28+word(0x60a),512))
        end
    end
    for _,pc in ipairs({0xc5da27,0xc5daba,0xc5da2a,0xc5dabd,0xc52a89,0xc5de2d}) do
        hook(pc,function() note(pc) end)
    end
    local first=0
    emu.addMemoryCallback(function(addr,value)
        if frame>=680 then
            local s=emu.getState()
            if s['cpu.pc']~=first then
                entry('read',string.format('%06X %04X',addr,s['cpu.pc']))
                first=s['cpu.pc']
            end
        end
    end,emu.callbackType.read,0xfd1580,0xfd15cf,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function(_,v)
        if frame>=780 then
            local s=emu.getState()
            entry('beam',string.format('%d %d %d',v,s['ppu.scanline'],s["memoryManager.hClock"]))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    local keys={[330]='a',[780]='select',[990]='a',[1050]='down',[1110]='a',
        [1230]='b',[1320]='b',[1410]='down',[1500]='a',[1650]='a',
        [1770]='b',[1860]='b',[1950]='down',[2040]='a',[2190]='a',
        [2310]='b',[2400]='b',[2490]='down',[2580]='down',[2670]='down',[2760]='a',
        [2850]='down',[2940]='a',[3060]='b',[3150]='b',[3240]='b'}
    keys=override or keys
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 then key="start" end
        if key and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame==700 and (root:find('/low/',1,true) or root:find('/high/',1,true)) then
            assert(read(0xf080)==37 and read(0xf319)==2)
            emu.write(0xf080,root:find('/low/',1,true) and 32 or 41,emu.memType.snesWorkRam)
        end
        if frame>=680 then
            entry("state",string.format("%04X %04X %04X %04X %04X %02X %02X %02X %02X %02X %02X",
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),
                read(0x6d6),read(0x6d7),read(0x3d41),read(0x3d7f),read(0xf319),read(0xf080)))
        end
        if frame==300 or frame>=720 and frame%60==0 then
            save(frame..'.png',emu.takeScreenshot())
            save(frame..'.party',bytes(0xf000,1280))
            save(frame..'.vram',bytes(0,65536,emu.memType.snesVideoRam))
        end
        if frame>=840 and frame%60~=0 and (frame%60<=3 or frame%60>=57) then
            save(frame..'.png',emu.takeScreenshot())
        end
        if frame==3360 then
            save('final.srm',bytes(0x306000,8192,emu.memType.snesMemory))
            entry('done',frame) emu.stop(0)
        end
    end,emu.eventType.endFrame)
end
