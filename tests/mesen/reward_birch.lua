-- Warm-start either assisted fight after combat, just before the first award.
local state=os.getenv("RS_REWARD_STATE")
local roof=assert(os.getenv("RS_SCENE"))=="A16"
local t=roof and 12404 or 11177
if not state then
    return function(root,hook,read,word,frame,entry)
        local original=dofile(os.getenv("RS_VICTORY"))(root,hook,read,word,frame,entry)
        local saved=false
        hook(0x00FF07,function()
            if frame()==t and not saved then
                saved=true
                local file=assert(io.open(root.."start.mss","wb"))
                file:write(emu.createSavestate())
                file:close()
            end
        end)
        return original
    end
end
local root=os.getenv("RS_OUT").."/"
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local function write(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
local capture=dofile(os.getenv("RS_TEST").."/reward_willow.lua")(root,hook,read,word,function()return t end)
hook(0x00FF00,function()
    local f=assert(io.open(state,"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
-- Temporarily substitute the message selector, then restore the real one.
hook(0xC2CDC2,function()
    assert(read(0x93d)==0)
    write(0x93d,1)
end)
hook(0xC2CDE2,function()
    assert(read(0x93d)==1)
    write(0x93d,0)
end)
if roof then
    hook(0xC2CF11,function()
        assert(t==12432 and word(0x9aa)==0x9d7 and read(0x91a)==2 and word(0x9d7)==0x0607)
        write(0x91a,1)
        write(0x9d7,1)
    end)
else
    hook(0xC2CE7A,function()
        assert(read(0x946)==0xdc)
        write(0x946,0xdb)
    end)
    hook(0xC2CEC0,function()
        assert(word(0x9aa)==0x958 and read(0x9ac)==0xfd)
    end)
    hook(0xC2CEEA,function()
        assert(read(0x946)==0xdb)
        write(0x946,0xdc)
    end)
end
emu.addEventCallback(function()
    if (t-(roof and 8947 or 8098))%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    capture(t)
    if t==(roof and 12466 or 11225) then emu.stop(0) end
end,emu.eventType.endFrame)
