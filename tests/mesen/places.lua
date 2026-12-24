-- Rewind at the two place ID reads, once per slot. Only the last
-- illustration for each reader proceeds through the original tile upload.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function sweep(key,start,call,src,dest,example)
        local state,slot,original
        local out=assert(io.open(root..key..".bin","wb"))
        local function select(id) emu.write(src,id,emu.memType.snesWorkRam) end
        hook(start,function()
            if not state then
                original=read(src)
                state=emu.createSavestate()
                slot=0
                entry(key,original)
                select(slot)
            elseif not slot and key=="file" then
                original=read(src)
                entry("redraw",original)
                slot=example
                select(slot)
            end
        end)
        hook(call,function()
            if not slot then return end
            assert(word(0x675)==0x1dc0+10*slot and word(0x638)==2*slot)
            assert(read(0x677)==0xfd and word(0x60a)==dest and word(0x606)==10)
            select(original)
        end)
        hook(call+3,function()
            if not slot then return end
            if not out then slot=nil return end
            local bytes={}
            for j=0,639 do bytes[j+1]=string.char(read(0x2b28+dest+j)) end
            out:write(table.concat(bytes))
            if slot==255 then
                out:close()
                out=nil
                entry(key.."-done",256)
                emu.loadSavestate(state)
                select(example)
                slot=example
            else
                slot=slot+1
                emu.loadSavestate(state)
                select(slot)
            end
        end)
    end
    sweep("party",0xc5d7ef,0xc5d813,0xf30e,0x280,60)
    sweep("file",0xc5ceb8,0xc5cedb,0x43e4,0xc04,59)
    local keys={[7860]="select",[7980]="up",[8040]="a",[8160]="a",[8280]="b",[8400]="a"}
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame%30>=4 then key=nil end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame==7960 or frame==8140 or frame==8260 or frame==8530 then
            local f=assert(io.open(root..frame..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
            entry("shot",read(0xf30e))
        end
        if frame==8530 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
