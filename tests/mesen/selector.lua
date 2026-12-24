-- The fixture runs the original pointer lookup once per ID, without executing scripts.
local out = assert(io.open(os.getenv("RS_OUT").."/lookups.tsv","w"))
local function read(address) return emu.read(address,emu.memType.snesWorkRam) end
local function word(address) return read(address) + read(address+1)*256 end
local function hook(address, fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,address,address,emu.cpuType.snes,emu.memType.snesMemory)
end
local before, probes, number = nil, 0, 0
local failed = false
local function fail(message)
    if failed then return end
    failed = true
    out:write(number," ",message,"\n")
    out:flush()
    emu.stop(1)
end
hook(0xC01B86,function()
    if before or word(0x8d) ~= number or word(0xd51b) ~= number then return fail("wrong ID") end
    before, probes = emu.getState(), 0
end)
-- Check either the comparison at the start of a sparse row or the
-- exact read order of a direct slot (bank, then bounds on a hit).
local direct = os.getenv("RS_DIRECT") == "1"
local offsets = {2,0,1,3,4}
local reads = 0
local origin = tonumber(os.getenv("RS_TABLE"))
local limit = origin + (direct and 5 or 7)*tonumber(os.getenv("RS_COUNT"))
emu.addMemoryCallback(function(addr)
    if direct then
        reads = reads + 1
        if not before or addr-origin ~= 5*number + (offsets[reads] or -1) or reads>5 then
            return fail("wrong direct address")
        end
        if reads == 1 then probes = probes+1 end
    elseif (addr-origin)%7 == 0 then probes = probes+1 end
end, emu.callbackType.read,origin,limit-1,emu.cpuType.snes,emu.memType.snesMemory)
hook(0xC01B8A,function()
    if direct then
        local bank = emu.read(origin + 5*number + 2,emu.memType.snesMemory)
        if probes ~= 1 or reads ~= (bank == 0 and 1 or 5) then return fail("wrong direct count") end
        reads = 0
    end
    local after = emu.getState()
    if not before or after["cpu.ps"] ~= (before["cpu.ps"] | 0x20) then return fail("status") end
    for _,key in ipairs({"cpu.a","cpu.x","cpu.y","cpu.sp","cpu.d","cpu.dbr","cpu.k"}) do
        if after[key] ~= before[key] then return fail(key) end
    end
    if word(0x8d) ~= number or word(0xd51b) ~= number then return fail("changed ID") end
    out:write(string.format("%03X\t%02X\t%04X\t%04X\t%d\n",number,read(0x7a),word(0x78),word(0x7b),probes))
    before, number = nil, number+1
    if number == 3072 then
        out:close()
        emu.stop(0)
    end
end)
