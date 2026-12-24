-- Select rows with the controller after entering the original script.
return function(root,dest,variant,hook,read,word,frame,entry)
    local function flag(index,x)
        local pos = 0xF46A+index//2
        local old = read(pos)
        emu.write(pos,index%2==0 and x*16+old%16 or old-old%16+x,emu.memType.snesWorkRam)
    end
    if dest==0x032 then flag(0xB5,4) end
    if dest==0x447 then flag(0x35,0) flag(0x36,0) flag(0x37,0) flag(0x30,12) end
    if dest==0x478 then flag(0x33,0) flag(0x34,0) end
    if dest==0x528 then flag(0xB7,0) end
    if dest==0xAAC then
        flag(0x88,0) flag(0xA5,0) flag(0x80,0)
        flag(0xB3,variant:sub(1,5)=="train" and 1 or 0)
    end
    local picks = variant:match("%d+$")
    local count,shot,presses = 0,nil,{}
    local function press(t,key)
        for i=t,t+2 do presses[i]=key end
    end
    emu.addEventCallback(function()
        local key = presses[frame()]
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    local function cursor(tag)
        entry(tag,string.format("%02X %02X",read(0xD3BF),read(0xD3C1)))
    end
    -- Overlapping windows can wait here even without a 2C command.
    hook(0xC026CF,function() press(frame()+28,"a") end)
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        local code = emu.read(pc,emu.memType.snesMemory,false)
        if code==0x27 or code==0x31 then
            count = count+1
            local row = tonumber(picks:sub(count,count))
            cursor("menu")
            if not row then return end
            for i=1,row do press(frame()+24*i,"down") end
            shot = frame()+24*row+20
            press(shot+10,"a")
        elseif code==0x2F or code==0x30 then cursor("select") end
    end)
    hook(0xC02EEC,function()
        local slot = 0xD6BD+word(0xD6BB)-2
        entry("queue",string.format("%02X%02X %02X%04X",read(slot),read(slot+1),read(0x7A),word(0x78)))
    end)
    emu.addEventCallback(function()
        if frame()==shot then
            cursor("chosen")
            local png = assert(io.open(root.."menu"..count..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
            if dest==0xAAC or dest==0x8A7 then
                local data = assert(io.open(root.."menu.bin","wb"))
                local top = word(0xD502)
                local vram = emu.memType.snesVideoRam
                data:write(string.pack("<I2",shot))
                local h,w = 2*read(0xD5C1),2*read(0xD5C0)
                for y=0,h-1 do
                    for x=0,w-1 do
                        local pos = 2*(top+32*y+x)
                        local tile = emu.read(pos,vram)+256*emu.read(pos+1,vram)
                        data:write(string.pack("<I2",tile))
                        for i=0,15 do data:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
                    end
                end
                data:close()
            end
        end
    end,emu.eventType.endFrame)
end
