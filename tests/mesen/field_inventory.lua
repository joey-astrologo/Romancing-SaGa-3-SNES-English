-- Ask the installed renderer about every possible marker in the supplied
-- script spans. The temporary cartridge uses quince_run's non-drawing exits.
local out=assert(io.open(os.getenv('RS_OUT')..'/markers.bin','wb'))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function put(addr,val)
    emu.write(addr,val%256,emu.memType.snesWorkRam)
end
local pcs,owner,limit={},{},{}
for id,a,b in os.getenv('RS_STORY_BANKS'):gmatch('(%x+):(%x+):(%x+)') do
    for pc=tonumber(a,16),tonumber(b,16)-1 do
        local byte=emu.read(pc,emu.memType.snesMemory,false)
        if byte>=80 and byte<96 then
            pcs[#pcs+1]=pc
            owner[pc]=tonumber(id,16)
            limit[pc]=tonumber(b,16)
        end
    end
end
local n,pending=0,false
hook(0xc01c20,function()
    assert(not pending)
    n=n+1
    local pc=pcs[n]
    if not pc then out:close() emu.stop(0) return end
    local cursor=(pc+1)%65536
    put(0xd51b,owner[pc])
    put(0xd51c,owner[pc]//256)
    put(0x7b,limit[pc])
    put(0x7c,limit[pc]//256)
    put(0x78,cursor)
    put(0x79,cursor//256)
    put(0x7a,pc//65536)
    put(0x8d,emu.read(pc,emu.memType.snesMemory,false)-80)
    put(0x8e,0)
    pending=true
end)
local function finish(hit)
    assert(pending)
    local pc=pcs[n]
    out:write(string.char(pc//65536,(pc//256)%256,pc%256,hit))
    pending=false
end
hook(0xfa5c1c,function()finish(1)end)
hook(0xfa5c13,function()finish(0)end)
