-- Party menu Funds. First visit uses Katarina’s real wallet.
return function(root,hook,entry,read,word,fail,tick)
 local frame=0
 local bedroom=os.getenv("RS_BEDROOM") and dofile(os.getenv("RS_BEDROOM"))
 local amounts={100,0,1,9,10,99,100,999,1000,9999,10000,0,8,5555,4321}
 local first,period=7860,240
 local final=first+#amounts*period-1
 local beam=assert(io.open(root..'beam.tsv','w'))
 local logs=assert(io.open(root..'cost.tsv','w'))
 local function save(name,data)
   local f=assert(io.open(root..frame..name,'wb'))
   f:write(data) f:close()
 end
 local function dump(name,mem,pos,n)
   local b={}
   for i=0,n-1 do b[i+1]=string.char(emu.read(pos+i,mem)) end
   save(name,table.concat(b))
 end
 for _,pc in ipairs({0xc5db79,0xc5db7f,0xc53b22,0xc53b28,0xc53b40,0xc53b43,0xc53b64}) do
    hook(pc,function()
        if frame<7800 then return end
        local s=emu.getState()
        logs:write(string.format('%d %06X %d %d %d %d %d\n',frame,pc,s['ppu.scanline'],
                                 s['memoryManager.hClock'],word(0xf31a),word(0x2b26),word(0x610)))
    end)
 end
 emu.addMemoryCallback(function(_,v)
    if frame<7800 then return end
    local s=emu.getState()
    beam:write(string.format('%d %d %d %d\n',frame,s['ppu.scanline'],s['memoryManager.hClock'],v))
 end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
 emu.addEventCallback(function()
    local key
    if frame>=120 and frame<300 and frame%30<4 then key='start'
    elseif frame>=300 and frame<304 then key='down'
    elseif frame>=330 and frame<334 then key='a'
    elseif frame>=375 and frame<465 and (frame-375)%30<4 then key='down'
    elseif bedroom and bedroom[frame]~=nil then key=bedroom[frame]
    elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and 'start' or 'a'
    elseif frame>=first then
        local offset=(frame-first)%period
        if offset<4 then key='select' elseif offset>=120 and offset<124 then key='b' end
    end
    if key then emu.setInput({[key]=true},0) end
 end,emu.eventType.inputPolled)
 emu.addEventCallback(function()
    frame=tick()
    if frame>=first then
        local i=(frame-first)//period+1
        local offset=(frame-first)%period
        if offset==0 and i>1 then
            local v=amounts[i]
            emu.write(0xf31a,v%256,emu.memType.snesWorkRam)
            emu.write(0xf31b,v//256,emu.memType.snesWorkRam)
        end
        entry('party',string.format('%d %d %d %d %d %d',word(0xf31a),word(0xf30a),word(0xf30c),
                                    word(0x914),word(0xd9aa),word(0xd9ac)))
        if offset>=202 and offset<=218 and offset~=210 then save('.png',emu.takeScreenshot()) end
        if offset==36 or offset==39 or offset==40 or offset==41 or offset==90 or offset==210 then
            dump('.vram',emu.memType.snesVideoRam,0,65536)
            dump('.party',emu.memType.snesWorkRam,0xf000,1280)
            if offset==90 or offset==210 then save('.png',emu.takeScreenshot()) end
        end
    end
    if frame==final then logs:close() beam:close() entry('done',frame) emu.stop(0) end
 end,emu.eventType.endFrame)
end
