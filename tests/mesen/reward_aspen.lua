-- Keep the original natural 76 award. For width fixtures substitute only
-- the digit array passed to the display path, after the award is computed.
local state=os.getenv("RS_AMOUNT_STATE")
if not state then return dofile(os.getenv("RS_TEST").."/reward_amounts.lua") end
local root = os.getenv("RS_OUT").."/"
local amount=assert(os.getenv("RS_AMOUNT"))
-- Older captures placed all strings at 09D7, the start for 76 only.
local aligned=os.getenv("RS_RIGHT_ALIGNED")=="1"
local address=aligned and (0x9D9-#amount) or 0x9D7
local t=12404
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local capture=dofile(os.getenv("RS_TEST").."/reward_willow.lua")(root,hook,read,word,function()return t end)
local log=assert(io.open(root.."formatter.tsv","w"))
local function sample(label)
    local cpu=emu.getState()
    log:write(string.format("%s %d %04X %04X %02X %04X %04X %04X %d %d %d\n",
        label,t,cpu["cpu.sp"],cpu["cpu.d"],cpu["cpu.dbr"],cpu["cpu.a"],cpu["cpu.x"],cpu["cpu.y"],
        word(0xF31A),word(0xF31C),word(0xF31E)))
    log:flush()
end
hook(0x00FF00,function()
    local f=assert(io.open(state,"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    sample("start")
end)
hook(0xC2CF11,function()
    assert(t==12432 and word(0x9aa)==0x9d7 and read(0x91a)==2 and word(0x9d7)==0x0607)
    sample("amount")
    if amount=="76" then return end
    if aligned then emu.write(0x9aa,address%256,emu.memType.snesWorkRam) end
    emu.write(0x91a,#amount,emu.memType.snesWorkRam)
    for i=1,#amount do emu.write(address+i-1,tonumber(amount:sub(i,i)),emu.memType.snesWorkRam) end
end)
if aligned then
    hook(0xFEABFA,function()
        if t>=12432 and word(0x9aa)==address and read(0x9ac)==0 then
            assert(read(0x91a)==#amount)
            local out=assert(io.open(root.."decimal.tsv","a"))
            out:write(string.format("%04X %d ",address,#amount))
            for i=0,#amount-1 do out:write(tostring(read(address+i))) end
            out:write("\n")
            out:close()
        end
    end)
end
hook(0xC2CF4B,function() sample("draw") end)
hook(0xC2CF4F,function()
    sample("return")
    assert(read(0x91a)==#amount)
    for i=1,#amount do assert(read(address+i-1)==tonumber(amount:sub(i,i))) end
end)
emu.addEventCallback(function()
    if (t-8947)%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    capture(t)
    if t==12466 then sample("end") emu.stop(0) end
end,emu.eventType.endFrame)
