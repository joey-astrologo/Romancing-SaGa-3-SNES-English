-- Enter the bank comparison with A8 set from the substitution's caller.
local root=os.getenv('RS_OUT')
local rows=assert(io.open(root..'/cases.txt'))
local out=assert(io.open(root..'/timing.tsv','w'))
local glyphs=assert(io.open(root..'/masks.bin','wb'))
local ram=emu.memType.snesWorkRam
local function put(p,x) emu.write(p,x%256,ram) end
local function pair(p,x) put(p,x) put(p+1,x//256) end
local function hook(p,f)
    emu.addMemoryCallback(f,emu.callbackType.exec,p,p,emu.cpuType.snes,emu.memType.snesMemory)
end
local start
hook(0xc01c20,function()
    assert(not start)
    local line=rows:read('*l')
    if not line then
        rows:close()
        out:close()
        glyphs:close()
        emu.stop(0)
        return
    end
    local values={}
    for x in string.gmatch(line,'%d+') do table.insert(values,tonumber(x)) end
    local b,d,ev,pos,lim,cur,stop,bank,x,y,z=table.unpack(values)
    put(0xd51f,b) put(0x77,d) pair(0xd51b,ev) pair(0xd51d,pos) pair(0xd520,lim)
    pair(0x78,cur) pair(0x7b,stop) put(0x7a,bank)
    put(0xd56d,x) put(0xd56e,y) put(0xd56f,z)
end)
hook(0x542100,function() start=emu.getState().masterClock end)
for _,addr in ipairs({0x532c00,0x556007,0xfa5b90,0xfa5cac})do
    hook(addr,function()
        local s=emu.getState()
        assert(start and s['cpu.sp']==0x1fff)
        out:write(string.format('%06X %d %d\n',addr,s['cpu.ps']&0x30,s.masterClock-start))
        if addr==0xfa5cac then
            for i=0,63 do glyphs:write(string.char(emu.read(0xd33f+i,ram))) end
        end
        start=nil
    end)
end
