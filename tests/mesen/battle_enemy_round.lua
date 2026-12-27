-- Exercise the new paths throughout the forest Defend replay. Substitute
-- display pointers only, leaving the actual enemies and AI alone.
local ram=emu.memType.snesWorkRam
local root=assert(os.getenv("RS_OUT")).."/"
local log=assert(io.open(root.."labels.tsv","w"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function word(a) return emu.read(a,ram)+256*emu.read(a+1,ram) end
local function put(a,v)
    emu.write(a,v%256,ram)
    emu.write(a+1,v//256,ram)
end
local function substitute(start,finish)
    local saved
    hook(start,function()
        saved=word(0x9aa)
        local label=assert(({[0x0b80]=13,[0x1200]=277})[saved])
        put(0x9aa,0x0a80+label*8)
    end)
    hook(finish,function()
        log:write(string.format("%06X %04X %04X %04X %04X\n",start,saved,word(0x9aa),word(0x97e),word(0x980)))
        log:flush()
        put(0x9aa,saved)
    end)
end
substitute(0xc244c1,0xc244df)
substitute(0xc2c972,0xc2c9e6)
-- End after the first victory. A later random encounter can have other IDs.
local f=assert(io.open(assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","battle_shortcuts.lua"),"rb"))
local driver,n=f:read("*all"):gsub("defend=13200","defend=11900")
f:close()
assert(n==1)
assert(load(driver))()
