-- Enter the spell vendor through the original menu dispatcher. No controller
-- overrides between the dispatch and the field return other than keys below.
return function(root,hook,entry,read,word,fail,tick)
    local f=0
    local mode=root:match('/([^/]+)/[^/]+/$')
    local keys={[330]='a',[780]='select'}
    -- Location index, existing school or -1, then controller inputs.
    local routes={
        buy={0,-1,'a','a','b'},
        forget={0,-1,'a','a','down','a','a','b'},
        poor={3,-1,'a','up','a','b','b'},
        status={8,-1,'x','b','r','l','a','b','b'},
        list={0,-1,'a','b','down','a','b','down','a','b','down','a','b','down','a','b','down','a','b','b'},
        decline={4,0,'a','a','right','a','b'},
        change={0,1,'a','a','a','b'},
        byakko={3,2,'a','a','b','b'},
        genbu={9,3,'a','a','b','b'},
        solar={5,4,'a','a','b','b'},
        lunar={1,5,'a','a','b','b'},
    }
    local route=assert(routes[mode],mode)
    for i=3,#route do keys[960+120*(i-3)]=route[i] end
    local back=960+120*(#route-3)
    keys[back+240]='select'
    keys[back+480]='b'
    local last=back+720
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
    local entered=false
    hook(0xc53000,function()
        if f<700 then return end
        entry('entry',word(0x600))
        if entered then return end
        entered=true
        assert(read(0x600)==0)
        put(0x600,6) put(0x601,route[1])
        local i=route[2]
        if i>=0 then
            put(0xf03f,0xab+7*i)
            put(0xf02a+i,1)
        end
        dump('start.bin',bytes(1280,nil,0xf000))
    end)
    if mode=='list' then
        hook(0xc551e9,function()
            -- Availability bits, one of each school in a single stress case.
            put(0x61a,0xfa)
            entry('stock','FA')
        end)
    end
    local count=0
    emu.addMemoryCallback(function(addr)
        if addr>=0x658280 and addr<=0x658287 then
            entry('selector',string.format('%06X',addr))
        elseif addr>=0x658300 and addr<=0x659140 then
            count=count+1
        else entry('unexpected',string.format('%06X',addr)) end
    end,emu.callbackType.read,0x658200,0x659140,emu.cpuType.snes,emu.memType.snesMemory)
    for _,pc in ipairs({0xc5497d,0xc54b0b,0xc54b2c,0xc54e82,0xc54e8a,0xc54f1e,0xc55023,
                         0xc55094,0xc551c4,0xc54cd0,0xc5cba8,0xc54aaf,0xc5f4a3,0xc5f4af})do
        hook(pc,function()
            if f<780 or pc==0xc5f4af and read(0x3728)==255 or pc==0xc5f4a3 and read(0x2b24)==255 then return end
            local s=emu.getState()
            local id=string.format('%06X %04X',pc,word(s['cpu.sp']+1))
            if pc==0xc5f4a3 then
                id=id..string.format(' %04X %04X',word(0x2b24),word(0x2b26))
            elseif pc==0xc5f4af then
                id=id..string.format(' %04X %04X',word(0x3728),word(0x372a))
            elseif pc==0xc5cba8 then
                id=id..string.format(' %04X %02X %02X',word(0x60e),read(0x606),read(0x608))
            elseif pc==0xc54e82 then
                id=id..string.format(' %02X %02X',read(0x649),read(0x3d8c))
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
            entry('state',string.format('%04X %04X %04X %04X %04X %04X %04X %02X %02X %02X %02X %02X %02X %02X',
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),word(0xf31a),
                word(0x600),read(0x3d84),read(0x3d8b),read(0x3d8c),read(0x3d8e),read(0x6db),read(0x57b7),read(0xf03f)))
        end
        local shot=f>=840 and keys[f-75] or f==last or f==back+135 or f==back+615
        if shot or f>=829 and f<=836 then
            if shot then entry('shot',f)end
            dump(f..'.png',emu.takeScreenshot())
            dump(f..'.vram',bytes(65536,emu.memType.snesVideoRam))
            dump(f..'.video',bytes(544,emu.memType.snesSpriteRam)..bytes(512,emu.memType.snesCgRam))
            dump(f..'.party',bytes(1280,nil,0xf000))
        end
        if f>=840 then
            for d=-4,4 do
                if d~=0 and (keys[f-75-d] or f-d==back+135 or f-d==back+615) then dump(f..'.png',emu.takeScreenshot())end
            end
        end
        if f==last then entry('reads',count)entry('done',last)emu.stop(0)end
    end,emu.eventType.endFrame)
end
