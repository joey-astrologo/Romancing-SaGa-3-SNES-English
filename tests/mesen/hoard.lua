-- One call to the live FD reader per row, on a disposable native-mode ROM.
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
    if not line then input:close() out:close() emu.stop(0) return end
    pending={}
    for s in string.gmatch(line,"%d+") do table.insert(pending,tonumber(s)) end
    local bank,cursor,limit,value,y=table.unpack(pending)
    put(0x7a,bank) pair(0x78,cursor) pair(0x7b,limit)
    pair(0xef01,value) pair(0x70,y)
    if pending[6] then
        pair(0xef00,value)
        put(0xf000+128*pending[6],value)
        pair(0x93,0)
    end
end)
for _,pc in ipairs({0x67a282,0x67a2a2}) do
    hook(pc,function()
        local s=emu.getState()
        assert(pending and s["cpu.sp"]==0x1fff and (s["cpu.ps"]&0x30)==0)
        assert(word(pending[6] and 0xef00 or 0xef01)==pending[4] and word(0x7b)==pending[3] and emu.read(0x7a,ram)==pending[1])
        out:write(string.format("%06X %04X %d %d\n",pc,word(0x78),s["cpu.y"],s["cpu.a"]))
        pending=nil
    end)
end
