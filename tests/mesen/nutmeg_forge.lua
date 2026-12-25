-- Catalyst for the original store path. Only the first dispatcher call is supplied.
return function(root,hook,entry,read,word,fail,tick)
    local frame,entered=0,false
    local empty=root:match('/empty/') ~= nil
    local keys={[330]='a',[780]='select',[960]='a',[1110]='b',[1260]='a',
                [1410]='a',[1560]='b',[1710]='a',[1860]='a',[2010]='b',[2160]='b'}
    if empty then
        keys={[330]='a',[780]='select',[960]='a',[1110]='b',[1260]='a',[1410]='b',[1560]='b'}
    end
    local finish=empty and 1785 or 2385
    local function set(a,v)emu.write(a,v,emu.memType.snesWorkRam) end
    hook(0xc53000,function()
        if frame<700 then return end
        if entered then fail('Dispatch repeated') return end
        entered=true
        entry('menu',word(0x600))
        set(0x600,8) set(0x601,32)
        set(0xf4dc,empty and 0 or 16) set(0xf4dd,0)
        set(0xf32a,11) set(0xf32b,3)
        set(0xf31a,0x88) set(0xf31b,0x13)
    end)
    local function bytes(a,n,space)
        local data={}
        for i=0,n-1 do data[#data+1]=string.char(emu.read(a+i,space or emu.memType.snesWorkRam)) end
        return table.concat(data)
    end
    local function save(ext,data)
        local f=assert(io.open(root..frame..ext,'wb'))
        f:write(data) f:close()
    end
    for _,pc in ipairs({0xc5a6c0,0xc5a893,0xc5a8af,0xc5a8b6,0xc5b214,0xc5b221,0xc5aa14,0xc5a945})do
        hook(pc,function() entry('call',string.format('%06X %04X %04X %04X',pc,word(0x675),word(0x606),word(0x60a)))end)
    end
    hook(0xc5f46b,function()
        if frame>=780 and (read(0x2b24)~=255 or read(0x3728)~=255) then
            entry('queue',string.format('%04X %04X %04X %04X',
                 word(0x2b24),word(0x2b26),word(0x3728),word(0x372a)))
        end
    end)
    hook(0xc5f4f7,function()
        if frame>=780 then entry('end',emu.getState()['ppu.scanline'])end
    end)
    emu.addMemoryCallback(function(_,v)
        if frame>=780 then
            local s=emu.getState()
            entry('beam',string.format('%d %d %d',v,s['ppu.scanline'],s['memoryManager.hClock']))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addEventCallback(function()
        local key=keys[frame-frame%15]
        if frame>=120 and frame<300 and frame%30<4 then key='start' end
        if key and frame%15<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=720 then
            entry('state',string.format('%04X %04X %04X %04X %04X %04X %04X %04X %04X %04X',word(0xf30b),
                word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),word(0xf31a),word(0x600),
                word(0xf32a),word(0xf330),word(0x4f75)))
        end
        if frame>=958 and frame<=968 then
            save('.initial',bytes(0,65536,emu.memType.snesVideoRam))
            save('.oam',bytes(0,544,emu.memType.snesSpriteRam)..bytes(0,512,emu.memType.snesCgRam))
        end
        if keys[frame-75] or frame==finish then
            save('.png',emu.takeScreenshot())
            save('.vram',bytes(0,65536,emu.memType.snesVideoRam))
            save('.video',bytes(0,544,emu.memType.snesSpriteRam)..bytes(0,512,emu.memType.snesCgRam))
            save('.party',bytes(0xf000,1536))
        end
        if frame==finish then entry('done',frame)emu.stop(0)end
    end,emu.eventType.endFrame)
end
