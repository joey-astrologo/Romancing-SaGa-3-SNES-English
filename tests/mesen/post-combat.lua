-- Standalone linked fixture. Never install the room fixture's post-combat flag hook.
return function(root,hook,read,word,frame,entry)
    local scene = assert(os.getenv("RS_SCENE"))
    local roof = scene=="A16"
    local trained = os.getenv("RS_TRAINED")=="1"
    local pause = tonumber(os.getenv("RS_PAUSE"),16)
    local maximum = roof and 16999 or 16000
    local destination = roof and 0xA14 or 0x6E6
    local armed,battle,returned,kill,cue,closed
    local top
    local script = assert(io.open(root.."script.tsv","w"))
    local function shot(name)
        local f=assert(io.open(root..name..".png","wb"))
        f:write(emu.takeScreenshot())
        f:close()
    end
    local function write(addr,x)
        assert(not battle)
        emu.write(addr,x,emu.memType.snesWorkRam)
        entry("setup",string.format("%04X %02X",addr,read(addr)))
    end
    hook(0xC01B4C,function()
        if armed or word(0x8D)~=0x406 then return end
        armed=true
        write(0x8D,destination%256)
        write(0x8E,destination//256)
    end)
    hook(0xC0C1DF,function()
        if armed and roof and word(0xD0A7)==0x25F then
            assert(read(0x2A)==0xF8 and word(0x28)==0xC0A4)
            write(0x28,0xE0)
            write(0x29,0x8F)
        end
    end)
    local function tiles(tick)
        local h,w = roof and 6 or 8,roof and 18 or 28
        local vram = emu.memType.snesVideoRam
        local f = assert(io.open(root.."reply.bin","wb"))
        f:write(string.pack("<I2",tick))
        for y=0,h-1 do
            for x=0,w-1 do
                local a = 2*(top+32*y+x)
                local tile = emu.read(a,vram)+256*emu.read(a+1,vram)
                f:write(string.pack("<I2",tile))
                for i=0,15 do f:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        f:close()
    end
    hook(0xC01BC6,function()
        if not armed then return end
        local pc=read(0x7A)*65536+word(0x78)
        local code=emu.read(pc,emu.memType.snesMemory,false)
        local w=word(0xD5A5)
        script:write(string.format("%d %06X %02X %03X %02X %02X %04X %04X %02X\n",
            frame(),pc,code,word(0xD51B),w,read(0xD5A7+w),word(0xD5C0+w),word(0xD5C2+w),read(0xD5B1+w)))
        script:flush()
        if code==0x19 then
            assert(not battle and read(0xF000)==7 and word(0xF014)==145)
            if trained then
                local stat=roof and 30 or 25
                local initial={[0x14]=231,[0x15]=3,[0x16]=231,[0x17]=3,[0x1A]=99,[0x1B]=99,
                    [0x1E]=stat,[0x20]=stat,[0x25]=50,[0x37]=0x1B,[0x47]=0x11,[0x48]=0x5E,
                    [0x4B]=roof and 0x66 or 0x6A,[0x4C]=0xAF,[0x4D]=0xBB,[0x4E]=0xD8}
                for i=0x14,0x4E do if initial[i] then write(0xF000+i,initial[i]) end end
            end
            battle=frame()
            entry("battle",string.format("%06X %02X %04X",pc,emu.read(pc+1,emu.memType.snesMemory,false),word(0xD0A7)))
        elseif battle and not returned then
            returned=frame()
            entry("result",string.format("%06X %02X %04X",pc,read(0xF4A3),word(0xF014)))
        elseif pc==0xFCC807 then
            entry("check",string.format("%02X",read(0xF4A3)))
        elseif pc==pause then
            entry("pause",string.format("%06X %04X",pc,word(0xD0A7)))
            cue=frame()+12
            top=word(0xD5BA+w)-64*read(0xD5C3+w)-2*read(0xD5C2+w)
        elseif cue and code==0x2A and not closed then
            closed=frame()
            entry("close",string.format("%06X",pc))
        end
    end)
    local previous
    hook(0xC20450,function()
        if battle and not returned then
            local base=word(0x99E)
            local line=string.format("%04X %02X %02X",base,read(base+8),read(base+5))
            if previous~=line then entry("action",line) previous=line end
        end
    end)
    emu.addEventCallback(function()
        if not armed then return end
        local now=frame()
        if not battle then
            if now>=8260 and (now-8260)%180<2 then emu.setInput({a=true},0) end
        elseif not returned then
            local t=now-battle
            if t%30<4 and (not trained or not roof or t>=180) then
                if trained and t>=210 and t<214 then emu.setInput({down=true},0)
                else emu.setInput({a=true},0) end
            end
        elseif (now-returned)%180<2 then emu.setInput({a=true},0) end
    end,emu.eventType.inputPolled)
    local old,seen
    return function(now)
        if battle and not returned then
            local t=now-battle
            if t==230 then shot("menu") end
            if t==400 then shot("attack") end
            if word(0x2016)==maximum and read(0x2280)==7 then
                local hp=word(0x2014)
                local current=string.format("%d %d %d",hp,word(0x2294),read(0x229A))
                if previous and old~=current then
                    old=current
                    entry("hp",current)
                    if hp==0 and not kill then kill=now end
                end
            end
            if kill and now==kill+60 then shot("defeat") end
        end
        if cue==now then shot("reply") tiles(now) end
        if closed and now>=closed+5 then
            entry("finish",scene)
            emu.stop(0)
        end
    end
end
