-- Guard probe. The disposable ROM supplies native P, X, Y and a clean stack.
local folder=os.getenv("RS_OUT")
local input=assert(io.open(folder.."/cases.txt"))
local out=assert(io.open(folder.."/paths.tsv","w"))
local ram=emu.memType.snesWorkRam
local function put(p,v) emu.write(p,v%256,ram) end
local function pair(p,v) put(p,v) put(p+1,v//256) end
local function word(p) return emu.read(p,ram)+256*emu.read(p+1,ram) end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local pending=nil
hook(0xc01c20,function()
    assert(not pending)
    local line=input:read("*l")
    if line==nil then input:close() out:close() emu.stop(0) return end
    pending={}
    for s in string.gmatch(line,"%d+") do table.insert(pending,tonumber(s)) end
    local bank,cursor,limit,event,depth=table.unpack(pending)
    put(0x7a,bank) pair(0x78,cursor) pair(0x7b,limit)
    pair(0xd51b,event) put(0x77,depth)
    if pending[6] then
        put(0xef00,pending[6])
        put(0xef20,pending[7])
    end
end)
local function finish(where)
    local s=emu.getState()
    assert(pending and s["cpu.sp"]==0x1fff and s["cpu.y"]==0x5aa5 and (s["cpu.ps"]&0x30)==0x20)
    assert(word(0xd51b)==pending[4] and emu.read(0x77,ram)==pending[5])
    if pending[6] then
        assert(emu.read(0xef00,ram)==pending[6] and emu.read(0xef20,ram)==pending[7])
    end
    out:write(string.format("%06X %02X %04X %04X %02X\n",where,emu.read(0x7a,ram),word(0x78),word(0x7b),s["cpu.x"]))
    pending=nil
end
for _,pc in ipairs({0xc01c8c,0x542206,0xc02095,0xc01bdd,0xc02285,0xc01c7a}) do
    hook(pc,function() finish(pc) end)
end
