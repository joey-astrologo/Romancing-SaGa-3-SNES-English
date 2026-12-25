-- Open a single shop from a controller save. Navigate Buy, Sell and return to Inventory.
return function(root,hook,entry,read,word,fail,tick)
    local frame,entered=0,false
    local keys={[330]='a',[780]='select',[960]='a',[2040]='b',[2160]='down',[2280]='a',
                [3030]='b',[3150]='b',[3300]='select',[3390]='down',[3480]='down',[3570]='down',
                [3660]='a',[3900]='b',[4020]='b'}
    for i=1,9 do keys[960+i*105]='down' end
    for i=1,6 do keys[2280+i*105]='down' end

    local sale=root:match('/sale/') ~= nil
    local shields=root:match('/shields/') ~= nil
    if sale then
        keys={[330]='a',[780]='select',[960]='a',[1110]='a',[1260]='up',[1410]='b',
              [1560]='a',[1710]='a',[1860]='b',[2010]='down',[2160]='a',
              [2310]='down',[2460]='down',[2610]='a',[2760]='a',[2910]='b',[3060]='b',
              [3300]='select',[3390]='down',[3480]='down',[3570]='down',[3660]='a'}
    end
    keys[3780]='down' keys[3900]='down' keys[4020]='b' keys[4140]='b'
    local function set(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
    hook(0xc53000,function()
        if frame<700 then return end
        entry('menu',word(0x600))
        if entered then return end
        entered=true
        set(0x600,8) set(0x601,2)
        local items=shields and {80,86,87,88,94,95,96,64} or {0,17,106,147,167,172,194,64}
        for i,id in ipairs(items) do
            set(0xf328+2*i,id) set(0xf329+2*i,2+i)
        end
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
    for _,pc in ipairs({0xc56bc0,0xc56bc3,0xc56ebf,0xc56ec2,0xc56ee1,0xc56ee4,
                         0xc56d29,0xc56d2c,0xc56d94,0xc56d97,0xc56aa6,0xc5a644,0xc5a6a4,0xc5a6c3}) do
        hook(pc,function()
            if frame<780 then return end
            local s=emu.getState()
            local d=s['cpu.d']
            entry('draw',string.format('%06X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %d %d',
                pc,s['cpu.a'],s['cpu.x'],s['cpu.y'],word(d),word(d+6),word(d+8),word(d+10),word(d+14),
                word(d+16),word(0x2b24),word(0x2b26),word(0x3728),word(0x372a),word(s['cpu.sp']+1),
                word(s['cpu.sp']+3),s['ppu.scanline'],s['memoryManager.hClock']))
        end)
    end
    hook(0xc5f4af,function()
        if frame>=780 and read(0x3728)~=0xff then
            entry('upload',string.format('%04X %04X',word(0x3728),word(0x372a)))
        end
    end)
    emu.addMemoryCallback(function(a)
        if a>=0x5ae000 and a<0x5af000 then fail('Unexpected ROM data read') end
    end,emu.callbackType.read,0x5ae000,0x5aefff,emu.cpuType.snes,emu.memType.snesMemory)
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
        if key and frame%15<4 then emu.setInput({[key]=true},0)end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=720 then
            entry('state',string.format('%04X %04X %04X %04X %04X %04X %04X %02X %02X %02X',word(0xf30b),
                word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),word(0xf31a),word(0x600),
                read(0x3d84),read(0x6db),read(0x57b7)))
        end
        if keys[frame-75] or frame==4380 then
            save('.png',emu.takeScreenshot())
            save('.vram',bytes(0,65536,emu.memType.snesVideoRam))
            save('.video',bytes(0,544,emu.memType.snesSpriteRam)..bytes(0,512,emu.memType.snesCgRam))
            save('.party',bytes(0xf000,1280))
        end
        if frame==4380 then entry('done',frame)emu.stop(0)end
    end,emu.eventType.endFrame)
end
