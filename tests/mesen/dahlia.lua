-- Extend the existing twenty target checks with six negative Ogre cases.
local file=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","sorrel_targets.lua")
local f=assert(io.open(file,"rb"))
local script=f:read("*all")
f:close()
local n
script,n=script:gsub("0x1108,0x1178}","0x1108,0x1178,0x0b78,0x0b78,0x0b78,0x0b78,0x0b78,0x0b70}")
assert(n==1)
script,n=script:gsub('        save%("in",0x8400,1024%)',[[
        if index==21 then put(0x980,3) end
        if index==22 then put(0x97e,0x107) end
        if index==23 then
            for j=0,7 do emu.write(0x10b78+j,emu.read(0xfd0b78+j,emu.memType.snesMemory),mem) end
            emu.write(0x9ac,0x7f,mem)
        end
        if index==24 then emu.write(0x91d,r(0x91d)|8,mem) end
        if index==25 then emu.write(0x91d,r(0x91d)|1,mem) end
        save("in",0x8200,2048)]])
assert(n==1)
script,n=script:gsub('save%("out",0x8400,1024%)','save("out",0x8200,2048)')
assert(n==1)
assert(load(script))()
