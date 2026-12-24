-- Native menu choices with eight test stacks per inventory page.
return function(root,hook,entry,read,word,fail,tick)
    local frame = 0
    local keys = {[7860]="select",[7980]="a",[8070]="a",[8160]="a",[8280]="b",[8370]="b",
                  [8460]="b",[8550]="down",[8610]="down",[8670]="down",[8730]="a"}
    local shots = {[8160]="equipped",[8250]="replacement",[8820]="inventory"}
    local stacks = {[7800]={13,86,17,106,0,21,14,123}}
    local finish
    for page=0,31 do
        local start = 8850+690*page
        keys[start]="b"
        local bag = {}
        for i=0,7 do
            bag[i+1]=(page*8+i)%255
            if i>0 then keys[start+150+60*i]="down" end
            finish=start+180+60*i
            shots[finish]=string.format("stack%03d",page*8+i)
        end
        stacks[start+60]=bag
        keys[start+90]="a"
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    hook(0xC5D768,function()
        local cpu=emu.getState()
        local dp=cpu["cpu.d"]
        local src=read(dp+0x77)*65536+word(dp+0x75)
        if src>=0xFD0280 and src<0xFD0A80 then
            entry("name",string.format("%06X %04X",src,word(dp+10)))
        end
    end)
    emu.addEventCallback(function()
        local key = keys[frame-frame%30]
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
        if stacks[frame] then
            for i,id in ipairs(stacks[frame]) do
                local pos=0xF32A+2*(i-1)
                emu.write(pos,id,emu.memType.snesWorkRam)
                emu.write(pos+1,i==1 and 99 or i,emu.memType.snesWorkRam)
                entry("stack",string.format("%02X %d",read(pos),read(pos+1)))
            end
        end
        if shots[frame] then
            local png=assert(io.open(root..shots[frame]..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
            entry("screen",shots[frame])
        end
        if frame==finish+10 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
