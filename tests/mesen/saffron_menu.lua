-- Reuse the original field drivers. Only observe the new ROM and the cache.
return function(root,hook,entry,read,word,fail,tick)
    local getenv=os.getenv
    local key=root:find('/shop/',1,true) and 'cinnamon_shop.lua' or 'chestnut_equipment.lua'
    local path=getenv('RS_BUSINESS'):gsub('saffron_menu.lua$',key)
    local reads=0
    local first=0
    emu.addMemoryCallback(function(addr)
        local pc=emu.getState()
        if addr<0x65d200 or addr>=0x65dcc0 then
            entry('unknown',string.format('%06X %02X%04X',addr,pc['cpu.k'],pc['cpu.pc']))
        else
            if reads%1216==0 then
                first=addr
                entry('source',string.format('%06X %02X%04X',addr,pc['cpu.k'],pc['cpu.pc']))
            end
            assert((first==0x65d800 or first==0x65d200) and addr==first+reads%1216)
            assert(pc['cpu.k']==0x65 and pc['cpu.pc']==0xd041)
            reads=reads+1
            if reads%1216==0 then entry('complete',reads) end
        end
    end,emu.callbackType.read,0x65d000,0x65dcbf,emu.cpuType.snes,emu.memType.snesMemory)
    os.getenv=function(k)
        if k=='RS_BUSINESS' then return path end
        return getenv(k)
    end
    local defense=root:find('/guard/',1,true)
    local stop=root:find('/last/',1,true)
    local selector=root:find('/phase/full/shoulder/',1,true)
    local frame=0
    if key=='cinnamon_shop.lua' then
        hook(0xc5cba8,function()
            if frame>=780 then
                entry('formatter',string.format('%04X %04X %04X %04X %04X %04X',
                      word(0x606),word(0x608),word(0x60a),word(0x60c),word(0x60e),word(0x610)))
            end
        end)
    end
    local function observe()
        local f=tick()
        frame=f
        if (stop or defense) and f==7800 then
            assert(read(0xf000)==7 and read(0xf319)==1)
            -- Supply four shield types. The last has a blank defense and 99% evade.
            for i,id in ipairs({80,87,81,95}) do
                emu.write(0xf046+i,id,emu.memType.snesWorkRam)
            end
        end
        local full=selector and math.abs(f-9150)<=12
        if full then
            local file=assert(io.open(root..f..'.ppu','wb'))
            for _,region in ipairs({{emu.memType.snesVideoRam,65536},
                                     {emu.memType.snesSpriteRam,544},{emu.memType.snesCgRam,512}})do
                local data={}
                for j=1,region[2]do data[j]=string.char(emu.read(j-1,region[1]))end
                file:write(table.concat(data))
            end
            file:close()
        end
        if root:find('/phase/',1,true) and (full or math.abs(f-8640)<=6 or math.abs(f-9150)<=6
            or key=='cinnamon_shop.lua' and (math.abs(f-405)<=3 or math.abs(f-3135)<=3 or
            math.abs(f-3225)<=3 or math.abs(f-3735)<=3 or math.abs(f-3855)<=3 or
            math.abs(f-3975)<=3 or math.abs(f-4095)<=3 or math.abs(f-4215)<=3 or
            math.abs(f-4380)<=3)) then
            local file=assert(io.open(root..f..'.png','wb'))
            file:write(emu.takeScreenshot())
            file:close()
        end
        return f
    end
    dofile(path)(root,hook,entry,read,word,fail,observe)
    if stop then
        emu.addEventCallback(function()
            if frame>=8370 and frame<8790 then
                emu.setInput({up=false,down=false,a=false,b=false},0)
            end
        end,emu.eventType.inputPolled)
    end
    os.getenv=getenv
end
