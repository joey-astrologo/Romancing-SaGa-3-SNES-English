-- Capture a pre-reward checkpoint on the normal, assisted rooftop route or
-- load one to substitute only the digits passed to the reward formatter.
local state=os.getenv("RS_AMOUNT_STATE")
if not state then
    return function(root,hook,read,word,frame,entry)
        local original=dofile(os.getenv("RS_VICTORY"))(root,hook,read,word,frame,entry)
        local saved=false
        hook(0x00FF07,function()
            if frame()==12404 and not saved then
                saved=true
                local file=assert(io.open(root.."amount.mss","wb"))
                file:write(emu.createSavestate())
                file:close()
            end
        end)
        return original
    end
end
local root = os.getenv("RS_OUT").."/"
local amount=assert(os.getenv("RS_AMOUNT"))
local t=12404
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local capture=dofile(os.getenv("RS_TEST").."/reward_willow.lua")(root,hook,read,word,function()return t end)
hook(0x00FF00,function()
    local f=assert(io.open(state,"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
hook(0xC2CF11,function()
    assert(t==12432 and word(0x9aa)==0x9d7 and read(0x91a)==2 and word(0x9d7)==0x0607)
    emu.write(0x91a,#amount,emu.memType.snesWorkRam)
    for i=1,#amount do emu.write(0x9d6+i,tonumber(amount:sub(i,i)),emu.memType.snesWorkRam) end
end)
emu.addEventCallback(function()
    if (t-8947)%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    capture(t)
    if t==12466 then emu.stop(0) end
end,emu.eventType.endFrame)
