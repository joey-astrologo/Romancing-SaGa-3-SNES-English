-- Keep the existing Alder/Hazel record of three fixed scratch addresses.
-- Observe the actual amount via the game's own pointer before its first draw.
local root=assert(os.getenv("RS_OUT")).."/"
local function read(addr) return emu.read(addr,emu.memType.snesWorkRam) end
local function record()
    local ptr=read(0x9aa)+read(0x9ab)*256
    local n=read(0x91a)
    assert(ptr+n==0x9d9 and n>0 and n<=4)
    local file=assert(io.open(root.."formatted.bin","wb"))
    for i=0,n-1 do file:write(string.char(read(ptr+i))) end
    file:close()
end
for _,pc in ipairs({0xc2cf11,0xc2cf70}) do
    emu.addMemoryCallback(record,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_TEST")).."/wallet_rowan.lua")
