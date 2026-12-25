-- Katarina's ordinary Save route. The limits case changes display sources only.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    -- Mesen can deliver one last callback after stop was requested.
    local finished=false
    local wide=root:find('/wide/',1,true)
    local keys={[7860]='select',[7980]='up',[8070]='a',[8190]='a',[8370]='a',
        [8490]='a',[8610]='down',[8730]='a',[8850]='a',[8970]='a',[9090]='down',
        [9210]='a',[9330]='a',[9450]='a',[9570]='a',[9690]='right',[9810]='a',
        [9930]='b',[10050]='b'}
    local function write(i,d) emu.write(i,d,emu.memType.snesWorkRam) end
    local function save(suffix,content)
        local f=assert(io.open(root..frame..suffix,'wb'))
        f:write(content) f:close()
    end
    local function dump(tag,pos,n,space)
        local b={}
        for i=0,n-1 do b[#b+1]=string.char(emu.read(pos+i,space)) end
        save(tag,table.concat(b))
    end
    local beam=assert(io.open(root..'beam.tsv','w'))
    emu.addMemoryCallback(function(_,v)
        if not finished and frame>=7800 then
            local s=emu.getState()
            beam:write(string.format('%d %d %d %d\n',frame,s['ppu.scanline'],s['memoryManager.hClock'],v))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    for _,pc in ipairs({0xc57f10,0xc57f73,0xc57ff8,0xc5829f,0xc5ccf7,0xc5cdc3,0xc5ce33,0xc5ceec,
            0xc5cefa,0xc5d07a,0xc5ce82,0xc5cba8,0xc5f474,0xc5f4af,0xc5fae8,0xc582f0}) do
        hook(pc,function()
            if finished or frame<7800 then return end
            local s=emu.getState()
            if pc==0xc5cdc3 and wide then
                local i=read(0x668)+1
                local hp=({999,111,9})[i]
                write(0x43e0,hp%256) write(0x43e1,hp//256)
                write(0x43e2,({1,12,7})[i]) write(0x43e3,({10,12,8})[i])
                write(0x43e6,({99,10,1})[i]) write(0x43e7,({59,0,9})[i])
            end
            if pc==0xc5829f and frame>8200 and frame%60~=0 then return end
            entry('draw',string.format('%06X %02X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X',
                pc,read(0x668),word(0x606),word(0x60a),word(0x60e),word(0x610),word(0x43e0),word(0x43e2),word(0x43e6),
                word(0x2b24),word(0x2b26),word(0x3728),word(0x372a),s['cpu.a'],s['cpu.x'],s['cpu.y']))
        end)
    end
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 and frame%30<4 then key='start'
        elseif frame>=300 and frame<304 then key='down'
        elseif frame>=330 and frame<334 then key='a'
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key='down'
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and 'start' or 'a'
        elseif frame%30>=4 then key=nil end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        if finished then return end
        frame=tick()
        if frame==7800 and wide then
            write(0xf30a,11) write(0xf30b,59) write(0xf30c,53)
        end
        if frame>=7800 then
            entry('state',string.format('%04X %04X %04X %04X %04X %04X %02X %02X %02X',
                word(0xf30a),word(0xf30c),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),
                read(0x6dc),read(0x3d41),read(0x3d7f)))
        end
        if frame>=7950 and (frame%30==0 or frame%120>=30 and frame%120<=48) then
            dump('.vram',0,65536,emu.memType.snesVideoRam)
            dump('.party',0xf000,1280,emu.memType.snesWorkRam)
            if frame%30==0 then save('.png',emu.takeScreenshot()) end
        end
        if frame==10200 then
            finished=true
            beam:close() entry('done',frame) emu.stop(0)
        end
    end,emu.eventType.endFrame)
end
