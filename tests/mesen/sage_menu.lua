-- Use a real save, then open the existing Warehouse via the field dispatch.
return function(root,hook,entry,read,word,fail,tick)
    local f,entered=0,false
    local mode=root:match('/([^/]+)/[^/]+/$')
    local keys={[330]='a',[780]='select'}
    local routes={
        store={'a','a','a','b','b'},
        withdraw={'down','a','a','a','b','b'},
        cancel={'a','a','b','b','b'},
        many={'down','a','r','r','l','b','up','a','r','l','b','b'},
        shields={'down','a','a','b','b','b'},
        empty={'down','a','b'}
    }
    local route=assert(routes[mode],mode)
    for i,key in ipairs(route) do keys[840+105*i]=key end
    local back=840+105*#route
    local last=back+1170
    for i,k in ipairs({'select','down','down','down','a','b','b'})do
        keys[back+90+120*i]=k
    end
    local function put(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
    local function dump(name,data)
        local file=assert(io.open(root..name,'wb'))
        file:write(data)
        file:close()
    end
    local function bytes(n,bank,offset)
        local a={}
        for i=1,n do a[i]=string.char(emu.read((offset or 0)+i-1,bank or emu.memType.snesWorkRam)) end
        return table.concat(a)
    end
    hook(0xc53000,function()
        if f<700 then return end
        entry('entry',word(0x600))
        if entered then return end
        entered=true
        assert(read(0x600)==0)
        put(0x600,7) put(0x601,0)
        if mode=='empty' or mode=='many' or mode=='shields' then
            for i=0,254 do put(0xf36a+i,0) end
        end
        if mode=='many' then
            for i=0,17 do put(0xf36a+80+i,i+22) end
            for i=0,15 do put(0xf32a+2*i,i+1) put(0xf32b+2*i,i+22) end
        elseif mode=='shields' then
            put(0xf36a+80,99)
            put(0xf36a+95,1)
        end
        dump('start.bin',bytes(1280,nil,0xf000))
    end)
    local reads=0
    emu.addMemoryCallback(function(addr)
        entry('unexpected',string.format('%06X',addr))
    end,emu.callbackType.read,0x65f000,0x65f03f,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function(addr)
        local s=emu.getState()
        if reads==0 then entry('read',string.format('%06X %02X%04X',addr,s['cpu.k'],s['cpu.pc'])) end
        if addr~=0x65f600+reads or s['cpu.k']~=0x65 or s['cpu.pc']~=0xf00f then entry('unexpected',addr)end
        reads=reads+1
        if reads==1024 then entry('loaded',reads)end
    end,emu.callbackType.read,0x65f600,0x65f9ff,emu.cpuType.snes,emu.memType.snesMemory)
    for _,pc in ipairs({0xc5cba8,0xc59de8,0xc59e53,0xc59e73,0xc59ea6,0xc5a09e,0xc5a1ce,
                         0xc59edc,0xc5f959,0xc5f4a3,0xc5f4af}) do
        hook(pc,function()
            if f<780 or pc==0xc5f4af and read(0x3728)==255 then return end
            local s=emu.getState()
            local id=string.format('%06X %04X',pc,word(s['cpu.sp']+1))
            if pc==0xc5cba8 then
                id=id..string.format(' %04X %04X %04X %04X',s['cpu.x'],word(0x606),word(0x608),word(0x60e))
            elseif pc==0xc5f4a3 then
                id=id..string.format(' %04X %04X',word(0x2b24),word(0x2b26))
            elseif pc==0xc5f4af then
                id=id..string.format(' %04X %04X',word(0x3728),word(0x372a))
            end
            entry('call',id..' '..s['ppu.scanline']..' '..s['memoryManager.hClock'])
        end)
    end
    emu.addMemoryCallback(function(_,value)
        if f>=780 then
            local s=emu.getState()
            entry('beam',value..' '..s['ppu.scanline']..' '..s['memoryManager.hClock'])
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addEventCallback(function()
        local key=keys[f-f%15]
        if f>=120 and f<300 and f%30<4 then key='start' end
        if key and f%15<4 then emu.setInput({[key]=true},0)end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        f=tick()
        if f>=720 then
            entry('state',string.format('%04X %04X %04X %04X %04X %04X %04X %02X %02X %02X %02X %02X %02X',
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),word(0xf31a),
                word(0x600),read(0x3d84),read(0x3d8f),read(0x3d92),read(0x3d93),read(0x6db),read(0x57b7)))
        end
        local shot=f>=840 and keys[f-75] or f==last
        if shot or f>=824 and f<=834 then
            if shot then entry('shot',f)end
            dump(f..'.png',emu.takeScreenshot())
            dump(f..'.vram',bytes(65536,emu.memType.snesVideoRam))
            dump(f..'.video',bytes(544,emu.memType.snesSpriteRam)..bytes(512,emu.memType.snesCgRam))
            dump(f..'.party',bytes(1280,nil,0xf000))
        end
        if root:find('/phase/',1,true) and f>=840 and f<back then
            for delta=-6,6 do
                if keys[f-75-delta] and delta~=0 then
                    dump(f..'.png',emu.takeScreenshot())
                    dump(f..'.vram',bytes(65536,emu.memType.snesVideoRam))
                    dump(f..'.video',bytes(544,emu.memType.snesSpriteRam)..bytes(512,emu.memType.snesCgRam))
                end
            end
        end
        if f>back then
            for delta=-4,4 do
                if keys[f-75-delta]and delta~=0 then
                    dump(f..'.png',emu.takeScreenshot())
                    if root:find('/phase/',1,true) then
                        dump(f..'.vram',bytes(65536,emu.memType.snesVideoRam))
                        dump(f..'.video',bytes(544,emu.memType.snesSpriteRam)..bytes(512,emu.memType.snesCgRam))
                    end
                end
            end
        end
        if f==last then entry('done',last)emu.stop(0)end
    end,emu.eventType.endFrame)
end
