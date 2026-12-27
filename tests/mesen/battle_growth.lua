-- Reuse the party and solo checkpoints. Record actual time before the next award.
local root=assert(os.getenv("RS_OUT")).."/"
local key=assert(os.getenv("RS_CASE"))
local ram=emu.memType.snesWorkRam
local function byte(p)return emu.read(p,ram)end
local function word(p)return byte(p)+256*byte(p+1)end
local log=assert(io.open(root.."times.tsv","w"))
local serial=0
local shot
local function hook(pc)
    emu.addMemoryCallback(function()
        local s=emu.getState()
        log:write(string.format("%06X %d %04X %02X %04X %04X %04X\n",
            pc,s.masterClock,word(0x914),byte(0x93d),word(0x97a),word(0x980),word(0x97c)))
        log:flush()
        if pc==0xc2ce26 or pc==0xc2ce3f or pc==0xc2cda2 or pc==0xc2cde2 then
            local v={}
            local pre=pc==0xc2ce26
            for i=0x8200,0xb9ff do v[#v+1]=string.char(byte(i))end
            local file=assert(io.open(root..serial..(pre and "pre" or "post")..".bin","wb"))
            file:write(table.concat(v))
            file:close()
            if not pre then shot=7 serial=serial+1 end
        end
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,pc in ipairs({0xc2cd85,0xc2cdc2,0xc2cdf7,0xc2ce26,0xc2ce3f,0xc2cda2,0xc2cde2,
                     0xc2dbe6,0xc2e09c})do hook(pc)end
emu.addEventCallback(function()
    if shot then
        shot=shot-1
        if shot==0 then
            local f=assert(io.open(root..(serial-1).."shot.png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
            shot=nil
        end
    end
end,emu.eventType.endFrame)
local script=(key=="hp" or key=="base") and "aspen_cases.lua" or
             (key=="mp" and "gain_linden.lua" or "gain_alder.lua")
dofile(assert(os.getenv("RS_TEST")).."/"..script)
