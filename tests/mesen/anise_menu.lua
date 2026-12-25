-- Keep the same launch, menu path and evidence format as the dessert-name study.
local original=dofile((assert(os.getenv('RS_BUSINESS')):gsub('anise_menu.lua$','hemlock_aliases.lua')))
local function sweep(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function save(name,pos,n,mem)
        local file=assert(io.open(root..name,'wb'))
        if pos then
            local bytes={}
            for i=0,n-1 do bytes[#bytes+1]=string.char(emu.read(pos+i,mem or emu.memType.snesWorkRam)) end
            file:write(table.concat(bytes))
        else
            file:write(emu.takeScreenshot())
        end
        file:close()
    end
    local first,last,step=780,780+34*210,210
    local current=-1
    local count=0
    emu.addMemoryCallback(function(addr)
        local s=emu.getState()
        assert(s['cpu.k']==0x4b and s['cpu.pc']==0x8044)
        assert(addr==0x4b8200+512*(current-8)+count%512)
        count=count+1
        if count%512==0 then entry('mask',current) end
    end,emu.callbackType.read,0x4b8000,0x4bb3ff,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function(_,v)
        if frame>=first then
            local s=emu.getState()
            entry('beam',string.format('%d %d %d',v,s['ppu.scanline'],s['memoryManager.hClock']))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    hook(0xc5da2a,function()
        if frame>=first and word(0x60a)==512 then
            entry('name',string.format('%d %06X',current,word(0x675)+65536*read(0x677)))
            save(current..'.bin',0x2d28,512)
        end
    end)
    emu.addEventCallback(function()
        local rel=(frame-first)%step
        local key
        if frame>=120 and frame<300 then key='start'
        elseif frame>=330 and frame<334 then key='a'
        elseif frame>=first and rel<4 then key='select'
        elseif frame>=first and rel>=120 and rel<124 then key='b' end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        local rel=(frame-first)%step
        if frame>=first and frame<=last and rel==0 then
            assert(read(0xf319)==2 and read(0xf081)==18)
            current=7+(frame-first)//step
            emu.write(0xf080,current,emu.memType.snesWorkRam)
        end
        if frame>=first then
            entry('state',string.format('%04X %04X %04X %04X %04X %02X %02X %02X %02X %02X %02X',
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),
                read(0x6d6),read(0x6d7),read(0x3d41),read(0x3d7f),read(0xf319),read(0xf080)))
            if rel>=102 and rel<=108 then save(frame..'.png') end
            if rel==105 or rel==202 then
                save(frame..'.party',0xf000,1280)
                save(frame..'.vram',0,65536,emu.memType.snesVideoRam)
            end
        end
        if frame==last+202 then
            assert(count%512==0)
            save('final.srm',0x306000,8192,emu.memType.snesMemory)
            entry('done',frame)
            emu.stop(0)
        end
    end,emu.eventType.endFrame)
end

return function(root,hook,entry,read,word,fail,tick)
    if root:find('/sweep/',1,true) then return sweep(root,hook,entry,read,word,fail,tick) end
    local id=tonumber(assert(root:match('/slot%-(%d+)/')))
    local first=0
    emu.addMemoryCallback(function(addr,value)
        local s=emu.getState()
        if s['cpu.pc']~=first then
            entry('mask',string.format('%06X %02X%04X',addr,s['cpu.k'],s['cpu.pc']))
            first=s['cpu.pc']
        end
    end,emu.callbackType.read,0x4b8000,0x4bb3ff,emu.cpuType.snes,emu.memType.snesMemory)
    local function advance()
        local frame=tick()
        if frame==700 then
            assert(read(0xf319)==2 and read(0xf081)==18)
            if id>=33 and id<=40 then
                assert(read(0xf080)==id)
            else
                assert(read(0xf080)==37)
                emu.write(0xf080,id,emu.memType.snesWorkRam)
            end
            entry('id',id)
        end
        return frame
    end
    original(root,hook,entry,read,word,fail,advance)
end
